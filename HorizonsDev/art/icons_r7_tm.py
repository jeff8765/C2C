"""Horizons round 7 "Tapestry", batch TM - the thread "the Remedy" (medicine and public health).

10 technology emblems (fin(cv, 'azure')), 13 ordinary buildings (bronze before the Industrial era, steel after,
the Sol-wide Radiation Repair Ward violet), 6 World Wonders (gold) and the National Wonder Royal College of Surgeons
(silver), each wonder as a 64 px icon and a 720 x 480 splash from ONE scene function.

Render (from this folder):
    python icons_r7_tm.py [ids]                       icons    -> out/png, out/big, out/<SHEET>_sheet.png
    PAINT_MODE=splash python icons_r7_tm.py [ids]     splashes -> out/splash, out/<SHEET>_splash_N.png
The sheet prefix is the environment variable SHEET (default r7_tm).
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
from icons_r2_fw_a import rects, lines, ells, polys, glowdot, fig, bez, blade
from icons_r4_qa import rp, arcpts, ellp, cr, spoly, sline, body, hd, sitting
import kit_people as KP

ICON = (MODE == 'icon')


# ============================================================== helpers
def mw(icon, other):
    """Mode-dependent size: thin things must stay visible after the 6x reduction of an icon."""
    return icon if ICON else other


def field(cv, inner, outer, cx=0.5, cy=0.42, r=0.8, tex=0.10, scale=6):
    """Calm graded backdrop for emblems: radial glow with a faint mottle."""
    cv.fill(rgrad(cx, cy, r, inner, outer))
    n = noise(cv.rng, scale, 3)
    cv.img = np.clip(cv.img * (1 - tex / 2 + tex * n[..., None]), 0, 1)


def ax(p0, p1):
    """Local frame along p0 -> p1: f(t, v) = point at fraction t of the way, offset v (absolute) to the left side."""
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1e-6
    nx, ny = -dy / L, dx / L
    return lambda t, v=0.0: (x0 + dx * t + nx * v, y0 + dy * t + ny * v)


def spindle(A, t0, t1, w, p=0.8, a=1.0, n=40):
    """Leaf / olive outline along frame A between t0 and t1, half-width w; a < 1 moves the widest point toward t0."""
    up, dn = [], []
    for i in range(n + 1):
        s = i / float(n)
        t = t0 + (t1 - t0) * s
        h = w * max(0.0, math.sin(math.pi * s ** a)) ** p
        up.append(A(t, h))
        dn.append(A(t, -h))
    return poly(up + dn[::-1])


def shp(cv, m, col, bv=0.02, gloss=0.3, sh=0.3, ol=0.6, ow=None, depth=1.0):
    cv.shape(m, col, bevel=bv, depth=depth, gloss=gloss, shadow=sh, outline=ol, ow=ow or mw(0.012, 0.005))


def flat(cv, m, col, ol=0.0, ow=None):
    cv.shape(m, col, bevel=0, gloss=0, shadow=0, outline=ol, ow=ow or mw(0.01, 0.004))


def edge(m, w):
    """Thin ring just inside the outline of mask m (w = width in picture units)."""
    k = max(2, int(w * U))
    return np.clip(m - np.clip(ndi.grey_erosion(m, size=(k, k)), 0, 1), 0, 1)


def outline_only(cv, m, ol=0.6, ow=None, col='#08080c'):
    ow = ow or mw(0.012, 0.005)
    om = np.clip(blur(m, ow * 0.6) * 2.6, 0, 1)
    cv.over(col, np.clip(om - m, 0, 1) * ol)


def glass(cv, m, tint='#bfe4ff', a=0.25, rim=0.6, ol=0.55, ow=None, rw=None):
    """Transparent glass: dark outline outside, a light tint inside, a bright rim just inside the edge."""
    outline_only(cv, m, ol, ow)
    cv.over(tint, m * a)
    cv.add(lighten(tint, 0.4), edge(m, rw or mw(0.02, 0.008)) * rim)


def sheen(cv, pts, w, a=0.7, col='#ffffff'):
    """A soft specular streak along a polyline."""
    cv.add(col, blur(line(pts, w), w * 0.3) * a)


def bricks(cv, m, x0, y0, x1, y1, bw, bh, col='#3a1a12', a=0.35, lw=None):
    """Mortar courses (staggered) inside mask m."""
    lw = lw or mw(0.006, 0.0022)
    segs = []
    y = y0
    k = 0
    while y < y1:
        segs.append(((x0, y), (x1, y)))
        x = x0 + (bw / 2 if k % 2 else 0)
        while x < x1:
            segs.append(((x, y), (x, min(y1, y + bh))))
            x += bw
        y += bh
        k += 1
    cv.over(col, lines(segs, lw) * m * a)


def window(cv, x0, y0, x1, y1, frame='#f4f0e6', glassc='#2c3a4c', bars=True, arch=False, lit=None, fw=None, ol=0.5):
    """Sash window: frame, glass panes, glazing bars. lit = colour of light inside."""
    fw = fw or mw(0.012, 0.005)
    m = rect(x0, y0, x1, y1)
    if arch:
        m = union(rect(x0, y0 + (x1 - x0) / 2, x1, y1), ell((x0 + x1) / 2, y0 + (x1 - x0) / 2, (x1 - x0) / 2))
    shp(cv, m, frame, bv=0.004, gloss=0.2, sh=0.15, ol=ol, ow=mw(0.008, 0.003))
    pane = m * rect(x0 + fw, y0 + fw, x1 - fw, y1 - fw)
    if arch:
        r = (x1 - x0) / 2 - fw
        pane = union(rect(x0 + fw, y0 + (x1 - x0) / 2, x1 - fw, y1 - fw), ell((x0 + x1) / 2, y0 + (x1 - x0) / 2, r)) * (YN > y0 + fw)
    cv.over(lit or glassc, pane)
    if lit is None:
        cv.add('#a8c0d8', pane * np.clip(1 - (YN - y0) / max(1e-3, y1 - y0), 0, 1) * 0.25)
    if bars:
        bw_ = max(fw * 0.5, mw(0.006, 0.0022))
        cm = (x0 + x1) / 2
        segs = [((cm, y0), (cm, y1)), ((x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2))]
        cv.over(frame, lines(segs, bw_) * pane)
    return m


def gable_roof(x0, x1, y_eave, h, over=0.02):
    return poly([(x0 - over, y_eave), ((x0 + x1) / 2, y_eave - h), (x1 + over, y_eave)])


def hip_roof(x0, x1, y_eave, h, inset=0.3, over=0.02):
    w = x1 - x0
    return poly([(x0 - over, y_eave), (x0 + w * inset, y_eave - h), (x1 - w * inset, y_eave - h), (x1 + over, y_eave)])


def tiles(cv, m, y0, y1, n, col='#000000', a=0.3):
    segs = [((XMIN - 0.1, y0 + (y1 - y0) * i / n), (XMAX + 0.1, y0 + (y1 - y0) * i / n)) for i in range(1, n)]
    cv.over(col, lines(segs, mw(0.006, 0.0022)) * m * a)


def strokes(cv, x0, x1, y, h, rng, col='#1a1410', a=0.85, w=None, gap=0.35):
    """A line of writing: short strokes with gaps (suggests script, no letters)."""
    w = w or mw(0.011, 0.004)
    segs = []
    x = x0
    while x < x1:
        L = h * (0.4 + 1.6 * rng.random())
        segs.append(((x, y + (rng.random() - 0.5) * h * 0.4), (min(x1, x + L), y + (rng.random() - 0.5) * h * 0.4)))
        x += L + h * gap * (0.5 + rng.random())
    cv.over(col, lines(segs, w) * a)


def seated_woman(cv, x, base, s, d=1, dress='#5a6a8a', shawl='#b8584a', skin='#e2b294', bonnet='#f2ece0', baby=True):
    """A woman sitting on a bench (bench top = base), a baby bundle in her arms."""
    sk = poly([(x - s * 0.20, base - s * 0.02), (x + d * s * 0.30, base - s * 0.06), (x + d * s * 0.34, base + s * 0.42),
               (x + d * s * 0.02, base + s * 0.44)])
    shp(cv, sk, dress, bv=s * 0.05, gloss=0.2, sh=0.3, ol=0.6, ow=mw(0.009, 0.004))
    tor = spoly([(x - s * 0.14, base), (x - s * 0.12, base - s * 0.36), (x + d * s * 0.02, base - s * 0.44),
                 (x + d * s * 0.14, base - s * 0.34), (x + d * s * 0.16, base)])
    shp(cv, tor, shawl, bv=s * 0.06, gloss=0.25, sh=0.2, ol=0.6, ow=mw(0.009, 0.004))
    hx, hy = x + d * s * 0.03, base - s * 0.54
    bon = union(ell(hx - d * s * 0.035, hy - s * 0.02, s * 0.115, s * 0.11), ell(hx - d * s * 0.08, hy + s * 0.04, s * 0.06, s * 0.07))
    shp(cv, bon, bonnet, bv=s * 0.03, gloss=0.3, sh=0.1, ol=0.55, ow=mw(0.008, 0.003))
    shp(cv, ell(hx + d * s * 0.025, hy + s * 0.01, s * 0.07, s * 0.08), skin, bv=s * 0.035, gloss=0.2, sh=0, ol=0.5, ow=mw(0.008, 0.003))
    cv.over('#2a1a14', ell(hx + d * s * 0.05, hy, s * 0.012) * 0.8)
    if baby:
        bb = ellp(x + d * s * 0.12, base - s * 0.20, s * 0.16, s * 0.085, ang=-d * 15)
        shp(cv, bb, '#f6f4ee', bv=s * 0.05, gloss=0.3, sh=0.2, ol=0.55, ow=mw(0.008, 0.003))
        shp(cv, ell(x + d * s * 0.23, base - s * 0.24, s * 0.05), '#f0c4a8', bv=s * 0.02, gloss=0.2, sh=0, ol=0.4, ow=mw(0.007, 0.003))
        arm = sline([(x + d * s * 0.08, base - s * 0.34), (x - d * s * 0.02, base - s * 0.16), (x + d * s * 0.16, base - s * 0.12)], s * 0.07)
        shp(cv, arm, shawl, bv=s * 0.02, gloss=0.2, sh=0, ol=0.5, ow=mw(0.008, 0.003))


def human(cv, cx, base, s, d=1, body_='#3a4a6a', skin='#c89a74', hair='#2a1e16', arm=0, arm2=0, stride=0.0, lean=0.0,
          legs=None, sh=0.25, hat=None, hatc='#1a1a1e', coat=None):
    """A standing person (paint-kit figure) with clothes, skin, hair and an optional hat ('top', 'turban', 'cap',
    'bonnet'). coat = long coat colour (frock coat skirt to the knees)."""
    m, hand, (hx, hy), hr = fig(cx, base, s, d, arm, arm2, stride, lean)
    bv = max(0.003, s * 0.03)
    cv.shape(m, legs if legs is not None else darken(body_, 0.3), bevel=bv, gloss=0.15, shadow=sh, outline=0.55, ow=mw(0.008, 0.004))
    top = KP.upper(m, base - s * 0.43)
    cv.shape(top, body_, bevel=bv, gloss=0.2, shadow=0, outline=0)
    KP.arm_over(cv, m, body_, bv)
    if coat:
        sk = poly([(cx - s * 0.13, base - s * 0.48), (cx + s * 0.13, base - s * 0.48), (cx + s * 0.16, base - s * 0.24), (cx - s * 0.16, base - s * 0.24)])
        cv.shape(sk, coat, bevel=bv, gloss=0.15, shadow=0, outline=0.5, ow=mw(0.008, 0.003))
    head = KP.peg_m(hx, hy, hr, d)
    cv.shape(head, skin, bevel=0.004, shadow=0, outline=0.45, ow=mw(0.008, 0.004))
    KP.peg_face(cv, hx, hy, hr, d, skin, hair)
    if not ICON:
        cv.over('#24160e', ell(hx + d * hr * 0.48, hy - hr * 0.02, hr * 0.13, hr * 0.15) * 0.9)
    if hair and hat not in ('turban', 'bonnet'):
        cv.shape(KP.peg_hair(hx, hy, hr, d), hair, bevel=0.004, shadow=0, outline=0.3)
    if hand is not None:
        cv.shape(KP.hand_at(hand[0], hand[1], s * 0.035), skin, bevel=0.003, shadow=0, outline=0.3)
        KP.far_hand(cv, m, skin)
    if hat == 'top':
        hm = union(rect(hx - hr * 0.8, hy - hr * 2.3, hx + hr * 0.8, hy - hr * 0.6), rect(hx - hr * 1.3, hy - hr * 0.75, hx + hr * 1.3, hy - hr * 0.55))
        cv.shape(hm, hatc, bevel=0.003, gloss=0.4, shadow=0, outline=0.5, ow=0.004)
    elif hat in ('turban', 'bonnet') and d:
        KP.wear(cv, hat, hx, hy, hr, d, hatc, 0.45)
    elif hat == 'turban':
        cv.shape(ell(hx - d * hr * 0.1, hy - hr * 0.55, hr * 1.2, hr * 0.85), hatc, bevel=hr * 0.4, gloss=0.3, shadow=0, outline=0.5, ow=0.004)
    elif hat == 'cap':
        cv.shape(ell(hx, hy - hr * 0.5, hr * 1.0, hr * 0.6) * (YN < hy - hr * 0.2), hatc, bevel=0.003, gloss=0.3, shadow=0, outline=0.4, ow=0.004)
    elif hat == 'bonnet':
        cv.shape(union(ell(hx - d * hr * 0.2, hy - hr * 0.3, hr * 1.25, hr * 1.1) * (YN < hy + hr * 0.1), ell(hx - d * hr * 0.8, hy + hr * 0.3, hr * 0.6, hr * 0.8)),
                 hatc, bevel=hr * 0.3, gloss=0.3, shadow=0, outline=0.5, ow=0.004)
    return m, hand, (hx, hy), hr


# ============================================================== technologies (emblems)
def hz_tech_surgery():
    cv = Canvas(70101)
    field(cv, '#a32a26', '#380a0c', cy=0.45)
    # the probe (specillum): a slender rod with an olive tip and a small spatula, upper left -> lower right
    A = ax((0.17, 0.20), (0.84, 0.82))
    pm = union(line([A(0.06), A(0.92)], 0.030), spindle(A, 0.0, 0.13, 0.036, p=0.6), spindle(A, 0.86, 1.0, 0.045, p=0.7))
    shp(cv, pm, '#a86c30', bv=0.012, gloss=0.55, sh=0.45, ol=0.9, ow=0.018)
    # the scalpel: ribbed bronze handle with a leaf-shaped blade, lower left -> upper right
    B = ax((0.15, 0.86), (0.86, 0.15))
    rib = union(*[spindle(B, t - 0.014, t + 0.014, 0.048, p=0.25) for t in (0.38, 0.46)])
    hm = union(line([B(0.07), B(0.56)], 0.060), ell(*B(0.05), 0.046), rib)
    shp(cv, hm, '#b87834', bv=0.02, gloss=0.5, sh=0.45, ol=0.9, ow=0.018)
    cv.mul(edge(rib, 0.012), 0.35)
    bl = spindle(B, 0.53, 1.0, 0.090, p=0.75, a=0.72)
    shp(cv, bl, '#e0aa62', bv=0.035, gloss=0.85, sh=0.45, ol=0.9, ow=0.018)
    cv.over('#8a5422', line([B(0.60), B(0.90)], 0.010) * bl * 0.5)
    cv.add('#fff4d0', np.clip(bl - shift(bl, 0.01, 0.01), 0, 1) * 0.55)
    return fin(cv, 'azure')


def hz_tech_infirmaries():
    cv = Canvas(70102)
    field(cv, '#33549c', '#0a1434', cy=0.38)
    cv.shape(band(0.885, 1.2), '#7a6a56', bevel=0.01, gloss=0.1, shadow=0, outline=0.5)
    cx, cy, ro, ri = 0.5, 0.50, 0.41, 0.31
    top = (YN < cy + 0.002).astype(np.float32)
    outer = union(ell(cx, cy, ro) * top, rect(cx - ro, cy, cx + ro, 0.89))
    inner = union(ell(cx, cy, ri) * top, rect(cx - ri, cy - 0.001, cx + ri, 0.95))
    cv.over(vgrad('#1c1a34', '#4a3424', 0.2, 0.89), inner * (YN < 0.886))
    cv.add('#ffb050', blur(ell(0.5, 0.78, 0.26, 0.12), 0.05) * 0.45)
    archm = np.clip(outer - inner, 0, 1)
    shp(cv, archm, '#dccfb0', bv=0.035, gloss=0.3, sh=0.4, ol=0.75)
    jm = Z()
    for a in np.linspace(180, 360, 10)[1:-1]:
        r_ = math.radians(a)
        jm = union(jm, line([(cx + ri * math.cos(r_), cy + ri * math.sin(r_)), (cx + ro * math.cos(r_), cy + ro * math.sin(r_))], 0.008))
    cv.mul(jm * archm, 0.4)
    # the bed, side view: tall headboard at the left, lower footboard, white blanket hanging down the near side
    wood = '#8a5228'
    hb = union(rrect(0.235, 0.50, 0.295, 0.885, 0.012), ell(0.265, 0.50, 0.036))
    fb = union(rrect(0.705, 0.60, 0.765, 0.885, 0.012), ell(0.735, 0.60, 0.034))
    rail = rect(0.27, 0.72, 0.73, 0.765)
    shp(cv, union(hb, fb, rail), wood, bv=0.016, gloss=0.35, sh=0.4, ol=0.75)
    shp(cv, ell(0.348, 0.612, 0.058, 0.034), '#f4f2ea', bv=0.02, gloss=0.3, sh=0.25, ol=0.6)
    bk = spoly([(0.30, 0.648), (0.45, 0.632), (0.60, 0.636), (0.70, 0.642), (0.705, 0.70), (0.70, 0.79), (0.60, 0.80),
                (0.50, 0.785), (0.40, 0.80), (0.30, 0.79)], n=6)
    shp(cv, bk, '#f4f2ea', bv=0.03, gloss=0.25, sh=0.35, ol=0.7)
    cv.mul(lines([((0.40, 0.66), (0.42, 0.79)), ((0.56, 0.655), (0.54, 0.785))], 0.008) * bk, 0.18)
    return fin(cv, 'azure')


def hz_tech_vaccination():
    cv = Canvas(70103)
    field(cv, '#bfe6b4', '#4a8a58', cy=0.32)
    skin = '#eca48a'
    arm = spoly([(-0.08, 0.54), (0.30, 0.54), (0.65, 0.56), (1.08, 0.60), (1.08, 0.83), (0.65, 0.85), (0.30, 0.88), (-0.08, 0.91)], n=8)
    shp(cv, arm, skin, bv=0.08, gloss=0.25, sh=0.45, ol=0.6)
    cv.mul(arm * np.clip((YN - 0.74) / 0.16, 0, 1), 0.22)
    # the pustule: red areola, raised pearl with a central dimple
    px, py = 0.42, 0.685
    cv.over('#d8484a', blur(ell(px, py, 0.085, 0.055), 0.016) * 0.8)
    shp(cv, ell(px, py, 0.048, 0.034), '#f6e2d2', bv=0.022, gloss=0.7, sh=0.12, ol=0.45)
    cv.over('#b07060', ell(px, py - 0.002, 0.013, 0.009) * 0.85)
    # the lancet: a steel double-edged blade pivoting between two tortoiseshell scales
    A = ax((px + 0.035, py - 0.045), (0.66, 0.35))
    for (p1, sh_) in (((0.81, 0.13), 0.35), ((0.74, 0.12), 0.2)):
        S = ax((0.655, 0.36), p1)
        sm = spindle(S, -0.05, 1.0, 0.042, p=0.35)
        shp(cv, sm, '#a0602a', bv=0.025, gloss=0.6, sh=sh_, ol=0.75)
        cv.mul(sm * np.clip((noise(cv.rng, 30, 2) - 0.45) * 3, 0, 1), 0.45)
    bl = spindle(A, 0.0, 1.0, 0.040, p=0.6, a=1.6)
    shp(cv, bl, '#d2dae2', bv=0.022, gloss=0.9, sh=0.35, ol=0.8)
    cv.over('#7a8490', line([A(0.15), A(0.92)], 0.007) * bl * 0.45)
    shp(cv, ell(0.656, 0.358, 0.022), '#e0b850', bv=0.012, gloss=0.8, sh=0.1, ol=0.6)
    return fin(cv, 'azure')


def hz_tech_germ_theory():
    cv = Canvas(70104)
    field(cv, '#2a3c4a', '#070c12', cy=0.45)
    bx, by, br = 0.38, 0.685, 0.215
    path = cr([(bx, by - br + 0.02), (bx + 0.005, 0.33), (0.45, 0.20), (0.56, 0.155), (0.66, 0.22), (0.72, 0.38), (0.77, 0.52),
               (0.82, 0.555), (0.87, 0.50)], 6)
    neck = blade(path, 0.085, 0.034)
    bulb = ell(bx, by, br)
    fl = union(bulb, neck)
    cv.add('#3a6a88', blur(fl, 0.05) * 0.35)
    # amber broth, clear: a lit body with a meniscus
    br_m = bulb * np.clip((YN - (by - 0.02)) * U, 0, 1)
    cv.over(vgrad('#f2b84a', '#9a5a14', by - 0.02, by + br), br_m)
    cv.add('#ffe8a8', br_m * np.clip(1 - np.abs(YN - (by - 0.015)) / 0.012, 0, 1) * 0.8)
    cv.add('#ffd070', blur(ell(bx - 0.05, by + 0.08, 0.08, 0.05), 0.03) * br_m * 0.5)
    # a drop caught in the dip of the neck
    cv.over('#c8e4f4', ell(0.815, 0.548, 0.016, 0.011) * 0.8)
    glass(cv, fl, tint='#b8e0ff', a=0.20, rim=0.75, ol=0.85, ow=0.016)
    sheen(cv, arcpts(bx, by, br * 0.78, br * 0.78, 200, 250, 10), 0.022, 0.75)
    sheen(cv, [p for p in path[2:14]], 0.010, 0.5)
    return fin(cv, 'azure')


def hz_tech_anesthesia():
    cv = Canvas(70105)
    field(cv, '#62389a', '#1a0830', cy=0.48)
    gx, gy, gr = 0.43, 0.58, 0.245
    brass = '#d8a842'
    # vapour rising from the top neck
    vm = Z()
    for k, (ox, ph) in enumerate(((-0.02, 0.0), (0.03, 1.8), (0.0, 3.3))):
        pts = [(gx - 0.03 + ox + 0.035 * math.sin(ph + t * 6.0) * (0.3 + t), 0.27 - 0.17 * t) for t in np.linspace(0, 1, 18)]
        vm = union(vm, line(pts, 0.026))
    cv.add('#e8dcff', blur(vm, 0.008) * np.clip((YN - 0.09) / 0.12, 0, 1) * 0.75)
    # tube and mouthpiece to the right
    tube = union(rrect(gx + gr - 0.03, gy + 0.01, 0.80, gy + 0.075, 0.03), poly([(0.78, gy - 0.005), (0.89, gy - 0.03), (0.89, gy + 0.115), (0.78, gy + 0.09)]))
    shp(cv, tube, brass, bv=0.025, gloss=0.7, sh=0.4, ol=0.8)
    cv.mul(lines([((0.70, gy + 0.005), (0.70, gy + 0.08)), ((0.75, gy + 0.0), (0.75, gy + 0.085))], 0.010) * tube, 0.4)
    # top neck with its brass cap
    nk = rrect(gx - 0.065, 0.27, gx + 0.005, gy - gr + 0.03, 0.01)
    # the globe: sponge inside, glass over it
    globe = union(ell(gx, gy, gr), nk)
    cv.add('#8a60c0', blur(globe, 0.05) * 0.3)
    sp = spoly([(gx - 0.14, gy + 0.17), (gx - 0.08, gy + 0.10), (gx + 0.03, gy + 0.09), (gx + 0.13, gy + 0.12), (gx + 0.16, gy + 0.18), (gx + 0.0, gy + 0.21)])
    shp(cv, sp * ell(gx, gy, gr - 0.01), '#e0c070', bv=0.03, gloss=0.2, sh=0, ol=0.3)
    cv.mul(sp * np.clip((noise(cv.rng, 40, 2) - 0.55) * 4, 0, 1), 0.5)
    glass(cv, globe, tint='#e4d8ff', a=0.16, rim=0.8, ol=0.85, ow=0.016)
    cap = union(rrect(gx - 0.08, 0.235, gx + 0.02, 0.285, 0.012), rect(gx - 0.05, 0.215, gx - 0.01, 0.24))
    shp(cv, cap, brass, bv=0.016, gloss=0.7, sh=0.3, ol=0.8)
    collar = rrect(gx + gr - 0.05, gy - 0.005, gx + gr + 0.015, gy + 0.09, 0.012)
    shp(cv, collar, brass, bv=0.016, gloss=0.7, sh=0.2, ol=0.8)
    sheen(cv, arcpts(gx, gy, gr * 0.8, gr * 0.8, 195, 245, 10), 0.024, 0.8)
    cv.add('#ffffff', ell(gx + 0.09, gy - 0.12, 0.018, 0.012) * 0.7)
    return fin(cv, 'azure')


def hz_tech_xrays():
    cv = Canvas(70106)
    field(cv, '#10305a', '#02060e', cy=0.5, r=0.75)
    # finger bones: (metacarpal base, angle from vertical (deg, + = to the right), lengths MC, P1, P2, P3)
    S = 1.08
    fingers = [((0.445, 0.745), -11, [0.19, 0.115, 0.07, 0.048]),
               ((0.495, 0.735), -2, [0.20, 0.125, 0.08, 0.052]),
               ((0.545, 0.745), 7, [0.185, 0.118, 0.075, 0.048]),
               ((0.59, 0.765), 16, [0.16, 0.095, 0.058, 0.044])]
    thumb = ((0.44, 0.80), -48, [0.12, 0.085, 0.06])
    gap = 0.013
    bones, tissue = [], []
    ring_seg = None
    for fi, (b0, ang, Ls) in enumerate(fingers + [thumb]):
        x, y = 0.5 + (b0[0] - 0.5) * S, 0.80 + (b0[1] - 0.80) * S
        a = ang
        pts = [(x, y)]
        for j, L in enumerate(Ls):
            a2 = a + (0 if j == 0 else (ang * 0.25))
            r_ = math.radians(a2)
            x1, y1 = x + math.sin(r_) * L * S, y - math.cos(r_) * L * S
            ux, uy = math.sin(r_), -math.cos(r_)
            w = (0.034 if j < 2 else 0.028) * S * (0.9 if fi == 3 else 1.0)
            bones.append(((x + ux * gap / 2, y + uy * gap / 2), (x1 - ux * gap / 2, y1 - uy * gap / 2), w))
            if fi == 2 and j == 1:
                ring_seg = ((x, y), (x1, y1), r_)
            x, y = x1, y1
            pts.append((x, y))
        tissue.append((pts, 0.085 * S))
    pal = poly([(0.36, 0.86), (0.36, 0.72), (0.43, 0.60), (0.62, 0.62), (0.68, 0.70), (0.62, 0.90), (0.40, 0.92)])
    tm = union(pal, rect(0.39, 0.86, 0.63, 1.1), *[line(p, w) for (p, w) in tissue])
    tm = blur(tm, 0.01)
    cv.over('#2c5c94', tm * 0.55)
    cv.add('#6ab0ff', edge(np.clip(tm * 1.5, 0, 1), 0.02) * 0.25)
    # forearm bones and the wrist
    bm = union(line([(0.455, 1.0), (0.465, 0.865)], 0.05), line([(0.555, 1.0), (0.545, 0.87)], 0.045),
               ell(0.465, 0.86, 0.035, 0.022), ell(0.548, 0.865, 0.03, 0.02))
    cm = ells([(0.46, 0.815, 0.022, 0.018), (0.50, 0.81, 0.022, 0.02), (0.54, 0.818, 0.02, 0.018), (0.575, 0.825, 0.018, 0.016),
               (0.45, 0.78, 0.02, 0.016), (0.49, 0.775, 0.02, 0.016), (0.53, 0.78, 0.02, 0.016), (0.57, 0.79, 0.018, 0.015)])
    bm = union(bm, cm)
    for (p0, p1, w) in bones:
        bm = union(bm, line([p0, p1], w * 0.78), ell(p0[0], p0[1], w * 0.55), ell(p1[0], p1[1], w * 0.52))
    cv.glow(bm, '#9fd0ff', 0.02, 0.6)
    shp(cv, bm, '#eef6ff', bv=0.012, gloss=0.3, sh=0, ol=0.35, ow=0.008)
    # the ring: a dark band around the ring finger
    (p0, p1, r_) = ring_seg
    mx, my = p0[0] + (p1[0] - p0[0]) * 0.55, p0[1] + (p1[1] - p0[1]) * 0.55
    rm = rot(rrect(mx - 0.062, my - 0.026, mx + 0.062, my + 0.026, 0.014), -math.degrees(r_), mx, my)
    cv.glow(rm, '#9fd0ff', 0.015, 0.5)
    shp(cv, rm, '#08080e', bv=0.012, gloss=0.7, sh=0.2, ol=0.0)
    cv.add('#a8c4ec', edge(rm, 0.010) * 0.9)
    return fin(cv, 'azure')


def hz_tech_organ_transplantation():
    cv = Canvas(70107)
    field(cv, '#2ea6a0', '#0a3a40', cy=0.40)
    # the heart (drawn first: the cupped fingers come in front of its lower part)
    red = '#c41c28'
    ves = '#d8505a'
    ao = union(sline([(0.52, 0.34), (0.53, 0.22), (0.60, 0.17), (0.67, 0.21), (0.67, 0.30)], 0.07),
               sline([(0.43, 0.33), (0.40, 0.23)], 0.06), sline([(0.60, 0.20), (0.60, 0.13)], 0.03), sline([(0.565, 0.195), (0.55, 0.13)], 0.03))
    shp(cv, ao, ves, bv=0.025, gloss=0.5, sh=0.35, ol=0.75)
    hm = spoly([(0.30, 0.42), (0.36, 0.31), (0.47, 0.29), (0.56, 0.32), (0.66, 0.31), (0.73, 0.40), (0.72, 0.52), (0.62, 0.64),
                (0.50, 0.74), (0.42, 0.70), (0.33, 0.58)], n=8)
    shp(cv, hm, red, bv=0.07, gloss=0.55, sh=0.45, ol=0.8)
    cor = union(sline([(0.55, 0.33), (0.52, 0.45), (0.48, 0.58), (0.47, 0.70)], 0.014), sline([(0.52, 0.45), (0.62, 0.52)], 0.010))
    cv.over('#f0c860', cor * hm * 0.75)
    cv.add('#ffd0d0', blur(ell(0.40, 0.40, 0.05, 0.035), 0.02) * 0.6)
    # two cupped hands in white gloves
    glove = '#f2f6f8'
    for sg in (-1, 1):
        X_ = lambda u: 0.5 + sg * u
        cuff = poly([(X_(0.24), 0.90), (X_(0.36), 0.74), (X_(0.56), 0.92), (X_(0.44), 1.08)])
        shp(cv, cuff, '#cfe0e8', bv=0.03, gloss=0.3, sh=0.35, ol=0.75)
        cv.over('#9ab4c4', line([(X_(0.30), 0.84), (X_(0.38), 0.75)], 0.014) * 0.6)
        palm = spoly([(X_(0.40), 0.62), (X_(0.39), 0.76), (X_(0.30), 0.88), (X_(0.20), 0.88), (X_(0.20), 0.72), (X_(0.30), 0.62)], n=7)
        shp(cv, palm, glove, bv=0.05, gloss=0.35, sh=0.35, ol=0.8)
        # four fingers curling under the heart toward the middle (index on top)
        for k in range(4):
            y0 = 0.655 + k * 0.055
            pts = [(X_(0.31), y0), (X_(0.20), y0 + 0.035), (X_(0.02), y0 + 0.03 - k * 0.006)]
            fm = sline(pts, 0.062 - k * 0.004)
            shp(cv, fm, glove, bv=0.022, gloss=0.4, sh=0.25, ol=0.8, ow=0.011)
        th = sline([(X_(0.38), 0.66), (X_(0.37), 0.55), (X_(0.31), 0.47)], 0.062)
        shp(cv, th, glove, bv=0.022, gloss=0.4, sh=0.3, ol=0.8, ow=0.011)
    return fin(cv, 'azure')


def hz_tech_medical_imaging():
    cv = Canvas(70108)
    field(cv, '#1c3266', '#050a20', cy=0.45)
    cx, cy, ro, ri = 0.5, 0.47, 0.37, 0.19
    shp(cv, rrect(0.36, 0.78, 0.64, 0.905, 0.02), '#c8d0da', bv=0.02, gloss=0.3, sh=0.4, ol=0.7)
    ringm = np.clip(ell(cx, cy, ro) - ell(cx, cy, ri), 0, 1)
    shp(cv, ringm, '#eef2f6', bv=0.09, depth=1.3, gloss=0.6, sh=0.45, ol=0.8)
    cv.add('#7fc0ff', ring(cx, cy, 0.28, 0.28, 0.012) * 0.55)
    # the bore
    bore = ell(cx, cy, ri)
    cv.over(rgrad(cx, cy + 0.03, ri, '#0a1430', '#1a3060'), bore)
    cv.add('#9fd8ff', edge(bore, 0.016) * 0.6)
    # the slice: a thin fan of light from the top of the bore to the bottom
    fan = poly([(cx, cy - ri + 0.01), (cx - 0.075, cy + ri - 0.02), (cx + 0.075, cy + ri - 0.02)])
    cv.add('#7fd8ff', fan * bore * 0.30)
    cv.glow(line([(cx, cy - ri + 0.01), (cx, cy + ri - 0.02)], 0.012), '#9fe8ff', 0.02, 0.8)
    cv.add('#eaffff', line([(cx, cy - ri + 0.01), (cx, cy + ri - 0.02)], 0.010) * 0.9)
    cv.add('#bff0ff', arc(cx, cy, ri - 0.012, ri - 0.012, 60, 120, 0.014) * 0.7)
    glowdot(cv, cx, cy - ri + 0.008, 0.016, '#bff0ff', g=2.0)
    return fin(cv, 'azure')


def hz_tech_connectomics():
    cv = Canvas(70109)
    field(cv, '#0c1420', '#000000', cy=0.45)
    outl = [(0.15, 0.50), (0.17, 0.36), (0.27, 0.24), (0.43, 0.17), (0.60, 0.18), (0.75, 0.25), (0.85, 0.37), (0.87, 0.50),
            (0.82, 0.60), (0.70, 0.63), (0.58, 0.62), (0.47, 0.68), (0.33, 0.67), (0.20, 0.61)]
    cereb = ell(0.72, 0.67, 0.12, 0.075)
    stem = poly([(0.55, 0.62), (0.62, 0.62), (0.63, 0.86), (0.57, 0.86)])
    br = union(spoly(outl, 8), cereb, stem)
    cv.over('#0a2a5a', br * 0.85)
    cv.glow(br, '#1a6aff', 0.04, 0.35)
    cv.add('#3a8aff', edge(br, 0.016) * 0.8)
    # nodes inside the brain and links between neighbours
    rng = cv.rng
    pts = []
    while len(pts) < 46:
        x, y = 0.15 + 0.72 * rng.random(), 0.17 + 0.68 * rng.random()
        if br[min(H - 1, int(y * (U - 1))), min(W - 1, int(X0 + x * (U - 1)))] > 0.9:
            pts.append((x, y))
    segs = []
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            if math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1]) < 0.15:
                segs.append((pts[i], pts[j]))
    lm = lines(segs, 0.006)
    cv.glow(lm, '#2a8aff', 0.012, 0.6)
    cv.add('#6ab8ff', lm * 0.8)
    for (x, y) in pts:
        cv.add('#bfe4ff', ell(x, y, 0.010) * 0.9)
    # one bright golden path across the web
    path = [(0.22, 0.48), (0.33, 0.36), (0.47, 0.42), (0.58, 0.30), (0.70, 0.40), (0.80, 0.47)]
    pm = line(path, 0.022)
    cv.glow(pm, '#ffb020', 0.03, 0.9)
    cv.add('#ffd860', pm)
    for (x, y) in path:
        glowdot(cv, x, y, 0.022, '#ffd040', g=2.0, strength=1.0)
    return fin(cv, 'azure')


def hz_tech_nanomedicine():
    cv = Canvas(70110)
    field(cv, '#e2f8fa', '#78c0cc', cy=0.36)
    # the red blood cell: a large tilted biconcave disc
    rc = (0.61, 0.64)
    cell = ellp(rc[0], rc[1], 0.29, 0.20, ang=-18)
    shp(cv, cell, '#c81e2a', bv=0.10, depth=1.2, gloss=0.45, sh=0.45, ol=0.75)
    dip = ellp(rc[0] + 0.01, rc[1] + 0.005, 0.15, 0.09, ang=-18)
    cv.shape(dip, '#a01420', bevel=0.06, depth=-1.0, gloss=0.2, shadow=0, outline=0)
    cv.add('#ff8080', blur(ellp(rc[0] + 0.05, rc[1] + 0.07, 0.10, 0.03, ang=-18), 0.02) * 0.4)
    # the nanomachine: a chrome sphere with short knobbed spines
    nx, ny, nr = 0.31, 0.34, 0.135
    sp = Z()
    kn = Z()
    for i in range(12):
        a = math.radians(i * 30 + 8)
        x0, y0 = nx + nr * 0.8 * math.cos(a), ny + nr * 0.8 * math.sin(a)
        x1, y1 = nx + (nr + 0.06) * math.cos(a), ny + (nr + 0.06) * math.sin(a)
        sp = union(sp, line([(x0, y0), (x1, y1)], 0.020))
        kn = union(kn, ell(x1, y1, 0.019))
    shp(cv, sp, '#9aa4b0', bv=0.008, gloss=0.5, sh=0.35, ol=0.75)
    shp(cv, kn, '#c8d2dc', bv=0.012, gloss=0.8, sh=0, ol=0.75)
    sphere = ell(nx, ny, nr)
    shp(cv, sphere, rgrad(nx - 0.05, ny - 0.06, nr * 1.4, '#ffffff', '#6a7684'), bv=0.05, gloss=0.6, sh=0.4, ol=0.8)
    cv.over('#4a5462', arc(nx, ny, nr * 0.98, nr * 0.32, 0, 180, 0.012) * 0.8)
    cv.mul(arc(nx, ny, nr * 0.98, nr * 0.32, 180, 360, 0.008) * 0.0, 0.3)
    glowdot(cv, nx + 0.045, ny + 0.05, 0.016, '#40e8ff', g=2.0)
    cv.add('#ffffff', ell(nx - 0.05, ny - 0.06, 0.03, 0.02) * 0.7)
    return fin(cv, 'azure')


# ============================================================== early buildings (bronze)
def hz_iatreion():
    cv = Canvas(70201)
    # an open whitewashed room: back wall, side walls, beamed ceiling, terracotta floor
    cv.fill('#e8e2d2')
    flo = poly([(0.20, 0.70), (0.80, 0.70), (1.3, 1.05), (-0.3, 1.05)])
    cv.over(vgrad('#c88458', '#9a5a34', 0.70, 1.0), flo)
    tl = []
    for k in range(-6, 7):
        tl.append(((0.5 + k * 0.05, 0.70), (0.5 + k * 0.17, 1.02)))
    for y in (0.75, 0.81, 0.89, 0.98):
        tl.append(((-0.2, y), (1.2, y)))
    cv.over('#6a3a1e', lines(tl, 0.006) * flo * 0.35)
    lw = poly([(-0.3, -0.1), (0.20, 0.16), (0.20, 0.70), (-0.3, 1.05)])
    cv.over(hgrad('#cfc8b6', '#e6e0d0', 0.0, 0.2), lw)
    rw = poly([(1.3, -0.1), (0.80, 0.16), (0.80, 0.70), (1.3, 1.05)])
    cv.over(hgrad('#f0ebdf', '#d8d1c0', 0.8, 1.0), rw)
    cl = poly([(-0.3, -0.1), (1.3, -0.1), (0.80, 0.16), (0.20, 0.16)])
    cv.over('#a88a68', cl)
    cv.over('#5a3a20', lines([((0.5 + k * 0.12, 0.16), (0.5 + k * 0.42, -0.1)) for k in range(-3, 4)], 0.02) * cl * 0.85)
    cv.over('#f4f0e6', rect(0.20, 0.16, 0.80, 0.70))
    cv.over('#8a6a48', line([(0.20, 0.16), (0.80, 0.16)], 0.012) * 0.6)
    # the wide doorway: sky and sea and a sunlit hill
    dx0, dx1, dy0, dy1 = 0.50, 0.75, 0.25, 0.70
    dm = rect(dx0, dy0, dx1, dy1)
    cv.over(vgrad('#3f86d0', '#b8dcf4', dy0, 0.52), dm)
    cv.over('#2a6aa8', dm * band(0.52, 0.60))
    cv.over('#c8b070', dm * ell(0.70, 0.66, 0.16, 0.08))
    cv.over('#d2b892', dm * band(0.60, 0.71) * (1 - ell(0.70, 0.66, 0.16, 0.08)))
    cv.shape(np.clip(rect(dx0 - 0.02, dy0 - 0.02, dx1 + 0.02, dy1) - dm, 0, 1), '#efe8d6', bevel=0.012, shadow=0.2, outline=0.5)
    # a pool of sunlight on the floor
    cv.add('#fff0c8', poly([(dx0, 0.70), (dx1, 0.70), (dx1 + 0.24, 0.98), (dx0 + 0.08, 0.98)], soft=6) * 0.35)
    # the rack of bronze instruments on the wall
    shp(cv, rect(0.23, 0.30, 0.47, 0.325), '#7a4a22', bv=0.006, gloss=0.3, sh=0.3, ol=0.6)
    tm = Z()
    for i, (x, L, kind) in enumerate(((0.26, 0.15, 'leaf'), (0.305, 0.13, 'hook'), (0.35, 0.16, 'leaf'), (0.395, 0.12, 'fork'), (0.44, 0.14, 'leaf'))):
        A = ax((x, 0.325), (x, 0.325 + L))
        tm = union(tm, line([A(0.0), A(0.75)], 0.012))
        if kind == 'leaf':
            tm = union(tm, spindle(A, 0.62, 1.0, 0.016, p=0.7))
        elif kind == 'hook':
            tm = union(tm, sline([A(0.7), A(1.0), (x + 0.02, 0.325 + L - 0.01)], 0.012))
        else:
            tm = union(tm, line([A(0.7), (x - 0.012, 0.325 + L)], 0.010), line([A(0.7), (x + 0.012, 0.325 + L)], 0.010))
    shp(cv, tm, '#d09a4a', bv=0.006, gloss=0.8, sh=0.35, ol=0.6, ow=0.009)
    # the wooden couch (kline) with a linen pad and a raised head end
    wood = '#7a4420'
    legs = rects([(0.12, 0.70, 0.15, 0.86), (0.42, 0.70, 0.45, 0.86)])
    shp(cv, legs, darken(wood, 0.15), bv=0.008, gloss=0.3, sh=0.35, ol=0.7)
    fr = union(rrect(0.09, 0.66, 0.48, 0.715, 0.01), rrect(0.09, 0.53, 0.14, 0.70, 0.02))
    shp(cv, fr, wood, bv=0.015, gloss=0.35, sh=0.4, ol=0.75)
    shp(cv, union(rrect(0.13, 0.625, 0.47, 0.67, 0.02), ellp(0.17, 0.60, 0.05, 0.03, ang=-20)), '#f4ede0', bv=0.018, gloss=0.25, sh=0.25, ol=0.6)
    # the stool
    st = union(ell(0.70, 0.775, 0.085, 0.024), lines([((0.63, 0.78), (0.65, 0.90)), ((0.77, 0.78), (0.75, 0.90)), ((0.68, 0.79), (0.69, 0.92)), ((0.72, 0.79), (0.71, 0.92))], 0.014))
    shp(cv, st, '#8a5428', bv=0.01, gloss=0.35, sh=0.45, ol=0.75)
    return fin(cv, 'bronze')


def hz_infirmary():
    cv = Canvas(70202)
    vx, vy = 0.5, 0.50
    HW, FY, SY, AY = 0.46, 0.40, -0.06, -0.44

    def P(X, Y, z):
        return (vx + X / z, vy + Y / z)

    def arch_pts(z, n=14):
        f = 0.3
        R = HW * (1 + f)
        th_a = math.degrees(math.acos(-HW * f / R))
        left = []
        for t in np.linspace(180, th_a, n):
            r_ = math.radians(t)
            left.append((HW * f + R * math.cos(r_), SY - R * math.sin(r_) * (AY - SY) / -(R * math.sin(math.radians(th_a)))))
        right = [(-x, y) for (x, y) in left[::-1]]
        return [P(x, y, z) for (x, y) in left + right]

    zs = [1.0, 1.35, 1.82, 2.45, 3.3]
    zf = 4.2
    # the vault and walls in warm gloom, brighter toward the altar end
    cv.fill(rgrad(vx, vy, 0.75, '#8a7458', '#2a221c'))
    flo = poly([P(-HW, FY, 1.0), P(HW, FY, 1.0), P(HW, FY, zf), P(-HW, FY, zf)])
    cv.over(vgrad('#6a5a48', '#3a3028', vy, 1.0), flo)
    cv.over('#2a2018', lines([(P(-HW + k * 0.115, FY, 1.0), P(-HW + k * 0.115, FY, zf)) for k in range(1, 8)], 0.004) * flo * 0.4)
    for sg in (-1, 1):
        wm = poly([P(sg * HW, SY, 1.0), P(sg * HW, FY, 1.0), P(sg * HW, FY, zf), P(sg * HW, SY, zf)])
        cv.over(hgrad('#5a4c3e', '#9a8a72', 0.0, 0.45) if sg < 0 else hgrad('#9a8a72', '#5a4c3e', 0.55, 1.0), wm)
    # the far wall: altar under a glowing lancet window, two candles
    fw = poly(arch_pts(zf) + [P(HW, FY, zf), P(-HW, FY, zf)])
    cv.over('#a08a6a', fw)
    lx, ly = P(0, SY - 0.12, zf)
    win = union(rect(lx - 0.022, ly - 0.02, lx + 0.022, ly + 0.07), ell(lx, ly - 0.02, 0.022))
    cv.glow(win, '#ffd890', 0.04, 0.7)
    cv.over('#ffe8b0', win)
    ax0, ay0 = P(-0.14, FY - 0.20, zf)
    ax1, ay1 = P(0.14, FY, zf)
    cv.glow(rect(ax0, ay0 - 0.05, ax1, ay0), '#ffb040', 0.06, 0.8)
    shp(cv, rect(ax0, ay0, ax1, ay1), '#e8e0cc', bv=0.006, gloss=0.2, sh=0.2, ol=0.5, ow=0.008)
    cv.over('#b02a2a', rect(ax0, ay0, ax1, ay0 + 0.012))
    for cx_ in (ax0 + 0.012, ax1 - 0.012):
        cv.over('#f2ead8', rect(cx_ - 0.004, ay0 - 0.035, cx_ + 0.004, ay0))
        glowdot(cv, cx_, ay0 - 0.042, 0.007, '#ffb040', g=3.0, strength=1.0)
    cv.add('#ffb050', blur(ell(vx, vy + 0.05, 0.25, 0.18), 0.06) * 0.35)
    # bays from the far end forward: a bed against the left wall, then the pier and rib in front of it
    stone = '#c8bca4'
    for i in range(len(zs) - 1, -1, -1):
        z0 = zs[i]
        z1 = zs[i + 1] if i + 1 < len(zs) else zf
        zc = (z0 + z1) / 2
        dz = (z1 - z0) * 0.28
        if i < len(zs) - 1 or True:
            Xa, Xb, Yt, Yb = -HW, -HW + 0.36, FY - 0.13, FY - 0.03
            topf = poly([P(Xa, Yt, zc - dz), P(Xb, Yt, zc - dz), P(Xb, Yt, zc + dz), P(Xa, Yt, zc + dz)])
            front = poly([P(Xa, Yt, zc - dz), P(Xb, Yt, zc - dz), P(Xb, Yb, zc - dz), P(Xa, Yb, zc - dz)])
            legs = lines([(P(Xb - 0.02, Yb, zc - dz), P(Xb - 0.02, FY, zc - dz)), (P(Xb - 0.02, Yb, zc + dz), P(Xb - 0.02, FY, zc + dz))], max(0.004, 0.02 / zc))
            cv.shape(legs, '#4a3020', bevel=0, shadow=0, outline=0.4, ow=0.004)
            cv.shape(front, '#d8d2c4', bevel=0.004, gloss=0.1, shadow=0.3, outline=0.55, ow=0.006)
            cv.shape(topf, '#f6f2e8', bevel=0.006, gloss=0.3, shadow=0, outline=0.55, ow=0.006)
            cv.over('#a03a30', poly([P(Xa + 0.16, Yt, zc - dz), P(Xb, Yt, zc - dz), P(Xb, Yt, zc + dz), P(Xa + 0.16, Yt, zc + dz)]) * 0.55)
            cv.over('#a03a30', poly([P(Xa + 0.16, Yt, zc - dz), P(Xb, Yt, zc - dz), P(Xb, Yb, zc - dz), P(Xa + 0.16, Yb, zc - dz)]) * 0.45)
            px, py = P(Xa + 0.06, Yt - 0.015, zc)
            cv.shape(ell(px, py, 0.05 / zc, 0.022 / zc), '#ffffff', bevel=0.004, gloss=0.3, shadow=0, outline=0.4, ow=0.004)
        w = 0.05 / z0
        ribm = line(arch_pts(z0), w)
        piers = union(line([P(-HW, SY, z0), P(-HW, FY, z0)], w * 1.4), line([P(HW, SY, z0), P(HW, FY, z0)], w * 1.4))
        shp(cv, union(ribm, piers), stone, bv=w * 0.4, gloss=0.25, sh=0.3, ol=0.6, ow=max(0.005, 0.012 / z0 ** 0.5))
    # the near arch frames the picture
    cv.mul(np.clip(1 - poly(arch_pts(1.0) + [P(HW, FY + 0.2, 1.0), P(-HW, FY + 0.2, 1.0)], soft=8), 0, 1), 0.55)
    return fin(cv, 'bronze')


def hz_lazar_house():
    cv = Canvas(70203)
    K.sky(cv, 'day', horizon=0.52, clouds=0.3)
    K.hills(cv, 0.47, '#9ab88a', amp=0.03, seed_scale=2)
    # the town, far left: roofs and a spire behind a crenellated wall with a gatehouse
    tw = '#bab2a4'
    cv.shape(poly([(0.31, 0.40), (0.335, 0.27), (0.36, 0.40)]), '#6a5a58', bevel=0.006, shadow=0, outline=0.5, ow=0.008)
    cv.shape(rects([(0.06, 0.39, 0.13, 0.45), (0.27, 0.38, 0.35, 0.45), (XMIN - 0.2, 0.39, -0.02, 0.45)]), '#b85a3a', bevel=0.006, shadow=0, outline=0.5, ow=0.008)
    wl = rect(XMIN, 0.44, 0.40, 0.535)
    cren = Z()
    for x in np.arange(XMIN, 0.40, 0.04):
        cren = union(cren, rect(x, 0.425, x + 0.022, 0.445))
    cv.shape(union(wl, cren), tw, bevel=0.008, gloss=0.1, shadow=0.2, outline=0.6, ow=0.008)
    gh = rect(0.14, 0.355, 0.28, 0.535)
    gcren = Z()
    for x in np.arange(0.14, 0.28, 0.035):
        gcren = union(gcren, rect(x, 0.335, x + 0.02, 0.36))
    cv.shape(union(gh, gcren), lighten(tw, 0.08), bevel=0.01, gloss=0.15, shadow=0.3, outline=0.65, ow=0.009)
    cv.shape(union(rect(0.18, 0.44, 0.24, 0.535), ell(0.21, 0.44, 0.03)), '#2e2420', bevel=0, shadow=0, outline=0.4)
    # fields
    K.land(cv, '#a8cc88', horizon=0.535, haze=0)
    cv.over('#8ab06a', lines([((XMIN, 0.60 + k * 0.05), (XMAX, 0.58 + k * 0.06)) for k in range(6)], 0.006) * band(0.56, 1) * 0.4)
    # the road from the gate down to the front
    road = poly([(0.185, 0.535), (0.235, 0.535), (0.31, 0.66), (0.58, 1.02), (0.28, 1.02), (0.16, 0.66)])
    cv.shape(road, vgrad('#d8b47e', '#b08250', 0.53, 1.0), bevel=0, gloss=0, shadow=0, outline=0.35, ow=0.008)
    # the chapel with its bellcote, and the low walled house beside it
    stone = '#a8a29a'
    cbx, cbw, cby = 0.55, 0.22, 0.74
    cv.shape(rect(cbx - cbw / 2, cby - 0.17, cbx + cbw / 2, cby), stone, bevel=0.014, gloss=0.15, shadow=0.35, outline=0.65)
    cv.shape(gable_roof(cbx - cbw / 2, cbx + cbw / 2, cby - 0.165, 0.13), '#6a5a50', bevel=0.016, gloss=0.2, shadow=0.2, outline=0.65)
    bc = union(rect(cbx - 0.025, cby - 0.36, cbx + 0.025, cby - 0.28), poly([(cbx - 0.035, cby - 0.36), (cbx, cby - 0.40), (cbx + 0.035, cby - 0.36)]))
    cv.shape(bc, stone, bevel=0.008, gloss=0.15, shadow=0.2, outline=0.6)
    cv.over('#2a2420', rect(cbx - 0.011, cby - 0.345, cbx + 0.011, cby - 0.30))
    cv.shape(union(rect(cbx - 0.03, cby - 0.09, cbx + 0.03, cby), ell(cbx, cby - 0.09, 0.03)), '#4a3020', bevel=0.006, shadow=0, outline=0.4)
    cv.shape(union(rect(cbx - 0.085, cby - 0.13, cbx - 0.06, cby - 0.08), ell(cbx - 0.0725, cby - 0.13, 0.0125)), '#2a2a34', bevel=0, shadow=0, outline=0.3)
    hx0, hx1 = 0.68, 0.93
    cv.shape(gable_roof(0.72, 0.90, 0.60, 0.07), '#8a5a3a', bevel=0.012, shadow=0.2, outline=0.6)
    cv.shape(rect(0.73, 0.60, 0.89, 0.70), '#c8beae', bevel=0.01, shadow=0.2, outline=0.6)
    cv.shape(rect(hx0, 0.66, hx1 + 0.2, 0.76), stone, bevel=0.01, gloss=0.1, shadow=0.3, outline=0.6)
    cv.over('#5a544c', lines([((hx0, 0.70), (hx1 + 0.2, 0.70))], 0.005) * 0.4)
    cv.shape(rect(0.76, 0.69, 0.80, 0.76), '#4a3020', bevel=0, shadow=0, outline=0.4)
    # the alms bowl on its post by the road
    cv.shape(rect(0.235, 0.72, 0.265, 0.93), '#6a4428', bevel=0.008, gloss=0.3, shadow=0.4, outline=0.7)
    bowl = ell(0.25, 0.72, 0.075, 0.035) * (YN > 0.71)
    cv.shape(union(bowl, ell(0.25, 0.71, 0.075, 0.016)), '#9a6234', bevel=0.014, gloss=0.4, shadow=0.3, outline=0.7)
    cv.over('#3a2414', ell(0.25, 0.71, 0.062, 0.011) * 0.85)
    cv.shape(ells([(0.235, 0.712, 0.012, 0.006), (0.262, 0.709, 0.012, 0.006)]), '#e0b850', bevel=0.004, gloss=0.8, shadow=0, outline=0.3)
    return fin(cv, 'bronze')


def hz_vaccination_station():
    cv = Canvas(70204)
    brick = '#a8452c'
    cv.fill('#a8452c')
    wall = rect(XMIN, 0.0, XMAX, 0.90)
    cv.over(vgrad('#b8553a', '#8a3622', 0.0, 0.9), wall)
    bricks(cv, wall, XMIN, 0.0, XMAX, 0.9, 0.08, 0.035, col='#e8d8c4', a=0.35)
    cv.shape(band(0.90, 1.2), '#8a8478', bevel=0.01, gloss=0.1, shadow=0, outline=0.5)
    # the plain doorway with its cream stone surround and dark green door
    shp(cv, rect(0.58, 0.40, 0.86, 0.905), '#e8dcc0', bv=0.012, gloss=0.2, sh=0.4, ol=0.65)
    shp(cv, rect(0.615, 0.44, 0.825, 0.905), '#2e5a3e', bv=0.01, gloss=0.25, sh=0, ol=0.5)
    cv.mul(rects([(0.635, 0.47, 0.71, 0.66), (0.73, 0.47, 0.805, 0.66), (0.635, 0.69, 0.71, 0.88), (0.73, 0.69, 0.805, 0.88)]) * 0.0 +
           edge(rects([(0.635, 0.47, 0.71, 0.66), (0.73, 0.47, 0.805, 0.66), (0.635, 0.69, 0.71, 0.88), (0.73, 0.69, 0.805, 0.88)]), 0.01), 0.5)
    shp(cv, ell(0.80, 0.68, 0.012), '#e0b850', bv=0.006, gloss=0.8, sh=0.1, ol=0.4)
    # the painted sign: a cow and a lancet on cream
    sx0, sy0, sx1, sy1 = 0.12, 0.10, 0.88, 0.34
    shp(cv, rect(sx0, sy0, sx1, sy1), '#3a2a1e', bv=0.012, gloss=0.3, sh=0.45, ol=0.7)
    shp(cv, rect(sx0 + 0.02, sy0 + 0.02, sx1 - 0.02, sy1 - 0.02), '#f0e4c4', bv=0.006, gloss=0.1, sh=0, ol=0.4)
    cow = union(rrect(0.24, 0.17, 0.44, 0.25, 0.03), poly([(0.42, 0.18), (0.50, 0.15), (0.53, 0.20), (0.48, 0.23), (0.43, 0.23)]),
                lines([((0.26, 0.24), (0.26, 0.295)), ((0.30, 0.245), (0.30, 0.30)), ((0.38, 0.245), (0.38, 0.30)), ((0.42, 0.24), (0.42, 0.295))], 0.016),
                line([(0.24, 0.19), (0.215, 0.26)], 0.008))
    shp(cv, cow, '#f4f0e8', bv=0.008, gloss=0.2, sh=0, ol=0.8, ow=0.010)
    cv.over('#6a3a1e', ells([(0.29, 0.20, 0.03, 0.022), (0.37, 0.215, 0.025, 0.02), (0.475, 0.175, 0.016, 0.012)]) * cow)
    cv.over('#3a2a1e', lines([((0.49, 0.155), (0.475, 0.13)), ((0.505, 0.155), (0.52, 0.13))], 0.008))
    A = ax((0.62, 0.29), (0.80, 0.15))
    lb = union(spindle(A, 0.0, 0.55, 0.022, p=0.6, a=1.6), spindle(A, 0.50, 1.0, 0.026, p=0.4))
    shp(cv, spindle(A, 0.0, 0.55, 0.022, p=0.6, a=1.6), '#9aa8b8', bv=0.006, gloss=0.6, sh=0, ol=0.8, ow=0.010)
    shp(cv, spindle(A, 0.50, 1.0, 0.026, p=0.4), '#9a5a24', bv=0.008, gloss=0.5, sh=0, ol=0.8, ow=0.010)
    # the bench and the waiting mothers
    shp(cv, rects([(0.08, 0.70, 0.54, 0.73), (0.10, 0.73, 0.125, 0.90), (0.495, 0.73, 0.52, 0.90)]), '#6a4426', bv=0.008, gloss=0.3, sh=0.45, ol=0.7)
    seated_woman(cv, 0.19, 0.70, 0.30, d=1, dress='#3e4e72', shawl='#c8a050', bonnet='#f2ece0')
    seated_woman(cv, 0.40, 0.70, 0.30, d=1, dress='#5a3a48', shawl='#5a8a6a', bonnet='#e8e0d0')
    return fin(cv, 'steel')


def hz_board_of_health():
    cv = Canvas(70205)
    stone = '#9a9c98'
    cv.fill('#8a8c88')
    wall = rect(XMIN, 0.0, XMAX, 0.80)
    cv.over(vgrad('#a6a8a2', '#7c7e7a', 0.0, 0.8), wall)
    bricks(cv, wall, XMIN, 0.0, XMAX, 0.8, 0.16, 0.07, col='#5a5c58', a=0.4)
    # steps and pavement
    cv.shape(band(0.80, 1.2), '#7a7a76', bevel=0.01, gloss=0.1, shadow=0, outline=0.5)
    cv.over('#5a5a56', lines([((XMIN, 0.86), (XMAX, 0.86)), ((XMIN, 0.94), (XMAX, 0.94))] + [((x, 0.86), (x - 0.06, 1.0)) for x in np.arange(XMIN, XMAX, 0.18)], 0.006) * band(0.85, 1.1) * 0.5)
    shp(cv, rect(0.36, 0.76, 0.90, 0.81), '#b4b6b0', bv=0.01, gloss=0.2, sh=0.4, ol=0.6)
    shp(cv, rect(0.39, 0.72, 0.87, 0.765), '#bcbeb8', bv=0.01, gloss=0.2, sh=0.3, ol=0.6)
    # the sober doorway: pilasters, cornice, a dark green door with a fanlight
    shp(cv, rect(0.42, 0.20, 0.84, 0.725), '#c4c6be', bv=0.014, gloss=0.2, sh=0.45, ol=0.7)
    shp(cv, rect(0.40, 0.15, 0.86, 0.21), '#d0d2ca', bv=0.012, gloss=0.25, sh=0.3, ol=0.7)
    dm = rect(0.49, 0.36, 0.77, 0.725)
    shp(cv, dm, '#1e4a32', bv=0.012, gloss=0.3, sh=0.2, ol=0.6)
    pan = rects([(0.51, 0.39, 0.62, 0.54), (0.64, 0.39, 0.75, 0.54), (0.51, 0.57, 0.62, 0.70), (0.64, 0.57, 0.75, 0.70)])
    cv.mul(edge(pan, 0.01), 0.55)
    cv.add('#5a8a6a', np.clip(pan - shift(pan, 0.006, 0.006), 0, 1) * 0.3)
    fan = pie(0.63, 0.355, 0.13, 180, 360) * (YN < 0.352)
    cv.over('#1a2430', fan * rect(0.49, 0.2, 0.77, 0.36))
    cv.over('#c4c6be', lines([((0.63, 0.35), (0.63 + 0.12 * math.cos(math.radians(a)), 0.35 + 0.12 * math.sin(math.radians(a)))) for a in (200, 235, 270, 305, 340)], 0.008) * fan)
    # the brass plate beside the door
    shp(cv, rrect(0.435, 0.40, 0.48, 0.52, 0.006), '#e2b84a', bv=0.008, gloss=0.9, sh=0.3, ol=0.6)
    cv.over('#6a4a10', lines([((0.445, 0.43 + k * 0.025), (0.47, 0.43 + k * 0.025)) for k in range(4)], 0.005) * 0.6)
    shp(cv, ell(0.72, 0.56, 0.014), '#e2b84a', bv=0.008, gloss=0.8, sh=0.1, ol=0.4)
    # the ledger of deaths: an open book with black borders and columns of figures
    lb = poly([(0.06, 0.60), (0.40, 0.56), (0.42, 0.88), (0.08, 0.92)])
    shp(cv, lb, '#2a2420', bv=0.012, gloss=0.3, sh=0.5, ol=0.8)
    for (pts, sg) in (([(0.08, 0.60), (0.235, 0.585), (0.245, 0.885), (0.10, 0.90)], -1), ([(0.235, 0.585), (0.385, 0.565), (0.40, 0.865), (0.245, 0.885)], 1)):
        pg = poly(pts)
        shp(cv, pg, '#f2ead4', bv=0.012, gloss=0.15, sh=0.1, ol=0.5)
        cv.over('#141414', edge(pg, 0.012) * 0.8)
    rng = cv.rng
    for (xa, xb, ya) in ((0.105, 0.225, 0.61), (0.255, 0.37, 0.60)):
        for k in range(8):
            y = ya + k * 0.034
            strokes(cv, xa, xb, y + (xa - 0.1) * -0.05, 0.022, rng, col='#1a1410', a=0.8, w=0.007, gap=0.5)
    cv.over('#141414', line([(0.10, 0.65), (0.39, 0.61)], 0.006) * 0.0)
    # the drain cover in the pavement
    dc = ell(0.72, 0.915, 0.13, 0.04)
    shp(cv, dc, '#3a3a3e', bv=0.012, gloss=0.4, sh=0.2, ol=0.7)
    cv.over('#121214', lines([((0.62 + k * 0.025, 0.89), (0.62 + k * 0.025, 0.94)) for k in range(9)], 0.008) * ell(0.72, 0.915, 0.11, 0.03) * 0.9)
    return fin(cv, 'steel')


def hz_isolation_hospital():
    cv = Canvas(70206)
    K.sky(cv, 'day', horizon=0.62, clouds=0.35)
    K.hills(cv, 0.58, '#7aa070', amp=0.02, seed_scale=2)
    K.land(cv, '#6ab050', horizon=0.62, haze=0)
    brick = '#b0503a'

    def pav(cx, base, w, h, s):
        x0, x1 = cx - w / 2, cx + w / 2
        body_ = rect(x0, base - h, x1, base)
        shp(cv, body_, brick, bv=0.012 * s, gloss=0.15, sh=0.4, ol=0.65, ow=0.010 * s ** 0.5)
        bricks(cv, body_, x0, base - h, x1, base, 0.05 * s, 0.022 * s, col='#f0d8c8', a=0.18)
        cv.shape(rect(x0, base - h * 0.52, x1, base - h * 0.47), '#e8dcc6', bevel=0, shadow=0, outline=0)
        shp(cv, rect(cx + w * 0.22, base - h - 0.17 * s, cx + w * 0.32, base - h + 0.02), '#9a4430', bv=0.006, gloss=0.2, sh=0.2, ol=0.6, ow=0.008)
        shp(cv, hip_roof(x0, x1, base - h, 0.11 * s, inset=0.22), '#4e5866', bv=0.016 * s, gloss=0.3, sh=0.2, ol=0.65, ow=0.010 * s ** 0.5)
        n = 3
        for i in range(n):
            wx = x0 + w * (i + 0.5) / n
            ww = w * 0.13
            window(cv, wx - ww / 2, base - h * 0.88, wx + ww / 2, base - h * 0.08, frame='#f6f2ea', glassc='#2a3a52', arch=True, fw=0.011 * s, ol=0.5)

    pav(0.80, 0.655, 0.22, 0.17, 0.75)
    pav(0.50, 0.70, 0.28, 0.21, 0.9)
    pav(0.20, 0.75, 0.30, 0.24, 1.0)
    if WIDE:
        K.tree(cv, -0.12, 0.76, 0.3)
        K.tree(cv, 1.12, 0.72, 0.26)
    # paths and the low fence across the front
    cv.over('#d8c8a0', poly([(0.12, 0.75), (0.28, 0.75), (0.34, 1.02), (0.06, 1.02)]) * 0.6)
    fence = union(lines([((XMIN, 0.84), (XMAX, 0.84)), ((XMIN, 0.89), (XMAX, 0.89))], 0.012),
                  lines([((x, 0.80), (x, 0.93)) for x in np.arange(XMIN + 0.02, XMAX, 0.07)], 0.014))
    shp(cv, fence, '#f2f0ea', bv=0.005, gloss=0.3, sh=0.4, ol=0.7, ow=0.009)
    return fin(cv, 'steel')


def hz_operating_theatre():
    cv = Canvas(70207)
    # pale green tiled walls and floor
    cv.fill(vgrad('#cfe6d6', '#9cc4aa', 0.0, 0.84))
    cv.over('#7a9a86', lines([((XMIN, y), (XMAX, y)) for y in np.arange(0.06, 0.84, 0.07)] + [((x, 0.0), (x, 0.84)) for x in np.arange(XMIN, XMAX, 0.07)], 0.004) * band(0, 0.84) * 0.45)
    cv.shape(band(0.84, 1.2), '#8aa494', bevel=0.01, gloss=0.1, shadow=0, outline=0.4)
    cv.over('#6a8474', lines([((XMIN, 0.90), (XMAX, 0.90))] + [((0.5 + k * 0.08, 0.84), (0.5 + k * 0.16, 1.0)) for k in range(-12, 13)], 0.005) * band(0.845, 1.1) * 0.4)
    # the light falling from the big lamp onto the table
    cv.add('#fffbe0', poly([(0.30, 0.30), (0.70, 0.30), (0.84, 0.62), (0.16, 0.62)], soft=10) * 0.30)
    # the operating table on its pedestal, a white sheet over it
    steel = '#b4bec8'
    shp(cv, rrect(0.30, 0.83, 0.62, 0.875, 0.01), steel, bv=0.01, gloss=0.5, sh=0.45, ol=0.7)
    shp(cv, rect(0.42, 0.64, 0.50, 0.84), steel, bv=0.02, gloss=0.6, sh=0.3, ol=0.7)
    shp(cv, rrect(0.15, 0.60, 0.77, 0.64, 0.008), '#7a8692', bv=0.01, gloss=0.5, sh=0.45, ol=0.75)
    cv.over('#4a5460', rects([(0.36, 0.60, 0.37, 0.64), (0.56, 0.60, 0.57, 0.64)]) * 0.7)
    sheet = poly([(0.13, 0.565), (0.79, 0.565), (0.80, 0.585), (0.795, 0.655), (0.765, 0.655), (0.76, 0.60), (0.16, 0.60), (0.155, 0.655),
                  (0.125, 0.655), (0.12, 0.585)])
    shp(cv, sheet, '#f8f8f4', bv=0.012, gloss=0.3, sh=0.4, ol=0.75)
    shp(cv, rrect(0.17, 0.53, 0.27, 0.57, 0.018), '#eef2f0', bv=0.014, gloss=0.3, sh=0.2, ol=0.65)
    # the instrument tray on its stand at the right
    shp(cv, rect(0.795, 0.52, 0.815, 0.84), steel, bv=0.006, gloss=0.5, sh=0.35, ol=0.7)
    shp(cv, rrect(0.74, 0.86, 0.87, 0.88, 0.008), steel, bv=0.006, gloss=0.5, sh=0.3, ol=0.6)
    tray = rrect(0.66, 0.49, 0.90, 0.53, 0.008)
    shp(cv, tray, '#d6dee6', bv=0.01, gloss=0.6, sh=0.4, ol=0.75)
    inst = lines([((0.68, 0.497), (0.73, 0.494)), ((0.745, 0.498), (0.80, 0.495)), ((0.815, 0.497), (0.88, 0.497))], 0.009)
    cv.shape(inst, '#6a7480', bevel=0, shadow=0, outline=0.3, ow=0.005)
    # the big round lamp hanging from its arm, glowing underneath
    shp(cv, union(rect(0.485, -0.05, 0.515, 0.14), line([(0.50, 0.14), (0.50, 0.19)], 0.03)), '#c8d0d8', bv=0.008, gloss=0.5, sh=0.35, ol=0.7)
    lamp = ell(0.50, 0.23, 0.27, 0.085) * (YN < 0.235)
    lamp = union(lamp, ell(0.50, 0.235, 0.27, 0.035))
    shp(cv, lamp, '#e4eaee', bv=0.04, gloss=0.6, sh=0.4, ol=0.8)
    face = ell(0.50, 0.25, 0.23, 0.034)
    cv.glow(face, '#fff8d0', 0.06, 0.9)
    cv.over('#fffdf0', face)
    for k in range(-3, 4):
        cv.over('#f0d890', ell(0.50 + k * 0.058, 0.25, 0.018, 0.010) * 0.8)
    return fin(cv, 'steel')


# ============================================================== wonders (icon + splash)
def hz_edwin_smith_papyrus():
    cv = Canvas(70301)
    if ICON:
        _edwin_icon(cv)
    else:
        _edwin_splash(cv)
    return fin(cv, 'gold', 'gold')


def _edwin_icon(cv):
    field(cv, '#3a5cb0', '#0e1a44', cy=0.35, r=0.9)
    rng = cv.rng
    y0, y1 = 0.35, 0.82
    top = [(0.15 + 0.72 * t, y0 + 0.012 * math.sin(t * 9.0)) for t in np.linspace(0, 1, 14)]
    bot = [(0.15 + 0.72 * t, y1 + 0.012 * math.sin(t * 7.0 + 1.0)) for t in np.linspace(1, 0, 14)]
    sh_m = poly(top + bot)
    pap = vgrad('#efdca8', '#d4b67a', y0, y1)
    shp(cv, sh_m, pap, bv=0.012, gloss=0.1, sh=0.45, ol=0.75)
    fib = np.clip((np.sin(YN * U * 0.9 + noise(rng, 40, 2) * 6) - 0.6) * 2, 0, 1) * 0.12 + \
        np.clip((np.sin(XN * U * 0.5 + noise(rng, 30, 2) * 4) - 0.8) * 2, 0, 1) * 0.08
    cv.mul(fib * sh_m, 1.0)
    # two columns of writing, each opening with a red heading line
    for (xa, xb) in ((0.20, 0.47), (0.52, 0.82)):
        for k in range(7):
            y = 0.405 + k * 0.055
            if xa > 0.5 and 1 <= k <= 3:
                strokes(cv, xa, xa + 0.13, y, 0.03, rng, col='#7a1810' if k == 0 else '#1a120c', a=0.85, w=0.013)
                continue
            strokes(cv, xa, xb, y, 0.03, rng, col='#b42818' if k == 0 else '#1a120c', a=0.85, w=0.013)
    # the small drawing of a head (profile, ink)
    hx, hy = 0.745, 0.53
    head = [(hx - 0.04, hy + 0.06), (hx - 0.05, hy - 0.01), (hx - 0.03, hy - 0.06), (hx + 0.01, hy - 0.075), (hx + 0.045, hy - 0.05),
            (hx + 0.05, hy - 0.02), (hx + 0.065, hy + 0.0), (hx + 0.05, hy + 0.015), (hx + 0.055, hy + 0.03), (hx + 0.045, hy + 0.045),
            (hx + 0.02, hy + 0.05), (hx + 0.015, hy + 0.08)]
    cv.over('#1a120c', line(cr(head, 5), 0.011) * 0.9)
    cv.over('#1a120c', ell(hx + 0.028, hy - 0.025, 0.007) * 0.9)
    cv.over('#b42818', line([(hx - 0.02, hy - 0.07), (hx + 0.035, hy - 0.035)], 0.010) * 0.85)
    # rolled ends
    for (xa, xb) in ((0.09, 0.175), (0.835, 0.91)):
        rl = rrect(xa, 0.315, xb, 0.855, 0.035)
        shp(cv, rl, hgrad('#d8bc84', '#9a7440', xa, xb), bv=0.03, gloss=0.3, sh=0.4, ol=0.75)
        cv.mul(lines([((xa + 0.01, y), (xb - 0.01, y + 0.01)) for y in np.arange(0.36, 0.84, 0.06)], 0.005) * rl, 0.25)


def hz_mansuri_bimaristan():
    cv = Canvas(70302)
    if ICON:
        _mansuri_icon(cv)
    else:
        _mansuri_splash(cv)
    return fin(cv, 'gold', 'gold')


def _minaret(cv, cx, base, h, w, stone='#d8b070', cap='#e8d4a8'):
    """Mamluk minaret: square shaft, octagonal stage, round top stage with a bulb finial; balconies between."""
    s1 = base - h * 0.45
    s2 = base - h * 0.75
    s3 = base - h * 0.92
    shp(cv, rect(cx - w / 2, s1, cx + w / 2, base), stone, bv=w * 0.25, gloss=0.25, sh=0.4, ol=0.7)
    shp(cv, rect(cx - w * 0.40, s2, cx + w * 0.40, s1), stone, bv=w * 0.25, gloss=0.25, sh=0.2, ol=0.7)
    shp(cv, rect(cx - w * 0.30, s3, cx + w * 0.30, s2), stone, bv=w * 0.2, gloss=0.25, sh=0.2, ol=0.7)
    for y, ww in ((s1, 0.62), (s2, 0.50)):
        shp(cv, rect(cx - w * ww, y - 0.012, cx + w * ww, y + 0.012), cap, bv=0.006, gloss=0.3, sh=0.3, ol=0.7, ow=0.009)
    fin_ = union(ell(cx, s3 - w * 0.25, w * 0.28, w * 0.32), poly([(cx - w * 0.08, s3 - w * 0.5), (cx, s3 - w * 0.95), (cx + w * 0.08, s3 - w * 0.5)]))
    shp(cv, fin_, '#3aa8a0', bv=w * 0.12, gloss=0.6, sh=0.2, ol=0.7)
    for y in (base - h * 0.30, s1 - (s1 - s2) * 0.5):
        cv.over('#2a1e14', union(rect(cx - w * 0.09, y, cx + w * 0.09, y + h * 0.07), ell(cx, y, w * 0.09)) * 0.9)


def _mansuri_icon(cv):
    K.sky(cv, 'night', horizon=0.9, clouds=0)
    cv.fill(vgrad('#0e2a6a', '#3a64b0', 0.0, 0.9))
    stone = '#dcb274'
    _minaret(cv, 0.765, 0.88, 0.70, 0.13, stone)
    # the carved portal: a tall rectangular frame with a deep pointed-arch recess
    px0, px1, py0, py1 = 0.16, 0.66, 0.30, 0.92
    shp(cv, rect(px0, py0, px1, py1), stone, bv=0.02, gloss=0.25, sh=0.45, ol=0.75)
    cv.over('#b8884a', lines([((px0, y), (px1, y)) for y in np.arange(py0 + 0.05, py1, 0.05)], 0.006) * rect(px0, py0, px1, py1) * 0.45)
    cx = (px0 + px1) / 2
    rx = 0.17
    ay = 0.52
    arch_m = union(rect(cx - rx, ay, cx + rx, py1), poly(arcpts(cx + rx * 0.35, ay, rx * 1.35, rx * 1.45, 180, 248, 10) + arcpts(cx - rx * 0.35, ay, rx * 1.35, rx * 1.45, 292, 360, 10) + [(cx + rx, ay)]))
    shp(cv, arch_m, '#a87a40', bv=0.03, depth=-1.0, gloss=0.2, sh=0, ol=0.6)
    inner = union(rect(cx - rx * 0.78, ay + 0.02, cx + rx * 0.78, py1), poly(arcpts(cx + rx * 0.27, ay + 0.02, rx * 1.05, rx * 1.1, 180, 248, 10) + arcpts(cx - rx * 0.27, ay + 0.02, rx * 1.05, rx * 1.1, 292, 360, 10) + [(cx + rx * 0.78, ay + 0.02)]))
    # muqarnas hood: rows of small niches in the arch head
    cv.over('#8a5a28', inner * (YN < ay + 0.10))
    nich = Z()
    for row, (yy, n) in enumerate(((ay - 0.07, 3), (ay - 0.01, 4), (ay + 0.05, 5))):
        for i in range(n):
            xx = cx - rx * 0.62 + rx * 1.24 * (i + 0.5) / n
            nich = union(nich, union(rect(xx - 0.016, yy, xx + 0.016, yy + 0.04), ell(xx, yy, 0.016)))
    shp(cv, nich * inner, '#e8c890', bv=0.008, depth=-1.0, gloss=0.3, sh=0, ol=0.4, ow=0.006)
    # the door with turquoise-glazed lintel and bronze-plated leaves
    dm = rect(cx - rx * 0.62, 0.66, cx + rx * 0.62, py1)
    shp(cv, rect(cx - rx * 0.78, 0.62, cx + rx * 0.78, 0.66), '#2ab0a8', bv=0.008, gloss=0.6, sh=0.2, ol=0.6)
    shp(cv, dm, '#5a3818', bv=0.012, gloss=0.3, sh=0.3, ol=0.6)
    cv.over('#c89040', lines([((cx, 0.66), (cx, py1))] + [((cx - rx * 0.6, y), (cx + rx * 0.6, y)) for y in (0.73, 0.80, 0.87)], 0.007) * dm * 0.8)
    # turquoise inlay band across the top of the portal
    shp(cv, rect(px0 + 0.02, py0 + 0.035, px1 - 0.02, py0 + 0.07), '#2ab0a8', bv=0.008, gloss=0.6, sh=0.1, ol=0.5)
    cv.over('#e8f8f0', lines([((x, py0 + 0.04), (x + 0.02, py0 + 0.065)) for x in np.arange(px0 + 0.03, px1 - 0.03, 0.04)], 0.005) * 0.6)
    # crenellations along the top
    cren = Z()
    for x in np.arange(px0 + 0.02, px1, 0.06):
        cren = union(cren, poly([(x, py0), (x + 0.02, py0 - 0.04), (x + 0.04, py0)]))
    shp(cv, cren, stone, bv=0.006, gloss=0.2, sh=0.2, ol=0.6)
    cv.shape(band(0.92, 1.2), '#b89a6a', bevel=0.01, shadow=0, outline=0.5)


def hz_pasteur_institute():
    cv = Canvas(70303)
    if ICON:
        _pasteur_icon(cv)
    else:
        _pasteur_splash(cv)
    return fin(cv, 'gold', 'gold')


def _pasteur_front(cv, cx, base, s, brick='#b04a34', stone='#ece0c6', slate='#4e5868', lit=None):
    """Brick-and-stone institute front: two-storey brick wings with stone quoins and slate roofs, a stone centre
    pavilion with a pediment and an arched door. s = total width / 0.84."""
    W_ = 0.84 * s
    x0, x1 = cx - W_ / 2, cx + W_ / 2
    cw = 0.28 * s
    wh = 0.30 * s
    ch = 0.40 * s
    lows = []
    for (a, b) in ((x0, cx - cw / 2), (cx + cw / 2, x1)):
        shp(cv, hip_roof(a, b, base - wh, 0.07 * s, inset=0.08, over=0.01 * s), slate, bv=0.012 * s, gloss=0.3, sh=0.3, ol=0.7, ow=mw(0.010, 0.004))
        wm = rect(a, base - wh, b, base)
        shp(cv, wm, brick, bv=0.01 * s, gloss=0.15, sh=0.4, ol=0.7, ow=mw(0.010, 0.004))
        bricks(cv, wm, a, base - wh, b, base, 0.045 * s, 0.018 * s, col='#f0d8c8', a=0.15)
        cv.over(stone, rects([(a, base - wh * 0.53, b, base - wh * 0.47), (a, base - wh, b, base - wh + 0.012 * s)]))
        for q in (a, b - 0.025 * s):
            cv.over(stone, rect(q, base - wh, q + 0.025 * s, base) * 0.95)
        n = 3
        for i in range(n):
            wx = a + (b - a) * (i + 0.5) / n
            ww = (b - a) * 0.14
            for j, (ya, yb) in enumerate(((base - wh * 0.92, base - wh * 0.60), (base - wh * 0.42, base - wh * 0.08))):
                window(cv, wx - ww / 2, ya, wx + ww / 2, yb, frame=stone, glassc='#2a3446', lit=lit, fw=0.009 * s, ol=0.5,
                       bars=(j == 0 or lit is None))
                if j == 1:
                    lows.append((wx - ww / 2, ya, wx + ww / 2, yb))
    # the centre pavilion
    pm = rect(cx - cw / 2, base - ch, cx + cw / 2, base)
    shp(cv, pm, stone, bv=0.012 * s, gloss=0.2, sh=0.45, ol=0.75, ow=mw(0.011, 0.004))
    ped = poly([(cx - cw / 2 - 0.012 * s, base - ch), (cx, base - ch - 0.11 * s), (cx + cw / 2 + 0.012 * s, base - ch)])
    shp(cv, ped, lighten(stone, 0.1), bv=0.016 * s, gloss=0.25, sh=0.3, ol=0.75, ow=mw(0.011, 0.004))
    cv.over(darken(stone, 0.18), poly([(cx - cw / 2 + 0.03 * s, base - ch - 0.012 * s), (cx, base - ch - 0.09 * s), (cx + cw / 2 - 0.03 * s, base - ch - 0.012 * s)]) * 0.6)
    cv.over(darken(stone, 0.25), rect(cx - cw / 2, base - ch + 0.03 * s, cx + cw / 2, base - ch + 0.04 * s) * 0.6)
    for q in (cx - cw / 2 + 0.02 * s, cx + cw / 2 - 0.045 * s):
        cv.over(darken(stone, 0.12), rect(q, base - ch + 0.05 * s, q + 0.025 * s, base) * 0.7)
    window(cv, cx - 0.04 * s, base - ch + 0.07 * s, cx + 0.04 * s, base - ch + 0.19 * s, frame=stone, glassc='#2a3446', arch=True, lit=lit, fw=0.009 * s, ol=0.5)
    dm = union(rect(cx - 0.055 * s, base - 0.15 * s, cx + 0.055 * s, base), ell(cx, base - 0.15 * s, 0.055 * s))
    shp(cv, dm, '#3a2a20', bv=0.01 * s, gloss=0.2, sh=0.1, ol=0.6, ow=mw(0.009, 0.004))
    return x0, x1, lows


def _pasteur_icon(cv):
    K.sky(cv, 'day', horizon=0.80, clouds=0.3)
    cv.shape(band(0.80, 1.2), '#c8bca4', bevel=0.01, gloss=0.1, shadow=0, outline=0.4)
    _pasteur_front(cv, 0.5, 0.80, 1.0)
    # the small statue on its pedestal in front
    shp(cv, rect(0.455, 0.80, 0.545, 0.93), '#d8d0bc', bv=0.01, gloss=0.25, sh=0.45, ol=0.7)
    shp(cv, rect(0.44, 0.785, 0.56, 0.805), '#e4dcc8', bv=0.006, gloss=0.2, sh=0.2, ol=0.6)
    m, hand, (hx, hy), hr = fig(0.5, 0.785, 0.17, 1, arm=(40, 120), arm2=10, stride=0.12)
    shp(cv, union(m, ell(hx, hy, hr)), '#4a7a6a', bv=0.006, gloss=0.5, sh=0.3, ol=0.75, ow=0.009)


# ============================================================== people helpers for the splashes
def bust(cv, x, y, s, coat='#22242a', skin='#e2b48e', hair='#3a2a1c', d=0, shirt='#f0ece0', lean=0.0, hat=None, hatc='#1a1a1e'):
    """Head and shoulders of a seated spectator; y = shoulder line, s = shoulder width."""
    hx = x + d * s * 0.10 + lean * s * 0.3
    hy = y - s * 0.30 + abs(lean) * s * 0.08
    sh_ = ellp(x, y + s * 0.30, s * 0.50, s * 0.40) * (YN < y + s * 0.62)
    shp(cv, sh_, coat, bv=s * 0.12, gloss=0.2, sh=0.25, ol=0.55, ow=mw(0.008, 0.003))
    cv.over(shirt, poly([(x - s * 0.08 + d * s * 0.05, y - s * 0.06), (x + s * 0.08 + d * s * 0.05, y - s * 0.06), (x + d * s * 0.05, y + s * 0.16)]) * 0.9)
    hr = s * 0.22
    shp(cv, ell(hx, hy, hr * 0.92, hr), skin, bv=hr * 0.4, gloss=0.2, sh=0, ol=0.5, ow=mw(0.008, 0.003))
    if not d:
        KP.front_face(cv, hx, hy, hr, skin, hair or '#2a1c14')
    if hair:
        cv.shape(KP.peg_hair(hx, hy, hr, d), hair, bevel=hr * 0.2, gloss=0.2, shadow=0, outline=0.3, ow=0.003)
    if hat == 'top':
        cv.shape(union(rect(hx - hr * 0.75, hy - hr * 2.2, hx + hr * 0.75, hy - hr * 0.6), rect(hx - hr * 1.2, hy - hr * 0.75, hx + hr * 1.2, hy - hr * 0.55)),
                 hatc, bevel=0.003, gloss=0.4, shadow=0, outline=0.5, ow=0.003)
    elif hat == 'turban':
        cv.shape(ell(hx, hy - hr * 0.55, hr * 1.15, hr * 0.8), hatc, bevel=hr * 0.4, gloss=0.3, shadow=0, outline=0.5, ow=0.003)


def crowd_row(cv, pts, sz, rng, coats=('#1e2026', '#2a2a30', '#262a24', '#30261e'), skins=('#e8bea0', '#dcae8a', '#f0c8aa'),
              hairs=('#3a2a1c', '#6a5a4a', '#c8c0b4', '#2a1e16'), shirt='#f0ece0'):
    """A row of spectators' heads and shoulders, drawn in batches (one mask per colour); pts = shoulder points."""
    ow = mw(0.008, 0.003)
    people = []
    for (x, y) in pts:
        lean = (0.5 - x) * 0.25 * sz
        people.append((x, y, x + lean, y - sz * 0.30, int(rng.integers(0, len(coats))), int(rng.integers(0, len(skins))), int(rng.integers(0, len(hairs)))))
    hr = sz * 0.22
    for ci, c in enumerate(coats):
        es = [(x, y + sz * 0.30, sz * 0.50, sz * 0.40) for (x, y, hx, hy, a, b, h) in people if a == ci]
        if es:
            shp(cv, ells(es), c, bv=sz * 0.12, gloss=0.2, sh=0.25, ol=0.55, ow=ow)
    cv.over(shirt, polys([[(x - sz * 0.07, y - sz * 0.05), (x + sz * 0.07, y - sz * 0.05), (x, y + sz * 0.14)] for (x, y, hx, hy, a, b, h) in people]) * 0.9)
    for si, c in enumerate(skins):
        es = [(hx, hy, hr * 0.92, hr) for (x, y, hx, hy, a, b, h) in people if b == si]
        if es:
            shp(cv, ells(es), c, bv=hr * 0.4, gloss=0.2, sh=0, ol=0.5, ow=ow)
    for hi, c in enumerate(hairs):
        es = [(hx, hy - hr * 0.55, hr * 0.92, hr * 0.5) for (x, y, hx, hy, a, b, h) in people if h == hi]
        if es:
            cv.shape(ells(es), c, bevel=hr * 0.2, gloss=0.2, shadow=0, outline=0.3, ow=ow)
    for (x, y, hx, hy, a, b, h) in people:
        KP.front_face(cv, hx, hy, hr, skins[b], hairs[h])


def sit_cross(cv, x, base, s, d=1, robe='#f2ece0', skin='#c8956a', turban='#f6f2e8', beard=None, arms='lap'):
    """A person sitting cross-legged on the ground (base = ground line), facing d. Returns (head centre, hand points)."""
    lap = ellp(x + d * s * 0.04, base - s * 0.06, s * 0.30, s * 0.09)
    shp(cv, lap, darken(robe, 0.08), bv=s * 0.06, gloss=0.2, sh=0.35, ol=0.6, ow=mw(0.008, 0.003))
    tor = spoly([(x - d * s * 0.17, base - s * 0.10), (x - d * s * 0.14, base - s * 0.45), (x + d * s * 0.02, base - s * 0.55),
                 (x + d * s * 0.16, base - s * 0.44), (x + d * s * 0.18, base - s * 0.10)])
    shp(cv, tor, robe, bv=s * 0.07, gloss=0.25, sh=0.2, ol=0.6, ow=mw(0.008, 0.003))
    hx, hy = x + d * s * 0.04, base - s * 0.66
    shp(cv, ell(hx, hy, s * 0.085, s * 0.095), skin, bv=s * 0.04, gloss=0.2, sh=0, ol=0.5, ow=mw(0.008, 0.003))
    if beard:
        cv.shape(ell(hx + d * s * 0.035, hy + s * 0.075, s * 0.05, s * 0.04), beard, bevel=s * 0.02, gloss=0.2, shadow=0, outline=0.4, ow=0.003)
    cv.over('#2a1a10', ell(hx + d * s * 0.05, hy - s * 0.005, s * 0.011) * 0.85)
    if turban:
        cv.shape(ell(hx - d * s * 0.01, hy - s * 0.085, s * 0.10, s * 0.06), turban, bevel=s * 0.03, gloss=0.3, shadow=0, outline=0.5, ow=0.003)
    hands = []
    if arms == 'lap':
        am = sline([(x + d * s * 0.08, base - s * 0.42), (x + d * s * 0.12, base - s * 0.24), (x + d * s * 0.22, base - s * 0.20)], s * 0.075)
        shp(cv, am, robe, bv=s * 0.03, gloss=0.2, sh=0, ol=0.5, ow=mw(0.008, 0.003))
        hands.append((x + d * s * 0.23, base - s * 0.20))
        shp(cv, ell(hands[0][0], hands[0][1], s * 0.035), skin, bv=0.003, gloss=0.2, sh=0, ol=0.4, ow=0.003)
    return (hx, hy), hands


def recline(cv, x0, x1, y, s, robe='#f2ece0', skin='#c8956a', cap=None):
    """A person lying on a bench from x0 (head, propped on a cushion) to x1 (feet); y = top of the bench."""
    bodym = spoly([(x0 + s * 0.12, y - s * 0.10), (x0 + s * 0.30, y - s * 0.16), (x1 - s * 0.15, y - s * 0.10), (x1, y - s * 0.05),
                   (x1, y), (x0 + s * 0.12, y)], n=6)
    shp(cv, bodym, robe, bv=s * 0.06, gloss=0.25, sh=0.3, ol=0.6, ow=mw(0.008, 0.003))
    shp(cv, ell(x0 + s * 0.06, y - s * 0.17, s * 0.085, s * 0.09), skin, bv=s * 0.04, gloss=0.2, sh=0.1, ol=0.5, ow=mw(0.008, 0.003))
    if cap:
        cv.shape(ell(x0 + s * 0.04, y - s * 0.22, s * 0.085, s * 0.05), cap, bevel=s * 0.03, gloss=0.3, shadow=0, outline=0.4, ow=0.003)


def skeleton(cv, x, base, s, col='#f2ece0', a=1.0):
    """A small museum skeleton standing on a stand (mask drawn in col)."""
    m = union(ell(x, base - s * 0.92, s * 0.07, s * 0.08),
              line([(x, base - s * 0.84), (x, base - s * 0.45)], s * 0.025),
              ellp(x, base - s * 0.66, s * 0.11, s * 0.13),
              ell(x, base - s * 0.44, s * 0.09, s * 0.05),
              lines([((x - s * 0.06, base - s * 0.42), (x - s * 0.07, base)), ((x + s * 0.06, base - s * 0.42), (x + s * 0.07, base)),
                     ((x - s * 0.10, base - s * 0.76), (x - s * 0.16, base - s * 0.46)), ((x + s * 0.10, base - s * 0.76), (x + s * 0.16, base - s * 0.46))], s * 0.022))
    cv.over(col, m * a)
    ribs = lines([((x - s * 0.09, base - s * 0.72 + k * s * 0.04), (x + s * 0.09, base - s * 0.72 + k * s * 0.04)) for k in range(4)], s * 0.012)
    cv.mul(ribs * ellp(x, base - s * 0.66, s * 0.11, s * 0.13), 0.35)


def palm(cv, x, base, s, lean=0.08, leaf='#3c7a36', trunk='#8a6a44', n=9, seed=0):
    """Date palm: a curved ringed trunk and a crown of arching feathery fronds."""
    rng = np.random.default_rng(seed)
    top = (x + lean * s, base - s)
    tp = bez((x, base), (x + lean * s * 0.1, base - s * 0.55), top, 20)
    tm = blade(tp, s * 0.075, s * 0.05)
    shp(cv, tm, trunk, bv=s * 0.03, gloss=0.2, sh=0.25, ol=0.55, ow=mw(0.008, 0.003))
    cv.mul(lines([((p[0] - s * 0.04, p[1] + s * 0.012), (p[0] + s * 0.04, p[1] - s * 0.008)) for p in tp[1:-1:2]], mw(0.006, 0.0025)) * tm, 0.35)
    angs = np.linspace(-172, -8, n) + (rng.random(n) - 0.5) * 12
    order = sorted(range(n), key=lambda i: -abs(angs[i] + 90))
    for i in order:
        a = math.radians(angs[i])
        L = s * (0.42 + 0.12 * rng.random())
        ca, sa = math.cos(a), math.sin(a)
        droop = L * (0.25 + 0.45 * abs(ca))
        p1 = (top[0] + ca * L * 0.55, top[1] + sa * L * 0.55 - L * 0.12)
        p2 = (top[0] + ca * L, top[1] + sa * L + droop)
        path = bez(top, p1, p2, 16)
        fm = blade(path, s * 0.11, s * 0.012)
        col = leaf if i % 2 else darken(leaf, 0.15)
        shp(cv, fm, col, bv=s * 0.02, gloss=0.25, sh=0.15, ol=0.5, ow=mw(0.008, 0.003))
        comb = []
        for j in range(2, len(path) - 1):
            (px, py), (qx, qy) = path[j - 1], path[j + 1]
            dx, dy = qx - px, qy - py
            L2 = math.hypot(dx, dy) or 1e-6
            nx, ny = -dy / L2, dx / L2
            w = s * 0.06 * (1 - j / len(path))
            comb.append(((path[j][0] + nx * w, path[j][1] + ny * w + w * 0.6), path[j], (path[j][0] - nx * w, path[j][1] - ny * w + w * 0.6)))
        cv.mul(lines(comb, mw(0.006, 0.002)) * fm, 0.45)
    cv.shape(ells([(top[0] + (k - 1) * s * 0.035, top[1] + s * 0.05, s * 0.03, s * 0.04) for k in range(3)]), '#c8782a', bevel=s * 0.015, gloss=0.4, shadow=0, outline=0.5, ow=mw(0.008, 0.003))


# ============================================================== splash scenes for the first three wonders
def _edwin_splash(cv):
    cv.fill(vgrad('#1c3a92', '#a8c8e8', 0.0, 0.46))
    # date palms behind the mud-brick wall
    for i, (x, b, s, ln) in enumerate(((-0.18, 0.58, 0.46, 0.10), (0.05, 0.57, 0.50, -0.12), (0.52, 0.58, 0.36, 0.06), (0.90, 0.57, 0.54, 0.12), (1.16, 0.58, 0.42, -0.08))):
        palm(cv, x, b, s, lean=ln, seed=11 + i)
    wall = band(0.40, 0.73)
    cv.over(vgrad('#cc9e66', '#a87a48', 0.40, 0.73), wall)
    bricks(cv, wall, XMIN, 0.40, XMAX, 0.73, 0.07, 0.033, col='#7a5432', a=0.3)
    cv.shape(band(0.385, 0.41), '#dcb27c', bevel=0.006, gloss=0.1, shadow=0.25, outline=0.45)
    # a doorway into a dim room, and a doorway at the left with a water jar
    for (a, b) in ((0.97, 1.13), (-0.12, -0.02)):
        cv.shape(rect(a, 0.50, b, 0.73), '#3a2618', bevel=0.004, gloss=0, shadow=0, outline=0.5, ow=0.004)
        cv.shape(rect(a - 0.012, 0.48, b + 0.012, 0.505), '#e0c08a', bevel=0.004, gloss=0.1, shadow=0.2, outline=0.5, ow=0.004)
    # the sunlit courtyard and the wall's shadow
    cv.over(vgrad('#ecd09a', '#c89e66', 0.73, 1.0), band(0.73, 1.1))
    cv.mul(band(0.73, 0.775, soft=3), 0.28)
    jar = union(ell(-0.20, 0.80, 0.035, 0.05), rect(-0.212, 0.735, -0.188, 0.76), ell(-0.20, 0.735, 0.022, 0.008))
    shp(cv, jar, '#b06a3a', bv=0.012, gloss=0.4, sh=0.4, ol=0.6)
    bask = ellp(1.20, 0.86, 0.06, 0.03)
    shp(cv, union(bask, rect(1.14, 0.83, 1.26, 0.86)), '#c8a060', bv=0.01, gloss=0.2, sh=0.4, ol=0.6)
    cv.over('#7a5a30', lines([((1.14 + k * 0.02, 0.83), (1.15 + k * 0.02, 0.88)) for k in range(6)], 0.003) * 0.6)
    # the reed mat
    mat = poly([(0.06, 0.79), (0.60, 0.79), (0.66, 0.935), (0.00, 0.935)])
    shp(cv, mat, '#d8b46c', bv=0.006, gloss=0.1, sh=0.3, ol=0.5)
    cv.over('#9a7432', lines([((0.06 + k * 0.03 - (0.06 * 0.0), 0.79), (k * 0.03 + 0.0, 0.935)) for k in range(22)], 0.0025) * mat * 0.5)
    skin = '#a8683c'
    linen = '#f4efe2'
    # the scribe-physician, kneeling, the papyrus across his knees
    body(cv, (0.30, 0.615), (0.27, 0.80), 0.42, d=1,
         arms=([(0.34, 0.71), (0.40, 0.755)], None),
         legs=([(0.41, 0.84), (0.25, 0.865)], [(0.43, 0.845), (0.27, 0.875)]),
         cloth='#e8e0cc', skin=skin, sleeve=0.45, robe=[(0.21, 0.765), (0.35, 0.755), (0.45, 0.83), (0.42, 0.865), (0.23, 0.87)], robec=linen, head=(0.315, 0.565))
    cv.shape(arc(0.30, 0.625, 0.045, 0.028, 0, 180, 0.012), '#2a6ab0', bevel=0.003, gloss=0.4, shadow=0, outline=0.4, ow=0.003)
    cv.over('#e0b040', arc(0.30, 0.625, 0.045, 0.034, 20, 160, 0.004) * 0.9)
    # his patient's shield, leaning on the wall
    shield = union(rect(0.535, 0.62, 0.60, 0.775), ell(0.5675, 0.62, 0.0325, 0.035))
    shp(cv, shield, '#e8dcc4', bv=0.01, gloss=0.2, sh=0.4, ol=0.6)
    cv.over('#5a3a22', ells([(0.555, 0.64, 0.015, 0.02), (0.58, 0.70, 0.017, 0.024), (0.555, 0.75, 0.014, 0.016)]) * shield * 0.85)
    hd(cv, 0.315, 0.565, 0.042, skin, d=1, expr='calm', hair=None, look=(0.6, 0.6))
    # the long papyrus: across his lap and down onto the mat
    rng = cv.rng
    top = [(0.17, 0.772), (0.40, 0.777), (0.64, 0.80)]
    pap = poly([top[0], top[1], top[2], (0.64, 0.842), (0.40, 0.817), (0.17, 0.812)])
    shp(cv, pap, '#ecdcac', bv=0.006, gloss=0.1, sh=0.35, ol=0.6)
    shp(cv, rrect(0.155, 0.765, 0.185, 0.82, 0.012), '#c8a870', bv=0.008, gloss=0.2, sh=0.2, ol=0.6)
    shp(cv, rrect(0.625, 0.79, 0.655, 0.85, 0.012), '#c8a870', bv=0.008, gloss=0.2, sh=0.2, ol=0.6)
    for k in range(9):
        xa = 0.20 + k * 0.047
        ya = 0.776 + (xa - 0.17) * 0.05 + (0.022 if xa > 0.40 else 0.0) * (xa - 0.40) / 0.24
        for j in range(4):
            col = '#b42818' if j == 0 else '#1a120c'
            cv.over(col, line([(xa, ya + 0.006 + j * 0.008), (xa + 0.032, ya + 0.006 + j * 0.008 + 0.002)], 0.0035) * 0.8)
    m, _ = None, None
    arm_ = sline([(0.315, 0.64), (0.35, 0.715), (0.44, 0.775)], 0.42 * 0.075)
    shp(cv, arm_, skin, bv=0.008, gloss=0.2, sh=0.2, ol=0.5, ow=0.004)
    shp(cv, sline([(0.315, 0.64), (0.335, 0.685)], 0.42 * 0.09), '#e8e0cc', bv=0.008, gloss=0.2, sh=0, ol=0.5, ow=0.004)
    shp(cv, ell(0.445, 0.776, 0.016), skin, bv=0.006, gloss=0.2, sh=0, ol=0.5, ow=0.004)
    # the soldier with the bandaged head, sitting on a stool
    stool = union(rect(0.61, 0.715, 0.77, 0.735), lines([((0.625, 0.735), (0.755, 0.885)), ((0.755, 0.735), (0.625, 0.885))], 0.010))
    shp(cv, stool, '#7a4a24', bv=0.006, gloss=0.3, sh=0.4, ol=0.6)
    body(cv, (0.69, 0.53), (0.70, 0.70), 0.42, d=-1,
         arms=([(0.665, 0.625), (0.635, 0.69)], [(0.66, 0.63), (0.62, 0.695)]),
         legs=([(0.62, 0.715), (0.625, 0.885)], [(0.61, 0.72), (0.60, 0.89)]),
         cloth=skin, skin=skin, sleeve=0, robe=[(0.655, 0.665), (0.74, 0.665), (0.735, 0.745), (0.60, 0.745)], robec=linen, head=(0.685, 0.485))
    hd(cv, 0.685, 0.485, 0.042, skin, d=-1, expr='calm', hair='short', hairc='#1a1410')
    band_ = union(ellp(0.687, 0.462, 0.048, 0.026, ang=8), ellp(0.70, 0.49, 0.03, 0.022, ang=8))
    shp(cv, band_, '#f8f4ea', bv=0.01, gloss=0.3, sh=0.1, ol=0.55, ow=0.004)
    cv.over('#c0b8a8', lines([((0.65, 0.455), (0.72, 0.47)), ((0.655, 0.47), (0.725, 0.485))], 0.003) * band_ * 0.7)
    cv.over('#b83a2a', ell(0.705, 0.47, 0.009, 0.007) * 0.8)
    # the assistant with a bowl and strips of linen
    o = 0.05
    body(cv, (0.87 + o, 0.47), (0.875 + o, 0.66), 0.44, d=-1,
         arms=([(0.90 + o, 0.56), (0.905 + o, 0.64)], [(0.85 + o, 0.56), (0.805 + o, 0.575)]),
         legs=([(0.88 + o, 0.78), (0.885 + o, 0.90)], [(0.865 + o, 0.78), (0.855 + o, 0.90)]),
         cloth=linen, skin=skin, sleeve=0.0, robe=[(0.83 + o, 0.63), (0.92 + o, 0.63), (0.935 + o, 0.895), (0.815 + o, 0.895)], robec=linen, head=(0.865 + o, 0.425))
    hd(cv, 0.865 + o, 0.425, 0.04, skin, d=-1, expr='calm', hair='long', hairc='#141010')
    bowl = ell(0.795 + o, 0.572, 0.04, 0.02) * (YN > 0.566)
    shp(cv, union(bowl, ell(0.795 + o, 0.567, 0.04, 0.008)), '#b8603a', bv=0.008, gloss=0.4, sh=0.2, ol=0.6, ow=0.004)
    strips = lines([((0.905 + o, 0.64), (0.895 + o, 0.70), (0.905 + o, 0.76)), ((0.91 + o, 0.64), (0.925 + o, 0.71), (0.915 + o, 0.77))], 0.012)
    shp(cv, strips, '#fbf8f0', bv=0.004, gloss=0.2, sh=0.2, ol=0.5, ow=0.003)


def _mansuri_splash(cv):
    cv.fill(vgrad('#1a4ca6', '#a8cceb', 0.0, 0.42))
    stone = '#dcb274'
    # the mausoleum dome behind at the right and the minaret behind at the left
    shp(cv, rect(0.80, 0.20, 1.10, 0.32), stone, bv=0.012, gloss=0.2, sh=0.3, ol=0.6)
    dm = ell(0.95, 0.205, 0.14, 0.155) * (YN < 0.207)
    shp(cv, dm, '#d8b47a', bv=0.05, gloss=0.4, sh=0.2, ol=0.6)
    cv.mul(lines([((0.95, 0.05), (0.95 + 0.14 * math.cos(math.radians(a)), 0.205 + 0.155 * math.sin(math.radians(a)))) for a in range(200, 345, 18)], 0.004) * dm, 0.3)
    shp(cv, union(rect(0.946, 0.02, 0.954, 0.06), ell(0.95, 0.03, 0.012)), '#e8c860', bv=0.004, gloss=0.6, sh=0, ol=0.5)
    _minaret(cv, 0.15, 0.53, 0.46, 0.085, stone)
    # the courtyard facade: striped (ablaq) masonry, a great central iwan, smaller iwans on either side
    wall = band(0.28, 0.82)
    cv.over(vgrad('#e2bc80', '#c89a5a', 0.28, 0.82), wall)
    cv.over('#b8884a', lines([((XMIN, y), (XMAX, y)) for y in np.arange(0.31, 0.82, 0.035)], 0.0025) * wall * 0.45)
    cren = Z()
    for x in np.arange(XMIN, XMAX, 0.04):
        cren = union(cren, poly([(x, 0.282), (x + 0.012, 0.255), (x + 0.024, 0.282)]))
    shp(cv, union(cren, band(0.278, 0.29)), stone, bv=0.004, gloss=0.2, sh=0.2, ol=0.5)

    def iwan(cx, rx, ay, base, frame=True):
        outer = union(rect(cx - rx, ay, cx + rx, base), poly(arcpts(cx + rx * 0.35, ay, rx * 1.35, rx * 1.45, 180, 248, 12) + arcpts(cx - rx * 0.35, ay, rx * 1.35, rx * 1.45, 292, 360, 12) + [(cx + rx, ay)]))
        if frame:
            al = rect(cx - rx - 0.035, ay - rx * 1.45 - 0.05, cx + rx + 0.035, base)
            shp(cv, al, '#e8c690', bv=0.008, gloss=0.2, sh=0.3, ol=0.55)
            cv.shape(rect(cx - rx - 0.025, ay - rx * 1.45 - 0.04, cx + rx + 0.025, ay - rx * 1.45 - 0.015), '#2aaaa2', bevel=0.004, gloss=0.6, shadow=0, outline=0.4, ow=0.003)
        vs = np.clip(outer - shift(outer, 0, 0.0) * 0.0, 0, 1)
        ab = Z()
        for i in range(14):
            a0 = 180 + i * 180 / 14.0
            ab = union(ab, pie(cx, ay, rx * 1.6, a0, a0 + 180 / 28.0))
        ring_ = np.clip(outer - union(rect(cx - rx * 0.86, ay, cx + rx * 0.86, base), poly(arcpts(cx + rx * 0.3, ay, rx * 1.16, rx * 1.26, 180, 248, 12) + arcpts(cx - rx * 0.3, ay, rx * 1.16, rx * 1.26, 292, 360, 12) + [(cx + rx * 0.86, ay)])), 0, 1)
        cv.over(stone, ring_)
        cv.over('#a8442a', ring_ * ab * (YN < ay + 0.002) * 0.8)
        inner = np.clip(outer - ring_, 0, 1)
        cv.over(vgrad('#4a2e18', '#7a5432', ay - rx, base), inner)
        cv.add('#ffcc80', inner * np.clip((YN - (base - 0.12)) / 0.12, 0, 1) * 0.18)
        outline_only(cv, outer, 0.5)
        return inner

    if WIDE:
        for cx in (-0.17, 1.17):
            iwan(cx, 0.06, 0.58, 0.82, frame=False)
    li = iwan(0.13, 0.10, 0.52, 0.82)
    ri = iwan(0.87, 0.10, 0.52, 0.82)
    ci = iwan(0.50, 0.19, 0.50, 0.82)
    # left iwan: a patient resting on a cushioned bench in the shade, a bolster under his head
    shp(cv, rect(0.035, 0.765, 0.225, 0.80), '#8a4a2a', bv=0.006, gloss=0.2, sh=0.3, ol=0.6)
    shp(cv, rrect(0.035, 0.735, 0.225, 0.77, 0.01), '#3a6aa8', bv=0.01, gloss=0.3, sh=0.1, ol=0.5)
    shp(cv, ellp(0.06, 0.715, 0.03, 0.02), '#c8423a', bv=0.008, gloss=0.3, sh=0.1, ol=0.5)
    recline(cv, 0.05, 0.215, 0.74, 0.22, robe='#f2ece0', skin='#c8956a', cap='#f6f2e8')
    cv.over('#c8a04a', spoly([(0.10, 0.705), (0.20, 0.712), (0.215, 0.74), (0.09, 0.74)], n=5) * 0.85)
    if WIDE:
        shp(cv, rect(-0.22, 0.765, -0.12, 0.80), '#8a4a2a', bv=0.006, gloss=0.2, sh=0.3, ol=0.6)
        sit_cross(cv, -0.17, 0.765, 0.20, d=1, robe='#d8c8a8', skin='#b8835a', turban='#e8e0d0', arms='lap')
    # the central iwan: the physician on a dais with a book, his students before him
    shp(cv, rect(0.38, 0.70, 0.62, 0.745), '#c8a46a', bv=0.006, gloss=0.2, sh=0.3, ol=0.55)
    shp(cv, rect(0.40, 0.685, 0.60, 0.705), '#9a2a2a', bv=0.006, gloss=0.2, sh=0.1, ol=0.5)
    (hx, hy), hands = sit_cross(cv, 0.50, 0.69, 0.32, d=1, robe='#2a5a8a', skin='#c08860', turban='#f6f2e8', beard='#3a2a20', arms=None)
    by_ = 0.615
    bk = poly([(0.455, by_), (0.50, by_ - 0.008), (0.545, by_), (0.545, by_ + 0.04), (0.50, by_ + 0.032), (0.455, by_ + 0.04)])
    shp(cv, bk, '#f4ead0', bv=0.004, gloss=0.2, sh=0.2, ol=0.6)
    cv.over('#6a2a20', edge(bk, 0.004) * 0.8)
    cv.mul(line([(0.50, by_ - 0.008), (0.50, by_ + 0.032)], 0.003), 0.5)
    for sx in (0.455, 0.545):
        shp(cv, ell(sx, by_ + 0.035, 0.012), '#c08860', bv=0.004, gloss=0.2, sh=0, ol=0.5)
    for (sx, rc, tc) in ((0.40, '#8a6a4a', '#e8e0cc'), (0.50, '#5a7a4a', '#f0ead8'), (0.60, '#7a4a5a', '#e8e0cc')):
        bust(cv, sx, 0.79, 0.09, coat=rc, skin='#b8835a', hair=None, d=0, shirt=rc, hat='turban', hatc=tc)
    # the right iwan: musicians with an oud and a flute
    (h1, _), _ = sit_cross(cv, 0.82, 0.80, 0.22, d=1, robe='#7a3a3a', skin='#b8835a', turban='#e8dcc8', arms=None)
    oud = union(ellp(0.835, 0.745, 0.035, 0.026, ang=-30), sline([(0.85, 0.735), (0.90, 0.70)], 0.01))
    shp(cv, oud, '#9a5a24', bv=0.008, gloss=0.5, sh=0.2, ol=0.6, ow=0.003)
    cv.over('#2a1a10', ell(0.836, 0.744, 0.007) * 0.9)
    (h2, _), _ = sit_cross(cv, 0.93, 0.80, 0.22, d=-1, robe='#3a5a7a', skin='#c08860', turban='#f2ece0', arms=None)
    flute = line([(0.915, 0.665), (0.87, 0.70)], 0.007)
    shp(cv, flute, '#d8b870', bv=0.002, gloss=0.4, sh=0.1, ol=0.5, ow=0.003)
    cv.over('#2a1a10', ells([(0.90, 0.676, 0.002, 0.002), (0.89, 0.684, 0.002, 0.002)]))
    # the marble courtyard and the fountain
    flo = band(0.82, 1.1)
    cv.over(vgrad('#efe6d6', '#c8bca6', 0.82, 1.0), flo)
    cv.over('#a89a84', lines([((0.5 + k * 0.08, 0.82), (0.5 + k * 0.30, 1.05)) for k in range(-12, 13)] + [((XMIN, y), (XMAX, y)) for y in (0.85, 0.89, 0.94, 1.0)], 0.0025) * flo * 0.55)
    cv.mul(band(0.82, 0.835, soft=3), 0.2)
    fx, fy = 0.50, 0.915
    shp(cv, ellp(fx, fy + 0.02, 0.17, 0.045), '#f2eee6', bv=0.012, gloss=0.4, sh=0.4, ol=0.6)
    shp(cv, rect(fx - 0.17, fy - 0.01, fx + 0.17, fy + 0.02), '#e8e2d6', bv=0.008, gloss=0.3, sh=0, ol=0.55)
    shp(cv, ellp(fx, fy - 0.01, 0.17, 0.042), '#f6f2ea', bv=0.012, gloss=0.4, sh=0, ol=0.55)
    cv.over(vgrad('#5aaac8', '#2a7a9a', fy - 0.04, fy + 0.02), ellp(fx, fy - 0.01, 0.15, 0.033))
    shp(cv, union(rect(fx - 0.012, fy - 0.10, fx + 0.012, fy - 0.01), ellp(fx, fy - 0.10, 0.04, 0.012)), '#f2eee6', bv=0.006, gloss=0.4, sh=0.1, ol=0.55)
    jet = lines([((fx, fy - 0.11), (fx + dx, fy - 0.16), (fx + dx * 2.2, fy - 0.03)) for dx in (-0.03, -0.012, 0.012, 0.03)], 0.004)
    cv.add('#e8f6ff', blur(jet, 0.002) * 0.8)
    # the attendant carrying a tray of bread and bowls
    m, hand, (hhx, hhy), hr = human(cv, 0.71, 0.985, 0.30, d=-1, body_='#3a7a5a', skin='#b8835a', hair=None, arm=(150, 175), arm2=-15, stride=0.15,
                                    legs='#5a4a3a', hat='turban', hatc='#f0e8d8', coat='#3a7a5a')
    tray = ellp(hand[0] - 0.01, hand[1] - 0.008, 0.06, 0.012)
    shp(cv, tray, '#c89a40', bv=0.004, gloss=0.6, sh=0.2, ol=0.6, ow=0.003)
    shp(cv, ells([(hand[0] - 0.04, hand[1] - 0.022, 0.018, 0.012), (hand[0] + 0.015, hand[1] - 0.024, 0.02, 0.013)]), '#d89a50', bv=0.006, gloss=0.3, sh=0, ol=0.5, ow=0.003)
    shp(cv, ell(hand[0] - 0.012, hand[1] - 0.02, 0.014, 0.008) * (YN > hand[1] - 0.028), '#2a8aa0', bv=0.004, gloss=0.5, sh=0, ol=0.5, ow=0.003)


def _pasteur_splash(cv):
    K.sky(cv, 'day', horizon=0.74, clouds=0.4)
    cv.add('#ffcf80', np.clip(1 - YN / 0.74, 0, 1) * 0.0 + np.clip((YN - 0.3) / 0.44, 0, 1) * 0.15)
    if WIDE:
        for (a, b, y) in ((-0.30, -0.08, 0.34), (1.08, 1.30, 0.32)):
            shp(cv, rect(a, y, b, 0.75), '#d8d0c0', bv=0.006, gloss=0.1, sh=0.2, ol=0.5)
            shp(cv, poly([(a - 0.01, y), (a + 0.02, y - 0.05), (b - 0.02, y - 0.05), (b + 0.01, y)]), '#6a7484', bv=0.006, sh=0.1, ol=0.5)
            for k in range(4):
                for j in range(3):
                    x = a + 0.03 + k * (b - a - 0.04) / 4
                    cv.over('#4a5262', rect(x, y + 0.04 + j * 0.11, x + 0.025, y + 0.10 + j * 0.11) * 0.8)
    cv.over(vgrad('#c8bcaa', '#9a8e7c', 0.74, 1.0), band(0.74, 1.1))
    x0, x1, lows = _pasteur_front(cv, 0.5, 0.74, 1.30, lit='#f6d698')
    # the laboratories behind the lower windows: a bench of flasks, scientists bent over microscopes
    for i, (a, ya, b, yb) in enumerate(lows):
        w = b - a
        hbench = ya + (yb - ya) * 0.70
        pane = rect(a + 0.008, ya + 0.008, b - 0.008, yb - 0.008)
        cv.over('#e8b870', pane * band(hbench + 0.01, yb) * 0.7)
        cv.over('#6a4a30', rect(a, hbench, b, hbench + 0.008) * pane)
        fl = Z()
        for k in range(3):
            fx = a + w * (0.2 + 0.3 * k)
            fl = union(fl, ell(fx, hbench - 0.012, 0.009), sline([(fx, hbench - 0.02), (fx + 0.004, hbench - 0.045), (fx + 0.014, hbench - 0.045), (fx + 0.016, hbench - 0.03)], 0.003))
        cv.over('#7a5a40', fl * pane * 0.8)
        if i % 2 == 0:
            sx = a + w * 0.62
            fgm = union(ell(sx, hbench - 0.09, 0.016), ellp(sx + 0.006, hbench - 0.04, 0.03, 0.045, ang=-20),
                        rect(sx - 0.03, hbench - 0.035, sx - 0.018, hbench - 0.002))
            cv.over('#3a2e28', fgm * pane * 0.85)
            cv.over('#3a2e28', union(line([(sx - 0.045, hbench - 0.002), (sx - 0.04, hbench - 0.05), (sx - 0.03, hbench - 0.06)], 0.006), ell(sx - 0.042, hbench - 0.005, 0.01, 0.004)) * pane * 0.9)
        cv.add('#ffffff', poly([(a + 0.01, ya + 0.01), (a + w * 0.4, ya + 0.01), (a + 0.01, ya + (yb - ya) * 0.4)]) * pane * 0.25)
    # autumn plane trees at the sides, the street and the iron railings
    for (x, b, s) in ((-0.20, 0.84, 0.50), (1.20, 0.84, 0.50)):
        K.tree(cv, x, b, s, kind='round', leaf='#d8962e', trunk='#8a7a62')
    rng = cv.rng
    leaves = Z()
    for _ in range(60):
        leaves = union(leaves, ellp(randx(rng), 0.80 + 0.2 * rng.random(), 0.006, 0.003, ang=rng.random() * 180))
    cv.over('#d07a28', leaves * 0.85)
    rail = Z()
    for x in np.arange(XMIN, XMAX, 0.024):
        if 0.42 < x < 0.58:
            continue
        rail = union(rail, line([(x, 0.80), (x, 0.905)], 0.005), poly([(x - 0.006, 0.80), (x, 0.785), (x + 0.006, 0.80)]))
    rail = union(rail, lines([((XMIN, 0.81), (0.42, 0.81)), ((XMIN, 0.89), (0.42, 0.89)), ((0.58, 0.81), (XMAX, 0.81)), ((0.58, 0.89), (XMAX, 0.89))], 0.006))
    shp(cv, rail, '#1e2024', bv=0.002, gloss=0.5, sh=0.4, ol=0.3, ow=0.003)
    shp(cv, rects([(0.41, 0.77, 0.43, 0.91), (0.57, 0.77, 0.59, 0.91)]), '#2a2c30', bv=0.004, gloss=0.5, sh=0.4, ol=0.5)
    # the mother leading her small boy towards the door
    mx = 0.47
    m, hand, _, _ = human(cv, mx, 0.975, 0.27, d=1, body_='#2a3448', skin='#e8bea0', hair='#4a3020', arm=(20, 30), arm2=-35, stride=0.12, hat='bonnet', hatc='#3a2a3a')
    skirt = poly([(mx - 0.045, 0.975 - 0.27 * 0.45), (mx + 0.045, 0.975 - 0.27 * 0.45), (mx + 0.08, 0.97), (mx - 0.075, 0.97)])
    shp(cv, skirt, '#2a3448', bv=0.008, gloss=0.2, sh=0.3, ol=0.55, ow=0.004)
    cv.over('#4a5468', lines([((mx - 0.02, 0.86), (mx - 0.035, 0.965)), ((mx + 0.02, 0.86), (mx + 0.035, 0.965))], 0.003) * skirt * 0.6)
    human(cv, mx - 0.085, 0.975, 0.155, d=1, body_='#8a6040', skin='#f0c8a8', hair='#8a6030', arm=(105, 110), arm2=-10, stride=0.18, legs='#3a3430', hat='cap', hatc='#3a4a6a')


# ============================================================== the later wonders
def hz_ether_dome():
    cv = Canvas(70304)
    if ICON:
        _ether_hall(cv, crowd=True, dense=False)
        _ether_chair(cv, 0.53, 0.91, 0.42, patient=False)
    else:
        _ether_hall(cv, crowd=True, dense=True)
        _ether_group(cv)
    return fin(cv, 'gold', 'gold')


def _ether_hall(cv, crowd=True, dense=False):
    cv.fill(rgrad(0.5, -0.08, 1.15, '#fff8e8', '#6e6250'))
    ox, oy = 0.5, mw(0.115, 0.03)
    ribs = [((ox + 0.14 * math.cos(a), oy + 0.05 * math.sin(a)), (ox + 1.6 * math.cos(a), oy + 1.6 * math.sin(a))) for a in np.radians(np.arange(6, 176, 12))]
    cv.mul(lines(ribs, mw(0.012, 0.005)) * (YN < 0.40), 0.16)
    cv.glow(ell(ox, oy, 0.22, 0.08), '#fff8e0', 0.10, 1.0)
    cv.over('#fffff6', ell(ox, oy, 0.15, 0.05))
    cv.over('#c8c0b0', lines([((ox, oy - 0.05), (ox, oy + 0.05)), ((ox - 0.15, oy), (ox + 0.15, oy))], mw(0.008, 0.003)) * ell(ox, oy, 0.15, 0.05) * 0.6)
    cv.add('#fff4d8', poly([(0.38, 0.06), (0.62, 0.06), (0.70, 0.96), (0.30, 0.96)], soft=14) * 0.22)
    # the cornice ring where the dome meets the drum
    half = 0.70
    xs = np.linspace(XMIN - 0.05, XMAX + 0.05, 80)
    cy0, rise0 = 0.36, 0.20
    cor = [(x, cy0 - rise0 * ((x - 0.5) / half) ** 2) for x in xs]
    cv.over('#d8ccb6', poly(cor + [(XMAX + 0.05, 1.2), (XMIN - 0.05, 1.2)]))
    shp(cv, line(cor, mw(0.03, 0.014)), '#f2ece0', bv=0.006, gloss=0.3, sh=0.3, ol=0.5)
    nt = 6
    rng = cv.rng
    for k in range(nt - 1, -1, -1):
        yc = 0.84 - k * 0.072
        rise = 0.10 + 0.025 * k
        top = [(x, yc - rise * ((x - 0.5) / half) ** 2) for x in xs]
        if crowd and not (ICON and k == 0):
            step = mw(0.075, 0.034 if dense else 0.05)
            sz = mw(0.055, 0.040 - 0.0015 * k)
            pts = []
            x = XMIN - 0.02 + rng.random() * step
            while x < XMAX + 0.02:
                pts.append((x, yc - rise * ((x - 0.5) / half) ** 2 - 0.004))
                x += step * (0.8 + 0.4 * rng.random())
            crowd_row(cv, pts, sz, rng)
        panel = poly(top + [(x_, y_ + mw(0.05, 0.045)) for (x_, y_) in top[::-1]])
        shp(cv, panel, vgrad('#6a4026', '#3a2216', yc - rise, yc + 0.05), bv=mw(0.01, 0.005), gloss=0.3, sh=0.35, ol=0.6)
        cv.add('#d8a878', line(top, mw(0.008, 0.003)) * 0.6)
    # the floor of the pit
    flo = ell(0.5, 1.05, 0.62, 0.20)
    shp(cv, flo, vgrad('#7a5232', '#4a3020', 0.85, 1.05), bv=0.01, gloss=0.2, sh=0.3, ol=0.5)
    cv.over('#3a2414', lines([((0.5 + k * 0.06, 0.85), (0.5 + k * 0.12, 1.05)) for k in range(-9, 10)], mw(0.006, 0.0025)) * flo * 0.4)


def _ether_chair(cv, x, base, s, patient=False):
    """Red velvet operating chair facing right, its back reclined to the left."""
    vel = '#b0202a'
    legs = lines([((x - s * 0.18, base - s * 0.22), (x - s * 0.20, base)), ((x + s * 0.18, base - s * 0.22), (x + s * 0.20, base))], s * 0.05)
    shp(cv, legs, '#4a2a18', bv=s * 0.02, gloss=0.3, sh=0.4, ol=0.6)
    back = poly([(x - s * 0.22, base - s * 0.25), (x - s * 0.40, base - s * 0.80), (x - s * 0.26, base - s * 0.86), (x - s * 0.06, base - s * 0.30)])
    shp(cv, back, vel, bv=s * 0.06, gloss=0.4, sh=0.35, ol=0.7)
    seat = rrect(x - s * 0.26, base - s * 0.34, x + s * 0.26, base - s * 0.20, s * 0.04)
    shp(cv, seat, vel, bv=s * 0.05, gloss=0.4, sh=0.3, ol=0.7)
    arm_ = rrect(x - s * 0.20, base - s * 0.48, x + s * 0.22, base - s * 0.42, s * 0.03)
    shp(cv, union(arm_, rect(x + s * 0.17, base - s * 0.46, x + s * 0.22, base - s * 0.26)), '#5a3420', bv=s * 0.02, gloss=0.4, sh=0.2, ol=0.7)


def _ether_group(cv):
    # the chair with the patient lying back, the dentist with the ether globe, the surgeon at the neck
    x, base, s = 0.52, 0.985, 0.40
    # the elderly surgeon behind the chair, bending over the patient's neck
    m, hand2, (hx2, hy2), hr2 = human(cv, x + 0.03, base - 0.05, 0.40, d=-1, body_='#16181e', skin='#e0b494', hair='#ece8e0', arm=(95, 110), arm2=(60, 80), lean=0.55, coat='#16181e')
    cv.shape(ell(hx2 + hr2 * 0.3, hy2 + hr2 * 0.55, hr2 * 0.7, hr2 * 0.45) * (YN > hy2 + hr2 * 0.2), '#ece8e0', bevel=0.003, shadow=0, outline=0.4, ow=0.003)
    cv.over('#e8eef4', line([(hand2[0], hand2[1]), (hand2[0] - 0.035, hand2[1] + 0.012)], 0.005))
    _ether_chair(cv, x, base, s)
    skin = '#ecc4a4'
    body(cv, (x - s * 0.24, base - s * 0.70), (x - s * 0.04, base - s * 0.36), 0.40, d=1,
         arms=(None, [(x - s * 0.02, base - s * 0.52), (x + s * 0.14, base - s * 0.47)]),
         legs=([(x + s * 0.24, base - s * 0.40), (x + s * 0.32, base - s * 0.04)], [(x + s * 0.26, base - s * 0.38), (x + s * 0.38, base - s * 0.02)]),
         cloth='#f0ece4', skin=skin, legc='#3a3230', shoe='#1a1410', sleeve=0.9, head=(x - s * 0.30, base - s * 0.78))
    hd(cv, x - s * 0.30, base - s * 0.79, 0.036, skin, d=1, expr='sleep', hair='short', hairc='#5a3a20', tilt=-35)
    # the dentist, standing left of the head, holding the glass globe to the face
    dx = x - s * 0.76
    m, hand, (hx, hy), hr = human(cv, dx, base, 0.40, d=1, body_='#1e2028', skin='#e8bea0', hair='#4a3020', arm=(70, 125), arm2=10, coat='#1e2028')
    # the glass globe of ether with its brass mouthpiece held to the patient's face
    gx, gy = hand[0] - 0.012, hand[1] + 0.005
    mp = line([(gx + 0.03, gy - 0.01), (x - s * 0.33, base - s * 0.76)], 0.012)
    shp(cv, mp, '#d0a040', bv=0.004, gloss=0.7, sh=0.15, ol=0.6, ow=0.003)
    gm = ell(gx, gy, 0.042)
    cv.over('#2a2a34', gm * 0.25)
    cv.over('#e0c070', ell(gx, gy + 0.022, 0.03, 0.014) * gm)
    glass(cv, gm, tint='#f0f6ff', a=0.35, rim=0.9, ol=0.8, ow=0.004, rw=0.005)
    cv.add('#ffffff', ell(gx - 0.014, gy - 0.016, 0.01, 0.007) * 0.9)
    shp(cv, rrect(gx - 0.012, gy - 0.056, gx + 0.012, gy - 0.036, 0.004), '#d0a040', bv=0.004, gloss=0.7, sh=0.1, ol=0.6, ow=0.003)
    shp(cv, ell(hand[0], hand[1], 0.012), '#e8bea0', bv=0.004, gloss=0.2, sh=0, ol=0.5, ow=0.003)
    # onlookers standing at the rail
    for (px, d_) in ((0.06, 1), (0.84, -1), (0.96, -1)):
        human(cv, px, base - 0.03, 0.36, d=d_, body_='#202228', skin='#e8bea0', hair='#5a4030', arm=0, arm2=0, coat='#202228')


def hz_royal_college_of_surgeons():
    cv = Canvas(70305)
    if ICON:
        cv.fill(vgrad('#8a96a6', '#d0d6dc', 0.0, 0.85))
        n = noise(cv.rng, 4, 3)
        cv.over('#eef0f2', np.clip((n - 0.5) * 2.2, 0, 1) * 0.35 * (YN < 0.6))
        cv.shape(band(0.90, 1.2), '#8a8a86', bevel=0.01, shadow=0, outline=0.4)
        _rcs_portico(cv, 0.5, 0.905, 1.04)
    else:
        _rcs_splash(cv)
    return fin(cv, 'silver', 'silver')


def _rcs_portico(cv, cx, base, s, stone='#e6e0d0', door_lit=False):
    W_ = 0.78 * s
    x0, x1 = cx - W_ / 2, cx + W_ / 2
    ow = mw(0.010, 0.004)
    # the porch behind the columns
    ch = 0.40 * s
    st = base - 0.075 * s
    tc = st - ch
    shp(cv, rect(x0 + 0.02 * s, tc, x1 - 0.02 * s, st), darken(stone, 0.35), bv=0.004, gloss=0.1, sh=0.0, ol=0.5, ow=ow)
    dm = rect(cx - 0.05 * s, tc + 0.12 * s, cx + 0.05 * s, st)
    shp(cv, dm, '#2a2220' if not door_lit else '#f0c870', bv=0.004, gloss=0.2, sh=0, ol=0.5, ow=ow)
    for sx in (-0.19, 0.19):
        cv.over('#3a3430', rect(cx + sx * s - 0.035 * s, tc + 0.15 * s, cx + sx * s + 0.035 * s, st - 0.07 * s) * 0.8)
    # the steps
    for k in range(3):
        yb = base - k * 0.025 * s
        shp(cv, rect(x0 - 0.06 * s + k * 0.02 * s, yb - 0.025 * s, x1 + 0.06 * s - k * 0.02 * s, yb), lighten(stone, 0.05 * (2 - k)), bv=0.006 * s, gloss=0.2, sh=0.3, ol=0.55, ow=ow)
    # six Ionic columns
    n = 6
    gap = W_ / n
    cw = gap * 0.46
    for i in range(n):
        x = x0 + gap * (i + 0.5)
        col = rrect(x - cw / 2, tc + 0.02 * s, x + cw / 2, st, cw * 0.15)
        shp(cv, col, stone, bv=cw * 0.42, depth=1.4, gloss=0.3, sh=0.25, ol=0.6, ow=ow)
        cv.mul(lines([((x + f * cw * 0.32, tc + 0.03 * s), (x + f * cw * 0.32, st - 0.005)) for f in (-1, 0, 1)], mw(0.006, 0.0022)) * col, 0.18)
        shp(cv, rect(x - cw * 0.65, st - 0.012 * s, x + cw * 0.65, st), stone, bv=0.003, gloss=0.2, sh=0, ol=0.5, ow=ow)
        cap = union(rect(x - cw * 0.75, tc, x + cw * 0.75, tc + 0.022 * s), ell(x - cw * 0.62, tc + 0.026 * s, cw * 0.2), ell(x + cw * 0.62, tc + 0.026 * s, cw * 0.2))
        shp(cv, cap, lighten(stone, 0.08), bv=0.006 * s, gloss=0.3, sh=0.2, ol=0.6, ow=ow)
        cv.mul(union(ring(x - cw * 0.62, tc + 0.026 * s, cw * 0.1, cw * 0.1, mw(0.007, 0.002)), ring(x + cw * 0.62, tc + 0.026 * s, cw * 0.1, cw * 0.1, mw(0.007, 0.002))), 0.4)
    # entablature, cornice and the attic carrying the arms
    shp(cv, rect(x0 - 0.01 * s, tc - 0.075 * s, x1 + 0.01 * s, tc), lighten(stone, 0.05), bv=0.008 * s, gloss=0.2, sh=0.35, ol=0.6, ow=ow)
    cv.mul(rect(x0 - 0.01 * s, tc - 0.05 * s, x1 + 0.01 * s, tc - 0.045 * s), 0.25)
    shp(cv, rect(x0 - 0.03 * s, tc - 0.10 * s, x1 + 0.03 * s, tc - 0.072 * s), lighten(stone, 0.1), bv=0.008 * s, gloss=0.3, sh=0.3, ol=0.65, ow=ow)
    ax0, ax1 = cx - 0.16 * s, cx + 0.16 * s
    shp(cv, rect(ax0, tc - 0.19 * s, ax1, tc - 0.10 * s), stone, bv=0.008 * s, gloss=0.2, sh=0.3, ol=0.6, ow=ow)
    # the arms: a heater shield in a gilt oval cartouche set on the attic
    acy = tc - 0.185 * s
    cart = ellp(cx, acy, 0.085 * s, 0.10 * s)
    shp(cv, cart, '#d8b048', bv=0.02 * s, gloss=0.7, sh=0.35, ol=0.7, ow=ow)
    shield = poly([(cx - 0.055 * s, acy - 0.07 * s), (cx + 0.055 * s, acy - 0.07 * s), (cx + 0.055 * s, acy + 0.01 * s),
                   (cx + 0.03 * s, acy + 0.06 * s), (cx, acy + 0.08 * s), (cx - 0.03 * s, acy + 0.06 * s), (cx - 0.055 * s, acy + 0.01 * s)])
    shp(cv, shield, '#f2f0ea', bv=0.01 * s, gloss=0.4, sh=0.25, ol=0.75, ow=ow)
    cv.over('#b02a2a', poly([(cx - 0.06 * s, acy + 0.03 * s), (cx, acy - 0.03 * s), (cx + 0.06 * s, acy + 0.03 * s), (cx + 0.06 * s, acy + 0.055 * s),
                             (cx, acy - 0.005 * s), (cx - 0.06 * s, acy + 0.055 * s)]) * shield)
    cv.over('#2a4a8a', rect(cx - 0.06 * s, acy - 0.075 * s, cx + 0.06 * s, acy - 0.045 * s) * shield)
    shp(cv, union(ell(cx, acy - 0.115 * s, 0.022 * s, 0.018 * s), rect(cx - 0.03 * s, acy - 0.105 * s, cx + 0.03 * s, acy - 0.095 * s)), '#e8c050', bv=0.006 * s, gloss=0.7, sh=0.1, ol=0.6, ow=ow)
    return x0, x1, tc


def _rcs_splash(cv):
    cv.fill(vgrad('#8c96a4', '#d8dcdc', 0.0, 0.84))
    n = noise(cv.rng, 3, 3)
    cv.over('#f2f2f0', np.clip((n - 0.5) * 2.0, 0, 1) * 0.35 * (YN < 0.5))
    stone = '#e6e0d0'
    # the long front of the College: pale stone with tall windows
    wf = rect(XMIN - 0.1, 0.22, XMAX + 0.1, 0.84)
    cv.over(vgrad('#e0dacb', '#c8c0ae', 0.22, 0.84), wf)
    cv.over('#b0a894', lines([((XMIN, y), (XMAX, y)) for y in np.arange(0.25, 0.84, 0.04)], 0.002) * wf * 0.4)
    shp(cv, band(0.20, 0.235), '#efe8da', bv=0.006, gloss=0.2, sh=0.3, ol=0.5)
    if WIDE:
        for x in (-0.20, 1.20):
            window(cv, x - 0.035, 0.30, x + 0.035, 0.45, frame='#f0eadc', glassc='#3a4250', fw=0.005)
            window(cv, x - 0.035, 0.53, x + 0.035, 0.72, frame='#f0eadc', glassc='#3a4250', fw=0.005)
    # the tall museum windows: glass cases and skeletons in a galleried hall
    for (a, b, skel) in ((-0.12, 0.06, True), (0.94, 1.12, True)):
        y0, y1 = 0.28, 0.78
        fr = union(rect(a, y0 + (b - a) / 2, b, y1), ell((a + b) / 2, y0 + (b - a) / 2, (b - a) / 2))
        shp(cv, fr, '#efe8da', bv=0.006, gloss=0.2, sh=0.35, ol=0.6)
        pn = union(rect(a + 0.01, y0 + (b - a) / 2, b - 0.01, y1 - 0.01), ell((a + b) / 2, y0 + (b - a) / 2, (b - a) / 2 - 0.01))
        cv.over(vgrad('#f2d8a0', '#c89a60', y0, y1), pn)
        cv.over('#7a5a3a', pn * rect(a, 0.50, b, 0.515))
        cv.over('#6a4a2a', pn * lines([((x, 0.515), (x, 0.56)) for x in np.arange(a, b, 0.012)], 0.002))
        for (ca, cb, cy0, cy1) in ((a + 0.015, a + 0.075, 0.57, 0.77), (a + 0.09, b - 0.015, 0.57, 0.77), (a + 0.02, b - 0.02, 0.36, 0.495)):
            case = rect(ca, cy0, cb, cy1)
            cv.over('#c8dce4', case * pn * 0.35)
            if skel and cy0 > 0.5:
                skeleton(cv, (ca + cb) / 2, cy1 - 0.01, (cy1 - cy0) * 0.9, col='#fbf6ea')
            elif cy0 < 0.5:
                for k in range(4):
                    cv.over('#f6f0e0', ell(ca + (cb - ca) * (k + 0.5) / 4, cy1 - 0.035, 0.012, 0.022) * 0.85)
            cv.over('#5a4030', edge(case, 0.004) * pn * 0.8)
        cv.over('#efe8da', pn * lines([(((a + b) / 2, y0), ((a + b) / 2, y1)), ((a, 0.52), (b, 0.52))], 0.005))
    _rcs_portico(cv, 0.5, 0.88, 1.0, stone=stone)
    # the pavement and the street
    cv.over(vgrad('#a8a49a', '#7a766e', 0.88, 1.0), band(0.88, 1.1))
    # plane trees and gas lamps at the sides
    for (x, b, s) in ((-0.32, 0.98, 0.50), (1.32, 0.98, 0.50)):
        K.tree(cv, x, b, s, kind='round', leaf='#5a8a46', trunk='#8a8270')
    for x in (-0.15, 1.15):
        shp(cv, union(rect(x - 0.006, 0.62, x + 0.006, 0.93), rect(x - 0.014, 0.91, x + 0.014, 0.93)), '#1e2a24', bv=0.003, gloss=0.4, sh=0.3, ol=0.5)
        lan = poly([(x - 0.022, 0.585), (x + 0.022, 0.585), (x + 0.014, 0.625), (x - 0.014, 0.625)])
        cv.glow(lan, '#ffd070', 0.04, 0.7)
        shp(cv, lan, '#ffe8a0', bv=0.004, gloss=0.5, sh=0, ol=0.6)
        shp(cv, poly([(x - 0.026, 0.588), (x, 0.565), (x + 0.026, 0.588)]), '#1e2a24', bv=0.003, sh=0, ol=0.5)
    # gentlemen in top hats climbing the steps with books under their arms
    for (x, b, s, c, d_) in ((0.30, 0.905, 0.27, '#1a1c22', 1), (0.40, 0.875, 0.26, '#262a30', 1), (0.58, 0.85, 0.25, '#2a2422', -1), (0.70, 0.905, 0.27, '#1e2228', -1)):
        m, hand, (hx, hy), hr = human(cv, x, b, s, d=d_, body_=c, skin='#e8c0a0', hair='#5a4030', arm=(20, 70), arm2=-15, stride=0.10, hat='top', hatc='#121216', coat=c)
        if hand is not None:
            shp(cv, rrect(hand[0] - 0.018, hand[1] - 0.025, hand[0] + 0.012, hand[1] + 0.008, 0.003), '#6a2a24', bv=0.003, gloss=0.3, sh=0, ol=0.5, ow=0.003)


def hz_radium_institute():
    cv = Canvas(70306)
    if ICON:
        cv.fill(vgrad('#1a2a5a', '#6a8ac0', 0.0, 0.85))
        cv.shape(band(0.84, 1.2), '#6a6a66', bevel=0.01, shadow=0, outline=0.4)
        _radium_pavilion(cv, 0.44, 0.84, 1.0, glowwin=True)
        _vial(cv, 0.76, 0.90, 0.40)
    else:
        _radium_splash(cv)
    return fin(cv, 'gold', 'gold')


def _radium_pavilion(cv, cx, base, s, glowwin=False, stone='#e8e2d4'):
    W_ = 0.62 * s
    x0, x1 = cx - W_ / 2, cx + W_ / 2
    h = 0.38 * s
    ow = mw(0.010, 0.004)
    mans = poly([(x0 - 0.01 * s, base - h), (x0 + 0.04 * s, base - h - 0.10 * s), (x1 - 0.04 * s, base - h - 0.10 * s), (x1 + 0.01 * s, base - h)])
    shp(cv, mans, '#4c5666', bv=0.014 * s, gloss=0.35, sh=0.3, ol=0.7, ow=ow)
    for k in range(3):
        dx = x0 + W_ * (0.22 + 0.28 * k)
        dmr = union(rect(dx - 0.025 * s, base - h - 0.09 * s, dx + 0.025 * s, base - h - 0.02 * s), poly([(dx - 0.032 * s, base - h - 0.088 * s), (dx, base - h - 0.12 * s), (dx + 0.032 * s, base - h - 0.088 * s)]))
        shp(cv, dmr, stone, bv=0.006 * s, gloss=0.2, sh=0.2, ol=0.6, ow=ow)
        cv.over('#2a3446', rect(dx - 0.013 * s, base - h - 0.075 * s, dx + 0.013 * s, base - h - 0.03 * s))
    bm = rect(x0, base - h, x1, base)
    shp(cv, bm, stone, bv=0.012 * s, gloss=0.2, sh=0.45, ol=0.75, ow=ow)
    cv.over(darken(stone, 0.12), rects([(x0, base - h * 0.52, x1, base - h * 0.48), (x0, base - h, x1, base - h + 0.015 * s)]) * 0.8)
    n = 4
    for i in range(n):
        wx = x0 + W_ * (i + 0.5) / n
        ww = W_ * 0.11
        for j, (ya, yb) in enumerate(((base - h * 0.92, base - h * 0.58), (base - h * 0.42, base - h * 0.04))):
            lit = '#7af0d8' if (glowwin and i == 1 and j == 1) else None
            wm = window(cv, wx - ww / 2, ya, wx + ww / 2, yb, frame='#f4f0e6', glassc='#2a3446', lit=lit, fw=0.009 * s, ol=0.5)
            if lit:
                cv.glow(wm, '#5fe8d0', 0.03 * s, 0.6)
    return x0, x1


def _vial(cv, x, base, s):
    """A small stoppered glass vial with glowing radium salt solution."""
    w = s * 0.11
    vm = rrect(x - w, base - s * 0.70, x + w, base, w * 0.9)
    liq = vm * (YN > base - s * 0.45)
    cv.glow(liq, '#3ff0d0', s * 0.25, 0.9)
    cv.over(vgrad('#b8fff0', '#3ac8b0', base - s * 0.45, base), liq)
    cv.add('#e8fffa', liq * np.clip(1 - np.abs(XN - x) / w, 0, 1) * 0.5)
    glass(cv, vm, tint='#e8fff8', a=0.15, rim=0.8, ol=0.8, ow=mw(0.014, 0.005))
    stp = rrect(x - w * 0.85, base - s * 0.80, x + w * 0.85, base - s * 0.66, w * 0.2)
    shp(cv, stp, '#8a5a34', bv=w * 0.3, gloss=0.4, sh=0.2, ol=0.75)
    sheen(cv, [(x - w * 0.5, base - s * 0.60), (x - w * 0.5, base - s * 0.08)], w * 0.25, 0.7)


def _radium_splash(cv):
    K.sky(cv, 'day', horizon=0.68, clouds=0.3)
    # the young garden of lime trees at the left
    cv.over(vgrad('#8ab868', '#5a8a48', 0.66, 0.74), band(0.66, 0.74))
    for (x, s) in ((-0.20, 0.30), (-0.08, 0.26), (0.04, 0.28), (0.12, 0.24)):
        K.tree(cv, x, 0.72, s, kind='round', leaf='#6aa84a', trunk='#7a6a52')
    cv.shape(band(0.72, 0.745), '#c8c4b8', bevel=0.004, shadow=0, outline=0.4)
    cv.over(vgrad('#8a8a86', '#6a6a66', 0.745, 1.0), band(0.745, 1.1))
    cv.over('#5a5a56', lines([((XMIN, y), (XMAX, y)) for y in (0.80, 0.86, 0.93)] + [((x, 0.745), (x - 0.04, 1.0)) for x in np.arange(XMIN, XMAX, 0.07)], 0.002) * band(0.75, 1.1) * 0.35)
    _radium_pavilion(cv, 0.42, 0.72, 1.05, glowwin=True)
    if WIDE:
        shp(cv, rect(0.80, 0.36, 1.30, 0.72), '#d8d0c0', bv=0.006, gloss=0.1, sh=0.2, ol=0.5)
        for k in range(5):
            for j in range(3):
                cv.over('#4a5262', rect(0.84 + k * 0.09, 0.40 + j * 0.10, 0.87 + k * 0.09, 0.46 + j * 0.10) * 0.8)
    # the X-ray motorcar: a boxy van with a red cross, its rear doors open on the tube and the generator
    vx0, vx1, vy0, vy1 = 0.62, 1.08, 0.50, 0.85
    body_c = '#3a4a5a'
    cab = poly([(vx1 - 0.10, vy0 + 0.10), (vx1 + 0.02, vy0 + 0.10), (vx1 + 0.08, vy0 + 0.18), (vx1 + 0.08, vy1 - 0.04), (vx1 - 0.10, vy1 - 0.04)])
    shp(cv, cab, body_c, bv=0.01, gloss=0.4, sh=0.4, ol=0.7)
    cv.over('#a8c0d8', poly([(vx1 - 0.08, vy0 + 0.12), (vx1 + 0.01, vy0 + 0.12), (vx1 + 0.05, vy0 + 0.19), (vx1 - 0.08, vy0 + 0.19)]) * 0.9)
    shp(cv, rect(vx1 + 0.06, vy1 - 0.12, vx1 + 0.10, vy1 - 0.05), '#2a2a2e', bv=0.004, gloss=0.4, sh=0.2, ol=0.6)
    box = rect(vx0, vy0, vx1 - 0.08, vy1 - 0.04)
    shp(cv, box, body_c, bv=0.01, gloss=0.3, sh=0.45, ol=0.75)
    # inside the open back: the tube on its stand and the dynamo
    ins = rect(vx0 + 0.005, vy0 + 0.02, vx0 + 0.16, vy1 - 0.07)
    cv.over('#1a1c20', ins)
    cv.over('#5a4a3a', ins * band(vy1 - 0.12, vy1))
    shp(cv, rect(vx0 + 0.07, vy1 - 0.20, vx0 + 0.15, vy1 - 0.08), '#5a6a4a', bv=0.006, gloss=0.3, sh=0.2, ol=0.6)
    shp(cv, ell(vx0 + 0.11, vy1 - 0.21, 0.03, 0.022), '#7a7a72', bv=0.008, gloss=0.5, sh=0, ol=0.6)
    tb = union(ell(vx0 + 0.06, vy0 + 0.14, 0.035), line([(vx0 + 0.015, vy0 + 0.14), (vx0 + 0.105, vy0 + 0.14)], 0.016))
    cv.glow(ell(vx0 + 0.06, vy0 + 0.14, 0.03), '#6aff9a', 0.03, 0.6)
    glass(cv, tb, tint='#c8ffd8', a=0.35, rim=0.8, ol=0.6, ow=0.004, rw=0.004)
    cv.over('#5a4a32', line([(vx0 + 0.06, vy0 + 0.175), (vx0 + 0.06, vy1 - 0.12)], 0.006))
    # the red cross on a white panel
    shp(cv, rect(vx0 + 0.20, vy0 + 0.06, vx0 + 0.32, vy0 + 0.18), '#f4f2ea', bv=0.004, gloss=0.2, sh=0.1, ol=0.6)
    cv.over('#c41e24', union(rect(vx0 + 0.24, vy0 + 0.075, vx0 + 0.28, vy0 + 0.165), rect(vx0 + 0.215, vy0 + 0.10, vx0 + 0.305, vy0 + 0.14)))
    # the two open rear doors
    for (a, b) in ((vx0 - 0.10, vx0 - 0.005),):
        dr = poly([(vx0, vy0), (a, vy0 + 0.03), (a, vy1 - 0.02), (vx0, vy1 - 0.05)])
        shp(cv, dr, '#465868', bv=0.006, gloss=0.3, sh=0.35, ol=0.7)
    # spoked wheels
    for wx in (vx0 + 0.10, vx1 - 0.02):
        wm = ell(wx, vy1 - 0.01, 0.065)
        shp(cv, wm, '#1a1a1c', bv=0.012, gloss=0.3, sh=0.4, ol=0.7)
        cv.over('#8a7a5a', ring(wx, vy1 - 0.01, 0.042, 0.042, 0.006))
        cv.over('#8a7a5a', lines([((wx - 0.042 * math.cos(a), vy1 - 0.01 - 0.042 * math.sin(a)), (wx + 0.042 * math.cos(a), vy1 - 0.01 + 0.042 * math.sin(a))) for a in np.radians(np.arange(0, 180, 30))], 0.004))
        shp(cv, ell(wx, vy1 - 0.01, 0.012), '#c8b080', bv=0.004, gloss=0.6, sh=0, ol=0.5)
    # the small woman in a dark dress and her teenage daughter, loading a case into the car
    m, hand, _, _ = human(cv, 0.44, 0.96, 0.24, d=1, body_='#1e1e26', skin='#ecc8ac', hair='#8a8478', arm=(80, 100), arm2=(70, 95), stride=0.1)
    skirt = poly([(0.44 - 0.04, 0.96 - 0.24 * 0.45), (0.44 + 0.04, 0.96 - 0.24 * 0.45), (0.44 + 0.06, 0.955), (0.44 - 0.055, 0.955)])
    shp(cv, skirt, '#1e1e26', bv=0.006, gloss=0.2, sh=0.3, ol=0.55, ow=0.004)
    shp(cv, rrect(hand[0] - 0.005, hand[1] - 0.03, hand[0] + 0.06, hand[1] + 0.012, 0.005), '#6a4a2a', bv=0.006, gloss=0.4, sh=0.3, ol=0.6)
    m, hand, _, _ = human(cv, 0.555, 0.955, 0.27, d=1, body_='#5a6a8a', skin='#f0ccb0', hair='#3a2618', arm=(100, 130), arm2=(90, 120), stride=0.05)
    skirt = poly([(0.555 - 0.04, 0.955 - 0.27 * 0.45), (0.555 + 0.04, 0.955 - 0.27 * 0.45), (0.555 + 0.058, 0.95), (0.555 - 0.055, 0.95)])
    shp(cv, skirt, '#4a5a7a', bv=0.006, gloss=0.2, sh=0.3, ol=0.55, ow=0.004)
    tc_ = rrect(hand[0] - 0.01, hand[1] - 0.05, hand[0] + 0.03, hand[1] + 0.01, 0.004)
    shp(cv, tc_, '#2a2a2e', bv=0.004, gloss=0.4, sh=0.2, ol=0.6)


def hz_groote_schuur_hospital():
    cv = Canvas(70307)
    if ICON:
        K.sky(cv, 'day', horizon=0.62, clouds=0.25)
        _table_mountain(cv, 0.58, night=False)
        cv.over(vgrad('#6a9a50', '#3a6a34', 0.62, 1.0), band(0.62, 1.1))
        _gs_building(cv, 0.5, 0.80, 1.0, night=False)
        for x in (0.10, 0.30, 0.72, 0.90):
            K.tree(cv, x, 0.93, 0.16, kind='round', leaf='#3a7a3a')
    else:
        _gs_splash(cv)
    return fin(cv, 'gold', 'gold')


def _table_mountain(cv, base, night=False):
    col = '#5a6a62' if not night else '#141c28'
    pts = [(XMIN - 0.1, base), (XMIN, base - 0.12), (-0.05, base - 0.18), (0.06, base - 0.30), (0.16, base - 0.40), (0.24, base - 0.43),
           (0.82, base - 0.43), (0.88, base - 0.36), (0.96, base - 0.30), (1.10, base - 0.22), (XMAX + 0.1, base - 0.16), (XMAX + 0.1, base)]
    if night:
        # Devil's Peak: a pointed summit rising from the long shoulder
        pts = [(XMIN - 0.1, base), (XMIN, base - 0.10), (-0.10, base - 0.18), (0.02, base - 0.30), (0.14, base - 0.44), (0.22, base - 0.54),
               (0.28, base - 0.50), (0.40, base - 0.40), (0.56, base - 0.36), (0.80, base - 0.33), (1.00, base - 0.28), (XMAX + 0.1, base - 0.22), (XMAX + 0.1, base)]
    m = poly(pts)
    g = vgrad(lighten(col, 0.15), darken(col, 0.2), base - 0.45, base)
    cv.shape(m, g, bevel=0.02, gloss=0.1, shadow=0, outline=0.45, ow=mw(0.010, 0.004))
    n = noise(cv.rng, 18, 3)
    cv.mul(m * np.clip((n - 0.5) * 2, 0, 1), 0.20)
    KS.rock_face(cv, m, 35, a=0.45 if night else 0.85, ribs=1.25)
    if not night:
        cv.over('#f4f6f8', poly([(0.20, base - 0.43), (0.86, base - 0.43), (0.84, base - 0.40), (0.22, base - 0.40)], soft=3) * 0.7)
    cv.over(darken(col, 0.3), lines([((x, base - 0.42), (x + 0.01, base - 0.25)) for x in np.arange(0.26, 0.82, 0.035)], mw(0.006, 0.002)) * m * 0.35)


def _gs_building(cv, cx, base, s, night=False, litrow=1):
    """Long white hospital with red-tiled hipped roofs and a raised centre block."""
    W_ = 0.86 * s
    x0, x1 = cx - W_ / 2, cx + W_ / 2
    wall = '#f2f0ea' if not night else '#8a92a8'
    roof = '#b84a32' if not night else '#4a2a30'
    ow = mw(0.010, 0.004)
    h = 0.16 * s
    shp(cv, hip_roof(x0, x1, base - h, 0.06 * s, inset=0.04, over=0.012 * s), roof, bv=0.01 * s, gloss=0.3, sh=0.3, ol=0.7, ow=ow)
    shp(cv, hip_roof(cx - 0.14 * s, cx + 0.14 * s, base - h - 0.08 * s, 0.06 * s, inset=0.12, over=0.012 * s), roof, bv=0.01 * s, gloss=0.3, sh=0.3, ol=0.7, ow=ow)
    shp(cv, rect(cx - 0.14 * s, base - h - 0.08 * s, cx + 0.14 * s, base - h + 0.01), wall, bv=0.008 * s, gloss=0.2, sh=0.3, ol=0.7, ow=ow)
    bm = rect(x0, base - h, x1, base)
    shp(cv, bm, wall, bv=0.01 * s, gloss=0.2, sh=0.45, ol=0.75, ow=ow)
    rows = [base - h * 0.80, base - h * 0.42]
    if s > 1.2:
        rows = [base - h * 0.85, base - h * 0.55, base - h * 0.25]
    for r_i, y in enumerate(rows):
        for k in range(int(W_ / (0.05 * s))):
            x = x0 + 0.03 * s + k * 0.05 * s
            if x > x1 - 0.03 * s:
                break
            lit = night and r_i == litrow
            col = '#ffd88a' if lit else ('#3a4a5a' if not night else '#1a2030')
            cv.over(col, rect(x, y, x + 0.022 * s, y + 0.045 * s))
            if lit:
                cv.glow(rect(x, y, x + 0.022 * s, y + 0.045 * s), '#ffc060', 0.012 * s, 0.4)
    for r_i, y in enumerate([base - h - 0.06 * s]):
        for k in range(5):
            x = cx - 0.12 * s + k * 0.05 * s
            cv.over('#3a4a5a' if not night else '#1a2030', rect(x, y, x + 0.022 * s, y + 0.04 * s))
    return x0, x1


def _gs_splash(cv):
    cv.fill(vgrad('#050c26', '#2e4a86', 0.0, 0.60))
    cv.add('#ff9a60', np.clip(1 - np.abs(YN - 0.58) / 0.12, 0, 1) * np.clip((XN - 0.6) / 0.7, 0, 1) * 0.25)
    K.stars(cv, 30, region=lambda x, y: y < 0.3)
    _table_mountain(cv, 0.62, night=True)
    cv.over(vgrad('#1a2a24', '#0c1410', 0.60, 1.0), band(0.60, 1.1))
    # the long hospital under the mountain, one row of windows lit
    _gs_building(cv, 0.25, 0.70, 1.15, night=True, litrow=1)
    # the nearest wing: a big lit window on the operating theatre
    wx0, wx1, wy0, wy1 = 0.56, 1.30, 0.26, 0.98
    shp(cv, hip_roof(wx0, wx1, wy0, 0.07, inset=0.05, over=0.01), '#4a2a30', bv=0.01, gloss=0.3, sh=0.3, ol=0.7)
    shp(cv, rect(wx0, wy0, wx1, wy1), '#7a8298', bv=0.01, gloss=0.2, sh=0.4, ol=0.75)
    for (x0_, y0_) in ((1.15, 0.36), (1.22, 0.36), (1.15, 0.58), (1.22, 0.58)):
        cv.over('#1a2030', rect(x0_, y0_, x0_ + 0.045, y0_ + 0.12))
    cv.over('#ffd88a', rect(1.15, 0.58, 1.195, 0.70) * 0.7)
    cv.over('#5a6278', lines([((0.56, y), (1.30, y)) for y in (0.30, 0.84)], 0.006) * 0.6)
    a, b, ya, yb = 0.64, 1.10, 0.34, 0.78
    shp(cv, rect(a - 0.015, ya - 0.015, b + 0.015, yb + 0.015), '#9aa2b4', bv=0.006, gloss=0.2, sh=0.3, ol=0.6)
    pane = rect(a, ya, b, yb)
    cv.over(vgrad('#cfe8dc', '#8ab8a6', ya, yb), pane)
    cv.glow(pane, '#ffe8b0', 0.05, 0.5)
    # round lamps over the table
    for (lx, lr) in ((0.80, 0.07), (0.94, 0.055)):
        cv.add('#fffbe8', pane * poly([(lx - lr, ya + 0.09), (lx + lr, ya + 0.09), (lx + lr * 1.8, ya + 0.33), (lx - lr * 1.8, ya + 0.33)], soft=6) * 0.35)
        shp(cv, line([(lx, ya), (lx, ya + 0.05)], 0.008), '#b8c0c8', bv=0.002, gloss=0.4, sh=0, ol=0.5)
        shp(cv, ell(lx, ya + 0.075, lr, lr * 0.32), '#e8ecee', bv=0.01, gloss=0.5, sh=0.2, ol=0.6)
        cv.over('#fffef0', ell(lx, ya + 0.085, lr * 0.8, lr * 0.16))
    # the heart-lung machine at the left: a cabinet with roller pumps
    shp(cv, rect(0.66, 0.56, 0.74, 0.78), '#c8ccd2', bv=0.006, gloss=0.4, sh=0.3, ol=0.6)
    for yy in (0.60, 0.67):
        shp(cv, ell(0.70, yy, 0.026), '#9aa4ae', bv=0.008, gloss=0.6, sh=0, ol=0.6)
        cv.over('#c8202a', ring(0.70, yy, 0.018, 0.018, 0.004))
    shp(cv, line([(0.74, 0.62), (0.78, 0.60), (0.82, 0.63)], 0.006), '#c8202a', bv=0.002, gloss=0.5, sh=0, ol=0.4)
    # the operating table and the team in green gowns and masks bending over it
    green = '#3a8a6a'
    for (x, d_, lean, s) in ((0.80, 1, 0.55, 0.29), (0.885, -1, 0.15, 0.31), (0.96, -1, 0.50, 0.30), (1.05, -1, 0.35, 0.29)):
        m, hand, (hx, hy), hr = human(cv, x, 0.78, s, d=d_, body_=green, skin='#e8c0a0', hair=None, arm=(80, 110), arm2=(60, 100), lean=lean, legs=darken(green, 0.2), hat='cap', hatc='#5aa888')
        cv.over('#d8f0e4', ell(hx + d_ * hr * 0.35, hy + hr * 0.35, hr * 0.75, hr * 0.5) * 0.95)
    # the table in front of them: the patient under a green drape, the open chest lit by the lamps
    shp(cv, rect(0.86, 0.70, 0.90, 0.78), '#9aa4ae', bv=0.004, gloss=0.4, sh=0.2, ol=0.6)
    drape = poly([(0.76, 0.655), (1.02, 0.655), (1.03, 0.73), (0.75, 0.73)])
    shp(cv, drape, '#2e7a5c', bv=0.008, gloss=0.25, sh=0.35, ol=0.65)
    cv.over('#1e5a44', lines([((0.80, 0.665), (0.79, 0.725)), ((0.98, 0.665), (0.99, 0.725))], 0.004) * drape * 0.7)
    shp(cv, ell(0.775, 0.648, 0.022, 0.016), '#e8c8b0', bv=0.006, gloss=0.3, sh=0.1, ol=0.5)
    cv.over('#a02a2a', ell(0.87, 0.66, 0.025, 0.008) * 0.9)
    cv.add('#fff4d0', ell(0.87, 0.655, 0.05, 0.015, soft=4) * 0.5)
    cv.over('#7a8298', rect(a - 0.015, yb + 0.02, b + 0.015, 0.90))
    shp(cv, rect(a - 0.03, yb, b + 0.03, yb + 0.028), '#a8b0c0', bv=0.006, gloss=0.3, sh=0.35, ol=0.65)
    cv.over('#d8dce4', lines([((a + (b - a) * k / 4, ya), (a + (b - a) * k / 4, yb)) for k in range(1, 4)] + [((a, (ya + yb) / 2 - 0.08), (b, (ya + yb) / 2 - 0.08))], 0.005) * pane * 0.8)
    # palms and dark garden trees in front
    for (x, s) in ((-0.20, 0.36), (0.02, 0.30), (0.40, 0.34)):
        K.tree(cv, x, 0.98, s, kind='round', leaf='#14281e', trunk='#1a1a18')


# ============================================================== the later buildings
def hz_radiology_clinic():
    cv = Canvas(70208)
    cv.fill(rgrad(0.5, 0.35, 0.85, '#3a4a5a', '#121a24'))
    # the light falling from the tube onto the plate
    cv.add('#9fd8ff', poly([(0.42, 0.42), (0.58, 0.42), (0.82, 0.78), (0.30, 0.82)], soft=10) * 0.18)
    # the photographic plate in its dark frame, showing a hand
    pl = poly([(0.24, 0.72), (0.80, 0.70), (0.88, 0.88), (0.18, 0.90)])
    shp(cv, pl, '#2a2018', bv=0.012, gloss=0.3, sh=0.45, ol=0.75)
    inner = poly([(0.28, 0.735), (0.77, 0.717), (0.83, 0.865), (0.23, 0.882)])
    cv.over('#0c1a2e', inner)
    hm = union(ellp(0.52, 0.81, 0.07, 0.035), lines([((0.50, 0.80), (x, 0.745)) for x in (0.45, 0.50, 0.55, 0.60)], 0.016), line([(0.47, 0.82), (0.40, 0.79)], 0.016), rect(0.49, 0.82, 0.56, 0.87))
    cv.over('#eaf4ff', hm * inner * 0.9)
    # the wooden stand with its clamp
    wood = '#7a4a24'
    shp(cv, rrect(0.06, 0.62, 0.30, 0.66, 0.01), wood, bv=0.01, gloss=0.3, sh=0.45, ol=0.75)
    shp(cv, rect(0.15, 0.24, 0.19, 0.64), wood, bv=0.012, gloss=0.35, sh=0.4, ol=0.75)
    shp(cv, rect(0.13, 0.30, 0.30, 0.34), darken(wood, 0.1), bv=0.008, gloss=0.3, sh=0.3, ol=0.75)
    # the X-ray tube: a glass globe with cathode and anode arms, glowing apple-green on one side
    gx, gy, gr = 0.54, 0.32, 0.17
    arms = union(rrect(0.26, gy - 0.032, gx, gy + 0.032, 0.03), rrect(gx, gy - 0.028, 0.88, gy + 0.028, 0.028))
    tube = union(ell(gx, gy, gr), arms)
    cv.glow(ell(gx + 0.04, gy, gr), '#6aff8a', 0.06, 0.6)
    cv.over('#8aff9a', ell(gx, gy, gr) * np.clip((XN - (gx - 0.04)) / 0.14, 0, 1) * 0.55)
    glass(cv, tube, tint='#d8ffe0', a=0.25, rim=0.8, ol=0.85, ow=0.014)
    shp(cv, union(ell(gx - 0.08, gy, 0.018, 0.04), line([(0.30, gy), (gx - 0.08, gy)], 0.012)), '#9aa4ae', bv=0.008, gloss=0.6, sh=0, ol=0.6)
    shp(cv, union(rot(rect(gx - 0.005, gy - 0.05, gx + 0.03, gy + 0.05), 35, gx, gy), line([(gx + 0.02, gy), (0.84, gy)], 0.012)), '#b8a070', bv=0.008, gloss=0.6, sh=0, ol=0.6)
    sheen(cv, arcpts(gx, gy, gr * 0.78, gr * 0.78, 200, 250, 10), 0.02, 0.8)
    for xe in (0.27, 0.87):
        shp(cv, rrect(xe - 0.02, gy - 0.038, xe + 0.02, gy + 0.038, 0.01), '#c8a040', bv=0.01, gloss=0.7, sh=0.2, ol=0.7)
    return fin(cv, 'steel')


def hz_transplant_center():
    cv = Canvas(70209)
    cv.fill(vgrad('#e8eef2', '#c8d2da', 0.0, 0.84))
    cv.shape(band(0.84, 1.2), '#8a96a2', bevel=0.01, shadow=0, outline=0.4)
    # the hospital doorway: sliding glass doors under a steel-blue canopy
    shp(cv, rect(0.46, 0.20, 0.92, 0.845), '#d8e0e6', bv=0.01, gloss=0.2, sh=0.35, ol=0.6)
    gd = rect(0.50, 0.30, 0.88, 0.845)
    cv.over(vgrad('#6a8aa8', '#2a4a6a', 0.30, 0.845), gd)
    cv.add('#ffffff', poly([(0.52, 0.32), (0.60, 0.32), (0.53, 0.60)]) * 0.25)
    cv.add('#ffffff', poly([(0.71, 0.32), (0.79, 0.32), (0.72, 0.60)]) * 0.2)
    shp(cv, lines([((0.69, 0.30), (0.69, 0.845)), ((0.50, 0.30), (0.88, 0.30))], 0.014), '#a8b4c0', bv=0.004, gloss=0.5, sh=0, ol=0.6)
    shp(cv, rect(0.40, 0.16, 0.96, 0.22), '#4a6a8a', bv=0.012, gloss=0.4, sh=0.45, ol=0.7)
    shp(cv, rrect(0.62, 0.225, 0.76, 0.28, 0.01), '#f4f6f8', bv=0.006, gloss=0.3, sh=0.2, ol=0.6)
    cv.over('#c41e28', union(rect(0.68, 0.232, 0.70, 0.273), rect(0.665, 0.243, 0.715, 0.262)))
    # the insulated organ box with its blue lid and a red heart on the side
    bx0, bx1, by0, by1 = 0.10, 0.56, 0.50, 0.88
    shp(cv, rrect(bx0, by0, bx1, by1, 0.03), '#f6f8fa', bv=0.04, gloss=0.4, sh=0.5, ol=0.8)
    shp(cv, rrect(bx0 - 0.015, by0 - 0.06, bx1 + 0.015, by0 + 0.02, 0.025), '#3a6aa8', bv=0.025, gloss=0.5, sh=0.3, ol=0.8)
    shp(cv, union(rect(0.27, by0 - 0.12, 0.29, by0 - 0.05), rect(0.37, by0 - 0.12, 0.39, by0 - 0.05), rrect(0.26, by0 - 0.13, 0.40, by0 - 0.10, 0.012)), '#2a3a4a', bv=0.006, gloss=0.4, sh=0.3, ol=0.7)
    hx, hy, hs = 0.33, 0.69, 0.11
    heart = union(ell(hx - hs * 0.45, hy - hs * 0.25, hs * 0.55), ell(hx + hs * 0.45, hy - hs * 0.25, hs * 0.55),
                  poly([(hx - hs * 0.98, hy - hs * 0.12), (hx + hs * 0.98, hy - hs * 0.12), (hx, hy + hs * 0.95)]))
    shp(cv, heart, '#d0202c', bv=0.025, gloss=0.6, sh=0.15, ol=0.6)
    cv.over('#b8c4ce', rect(bx0 + 0.02, by1 - 0.06, bx1 - 0.02, by1 - 0.05) * 0.8)
    return fin(cv, 'steel')


def hz_diagnostic_imaging_center():
    cv = Canvas(70210)
    cv.fill(vgrad('#dfeaf2', '#b8cad8', 0.0, 0.80))
    cv.over(vgrad('#c8d2da', '#a8b4c0', 0.80, 1.0), band(0.80, 1.1))
    cv.over('#e8f0f6', lines([((0.5 + k * 0.1, 0.80), (0.5 + k * 0.3, 1.05)) for k in range(-6, 7)], 0.004) * band(0.80, 1.1) * 0.5)
    # the gantry: a thick white ring seen at an angle
    gx, gy = 0.64, 0.46
    back = ell(gx + 0.06, gy, 0.23, 0.33)
    front = ell(gx, gy, 0.23, 0.33)
    gant = union(back, front, rect(gx, gy - 0.33, gx + 0.06, gy + 0.33))
    shp(cv, union(gant, rect(gx - 0.17, gy + 0.20, gx + 0.23, 0.84)), '#e8ecf0', bv=0.05, gloss=0.5, sh=0.5, ol=0.8)
    cv.shape(front, rgrad(gx - 0.06, gy - 0.1, 0.4, '#ffffff', '#c8d2dc'), bevel=0.05, gloss=0.5, shadow=0, outline=0.6)
    bore = ell(gx + 0.01, gy - 0.01, 0.105, 0.15)
    cv.over(rgrad(gx + 0.04, gy, 0.15, '#3a4a5a', '#7a8a9a'), bore)
    cv.add('#8fd0ff', ring(gx + 0.01, gy - 0.01, 0.105, 0.15, 0.010) * 0.7)
    cv.add('#7fc8ff', arc(gx, gy, 0.185, 0.27, 150, 210, 0.010) * 0.6)
    # the patient table sliding into the bore
    ped = poly([(0.16, 0.68), (0.36, 0.63), (0.38, 0.84), (0.18, 0.88)])
    shp(cv, ped, '#c8d0d8', bv=0.02, gloss=0.4, sh=0.45, ol=0.75)
    shp(cv, poly([(0.12, 0.86), (0.40, 0.80), (0.44, 0.84), (0.16, 0.91)]), '#aab4be', bv=0.01, gloss=0.3, sh=0.3, ol=0.7)
    clip_ = 1 - np.clip(front - bore, 0, 1)
    tside = poly([(0.06, 0.655), (0.70, 0.49), (0.70, 0.525), (0.07, 0.695)]) * clip_
    shp(cv, tside, '#8a96a4', bv=0.006, gloss=0.3, sh=0.35, ol=0.75)
    ttop = poly([(0.05, 0.635), (0.66, 0.475), (0.72, 0.49), (0.08, 0.66)]) * clip_
    shp(cv, ttop, '#f6f8fa', bv=0.012, gloss=0.5, sh=0, ol=0.75)
    cv.over('#8ac4ec', poly([(0.09, 0.638), (0.62, 0.50), (0.66, 0.508), (0.12, 0.652)]) * ttop * 0.6)
    return fin(cv, 'steel')


def hz_brain_mapping_center():
    cv = Canvas(70211)
    cv.fill(vgrad('#2a2a40', '#141420', 0.0, 0.80))
    # the screen behind: a dark monitor with a web of traced cyan lines
    sx0, sy0, sx1, sy1 = 0.50, 0.12, 0.90, 0.52
    shp(cv, rrect(sx0, sy0, sx1, sy1, 0.015), '#1a1c22', bv=0.012, gloss=0.4, sh=0.4, ol=0.75)
    scr = rect(sx0 + 0.02, sy0 + 0.02, sx1 - 0.02, sy1 - 0.02)
    cv.over('#06121c', scr)
    rng = np.random.default_rng(7)
    pts = [(sx0 + 0.04 + 0.32 * rng.random(), sy0 + 0.04 + 0.32 * rng.random()) for _ in range(22)]
    segs = [(p, q) for i, p in enumerate(pts) for q in pts[i + 1:] if math.hypot(p[0] - q[0], p[1] - q[1]) < 0.11]
    lm = lines(segs, 0.008) * scr
    cv.glow(lm, '#2ae8ff', 0.012, 0.6)
    cv.add('#7ff4ff', lm * 0.9)
    shp(cv, rect(0.68, 0.52, 0.72, 0.60), '#2a2c34', bv=0.006, gloss=0.3, sh=0.3, ol=0.6)
    # the bench
    cv.shape(band(0.80, 1.2), '#5a5e6a', bevel=0.012, gloss=0.2, shadow=0, outline=0.5)
    # the microscope: heavy base, curved arm, stage with the stained slice, objective, angled eyepieces
    st = '#d8dee6'
    dk = '#3a3e48'
    shp(cv, rrect(0.08, 0.76, 0.56, 0.84, 0.02), dk, bv=0.02, gloss=0.4, sh=0.5, ol=0.8)
    armm = spoly([(0.12, 0.78), (0.10, 0.50), (0.16, 0.26), (0.26, 0.20), (0.30, 0.26), (0.22, 0.36), (0.22, 0.62), (0.26, 0.78)], n=6)
    shp(cv, armm, st, bv=0.04, gloss=0.5, sh=0.45, ol=0.8)
    shp(cv, rrect(0.16, 0.56, 0.58, 0.60, 0.008), dk, bv=0.01, gloss=0.4, sh=0.4, ol=0.8)
    slide = rect(0.28, 0.535, 0.54, 0.56)
    shp(cv, slide, '#e8f4fa', bv=0.004, gloss=0.8, sh=0.2, ol=0.6)
    shp(cv, ellp(0.41, 0.547, 0.06, 0.011), '#9a3ac8', bv=0.004, gloss=0.4, sh=0, ol=0.4)
    cv.glow(ell(0.41, 0.545, 0.06, 0.02), '#ffffff', 0.02, 0.5)
    head = union(rrect(0.20, 0.26, 0.48, 0.34, 0.02), poly([(0.36, 0.34), (0.46, 0.34), (0.44, 0.44), (0.38, 0.44)]))
    shp(cv, head, st, bv=0.025, gloss=0.5, sh=0.4, ol=0.8)
    shp(cv, rrect(0.385, 0.44, 0.435, 0.51, 0.008), '#b8c0ca', bv=0.012, gloss=0.6, sh=0.3, ol=0.8)
    cv.over('#c8a040', rect(0.385, 0.47, 0.435, 0.48) * 0.8)
    eye = union(line([(0.24, 0.27), (0.14, 0.13)], 0.045), line([(0.29, 0.26), (0.21, 0.12)], 0.040))
    shp(cv, eye, dk, bv=0.012, gloss=0.5, sh=0.3, ol=0.8)
    shp(cv, ell(0.20, 0.33, 0.032), '#8a929e', bv=0.012, gloss=0.6, sh=0.2, ol=0.75)
    return fin(cv, 'steel')


def hz_nanotherapy_clinic():
    cv = Canvas(70212)
    field(cv, '#f4fcfd', '#9cd4dc', cx=0.45, cy=0.40, r=0.85, tex=0.06)
    # the stand and its hook
    st = '#9aa6b2'
    shp(cv, union(rect(0.70, 0.10, 0.725, 0.96), rect(0.40, 0.10, 0.725, 0.125)), st, bv=0.008, gloss=0.6, sh=0.35, ol=0.7)
    shp(cv, sline([(0.50, 0.125), (0.50, 0.16), (0.53, 0.17)], 0.012), st, bv=0.004, gloss=0.6, sh=0.2, ol=0.6)
    # the bag of shimmering silver fluid
    bag = spoly([(0.32, 0.20), (0.50, 0.17), (0.68, 0.20), (0.69, 0.48), (0.60, 0.58), (0.40, 0.58), (0.31, 0.48)], n=7)
    liq = bag * (YN > 0.25)
    n = noise(cv.rng, 18, 3)
    silver = np.clip(C('#b8c4d0') * (0.75 + 0.55 * n[..., None]), 0, 1)
    cv.over(silver, liq)
    sp = cv.rng
    for _ in range(26):
        x, y = 0.34 + 0.32 * sp.random(), 0.27 + 0.29 * sp.random()
        if bag[int(y * (U - 1)), int(X0 + x * (U - 1))] > 0.9:
            r_ = 0.008 + 0.01 * sp.random()
            cv.add('#ffffff', ell(x, y, r_) * 0.9)
            cv.add('#9ff4ff', blur(ell(x, y, r_), 0.01) * 0.6)
    glass(cv, bag, tint='#f0f8fc', a=0.25, rim=0.9, ol=0.85, ow=0.014)
    cv.add('#ffffff', blur(line([(0.36, 0.24), (0.355, 0.46)], 0.02), 0.006) * 0.7)
    shp(cv, rect(0.44, 0.205, 0.56, 0.225), '#e8eef2', bv=0.004, gloss=0.3, sh=0, ol=0.6)
    # the drip chamber and the fine tube
    shp(cv, rrect(0.475, 0.58, 0.525, 0.68, 0.015), '#e8f6fa', bv=0.012, gloss=0.6, sh=0.3, ol=0.75)
    cv.over('#b8c4d0', rect(0.48, 0.645, 0.52, 0.675))
    glowdot(cv, 0.50, 0.625, 0.008, '#ffffff', g=2.0)
    tube_pts = cr([(0.50, 0.68), (0.50, 0.78), (0.42, 0.86), (0.28, 0.84), (0.20, 0.76), (0.14, 0.82), (0.10, 0.92)], 6)
    tm = line(tube_pts, 0.016)
    glass(cv, tm, tint='#e0f0f6', a=0.4, rim=0.6, ol=0.75, ow=0.010, rw=0.004)
    for t in (0.15, 0.4, 0.62, 0.85):
        p = tube_pts[int(t * (len(tube_pts) - 1))]
        cv.add('#ffffff', ell(p[0], p[1], 0.007) * 0.95)
        cv.add('#9ff4ff', blur(ell(p[0], p[1], 0.007), 0.008) * 0.6)
    return fin(cv, 'steel')


def hz_radiation_repair_ward():
    cv = Canvas(70213)
    # the curved white module seen from inside: a vaulted shell with ribs and a round window of stars
    cv.fill(rgrad(0.5, 0.45, 0.8, '#f2f4f8', '#9aa2b4'))
    for k in range(1, 6):
        rx = 0.10 + k * 0.09
        cv.mul(arc(0.5, 0.92, rx * 1.5, rx * 1.6, 180, 360, 0.010) * 0.0 + ring(0.5, 0.95, rx * 1.4, rx * 1.55, 0.008), 0.12)
    wx, wy, wr = 0.50, 0.33, 0.21
    shp(cv, ell(wx, wy, wr + 0.035), '#e2e6ee', bv=0.03, gloss=0.5, sh=0.35, ol=0.75)
    win = ell(wx, wy, wr)
    cv.over('#02040c', win)
    sub_ = cv.img.copy()
    K.stars(cv, 120, region=lambda x, y: (x - wx) ** 2 + (y - wy) ** 2 < (wr * 0.95) ** 2)
    cv.img = sub_ * (1 - win[..., None]) + cv.img * win[..., None]
    cv.add('#4a6ab8', win * blur(ell(wx + 0.18, wy + 0.22, 0.20), 0.05) * 0.6)
    cv.add('#ffffff', arc(wx, wy, wr * 0.85, wr * 0.85, 200, 250, 0.012) * 0.35)
    cv.over(vgrad('#b8c0cc', '#8a92a2', 0.74, 1.0), band(0.76, 1.2))
    # the resting bed and the figure under a dome of golden shielding light
    shp(cv, rrect(0.14, 0.66, 0.86, 0.76, 0.04), '#f4f6f8', bv=0.03, gloss=0.4, sh=0.45, ol=0.75)
    shp(cv, rrect(0.22, 0.76, 0.78, 0.82, 0.02), '#a8b0bc', bv=0.01, gloss=0.4, sh=0.3, ol=0.7)
    shp(cv, ell(0.25, 0.625, 0.045, 0.04), '#e8c0a0', bv=0.02, gloss=0.3, sh=0.2, ol=0.65)
    cv.shape(ell(0.24, 0.61, 0.045, 0.028) * (YN < 0.615), '#4a3020', bevel=0.01, shadow=0, outline=0.4)
    bdy = spoly([(0.30, 0.63), (0.50, 0.615), (0.70, 0.62), (0.80, 0.64), (0.80, 0.67), (0.30, 0.67)], n=6)
    shp(cv, bdy, '#d8e6f2', bv=0.03, gloss=0.4, sh=0.25, ol=0.7)
    dome = ell(0.50, 0.68, 0.40, 0.25) * (YN < 0.68)
    cv.add('#ffcc40', dome * 0.18)
    cv.add('#ffe080', edge(dome, 0.02) * 0.9)
    cv.glow(edge(dome, 0.01), '#ffc030', 0.03, 0.8)
    hexes = np.clip(1 - np.abs(np.sin((XN - 0.5) * 40) * np.sin((YN - 0.68) * 40)) * 3, 0, 1)
    cv.add('#ffd860', dome * hexes * 0.12)
    return fin(cv, 'violet')


# ============================================================== registry
ICONS = {
    'hz_tech_surgery': hz_tech_surgery,
    'hz_tech_infirmaries': hz_tech_infirmaries,
    'hz_tech_vaccination': hz_tech_vaccination,
    'hz_tech_germ_theory': hz_tech_germ_theory,
    'hz_tech_anesthesia': hz_tech_anesthesia,
    'hz_tech_xrays': hz_tech_xrays,
    'hz_tech_organ_transplantation': hz_tech_organ_transplantation,
    'hz_tech_medical_imaging': hz_tech_medical_imaging,
    'hz_tech_connectomics': hz_tech_connectomics,
    'hz_tech_nanomedicine': hz_tech_nanomedicine,
    'hz_iatreion': hz_iatreion,
    'hz_edwin_smith_papyrus': hz_edwin_smith_papyrus,
    'hz_infirmary': hz_infirmary,
    'hz_lazar_house': hz_lazar_house,
    'hz_mansuri_bimaristan': hz_mansuri_bimaristan,
    'hz_vaccination_station': hz_vaccination_station,
    'hz_board_of_health': hz_board_of_health,
    'hz_isolation_hospital': hz_isolation_hospital,
    'hz_pasteur_institute': hz_pasteur_institute,
    'hz_operating_theatre': hz_operating_theatre,
    'hz_ether_dome': hz_ether_dome,
    'hz_royal_college_of_surgeons': hz_royal_college_of_surgeons,
    'hz_radiology_clinic': hz_radiology_clinic,
    'hz_radium_institute': hz_radium_institute,
    'hz_transplant_center': hz_transplant_center,
    'hz_groote_schuur_hospital': hz_groote_schuur_hospital,
    'hz_diagnostic_imaging_center': hz_diagnostic_imaging_center,
    'hz_brain_mapping_center': hz_brain_mapping_center,
    'hz_nanotherapy_clinic': hz_nanotherapy_clinic,
    'hz_radiation_repair_ward': hz_radiation_repair_ward,
}

SPLASH_IDS = ['hz_edwin_smith_papyrus', 'hz_mansuri_bimaristan', 'hz_pasteur_institute', 'hz_ether_dome',
              'hz_royal_college_of_surgeons', 'hz_radium_institute', 'hz_groote_schuur_hospital']

if __name__ == '__main__':
    from sheet import run
    run('icons_r7_tm', os.environ.get('SHEET', 'r7_tm'), procs=int(os.environ.get('PROCS', '6')))
