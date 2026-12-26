"""Round 7 "Tapestry" - batch TI: 41 civic buttons (fin(cv, 'copper')), one bold symbol per civic.

Categories: Economy, Welfare, Currency, Workforce, Education, Language, Immigration, Agriculture, Garbage and the new
Foreign Policy. Sister batch: icons_r7_tv.py (same finish and house style, different motifs)."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from paint import *
import kit as K
import kit_extra as X


# ------------------------------------------------------------------ helpers
def lines(segs, w, soft=0.6):
    m = Z()
    for s in segs:
        m = union(m, line(list(s), w, soft))
    return m


def rmask(cx, cy, r):
    d = np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2)
    return np.clip(1 - d / r, 0, 1)


def ellr(cx, cy, rx, ry, ang=0.0):
    m = ell(cx, cy, rx, ry)
    return rot(m, ang, cx, cy) if ang else m


def tex(cv, m, scale=10, amt=0.18):
    n = noise(cv.rng, scale, 3)
    cv.mul(m * np.clip(n - 0.35, 0, 1), amt)


def lathe(cx, prof, soft=0.6):
    """Symmetric outline from a profile [(y, half_width), ...] top to bottom."""
    pts = [(cx - w, y) for y, w in prof] + [(cx + w, y) for y, w in reversed(prof)]
    return poly(pts, soft)


def cyl(col, cx, rx, lo=0.55, hi=1.22):
    """Cylinder shading: bright a little left of centre, dark at the sides."""
    t = (XN - (cx - 0.3 * rx)) / (1.3 * rx)
    s = lo + (hi - lo) * np.clip(1 - t * t, 0, 1)
    return np.clip(C(col) * s[..., None], 0, 1).astype(np.float32)


def layer(cv, clip, fn):
    """Run fn() (which draws on cv) but keep its result only inside clip: for over/under interlocks."""
    saved = cv.img.copy()
    fn()
    cv.img = saved * (1 - clip[..., None]) + cv.img * clip[..., None]


def scribble_rows(cv, m, x0, x1, y0, y1, step, w, col, alpha=0.85, wig=0.004, seg=(0.04, 0.12)):
    out = Z()
    y = y0
    while y <= y1:
        x = x0 + cv.rng.random() * 0.02
        while x < x1:
            L = seg[0] + (seg[1] - seg[0]) * cv.rng.random()
            xe = min(x1, x + L)
            n = max(3, int((xe - x) / 0.012))
            pts = [(x + (xe - x) * i / n, y + wig * math.sin(i * 2.1 + cv.rng.random())) for i in range(n + 1)]
            out = union(out, line(pts, w, 0.5))
            x = xe + 0.015 + 0.015 * cv.rng.random()
        y += step
    cv.over(col, out * m * alpha)


def speckle(cv, m, n, cols, r=(0.006, 0.012)):
    """Grains / specks scattered inside mask m."""
    H_, W_ = m.shape
    for _ in range(n):
        for _t in range(20):
            x, y = randx(cv.rng), cv.rng.random()
            px, py = int(round(x * (U - 1) + X0)), int(round(y * (U - 1)))
            if 0 <= px < W_ and 0 <= py < H_ and m[py, px] > 0.5:
                break
        else:
            continue
        rr = r[0] + (r[1] - r[0]) * cv.rng.random()
        c = cols[int(cv.rng.integers(len(cols)))]
        cv.over(c, ellr(x, y, rr * 1.5, rr, float(cv.rng.random() * 180)) * m * 0.9)


def crown_mask(cx, base, w, h, n=3):
    """Small open crown: band plus n points with balls."""
    band_ = rrect(cx - w / 2, base - h * 0.32, cx + w / 2, base, h * 0.08)
    pts = [(cx - w / 2, base - h * 0.30)]
    for i in range(n):
        xa = cx - w / 2 + w * (i + 0.5) / n
        pts += [(xa - w * 0.18 / n * 2.2, base - h * 0.62), (xa, base - h * 0.95), (xa + w * 0.18 / n * 2.2, base - h * 0.62)]
        if i < n - 1:
            pts.append((cx - w / 2 + w * (i + 1) / n, base - h * 0.45))
    pts += [(cx + w / 2, base - h * 0.30)]
    balls = union(*[ell(cx - w / 2 + w * (i + 0.5) / n, base - h * 0.97, h * 0.09) for i in range(n)])
    return union(band_, poly(pts)), balls


GOLD = vgrad('#fff0a0', '#b8801c', 0.0, 1.0)


# ------------------------------------------------------------------ ECONOMY
def hz_civic_palace_economy():
    cv = Canvas(7201)
    K.interior(cv, '#260404', '#7a1812', 0.5, 0.40)
    # lug handles behind the body
    for s in (-1, 1):
        cv.shape(ellr(0.5 + s * 0.235, 0.36, 0.045, 0.03, -s * 20), '#b85a30', bevel=0.012, gloss=0.3, shadow=0.4, outline=0.6)
    prof = [(0.17, 0.085), (0.21, 0.095), (0.27, 0.15), (0.34, 0.205), (0.44, 0.225), (0.54, 0.215), (0.64, 0.18),
            (0.74, 0.135), (0.82, 0.105), (0.86, 0.10)]
    body = lathe(0.5, prof)
    cv.shape(body, cyl('#cc6a3a', 0.5, 0.225), bevel=0.04, gloss=0.35, shadow=0.55, outline=0.7, grad=0)
    tex(cv, body, 12, 0.15)
    # raised rope bands
    hatch = np.clip(np.sin((XN + YN) * 2 * math.pi / 0.03) * 2.0, 0, 1)
    for y in (0.32, 0.46, 0.60):
        bm = inter(body, rect(0.0, y - 0.02, 1.0, y + 0.02))
        cv.shape(bm, cyl('#b45a30', 0.5, 0.225), bevel=0.012, gloss=0.4, shadow=0.25, outline=0.45, ow=0.008, grad=0)
        cv.mul(bm * hatch, 0.35)
    # small painted spirals between the bands
    for x in (0.40, 0.5, 0.60):
        cv.over('#4a1a0a', ring(x, 0.53, 0.022, 0.018, 0.008) * 0.6)
    # rim and mouth
    cv.shape(rrect(0.37, 0.12, 0.63, 0.18, 0.025), cyl('#d27a48', 0.5, 0.13), bevel=0.016, gloss=0.4, shadow=0.3, outline=0.65, grad=0)
    cv.shape(ell(0.5, 0.13, 0.105, 0.022), '#3a1208', bevel=0, shadow=0, outline=0)
    # heap of pale grain at the foot
    heap = union(inter(ell(0.5, 0.93, 0.40, 0.15), band(-1, 0.93)), ell(0.24, 0.89, 0.09, 0.04), ell(0.77, 0.90, 0.08, 0.035))
    cv.shape(heap, vgrad('#fff4d0', '#d8c088', 0.78, 0.93), bevel=0.04, gloss=0.2, shadow=0.5, outline=0.55, grad=0)
    speckle(cv, heap, 70, ['#c8aa6a', '#fffbe8', '#b8965a'], (0.006, 0.01))
    return fin(cv, 'copper')


def ear_mask(p0, ang, L, wid=0.026):
    """An ear of wheat: kernels in pairs along a direction (screen angle ang, degrees, 0 = +x, 90 = up)."""
    a = math.radians(ang)
    ux, uy = math.cos(a), -math.sin(a)
    nx, ny = -uy, ux
    m = Z()
    for i in range(6):
        t = 0.12 + i * 0.16
        bx, by = p0[0] + ux * L * t, p0[1] + uy * L * t
        for s in (-1, 1):
            m = union(m, ellr(bx + nx * s * wid * 0.55, by + ny * s * wid * 0.55, wid * 0.95, wid * 0.55, ang + s * 22))
    m = union(m, ellr(p0[0] + ux * L * 1.02, p0[1] + uy * L * 1.02, wid * 0.8, wid * 0.45, ang))
    return m


def hz_civic_cooperatives():
    cv = Canvas(7202)
    K.interior(cv, '#041a0a', '#1c5a2c', 0.5, 0.40)
    wx, wy = 0.5, 0.60
    STALK = '#d8a838'
    # lower stalks, cut ends at the bottom
    low = Z()
    ends = Z()
    for i in range(9):
        xb = 0.30 + i * 0.05
        low = union(low, line([(wx + (xb - 0.5) * 0.25, wy), (xb, 0.885)], 0.022))
        ends = union(ends, ell(xb, 0.885, 0.013, 0.009))
    cv.shape(low, STALK, bevel=0.008, gloss=0.4, shadow=0.5, outline=0.55, ow=0.008)
    cv.shape(ends, '#f6dc8a', bevel=0.004, shadow=0, outline=0.5, ow=0.006)
    # upper stalks fanning out, ears at the tips
    angs = [148, 132, 118, 105, 92, 80, 67, 54, 38]
    up = Z()
    tips = []
    for k, a in enumerate(angs):
        r = math.radians(a)
        L = 0.30 if 60 < a < 125 else 0.26
        x0 = wx + (k - 4) * 0.012
        tx, ty = x0 + L * math.cos(r), wy - L * math.sin(r)
        up = union(up, line([(x0, wy), (tx, ty)], 0.018))
        tips.append((tx, ty, a))
    cv.shape(up, STALK, bevel=0.007, gloss=0.4, shadow=0.4, outline=0.55, ow=0.008)
    order = [0, 8, 1, 7, 2, 6, 3, 5, 4]
    for k in order:
        tx, ty, a = tips[k]
        r = math.radians(a)
        L = 0.15
        aw = Z()
        for s in (-1, 1):
            aw = union(aw, line([(tx + math.cos(r) * L * 0.6, ty - math.sin(r) * L * 0.6),
                                 (tx + math.cos(r + s * 0.35) * L * 1.35, ty - math.sin(r + s * 0.35) * L * 1.35)], 0.005))
        cv.over('#f0d070', aw * 0.75)
        cv.shape(ear_mask((tx, ty), a, L), vgrad('#ffe48a', '#d09828', 0.08, 0.5), bevel=0.012, gloss=0.6, shadow=0.35, outline=0.6,
                 ow=0.008, grad=0)
    # red band and knot round the waist
    cv.shape(rrect(0.385, wy - 0.035, 0.615, wy + 0.035, 0.015), '#c8202a', bevel=0.014, gloss=0.5, shadow=0.4, outline=0.65)
    cv.shape(lines([[(0.53, wy + 0.01), (0.57, wy + 0.12)], [(0.55, wy + 0.01), (0.64, wy + 0.10)]], 0.03), '#b01822', bevel=0.01,
             gloss=0.4, shadow=0.35, outline=0.6)
    cv.shape(ell(0.545, wy, 0.035, 0.03), '#d42a32', bevel=0.012, gloss=0.6, shadow=0.3, outline=0.65)
    return fin(cv, 'copper')


def hz_civic_platform_economy():
    cv = Canvas(7203)
    K.interior(cv, '#030a22', '#12306a', 0.5, 0.50)
    cx, cy, R = 0.5, 0.5, 0.315
    pts = [(cx + R * math.cos(math.radians(22.5 + 45 * i)), cy + R * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]
    sp = lines([[(cx, cy), p] for p in pts], 0.022)
    cv.glow(sp, '#20c8c0', 0.02, 0.45)
    cv.shape(sp, '#8aeee6', bevel=0.008, gloss=0.5, shadow=0.4, outline=0.55, ow=0.008)
    for (x, y) in pts:
        cv.shape(ell(x, y, 0.058), '#1fb0a8', bevel=0.022, gloss=0.7, shadow=0.45, outline=0.65)
        cv.shape(ell(x - 0.008, y - 0.008, 0.024), '#c8fbf6', bevel=0.008, gloss=0.6, shadow=0, outline=0)
    cv.glow(ell(cx, cy, 0.12), '#ffffff', 0.07, 0.6)
    cv.shape(ell(cx, cy, 0.125), rgrad(0.47, 0.47, 0.15, '#ffffff', '#cfe8f0'), bevel=0.04, gloss=0.8, shadow=0.5, outline=0.7, grad=0)
    cv.shape(ring(cx, cy, 0.075, 0.075, 0.018), '#28b8b0', bevel=0.006, shadow=0, outline=0.3)
    return fin(cv, 'copper')


# ------------------------------------------------------------------ WELFARE
def hz_civic_grain_dole():
    cv = Canvas(7204)
    K.interior(cv, '#1c030c', '#5c1230', 0.5, 0.42)
    BZ = '#c0843a'
    cx = 0.5
    # three small feet
    for x in (0.28, 0.5, 0.72):
        cv.shape(poly([(x - 0.045, 0.80), (x + 0.045, 0.80), (x + 0.035, 0.88), (x - 0.035, 0.88)]), cyl(BZ, x, 0.05), bevel=0.012,
                 gloss=0.5, shadow=0.5, outline=0.65, grad=0)
    # heaped grain behind the rim
    heap = union(inter(ell(cx, 0.47, 0.25, 0.20), band(-1, 0.47)), ell(cx, 0.47, 0.25, 0.04))
    cv.shape(heap, vgrad('#ffe27a', '#d89a24', 0.27, 0.48), bevel=0.04, gloss=0.3, shadow=0.4, outline=0.6, grad=0)
    speckle(cv, heap, 60, ['#fff2b0', '#b8801c', '#f8d060'], (0.006, 0.011))
    # squat bucket, slightly narrower at the top
    body = poly([(0.25, 0.46), (0.75, 0.46), (0.80, 0.80), (0.20, 0.80)])
    body = union(body, ell(cx, 0.80, 0.30, 0.05))
    cv.shape(body, cyl(BZ, cx, 0.30), bevel=0.03, gloss=0.6, shadow=0.55, outline=0.7, grad=0)
    for y, w in ((0.56, 0.025), (0.70, 0.025)):
        hw0 = 0.25 + (0.05 * (y - 0.46) / 0.34)
        b = inter(body, rect(0.0, y - w / 2, 1.0, y + w / 2))
        cv.shape(b, cyl('#d8984a', cx, 0.30), bevel=0.008, gloss=0.7, shadow=0.2, outline=0.5, ow=0.007, grad=0)
    cv.shape(sub(ell(cx, 0.46, 0.265, 0.05), ell(cx, 0.46, 0.235, 0.035)), cyl('#e0a858', cx, 0.27), bevel=0.01, gloss=0.7, shadow=0.2,
             outline=0.6, grad=0)
    # iron cross-bar over the mouth with its centre boss
    cv.shape(rrect(0.20, 0.405, 0.80, 0.435, 0.012), '#5a4a40', bevel=0.01, gloss=0.6, shadow=0.45, outline=0.65)
    for x in (0.215, 0.785):
        cv.shape(ell(x, 0.42, 0.025), '#6a5a4e', bevel=0.008, gloss=0.6, shadow=0.2, outline=0.6)
    cv.shape(rect(0.488, 0.30, 0.512, 0.42), '#5a4a40', bevel=0.006, gloss=0.6, shadow=0.35, outline=0.6)
    cv.shape(ell(0.5, 0.295, 0.025), '#6a5a4e', bevel=0.008, gloss=0.7, shadow=0.2, outline=0.6)
    return fin(cv, 'copper')


def padlock(cv, x, y, s=1.0):
    cv.shape(arc(x, y, 0.035 * s, 0.045 * s, 180, 360, 0.018 * s), '#9aa0a8', bevel=0.006, gloss=0.8, shadow=0.35, outline=0.6, ow=0.007)
    cv.shape(rrect(x - 0.055 * s, y, x + 0.055 * s, y + 0.10 * s, 0.015), '#4a4c54', bevel=0.016, gloss=0.6, shadow=0.45, outline=0.7)
    kh = union(ell(x, y + 0.035 * s, 0.012 * s), poly([(x - 0.007 * s, y + 0.04 * s), (x + 0.007 * s, y + 0.04 * s), (x + 0.012 * s, y + 0.07 * s),
                                                      (x - 0.012 * s, y + 0.07 * s)]))
    cv.shape(kh, '#08080a', bevel=0, shadow=0, outline=0)


def hz_civic_poor_laws():
    cv = Canvas(7205)
    K.interior(cv, '#1a2636', '#5c7690', 0.5, 0.38)
    WD = '#7e4c24'
    top = poly([(0.15, 0.40), (0.85, 0.40), (0.79, 0.25), (0.21, 0.25)])
    cv.shape(top, '#946034', bevel=0.012, gloss=0.3, shadow=0.4, outline=0.6)
    cv.mul(lines([[(0.21 + 0.0, 0.29), (0.79, 0.29)], [(0.19, 0.34), (0.81, 0.34)]], 0.004) * top, 0.3)
    # coin slot in an iron plate
    cv.shape(poly([(0.38, 0.35), (0.62, 0.35), (0.60, 0.29), (0.40, 0.29)]), '#3a3c42', bevel=0.006, gloss=0.6, shadow=0.15, outline=0.6)
    cv.shape(rect(0.44, 0.313, 0.56, 0.327), '#050506', bevel=0, shadow=0, outline=0)
    cv.shape(ell(0.5, 0.22, 0.03, 0.03), '#f0c040', bevel=0.01, gloss=0.8, shadow=0.25, outline=0.6)
    front = rect(0.15, 0.40, 0.85, 0.85)
    cv.shape(front, WD, bevel=0.016, gloss=0.25, shadow=0.55, outline=0.7)
    grain = np.clip(np.sin(YN * 260 + noise(cv.rng, 10, 2) * 8) * 0.5 + 0.5, 0, 1)
    cv.mul(front * grain, 0.18)
    cv.mul(lines([[(0.15, 0.55), (0.85, 0.55)], [(0.15, 0.70), (0.85, 0.70)]], 0.005), 0.4)
    # lid lip and iron bands
    IR = '#34363c'
    cv.shape(rect(0.135, 0.38, 0.865, 0.43), '#8a5a2e', bevel=0.01, gloss=0.3, shadow=0.35, outline=0.65)
    bands = union(rect(0.15, 0.40, 0.20, 0.85), rect(0.80, 0.40, 0.85, 0.85), rect(0.15, 0.80, 0.85, 0.85), rect(0.135, 0.38, 0.865, 0.405))
    cv.shape(bands, IR, bevel=0.01, gloss=0.5, shadow=0.2, outline=0.6)
    rv = Z()
    for y in (0.47, 0.57, 0.67, 0.77):
        rv = union(rv, ell(0.175, y, 0.009), ell(0.825, y, 0.009))
    for x in (0.25, 0.35, 0.45, 0.55, 0.65, 0.75):
        rv = union(rv, ell(x, 0.825, 0.008))
    cv.shape(rv, '#8a8e96', bevel=0.004, gloss=0.8, shadow=0, outline=0.4, ow=0.004)
    # three hasps and padlocks
    for x in (0.31, 0.5, 0.69):
        cv.shape(rect(x - 0.022, 0.40, x + 0.022, 0.52), IR, bevel=0.006, gloss=0.5, shadow=0.3, outline=0.6)
        padlock(cv, x, 0.545, 1.0)
    return fin(cv, 'copper')


def link_ring(cv, x, y, rx, ry, w, col):
    cv.shape(ring(x, y, rx, ry, w), col, bevel=0.02, gloss=0.85, shadow=0.45, outline=0.7, grad=0)


def hz_civic_friendly_societies():
    cv = Canvas(7206)
    K.interior(cv, '#030820', '#182a62', 0.5, 0.48)
    xs, y, rx, ry, w = (0.25, 0.5, 0.75), 0.5, 0.165, 0.125, 0.058
    G = vgrad('#fff4a8', '#b0761a', y - ry, y + ry)
    for x in xs:
        link_ring(cv, x, y, rx, ry, w, G)
    # interlock: the left link passes over the middle one above, the middle one over the right link above
    layer(cv, rect(0.31, 0.33, 0.44, 0.49), lambda: link_ring(cv, xs[0], y, rx, ry, w, G))
    layer(cv, rect(0.56, 0.33, 0.69, 0.49), lambda: link_ring(cv, xs[1], y, rx, ry, w, G))
    for x in xs:
        cv.add('#ffffff', arc(x, y, rx, ry, 200, 250, 0.01) * 0.5)
    return fin(cv, 'copper')


def hz_civic_basic_income():
    cv = Canvas(7207)
    K.interior(cv, '#042a28', '#178078', 0.5, 0.36)
    SK, SD = '#e6a676', '#c8865a'
    # side view: forearm from the lower left, palm up, fingers together reaching right, thumb along the top
    cv.shape(line([(-0.06, 1.00), (0.26, 0.80)], 0.17), SD, bevel=0.04, gloss=0.2, shadow=0.45)
    palm = ellr(0.40, 0.745, 0.17, 0.08, 4)
    cv.shape(palm, rgrad(0.40, 0.70, 0.22, '#f6c8a0', '#d08c5e'), bevel=0.04, gloss=0.25, shadow=0.45, outline=0.6, grad=0)
    for (a, b, w) in (((0.50, 0.700), (0.76, 0.665), 0.046), ((0.50, 0.725), (0.80, 0.695), 0.05), ((0.50, 0.752), (0.81, 0.728), 0.05),
                      ((0.48, 0.780), (0.77, 0.765), 0.046)):
        cv.shape(line([a, (b[0] - 0.04, b[1] + 0.006), b], w), SK, bevel=0.02, gloss=0.25, shadow=0.3, outline=0.55)
    cv.shape(line([(0.30, 0.71), (0.40, 0.655), (0.50, 0.645)], 0.052), SD, bevel=0.02, gloss=0.25, shadow=0.3, outline=0.6)
    cv.shape(ell(0.51, 0.645, 0.026, 0.022), '#f2c4a4', bevel=0.008, shadow=0, outline=0.5, ow=0.006)
    cv.over('#a8643c', arc(0.40, 0.70, 0.11, 0.04, 20, 160, 0.007) * palm * 0.5)
    # warm light from the coin onto the hand
    cv.add('#ffd860', union(palm, rect(0.45, 0.62, 0.85, 0.80)) * rmask(0.5, 0.62, 0.35) * 0.3)
    # the coin
    cx, cy, r = 0.5, 0.29, 0.15
    cv.glow(ell(cx, cy, r), '#ffd040', 0.08, 0.8)
    cv.shape(ell(cx, cy, r), rgrad(0.46, 0.25, 0.2, '#fff2a0', '#c88a1c'), bevel=0.04, gloss=0.85, shadow=0.0, outline=0.65, grad=0)
    cv.shape(ring(cx, cy, r - 0.03, r - 0.03, 0.012), '#b07a18', bevel=0.006, depth=-1, shadow=0, outline=0)
    dots = union(*[ell(cx + (r - 0.055) * math.cos(a), cy + (r - 0.055) * math.sin(a), 0.008) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)])
    cv.over('#b07a18', dots * 0.8)
    cv.shape(star(cx, cy, 0.045, 5, 0.45), '#ffe070', bevel=0.01, gloss=0.8, shadow=0.2, outline=0.5, ow=0.006)
    for (x, y, s) in ((0.70, 0.17, 0.03), (0.30, 0.20, 0.022)):
        cv.add('#ffffff', union(line([(x - s, y), (x + s, y)], 0.006), line([(x, y - s), (x, y + s)], 0.006)) * 0.8)
    return fin(cv, 'copper')


# ------------------------------------------------------------------ CURRENCY
def hz_civic_commodity_money():
    cv = Canvas(7208)
    K.interior(cv, '#160a04', '#4e2e16', 0.5, 0.45)
    A, cx, cy = 18, 0.5, 0.5
    R_ = lambda m: rot(m, A, cx, cy)
    shell = R_(ell(cx, cy, 0.25, 0.38))
    cv.shape(shell, rgrad(0.40, 0.36, 0.5, '#fffaf0', '#c49a68'), bevel=0.07, depth=1.2, gloss=0.9, shadow=0.6, outline=0.75, grad=0)
    n = noise(cv.rng, 14, 3)
    spots = np.clip((n - 0.55) * 4, 0, 1) * R_(sub(ell(cx, cy, 0.24, 0.37), ell(cx, cy, 0.15, 0.36)))
    cv.over('#a87a4a', spots * 0.45)
    # the long toothed opening: lips, teeth, slit
    path = [(cx + 0.012 * math.sin(t * 3.0), cy + t) for t in np.linspace(-0.33, 0.33, 14)]
    lips = R_(line(path, 0.105))
    cv.shape(lips, rgrad(0.45, 0.45, 0.4, '#fffcf2', '#e0c8a0'), bevel=0.035, gloss=0.85, shadow=0.15, outline=0.35, grad=0)
    teeth = Z()
    for i, t in enumerate(np.linspace(-0.28, 0.28, 13)):
        y = cy + t
        xo = cx + 0.012 * math.sin(t / 0.33 * 0.33 * 3.0 + 0.0)
        for s in (-1, 1):
            teeth = union(teeth, line([(xo + s * 0.016, y + s * 0.006), (xo + s * 0.042, y)], 0.012))
    cv.over('#5a3618', R_(teeth) * lips * 0.85)
    slit = R_(line(path, 0.034))
    cv.shape(slit, '#1e0e06', bevel=0.012, depth=-1, gloss=0, shadow=0, outline=0.4)
    cv.add('#ffffff', R_(arc(cx, cy, 0.20, 0.32, 200, 250, 0.02)) * 0.6)
    return fin(cv, 'copper')


def hz_civic_letters_of_credit():
    cv = Canvas(7209)
    K.interior(cv, '#041c0c', '#1e5a34', 0.5, 0.42)
    A = 7
    R_ = lambda m: rot(m, A, 0.5, 0.5)
    body = R_(rect(0.12, 0.25, 0.88, 0.77))
    cv.shape(body, '#e6d6ae', bevel=0.012, gloss=0.15, shadow=0.55, outline=0.6)
    tex(cv, body, 9, 0.12)
    # side folds meeting under the flap
    cv.mul(R_(union(poly([(0.12, 0.77), (0.50, 0.50), (0.12, 0.25)]), poly([(0.88, 0.77), (0.50, 0.50), (0.88, 0.25)]))) * body, 0.10)
    cv.over('#a08a5a', R_(lines([[(0.12, 0.77), (0.45, 0.54)], [(0.88, 0.77), (0.55, 0.54)]], 0.006)) * 0.7)
    flap = R_(poly([(0.12, 0.25), (0.88, 0.25), (0.50, 0.62)]))
    cv.shape(flap, vgrad('#fbf2d8', '#e2cfa0', 0.2, 0.62), bevel=0.012, gloss=0.2, shadow=0.35, outline=0.55, grad=0)
    inner = R_(poly([(0.24, 0.29), (0.76, 0.29), (0.50, 0.53)]))
    scribble_rows(cv, inner, 0.18, 0.84, 0.31, 0.47, 0.045, 0.011, '#3a2a40', 0.85, 0.004, (0.05, 0.13))
    # wax seal on the flap's point
    sx, sy = 0.47, 0.62
    blob = union(ell(sx, sy, 0.085), *[ell(sx + 0.075 * math.cos(a), sy + 0.075 * math.sin(a), 0.03) for a in np.linspace(0.3, 6.5, 7)])
    cv.shape(blob, '#c41e22', bevel=0.03, gloss=0.7, shadow=0.5, outline=0.65)
    cv.shape(ring(sx, sy, 0.05, 0.05, 0.012), '#8a0e12', bevel=0.006, depth=-1, shadow=0, outline=0)
    cv.shape(star(sx, sy, 0.03, 6, 0.5), '#8a0e12', bevel=0.006, depth=-1, shadow=0, outline=0)
    return fin(cv, 'copper')


def hz_civic_managed_currency():
    cv = Canvas(7210)
    K.interior(cv, '#020718', '#14285c', 0.5, 0.40)
    ST = '#e8e2d2'
    cv.shape(rect(0.20, 0.36, 0.80, 0.71), '#24263a', bevel=0, shadow=0.4, outline=0.5)
    cv.add('#ffcf70', rect(0.43, 0.48, 0.57, 0.71) * 0.55)
    for (x0, y0, x1, y1) in ((0.10, 0.83, 0.90, 0.89), (0.14, 0.77, 0.86, 0.83), (0.18, 0.71, 0.82, 0.77)):
        cv.shape(rect(x0, y0, x1, y1), ST, bevel=0.01, gloss=0.3, shadow=0.4, outline=0.6)
    for x in (0.265, 0.42, 0.58, 0.735):
        cv.shape(rect(x - 0.036, 0.40, x + 0.036, 0.69), cyl(ST, x, 0.036), bevel=0.008, gloss=0.4, shadow=0.45, outline=0.6, grad=0)
        cv.mul(lines([[(x + dx, 0.41), (x + dx, 0.68)] for dx in (-0.018, 0.0, 0.018)], 0.004), 0.25)
        cv.shape(rect(x - 0.05, 0.37, x + 0.05, 0.40), ST, bevel=0.006, gloss=0.3, shadow=0.2, outline=0.6)
        cv.shape(rect(x - 0.046, 0.685, x + 0.046, 0.71), ST, bevel=0.006, gloss=0.3, shadow=0.2, outline=0.6)
    cv.shape(rect(0.16, 0.305, 0.84, 0.37), ST, bevel=0.01, gloss=0.3, shadow=0.45, outline=0.6)
    cv.mul(lines([[(0.16, 0.335), (0.84, 0.335)]], 0.005), 0.3)
    ped = poly([(0.13, 0.31), (0.87, 0.31), (0.5, 0.13)])
    cv.shape(ped, ST, bevel=0.014, gloss=0.3, shadow=0.45, outline=0.65)
    cv.shape(poly([(0.22, 0.29), (0.78, 0.29), (0.5, 0.16)]), '#c8c0aa', bevel=0.006, depth=-1, shadow=0, outline=0.3)
    cv.shape(ell(0.5, 0.245, 0.04), '#f0c040', bevel=0.012, gloss=0.8, shadow=0.2, outline=0.6)
    cv.shape(ring(0.5, 0.245, 0.024, 0.024, 0.006), '#b07a18', bevel=0, shadow=0, outline=0)
    return fin(cv, 'copper')


def cube(cv, cx, cy, s, d, col):
    front = rect(cx - s, cy - s, cx + s, cy + s)
    top = poly([(cx - s, cy - s), (cx + s, cy - s), (cx + s + d, cy - s - d), (cx - s + d, cy - s - d)])
    side = poly([(cx + s, cy - s), (cx + s + d, cy - s - d), (cx + s + d, cy + s - d), (cx + s, cy + s)])
    cv.mul(blur(shift(union(front, top, side), 0.02, 0.03), 0.025), 0.5)
    cv.shape(top, lighten(col, 0.35), bevel=0.008, gloss=0.4, shadow=0, outline=0.6)
    cv.shape(side, darken(col, 0.35), bevel=0.008, gloss=0.2, shadow=0, outline=0.6)
    cv.shape(front, col, bevel=0.016, gloss=0.6, shadow=0, outline=0.6)
    cv.shape(sub(rect(cx - s * 0.6, cy - s * 0.6, cx + s * 0.6, cy + s * 0.6), rect(cx - s * 0.4, cy - s * 0.4, cx + s * 0.4, cy + s * 0.4)),
             darken(col, 0.25), bevel=0.004, depth=-1, shadow=0, outline=0)


def hz_civic_cryptocurrency():
    cv = Canvas(7211)
    cv.fill(rgrad(0.5, 0.48, 0.8, '#3a3a40', '#121214'))
    tex(cv, band(-1, 2), 8, 0.15)
    C3 = [(0.25, 0.74), (0.495, 0.505), (0.74, 0.27)]
    s, d = 0.085, 0.045
    cv.glow(union(*[rect(x - s, y - s, x + s, y + s) for x, y in C3]), '#ff8a10', 0.06, 0.45)
    for (x, y) in C3:
        cube(cv, x, y, s, d, '#f28a14')
    LK = '#d6dce4'
    for i in range(2):
        (x0, y0), (x1, y1) = C3[i], C3[i + 1]
        mx, my = (x0 + x1) / 2 + 0.01, (y0 + y1) / 2 - 0.01
        lk = rot(ring(mx, my, 0.085, 0.036, 0.026), 45, mx, my)
        cv.shape(lk, LK, bevel=0.01, gloss=0.85, shadow=0.45, outline=0.7)
    return fin(cv, 'copper')


# ------------------------------------------------------------------ WORKFORCE
def hz_civic_corvee():
    cv = Canvas(7212)
    K.interior(cv, '#6a4010', '#d8a43c', 0.5, 0.40)
    LE = '#6a3a1a'
    # head strap (tumpline): thin cords from the basket's sides to a broad forehead band
    cv.shape(union(line([(0.19, 0.60), (0.13, 0.44), (0.17, 0.27), (0.30, 0.16), (0.38, 0.14)], 0.022),
                   line([(0.81, 0.60), (0.87, 0.44), (0.83, 0.27), (0.70, 0.16), (0.62, 0.14)], 0.022)), LE, bevel=0.008, gloss=0.35,
             shadow=0.45, outline=0.65)
    band_ = poly([(0.33, 0.115), (0.50, 0.095), (0.67, 0.115), (0.67, 0.185), (0.50, 0.165), (0.33, 0.185)])
    cv.shape(band_, '#8a5228', bevel=0.016, gloss=0.35, shadow=0.4, outline=0.65)
    cv.mul(lines([[(0.35, 0.15), (0.65, 0.15)]], 0.005) * band_, 0.4)
    # bricks in a staggered pile
    BR = ['#8a4424', '#9a5030', '#7a3a1e', '#a45a34']
    k = 0
    for (y0, xs) in ((0.43, (0.22, 0.34, 0.46, 0.58, 0.70)), (0.35, (0.28, 0.40, 0.52, 0.64)), (0.27, (0.34, 0.46, 0.58))):
        for x in xs:
            b = rect(x - 0.002, y0, x + 0.115, y0 + 0.075)
            cv.shape(b, BR[k % 4], bevel=0.012, gloss=0.25, shadow=0.35, outline=0.65)
            tex(cv, b, 18, 0.3)
            k += 1
    # wicker basket
    bk = union(poly([(0.17, 0.50), (0.83, 0.50), (0.74, 0.86), (0.26, 0.86)]), ell(0.5, 0.86, 0.24, 0.04))
    cv.shape(bk, '#d8b878', bevel=0.03, gloss=0.25, shadow=0.55, outline=0.7)
    weave = np.sin((YN - 0.5) * 2 * math.pi / 0.05) * np.sin(XN * 2 * math.pi / 0.06)
    cv.mul(bk * np.clip(weave, 0, 1), 0.3)
    cv.add('#fff0c0', bk * np.clip(-weave, 0, 1) * 0.12)
    cv.mul(lines([[(0.5 + dx, 0.51), (0.5 + dx * 0.72, 0.88)] for dx in (-0.24, -0.16, -0.08, 0.0, 0.08, 0.16, 0.24)], 0.006) * bk, 0.35)
    cv.shape(rrect(0.15, 0.48, 0.85, 0.535, 0.02), '#c8a060', bevel=0.012, gloss=0.3, shadow=0.3, outline=0.65)
    cv.mul(np.clip(np.sin((XN - YN) * 2 * math.pi / 0.03) * 2, 0, 1) * rrect(0.15, 0.48, 0.85, 0.535, 0.02), 0.3)
    return fin(cv, 'copper')


def hz_civic_eight_hour_day():
    cv = Canvas(7213)
    K.interior(cv, '#b8a684', '#fcf6e6', 0.5, 0.42)
    cx, cy, r = 0.5, 0.54, 0.31
    # crown and ring on top, as on a clock case
    cv.shape(ring(cx, 0.155, 0.04, 0.035, 0.018), '#2a2a2e', bevel=0.006, gloss=0.6, shadow=0.35, outline=0.6)
    cv.shape(rrect(cx - 0.03, 0.18, cx + 0.03, 0.22, 0.008), '#2a2a2e', bevel=0.006, gloss=0.6, shadow=0.35, outline=0.6)
    cv.shape(ell(cx, cy, r + 0.05), '#1c1c20', bevel=0.03, gloss=0.6, shadow=0.55, outline=0.7)
    for a0, a1, c in ((270, 390, '#d22a2a'), (30, 150, '#2a5ad2'), (150, 270, '#f0b828')):
        cv.shape(pie(cx, cy, r, a0, a1), c, bevel=0.025, gloss=0.4, shadow=0, outline=0.25, grad=0.1)
    cv.over('#fbf6ea', lines([[(cx, cy), (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))] for a in (270, 30, 150)],
                             0.012))
    tk = Z()
    for i in range(12):
        a = math.radians(i * 30)
        tk = union(tk, line([(cx + (r - 0.045) * math.cos(a), cy + (r - 0.045) * math.sin(a)), (cx + (r - 0.01) * math.cos(a), cy + (r - 0.01) * math.sin(a))],
                            0.012))
    cv.over('#fbf6ea', tk * 0.9)
    hands = union(line([(cx, cy), (cx + 0.2 * math.cos(math.radians(270)), cy + 0.2 * math.sin(math.radians(270)))], 0.03),
                  line([(cx, cy), (cx + 0.25 * math.cos(math.radians(30)), cy + 0.25 * math.sin(math.radians(30)))], 0.022))
    cv.shape(hands, '#141416', bevel=0.006, gloss=0.4, shadow=0.4, outline=0.4)
    cv.shape(ell(cx, cy, 0.03), '#141416', bevel=0.01, gloss=0.7, shadow=0.3, outline=0.5)
    cv.add('#ffffff', arc(cx, cy, r - 0.03, r - 0.03, 200, 245, 0.02) * 0.35)
    return fin(cv, 'copper')


def hz_civic_remote_work():
    cv = Canvas(7214)
    K.interior(cv, '#0c121a', '#30404e', 0.5, 0.45)
    out = [(0.17, 0.87), (0.17, 0.47), (0.5, 0.17), (0.83, 0.47), (0.83, 0.87), (0.17, 0.87)]
    hs = union(line(out, 0.045), line([(0.66, 0.31), (0.66, 0.20), (0.74, 0.20), (0.74, 0.38)], 0.04))
    cv.glow(hs, '#a8d8ff', 0.02, 0.3)
    cv.shape(hs, '#f4f8fc', bevel=0.012, gloss=0.5, shadow=0.45, outline=0.6)
    # the glowing screen
    scr = rrect(0.27, 0.52, 0.73, 0.79, 0.015)
    cv.glow(scr, '#7ac8ff', 0.06, 0.8)
    cv.shape(rrect(0.25, 0.50, 0.75, 0.81, 0.02), '#1a1e26', bevel=0.012, gloss=0.5, shadow=0.4, outline=0.6)
    cv.shape(scr, vgrad('#e8f6ff', '#7ab8f0', 0.52, 0.79), bevel=0.008, gloss=0.3, shadow=0, outline=0.3, grad=0)
    # a face on a video call
    cv.shape(union(ell(0.5, 0.62, 0.042), inter(ell(0.5, 0.77, 0.09, 0.07), band(0.70, 0.79))), '#3a6aa8', bevel=0.008, shadow=0, outline=0,
             gloss=0.2)
    cv.shape(rect(0.47, 0.81, 0.53, 0.845), '#1a1e26', bevel=0.004, shadow=0.2, outline=0.5)
    return fin(cv, 'copper')


# ------------------------------------------------------------------ EDUCATION
def hz_civic_tablet_houses():
    cv = Canvas(7215)
    K.interior(cv, '#120804', '#4a2a14', 0.5, 0.45)
    A, cx, cy = 8, 0.48, 0.48
    R_ = lambda m: rot(m, A, cx, cy)
    tab = R_(rrect(0.20, 0.12, 0.76, 0.84, 0.11))
    cv.shape(tab, rgrad(0.38, 0.32, 0.6, '#ecca90', '#a47640'), bevel=0.09, depth=1.3, gloss=0.3, shadow=0.6, outline=0.7, grad=0)
    tex(cv, tab, 16, 0.18)
    rule = Z()
    wd = Z()
    y = 0.19
    while y < 0.78:
        rule = union(rule, line([(0.25, y + 0.042), (0.71, y + 0.042)], 0.005))
        x = 0.26 + 0.02 * cv.rng.random()
        while x < 0.69:
            if cv.rng.random() < 0.6:
                wd = union(wd, poly([(x, y), (x + 0.03, y + 0.018), (x, y + 0.034)]), line([(x + 0.02, y + 0.017), (x + 0.055, y + 0.017)], 0.008))
                x += 0.065
            else:
                wd = union(wd, poly([(x - 0.012, y + 0.002), (x + 0.012, y + 0.002), (x, y + 0.02)]), line([(x, y + 0.012), (x, y + 0.038)], 0.008))
                x += 0.035
        y += 0.075
    rule, wd = R_(rule) * tab, R_(wd) * tab
    cv.mul(rule, 0.3)
    cv.add('#fff0d0', shift(wd, 0.004, 0.005) * 0.25)
    cv.mul(wd, 0.6)
    # cut reed stylus across the lower right corner
    p0, p1 = (0.56, 0.92), (0.92, 0.60)
    cv.shape(line([p0, p1], 0.045), hgrad('#d8c870', '#9a8a3a', 0.56, 0.92), bevel=0.014, gloss=0.5, shadow=0.5, outline=0.65, grad=0)
    for t in (0.35, 0.72):
        x, y = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
        cv.shape(rot(rect(x - 0.006, y - 0.026, x + 0.006, y + 0.026), -48, x, y), '#8a7a30', bevel=0.004, shadow=0, outline=0.4)
    cv.shape(poly([(0.555, 0.90), (0.52, 0.955), (0.585, 0.935)]), '#f0e4a8', bevel=0.004, shadow=0, outline=0.5)
    return fin(cv, 'copper')


def hz_civic_liberal_arts():
    cv = Canvas(7216)
    K.interior(cv, '#1c0410', '#601430', 0.5, 0.40)
    G = '#e8b840'
    # curved arms (horns)
    for s in (-1, 1):
        pts = [(0.5 + s * 0.10, 0.68), (0.5 + s * 0.19, 0.56), (0.5 + s * 0.22, 0.42), (0.5 + s * 0.18, 0.30), (0.5 + s * 0.20, 0.19),
               (0.5 + s * 0.26, 0.14)]
        cv.shape(line(pts, 0.048), hgrad('#fff0a0', '#a8761c', 0.25, 0.75), bevel=0.016, gloss=0.8, shadow=0.5, outline=0.7, grad=0)
    # yoke
    cv.shape(rrect(0.26, 0.205, 0.74, 0.245, 0.012), G, bevel=0.012, gloss=0.8, shadow=0.45, outline=0.7)
    for x in (0.25, 0.75):
        cv.shape(ell(x, 0.225, 0.028), '#f6d060', bevel=0.01, gloss=0.8, shadow=0.3, outline=0.65)
    # tortoise-shell sound box
    box = ell(0.5, 0.74, 0.20, 0.135)
    cv.shape(box, rgrad(0.45, 0.70, 0.25, '#f6eacc', '#b8a070'), bevel=0.05, gloss=0.6, shadow=0.55, outline=0.7, grad=0)
    for (x, y) in ((0.5, 0.70), (0.41, 0.745), (0.59, 0.745), (0.5, 0.80), (0.37, 0.69), (0.63, 0.69)):
        cv.over('#8a6a3a', ring(x, y, 0.04, 0.03, 0.007) * box * 0.7)
    # bridge, strings and tailpiece
    cv.shape(rrect(0.40, 0.655, 0.60, 0.675, 0.006), G, bevel=0.006, gloss=0.7, shadow=0.3, outline=0.6)
    st = lines([[(0.415 + i * 0.0283, 0.665), (0.38 + i * 0.04, 0.225)] for i in range(7)], 0.007)
    cv.shape(st, '#fff8e4', bevel=0, gloss=0, shadow=0.3, outline=0.3, ow=0.004)
    cv.shape(rrect(0.44, 0.83, 0.56, 0.86, 0.008), G, bevel=0.006, gloss=0.7, shadow=0.3, outline=0.6)
    cv.over('#fff8e4', lines([[(0.415 + i * 0.0283, 0.675), (0.45 + i * 0.0167, 0.835)] for i in range(7)], 0.005) * 0.7)
    return fin(cv, 'copper')


def hz_civic_academic_freedom():
    cv = Canvas(7217)
    K.interior(cv, '#021c1a', '#0e5a54', 0.5, 0.30)
    cv.add('#ffb040', rmask(0.5, 0.26, 0.55) ** 2 * 0.5)
    BZ = '#c08038'
    cv.shape(poly([(0.445, 0.47), (0.555, 0.47), (0.52, 0.91), (0.48, 0.91)]), hgrad('#f0c070', '#7a4a1c', 0.445, 0.555), bevel=0.014,
             gloss=0.6, shadow=0.5, outline=0.7, grad=0)
    for y, w in ((0.60, 0.044), (0.74, 0.036)):
        cv.shape(rrect(0.5 - w, y - 0.012, 0.5 + w, y + 0.012, 0.008), '#a86a2a', bevel=0.006, gloss=0.6, shadow=0.2, outline=0.6)
    cup = poly([(0.37, 0.40), (0.63, 0.40), (0.58, 0.48), (0.42, 0.48)])
    cv.shape(cup, cyl(BZ, 0.5, 0.13), bevel=0.016, gloss=0.6, shadow=0.45, outline=0.7, grad=0)
    cv.shape(rrect(0.355, 0.385, 0.645, 0.415, 0.01), '#d89a48', bevel=0.008, gloss=0.7, shadow=0.2, outline=0.6)
    K.flame(cv, 0.5, 0.40, 0.31)
    return fin(cv, 'copper')


def hz_civic_open_learning():
    cv = Canvas(7218)
    K.interior(cv, '#0a5a1a', '#3ccc52', 0.5, 0.42)
    # signal arcs rising from the top of the cap
    arcs = union(*[arc(0.5, 0.56, r, r, 228, 312, 0.032) for r in (0.14, 0.235, 0.33)])
    cv.glow(arcs, '#ffffff', 0.02, 0.4)
    cv.shape(arcs, '#ffffff', bevel=0.01, gloss=0.4, shadow=0.4, outline=0.55)
    # skull cap and board
    cv.shape(union(rect(0.31, 0.62, 0.69, 0.80), ell(0.5, 0.80, 0.19, 0.05)), '#202024', bevel=0.025, gloss=0.4, shadow=0.5, outline=0.7)
    board = poly([(0.12, 0.62), (0.50, 0.50), (0.88, 0.62), (0.50, 0.74)])
    cv.shape(board, '#1a1a1e', bevel=0.02, gloss=0.6, shadow=0.5, outline=0.7)
    cv.add('#ffffff', poly([(0.20, 0.62), (0.50, 0.525), (0.55, 0.54), (0.26, 0.635)]) * 0.12)
    # tassel
    GD = '#f0c030'
    cv.shape(line([(0.5, 0.62), (0.70, 0.66), (0.75, 0.70), (0.75, 0.80)], 0.016), GD, bevel=0.005, gloss=0.6, shadow=0.35, outline=0.6, ow=0.006)
    fr = poly([(0.73, 0.79), (0.77, 0.79), (0.795, 0.91), (0.705, 0.91)])
    cv.shape(fr, GD, bevel=0.01, gloss=0.6, shadow=0.4, outline=0.65)
    cv.mul(lines([[(0.735 + i * 0.016, 0.82), (0.72 + i * 0.022, 0.905)] for i in range(4)], 0.004) * fr, 0.35)
    cv.shape(ell(0.75, 0.79, 0.022, 0.016), GD, bevel=0.006, gloss=0.7, shadow=0, outline=0.6)
    cv.shape(ell(0.5, 0.62, 0.028, 0.018), GD, bevel=0.008, gloss=0.7, shadow=0.2, outline=0.6)
    return fin(cv, 'copper')


# ------------------------------------------------------------------ LANGUAGE
def hz_civic_sacred_language():
    cv = Canvas(7219)
    K.interior(cv, '#030620', '#1a2a6c', 0.46, 0.45)
    # page block showing at the right, back cover below
    cv.shape(rrect(0.17, 0.12, 0.78, 0.89, 0.02), '#5a0c12', bevel=0.012, shadow=0.55)
    cv.shape(rect(0.70, 0.14, 0.77, 0.86), '#efe2bc', bevel=0.008, shadow=0, outline=0.45, gloss=0.1)
    cv.mul(lines([[(0.71 + i * 0.012, 0.15), (0.71 + i * 0.012, 0.85)] for i in range(5)], 0.003), 0.3)
    cov = rrect(0.14, 0.10, 0.72, 0.86, 0.02)
    cv.shape(cov, '#9c1622', bevel=0.02, gloss=0.3, shadow=0.35)
    tex(cv, cov, 14, 0.2)
    cx, cy = 0.43, 0.46
    frame = sub(rrect(0.17, 0.13, 0.69, 0.83, 0.015), rrect(0.215, 0.175, 0.645, 0.785, 0.01))
    cross = union(rect(cx - 0.045, 0.175, cx + 0.045, 0.785), rect(0.215, cy - 0.045, 0.645, cy + 0.045))
    cv.shape(union(frame, cross), GOLD, bevel=0.012, gloss=0.75, shadow=0.35, outline=0.6, grad=0)
    cv.over('#a8761c', union(*[ell(x, 0.15, 0.007) for x in np.linspace(0.20, 0.66, 11)],
                             *[ell(x, 0.81, 0.007) for x in np.linspace(0.20, 0.66, 11)]) * 0.8)
    for (x, y, r, c) in ((cx, cy, 0.062, '#2a50e0'), (cx, 0.235, 0.042, '#20a058'), (cx, 0.725, 0.042, '#20a058'),
                         (0.265, cy, 0.042, '#f2f0ea'), (0.595, cy, 0.042, '#f2f0ea')):
        cv.shape(ell(x, y, r + 0.012), '#f6d060', bevel=0.008, gloss=0.8, shadow=0.3, outline=0.6)
        cv.shape(ell(x, y, r), rgrad(x - r * 0.3, y - r * 0.3, r * 1.4, lighten(c, 0.55), darken(c, 0.35)), bevel=r * 0.45, gloss=0.95,
                 shadow=0, outline=0.5, grad=0)
    # clasp across the fore-edge
    cv.shape(rrect(0.66, 0.43, 0.84, 0.49, 0.015), '#d8a830', bevel=0.012, gloss=0.75, shadow=0.45, outline=0.7)
    cv.shape(ell(0.83, 0.46, 0.035), '#e8b838', bevel=0.012, gloss=0.8, shadow=0.35, outline=0.7)
    return fin(cv, 'copper')


def hz_civic_vernacular():
    cv = Canvas(7220)
    K.interior(cv, '#b07c10', '#fcd848', 0.5, 0.40)
    # quill: curved shaft, vane broader on the right, tip curling
    path = [(0.40, 0.66), (0.48, 0.52), (0.56, 0.38), (0.64, 0.25), (0.72, 0.15), (0.79, 0.11), (0.84, 0.13)]
    P = np.array(path)
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    ts = np.linspace(0.30, 1.0, 30)
    px = np.interp(ts * seg[-1], seg, P[:, 0])
    py = np.interp(ts * seg[-1], seg, P[:, 1])
    dx, dy = np.gradient(px), np.gradient(py)
    nl = np.hypot(dx, dy)
    nx, ny = dy / nl, -dx / nl                      # normal pointing to the right of the shaft (down-right)
    prof = np.sin(np.clip((ts - 0.30) / 0.70, 0, 1) * math.pi) ** 0.55
    prof[-1] = 0.0
    wr, wl = 0.085 * prof, 0.04 * prof
    right = [(px[i] - nx[i] * wr[i], py[i] - ny[i] * wr[i]) for i in range(len(ts))]
    left = [(px[i] + nx[i] * wl[i], py[i] + ny[i] * wl[i]) for i in range(len(ts))]
    vane = poly(right + left[::-1])
    cv.shape(vane, vgrad('#ffffff', '#d8d4c8', 0.1, 0.5), bevel=0.02, gloss=0.4, shadow=0.5, outline=0.65, grad=0)
    barbs = Z()
    for i in range(3, len(ts) - 2, 3):
        barbs = union(barbs, line([(px[i], py[i]), (px[i] - nx[i] * wr[i] + dx[i] * 2.0, py[i] - ny[i] * wr[i] + dy[i] * 2.0)], 0.005))
    cv.mul(barbs * vane, 0.25)
    cv.shape(line(path, 0.014), '#eae6da', bevel=0.004, gloss=0.6, shadow=0.15, outline=0.5, ow=0.006)
    # squat inkpot
    pot = union(ell(0.42, 0.79, 0.23, 0.10), rect(0.19, 0.70, 0.65, 0.79), ell(0.42, 0.70, 0.23, 0.07))
    cv.shape(pot, rgrad(0.34, 0.70, 0.3, '#4a4a54', '#08080a'), bevel=0.05, gloss=0.9, shadow=0.55, outline=0.7, grad=0)
    cv.shape(rect(0.345, 0.60, 0.495, 0.68), cyl('#2a2a30', 0.42, 0.075), bevel=0.012, gloss=0.8, shadow=0.3, outline=0.7, grad=0)
    cv.shape(ell(0.42, 0.60, 0.085, 0.025), '#3a3a42', bevel=0.008, gloss=0.8, shadow=0, outline=0.7)
    cv.shape(ell(0.42, 0.60, 0.06, 0.016), '#020204', bevel=0, shadow=0, outline=0)
    cv.shape(line([(0.405, 0.64), (0.44, 0.58)], 0.016), '#eae6da', bevel=0.004, gloss=0.6, shadow=0, outline=0.5, ow=0.006)
    cv.add('#ffffff', arc(0.40, 0.76, 0.17, 0.06, 200, 250, 0.02) * 0.6)
    return fin(cv, 'copper')


def bubble(cx, cy, tail):
    return union(ell(cx, cy, 0.205, 0.15), poly(tail))


def hz_civic_multilingualism():
    cv = Canvas(7221)
    K.interior(cv, '#a8acb6', '#ffffff', 0.5, 0.45)
    specs = [((0.355, 0.355), [(0.22, 0.30), (0.27, 0.24), (0.11, 0.15)], '#d8282a'),
             ((0.645, 0.375), [(0.74, 0.44), (0.78, 0.38), (0.90, 0.56)], '#2a5ad8'),
             ((0.48, 0.64), [(0.40, 0.72), (0.49, 0.77), (0.33, 0.90)], '#f2c018')]
    for (cx, cy), tail, c in specs:
        m = bubble(cx, cy, tail)
        cv.shape(m, c, bevel=0.03, gloss=0.5, shadow=0.5, outline=0.7)
        cv.add('#ffffff', inter(arc(cx, cy, 0.17, 0.115, 200, 250, 0.018), m) * 0.45)
    cv.over('#ffffff', lines([[(0.25, 0.32), (0.42, 0.32)], [(0.25, 0.37), (0.36, 0.37)]], 0.018) * 0.85)
    cv.over('#ffffff', lines([[(0.62, 0.32), (0.79, 0.32)], [(0.68, 0.37), (0.80, 0.37)]], 0.018) * 0.85)
    cv.over('#5a3a0a', lines([[(0.37, 0.62), (0.59, 0.62)], [(0.37, 0.675), (0.52, 0.675)]], 0.018) * 0.75)
    return fin(cv, 'copper')


# ------------------------------------------------------------------ IMMIGRATION
def hz_civic_resident_aliens():
    cv = Canvas(7222)
    K.interior(cv, '#141a06', '#46521e', 0.5, 0.45)
    flan = union(ell(0.5, 0.5, 0.37, 0.36), ell(0.30, 0.68, 0.17), ell(0.72, 0.30, 0.16), ell(0.66, 0.72, 0.18))
    cv.shape(flan, rgrad(0.40, 0.38, 0.6, '#f4f6f8', '#7a828c'), bevel=0.05, gloss=0.6, shadow=0.6, outline=0.7, grad=0)
    tex(cv, flan, 12, 0.18)
    SV = rgrad(0.45, 0.42, 0.4, '#ffffff', '#9aa2ac')
    # owl: body, head, ear tufts, feet
    body = union(ellr(0.53, 0.60, 0.115, 0.17, 0), poly([(0.47, 0.72), (0.53, 0.82), (0.60, 0.72)]))
    cv.mul(blur(shift(body, 0.015, 0.02), 0.02), 0.4)
    cv.shape(body, SV, bevel=0.03, gloss=0.6, shadow=0, outline=0.45, grad=0)
    feath = Z()
    for i in range(3):
        y = 0.56 + i * 0.05
        feath = union(feath, arc(0.53, y, 0.06, 0.03, 20, 160, 0.008))
    cv.mul(feath * body, 0.35)
    cv.mul(inter(arc(0.60, 0.56, 0.06, 0.15, 270, 450, 0.012), body), 0.4)
    head = union(ell(0.53, 0.37, 0.125, 0.105), poly([(0.42, 0.33), (0.43, 0.25), (0.47, 0.30)]), poly([(0.64, 0.33), (0.63, 0.25), (0.59, 0.30)]))
    cv.mul(blur(shift(head, 0.015, 0.02), 0.02), 0.4)
    cv.shape(head, SV, bevel=0.03, gloss=0.6, shadow=0, outline=0.45, grad=0)
    for x in (0.48, 0.58):
        cv.shape(ell(x, 0.37, 0.045), '#eef2f6', bevel=0.012, gloss=0.6, shadow=0, outline=0.6)
        cv.shape(ell(x, 0.37, 0.022), '#1a1c20', bevel=0.005, gloss=0.8, shadow=0, outline=0)
    cv.shape(poly([(0.515, 0.405), (0.545, 0.405), (0.53, 0.45)]), '#8a929c', bevel=0.004, shadow=0, outline=0.5)
    cv.over('#4a5058', lines([[(0.49, 0.80), (0.48, 0.83)], [(0.57, 0.80), (0.58, 0.83)]], 0.012) * 0.7)
    # olive sprig at the upper left
    cv.shape(arc(0.34, 0.33, 0.10, 0.12, 120, 230, 0.01), '#6a7280', bevel=0.003, shadow=0, outline=0.4, ow=0.005)
    for (x, y, a) in ((0.27, 0.24, 110), (0.24, 0.32, 160), (0.26, 0.40, 210)):
        cv.shape(X.leaf(x, y, 0.10, a), SV, bevel=0.012, gloss=0.6, shadow=0.25, outline=0.5, ow=0.006, grad=0)
    cv.shape(ell(0.33, 0.27, 0.018), SV, bevel=0.008, gloss=0.6, shadow=0.2, outline=0.5, ow=0.005, grad=0)
    return fin(cv, 'copper')


def hz_civic_settler_charters():
    cv = Canvas(7223)
    K.interior(cv, '#020818', '#183068', 0.5, 0.40)
    A = -4
    R_ = lambda m: rot(m, A, 0.5, 0.45)
    sheet = R_(poly([(0.21, 0.17), (0.79, 0.17), (0.80, 0.69), (0.20, 0.70)]))
    cv.shape(sheet, vgrad('#fbf0d0', '#dcc694', 0.17, 0.70), bevel=0.012, gloss=0.15, shadow=0.55, outline=0.55, grad=0)
    tex(cv, sheet, 9, 0.12)
    scribble_rows(cv, R_(rect(0.27, 0.24, 0.73, 0.60)), 0.27, 0.73, 0.26, 0.58, 0.05, 0.011, '#4a3220', 0.8, 0.004, (0.05, 0.14))
    # the roll at the top and the curl at the bottom
    for (y0, y1) in ((0.11, 0.21), (0.66, 0.735)):
        roll = R_(rrect(0.16, y0, 0.84, y1, 0.04))
        cv.shape(roll, vgrad('#fff6dc', '#b89c64', y0, y1), bevel=0.03, gloss=0.35, shadow=0.45, outline=0.6, grad=0)
        for ex in (0.17, 0.83):
            cv.over('#8a6a3a', R_(ring(ex, (y0 + y1) / 2, 0.016, (y1 - y0) * 0.33, 0.007)) * 0.7)
    # ribbon and hanging seal
    cv.shape(R_(lines([[(0.47, 0.71), (0.45, 0.80)], [(0.53, 0.71), (0.57, 0.79)]], 0.032)), '#b8141e', bevel=0.01, gloss=0.4, shadow=0.35,
             outline=0.6)
    sx, sy = 0.52, 0.82
    blob = union(ell(sx, sy, 0.08), *[ell(sx + 0.07 * math.cos(a), sy + 0.07 * math.sin(a), 0.026) for a in np.linspace(0.5, 6.7, 7)])
    cv.shape(blob, '#c8202a', bevel=0.03, gloss=0.7, shadow=0.5, outline=0.65)
    cv.shape(ring(sx, sy, 0.048, 0.048, 0.012), '#8a0e14', bevel=0.006, depth=-1, shadow=0, outline=0)
    cv.shape(crown_mask(sx, sy + 0.022, 0.06, 0.05)[0], '#8a0e14', bevel=0.004, depth=-1, shadow=0, outline=0)
    return fin(cv, 'copper')


def hz_civic_guest_workers():
    cv = Canvas(7224)
    K.interior(cv, '#80868e', '#e8ecf0', 0.5, 0.40)
    cv.mul(blur(ell(0.53, 0.885, 0.38, 0.04), 0.02), 0.45)
    case = rrect(0.16, 0.32, 0.84, 0.87, 0.04)
    cv.shape(case, '#9c6c3c', bevel=0.025, gloss=0.25, shadow=0.45, outline=0.7)
    n = noise(cv.rng, 16, 3)
    cv.mul(case * np.clip(n - 0.4, 0, 1), 0.4)
    cv.add('#f0d8b0', case * np.clip(0.4 - n, 0, 1) * 0.35)
    cv.mul(sub(rrect(0.19, 0.35, 0.81, 0.84, 0.03), rrect(0.20, 0.36, 0.80, 0.83, 0.03)), 0.45)
    for (x, y, dx, dy) in ((0.16, 0.32, 1, 1), (0.84, 0.32, -1, 1), (0.16, 0.87, 1, -1), (0.84, 0.87, -1, -1)):
        cv.shape(poly([(x, y), (x + dx * 0.07, y), (x, y + dy * 0.07)]), '#5a3a1e', bevel=0.006, gloss=0.4, shadow=0, outline=0.5)
    for x in (0.33, 0.67):
        st = rect(x - 0.03, 0.31, x + 0.03, 0.88)
        cv.shape(st, '#5c3418', bevel=0.01, gloss=0.35, shadow=0.3, outline=0.6)
        cv.shape(sub(rrect(x - 0.042, 0.52, x + 0.042, 0.585, 0.008), rect(x - 0.026, 0.533, x + 0.026, 0.572)), '#c8ccd0', bevel=0.006,
                 gloss=0.8, shadow=0.3, outline=0.6)
        cv.shape(rect(x - 0.005, 0.528, x + 0.005, 0.578), '#c8ccd0', bevel=0.003, shadow=0, outline=0.4)
    # handle tied on with string
    for x in (0.42, 0.58):
        cv.shape(rect(x - 0.025, 0.295, x + 0.025, 0.33), '#5c3418', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.6)
    h = arc(0.5, 0.32, 0.08, 0.085, 180, 360, 0.035)
    cv.shape(h, '#6a3e1c', bevel=0.012, gloss=0.4, shadow=0.4, outline=0.65)
    cv.over('#f2ead6', lines([[(x - 0.012, 0.31), (x + 0.012, 0.275)] for x in (0.41, 0.43, 0.45)] + [[(x - 0.012, 0.275), (x + 0.012, 0.31)] for x in (0.56, 0.58)],
                             0.007) * h * 1.0)
    cv.shape(line([(0.43, 0.27), (0.40, 0.21), (0.37, 0.24)], 0.008), '#f2ead6', bevel=0, shadow=0.2, outline=0.4, ow=0.004)
    return fin(cv, 'copper')


def hz_civic_right_of_asylum():
    cv = Canvas(7225)
    cv.fill(vgrad('#0c0a26', '#1a1444', 0.0, 1.0))
    jm = Z()
    for r in range(12):
        y = r * 0.08
        jm = union(jm, line([(XMIN, y), (XMAX, y)], 0.005))
        for k in range(18):
            x = XMIN + k * 0.15 + (0.075 if r % 2 else 0)
            jm = union(jm, line([(x, y), (x, y + 0.08)], 0.005))
    cv.mul(jm, 0.45)
    cv.over('#08061a', band(0.84, 1.01))
    opening = union(rect(0.33, 0.36, 0.67, 0.82), ell(0.5, 0.36, 0.17, 0.16))
    cv.glow(opening, '#ffc040', 0.09, 0.8)
    # light spilling across the step and the ground
    spill = poly([(0.33, 0.82), (0.67, 0.82), (0.95, 1.02), (0.05, 1.02)])
    cv.add('#ffc848', spill * vgrad('#ffffff', '#202020', 0.82, 1.02)[..., 0] * 0.8)
    frame = sub(union(rect(0.28, 0.36, 0.72, 0.84), ell(0.5, 0.36, 0.22, 0.21)), opening)
    cv.shape(frame, '#3a3466', bevel=0.016, gloss=0.3, shadow=0.4, outline=0.6)
    cv.add('#ffb040', frame * rmask(0.5, 0.55, 0.3) * 0.35)
    cv.over(rgrad(0.5, 0.58, 0.35, '#fffbe0', '#ffb428'), opening)
    # the door leaf, opened inward
    leaf = poly([(0.33, 0.30), (0.405, 0.37), (0.405, 0.78), (0.33, 0.82)])
    cv.shape(inter(leaf, opening), '#4a2a14', bevel=0.008, gloss=0.2, shadow=0, outline=0.5)
    cv.add('#ffb040', inter(line([(0.405, 0.37), (0.405, 0.78)], 0.012), opening) * 0.7)
    step = rrect(0.25, 0.82, 0.75, 0.875, 0.008)
    cv.shape(step, vgrad('#f0d290', '#b89058', 0.82, 0.875), bevel=0.01, gloss=0.4, shadow=0.4, outline=0.6, grad=0)
    return fin(cv, 'copper')


# ------------------------------------------------------------------ AGRICULTURE
def hz_civic_pastoralism():
    cv = Canvas(7226)
    cv.fill(rgrad(0.5, 0.45, 0.8, '#5cb442', '#1c5a1a'))
    tex(cv, band(-1, 2), 9, 0.2)
    # lyre-shaped horns
    for s in (-1, 1):
        pts = [(0.5 + s * 0.06, 0.30), (0.5 + s * 0.16, 0.27), (0.5 + s * 0.27, 0.24), (0.5 + s * 0.34, 0.17), (0.5 + s * 0.35, 0.11),
               (0.5 + s * 0.31, 0.08)]
        for i in range(len(pts) - 1):
            w = 0.07 - i * 0.011
            c = '#f2e8cc' if i < 3 else ('#c8b890' if i < 4 else '#3a3020')
            cv.shape(line([pts[i], pts[i + 1]], w), c, bevel=0.012, gloss=0.6, shadow=0.35 if i == 0 else 0.2, outline=0.6)
    # ears
    for s in (-1, 1):
        cv.shape(ellr(0.5 + s * 0.20, 0.37, 0.085, 0.04, s * -20), '#8a3a1c', bevel=0.016, gloss=0.3, shadow=0.4, outline=0.65)
    head = poly([(0.37, 0.27), (0.63, 0.27), (0.665, 0.40), (0.61, 0.58), (0.59, 0.74), (0.41, 0.74), (0.39, 0.58), (0.335, 0.40)])
    head = union(head, ell(0.5, 0.29, 0.13, 0.045))
    cv.shape(head, '#8a3a1c', bevel=0.04, gloss=0.3, shadow=0.55, outline=0.7)
    blaze = poly([(0.43, 0.28), (0.57, 0.28), (0.56, 0.40), (0.53, 0.58), (0.535, 0.74), (0.465, 0.74), (0.47, 0.58), (0.44, 0.40)])
    cv.shape(blaze, '#f4eee2', bevel=0.02, gloss=0.3, shadow=0, outline=0.3)
    tex(cv, head, 14, 0.12)
    muz = ell(0.5, 0.78, 0.115, 0.085)
    cv.shape(muz, rgrad(0.48, 0.75, 0.15, '#e8c2b4', '#a87a70'), bevel=0.03, gloss=0.5, shadow=0.4, outline=0.65, grad=0)
    for x in (0.455, 0.545):
        cv.shape(ellr(x, 0.80, 0.022, 0.014, 0), '#2a1612', bevel=0, shadow=0, outline=0)
    for x in (0.40, 0.60):
        cv.shape(ell(x, 0.44, 0.03, 0.026), '#14100c', bevel=0.008, gloss=0.9, shadow=0, outline=0.4)
        cv.add('#ffffff', ell(x - 0.008, 0.433, 0.007) * 0.8)
    return fin(cv, 'copper')


def hz_civic_open_fields():
    cv = Canvas(7227)
    bands_ = [(-0.05, 0.355, ('#5aa83a', '#3e8a2a', '#6ab848')), (0.355, 0.655, ('#e8c048', '#d4a432', '#f0d060')),
              (0.655, 1.05, ('#8a5a34', '#7a4a28', '#966640'))]
    for bi, (y0, y1, cols) in enumerate(bands_):
        curve = 0.035 * np.sin((YN - y0) / (y1 - y0) * math.pi * 1.0 + bi) * (1 if bi != 1 else -1)
        xs = XN + curve
        w = 0.075
        k = np.floor((xs - XMIN) / w).astype(int)
        col = np.zeros((H, W, 3), np.float32)
        for j in range(3):
            col += (k % 3 == j)[..., None] * C(cols[j])
        ridge = 0.84 + 0.22 * np.sin(((xs - XMIN) / w) * 2 * math.pi) * 0.5 + 0.11
        m = rect(XMIN - 0.1, y0, XMAX + 0.1, y1)
        cv.over(np.clip(col * ridge[..., None], 0, 1), m)
        furrow = np.clip(1 - np.abs(((xs - XMIN) / w) % 1.0) / 0.08, 0, 1)
        cv.mul(m * furrow, 0.3)
        if bi == 0:
            tex(cv, m, 18, 0.2)
        if bi == 1:
            ears = np.clip(np.sin(YN * 400 + np.sin(XN * 300) * 2) - 0.6, 0, 1)
            cv.mul(m * ears, 0.3)
        if bi == 2:
            cl = noise(cv.rng, 30, 2)
            cv.mul(m * np.clip(cl - 0.5, 0, 1), 0.6)
    # grassy balks between the furlongs
    for y in (0.355, 0.655):
        b = rect(XMIN - 0.1, y - 0.016, XMAX + 0.1, y + 0.016)
        cv.shape(b, '#3a7a28', bevel=0.008, gloss=0.2, shadow=0.35, outline=0.4)
    cv.add('#fff4c0', rmask(0.3, 0.2, 0.9) ** 2 * 0.15)
    return fin(cv, 'copper')


def hz_civic_improving_landlords():
    cv = Canvas(7228)
    cv.fill(vgrad('#c8dcc0', '#e8eccc', 0.0, 0.45))
    hedge = rect(XMIN - 0.1, 0.38, XMAX + 0.1, 0.64)
    cv.shape(hedge, '#2e5e24', bevel=0.02, gloss=0.2, shadow=0, outline=0.5)
    n = noise(cv.rng, 30, 2)
    cv.mul(hedge * np.clip(n - 0.4, 0, 1), 0.5)
    cv.add('#8ac860', hedge * np.clip(0.45 - n, 0, 1) * 0.5)
    cv.over(vgrad('#6aa844', '#3e7a2a', 0.62, 1.0), rect(XMIN - 0.1, 0.62, XMAX + 0.1, 1.05))
    cv.mul(blur(ell(0.50, 0.84, 0.34, 0.035), 0.02), 0.45)
    # four short legs
    for x in (0.27, 0.36, 0.62, 0.71):
        cv.shape(rect(x - 0.022, 0.64, x + 0.022, 0.82), '#d8ccb0', bevel=0.008, gloss=0.2, shadow=0.35, outline=0.6)
        cv.shape(rect(x - 0.024, 0.80, x + 0.024, 0.84), '#2a221c', bevel=0.004, shadow=0, outline=0.5)
    # the vast fleece
    body = union(rrect(0.20, 0.33, 0.82, 0.70, 0.13), ell(0.52, 0.36, 0.26, 0.07))
    cv.shape(body, rgrad(0.42, 0.40, 0.45, '#fffcf0', '#d0c4a2'), bevel=0.06, gloss=0.3, shadow=0.55, outline=0.7, grad=0)
    curls = Z()
    for i in range(40):
        x, y = 0.24 + 0.56 * cv.rng.random(), 0.36 + 0.32 * cv.rng.random()
        curls = union(curls, arc(x, y, 0.018, 0.014, 200, 520, 0.005))
    cv.mul(curls * body, 0.22)
    cv.shape(line([(0.815, 0.45), (0.85, 0.56)], 0.035), '#efe6cc', bevel=0.01, gloss=0.2, shadow=0.3, outline=0.6)
    # small head, facing left
    cv.shape(ellr(0.20, 0.40, 0.04, 0.025, 30), '#f0e8d4', bevel=0.01, gloss=0.2, shadow=0.3, outline=0.6)
    head = union(ellr(0.165, 0.46, 0.065, 0.085, -25), ellr(0.12, 0.51, 0.045, 0.04, 0))
    cv.shape(head, '#f4ecda', bevel=0.025, gloss=0.3, shadow=0.4, outline=0.65)
    cv.shape(ellr(0.11, 0.53, 0.02, 0.014, 0), '#8a6a5a', bevel=0, shadow=0, outline=0)
    cv.shape(ell(0.16, 0.44, 0.012), '#1a1410', bevel=0, shadow=0, outline=0)
    return fin(cv, 'copper')


def hz_civic_precision_farming():
    cv = Canvas(7229)
    v = (XN * 0.75 + YN * 0.66) / 0.07
    k = np.floor(v).astype(int)
    col = np.where((k % 2 == 0)[..., None], C('#3e9a34'), C('#e6c440')).astype(np.float32)
    shade = 0.80 + 0.30 * np.sin((v % 1.0) * math.pi)
    cv.fill(np.clip(col * shade[..., None], 0, 1))
    tex(cv, band(-1, 2), 20, 0.25)
    cv.add('#fff8d0', rmask(0.3, 0.2, 1.0) ** 2 * 0.15)
    tip = (0.5, 0.82)
    for r, a in ((0.10, 0.6), (0.17, 0.35), (0.24, 0.18)):
        cv.over('#ffffff', ring(tip[0], tip[1], r, r * 0.35, 0.012) * a)
    cv.mul(blur(poly([(0.5, 0.82), (0.62, 0.66), (0.80, 0.56), (0.86, 0.66)]), 0.03), 0.35)
    pin = union(ell(0.5, 0.36, 0.18), poly([(0.35, 0.46), (0.65, 0.46), (0.5, 0.82)]))
    hole = ell(0.5, 0.36, 0.068)
    cv.shape(sub(pin, hole), rgrad(0.44, 0.30, 0.45, '#ffffff', '#c8ccd4'), bevel=0.05, gloss=0.8, shadow=0.5, outline=0.75, grad=0)
    cv.shape(ring(0.5, 0.36, 0.068, 0.068, 0.012), '#8a8e96', bevel=0.004, depth=-1, shadow=0, outline=0)
    return fin(cv, 'copper')


# ------------------------------------------------------------------ GARBAGE
def bucket(cv, cx, top, bot, w):
    WD = '#9a6634'
    body = poly([(cx - w, top), (cx + w, top), (cx + w * 0.85, bot), (cx - w * 0.85, bot)])
    cv.shape(body, cyl(WD, cx, w), bevel=0.016, gloss=0.3, shadow=0.5, outline=0.7, grad=0)
    cv.mul(lines([[(cx + dx * w, top + 0.01), (cx + dx * w * 0.85, bot - 0.005)] for dx in (-0.6, -0.2, 0.2, 0.6)], 0.005) * body, 0.4)
    for t in (0.18, 0.80):
        y = top + (bot - top) * t
        ww = w * (1 - 0.15 * t) + 0.004
        cv.shape(rect(cx - ww, y - 0.014, cx + ww, y + 0.014), '#3a3028', bevel=0.006, gloss=0.5, shadow=0.15, outline=0.5)
    cv.shape(ell(cx, top, w + 0.012, 0.03), '#b07a44', bevel=0.012, gloss=0.4, shadow=0.3, outline=0.65)
    cv.shape(rrect(cx - 0.02, top - 0.045, cx + 0.02, top - 0.012, 0.008), '#7a4a22', bevel=0.006, gloss=0.4, shadow=0.2, outline=0.6)


def hz_civic_night_soil():
    cv = Canvas(7230)
    K.interior(cv, '#6a8a62', '#e0f0d6', 0.5, 0.40)
    cv.over('#a8c094', band(0.90, 1.01))
    for cx in (0.22, 0.78):
        cv.mul(blur(ell(cx + 0.02, 0.905, 0.12, 0.02), 0.015), 0.4)
    # ropes from the pole's ends to the bucket rims
    pole_y = lambda x: 0.27 + 0.30 * (x - 0.5) ** 2
    rp = Z()
    for cx in (0.22, 0.78):
        rp = union(rp, lines([[(cx, pole_y(cx)), (cx - 0.12, 0.53)], [(cx, pole_y(cx)), (cx + 0.12, 0.53)]], 0.01))
    cv.shape(rp, '#d8c49a', bevel=0.003, gloss=0.2, shadow=0.35, outline=0.55, ow=0.005)
    for cx in (0.22, 0.78):
        bucket(cv, cx, 0.55, 0.88, 0.125)
    xs = np.linspace(0.07, 0.93, 20)
    pole = line([(x, pole_y(x)) for x in xs], 0.04)
    cv.shape(pole, vgrad('#f6e27a', '#b89a2a', 0.22, 0.34), bevel=0.014, gloss=0.6, shadow=0.45, outline=0.65, grad=0)
    for x in (0.14, 0.36, 0.64, 0.86):
        cv.shape(rect(x - 0.006, pole_y(x) - 0.022, x + 0.006, pole_y(x) + 0.022), '#8a6a1a', bevel=0.003, shadow=0, outline=0.3)
    for cx in (0.22, 0.78):
        cv.shape(ring(cx, pole_y(cx), 0.018, 0.026, 0.009), '#d8c49a', bevel=0.003, shadow=0.2, outline=0.55, ow=0.005)
    return fin(cv, 'copper')


def hz_civic_rag_and_bone():
    cv = Canvas(7231)
    K.interior(cv, '#36383c', '#8c9096', 0.5, 0.45)
    sack = union(ell(0.47, 0.67, 0.30, 0.23), poly([(0.32, 0.50), (0.60, 0.50), (0.58, 0.36), (0.36, 0.36)]))
    cv.shape(sack, rgrad(0.40, 0.55, 0.45, '#b49a70', '#6a5434'), bevel=0.05, gloss=0.15, shadow=0.55, outline=0.7, grad=0)
    hes = np.clip(np.sin(XN * 2 * math.pi / 0.018) * np.sin(YN * 2 * math.pi / 0.018) * 2, 0, 1)
    cv.mul(sack * hes, 0.18)
    for (x0, y0, x1, y1, a, c) in ((0.24, 0.62, 0.38, 0.74, 10, '#8a7a50'), (0.55, 0.70, 0.68, 0.80, -12, '#5e4a2c')):
        p = rot(rect(x0, y0, x1, y1), a, (x0 + x1) / 2, (y0 + y1) / 2)
        cv.shape(p, c, bevel=0.01, gloss=0.15, shadow=0.2, outline=0.5)
        st = sub(rot(rect(x0 + 0.012, y0 + 0.012, x1 - 0.012, y1 - 0.012), a, (x0 + x1) / 2, (y0 + y1) / 2),
                 rot(rect(x0 + 0.018, y0 + 0.018, x1 - 0.018, y1 - 0.018), a, (x0 + x1) / 2, (y0 + y1) / 2))
        cv.over('#e8dcc0', st * (np.sin((XN + YN) * 300) > 0) * 0.7)
    cv.shape(ell(0.47, 0.36, 0.13, 0.045), '#1a120a', bevel=0.006, shadow=0, outline=0.5)
    # the bone
    b0, b1 = (0.52, 0.38), (0.78, 0.13)
    cv.shape(line([b0, b1], 0.042), '#f2ecdc', bevel=0.014, gloss=0.4, shadow=0.45, outline=0.7)
    cv.shape(union(ell(b1[0] - 0.025, b1[1] - 0.012, 0.032), ell(b1[0] + 0.012, b1[1] + 0.025, 0.032)), '#f6f0e2', bevel=0.014, gloss=0.4,
             shadow=0.3, outline=0.7)
    # rags spilling out
    red = union(line([(0.40, 0.37), (0.30, 0.40), (0.22, 0.47), (0.19, 0.56)], 0.07), ell(0.20, 0.57, 0.045, 0.035))
    cv.shape(red, '#a8443a', bevel=0.025, gloss=0.2, shadow=0.45, outline=0.65)
    cv.mul(inter(lines([[(0.36, 0.36), (0.24, 0.45)], [(0.30, 0.43), (0.21, 0.53)]], 0.008), red), 0.35)
    blue = union(line([(0.50, 0.37), (0.60, 0.36), (0.68, 0.40), (0.72, 0.50), (0.72, 0.58)], 0.075),
                 poly([(0.675, 0.57), (0.765, 0.57), (0.76, 0.65), (0.74, 0.61), (0.72, 0.66), (0.70, 0.61), (0.68, 0.65)]))
    cv.shape(blue, '#4a6a9c', bevel=0.025, gloss=0.2, shadow=0.45, outline=0.65)
    cv.mul(inter(lines([[(0.58, 0.35), (0.70, 0.45)], [(0.66, 0.42), (0.73, 0.60)]], 0.008), blue), 0.35)
    cv.shape(poly([(0.20, 0.55), (0.25, 0.56), (0.245, 0.62), (0.225, 0.59), (0.20, 0.63), (0.19, 0.59), (0.165, 0.61), (0.17, 0.56)]), '#a8443a',
             bevel=0.01, gloss=0.2, shadow=0.35, outline=0.65)
    cv.shape(line([(0.43, 0.36), (0.46, 0.30), (0.42, 0.25)], 0.05), '#c8b47a', bevel=0.02, gloss=0.2, shadow=0.35, outline=0.65)
    cv.shape(arc(0.47, 0.36, 0.13, 0.045, 10, 170, 0.025), '#8a7450', bevel=0.01, gloss=0.2, shadow=0.2, outline=0.6)
    cv.shape(rrect(0.33, 0.405, 0.61, 0.43, 0.01), '#5a4024', bevel=0.006, shadow=0.15, outline=0.55)
    return fin(cv, 'copper')


# ------------------------------------------------------------------ FOREIGN POLICY
def hz_civic_isolation():
    cv = Canvas(7232)
    cv.fill('#6a6a6e')
    for r in range(14):
        y0 = r * 0.075
        off = 0.0 if r % 2 else 0.07
        x = XMIN - off
        while x < XMAX:
            w = 0.14
            c = mix('#7a7a7e', '#5a5a60', cv.rng.random())
            cv.shape(rect(x + 0.005, y0 + 0.005, x + w - 0.005, y0 + 0.075 - 0.005), c, bevel=0.01, gloss=0.15, shadow=0, outline=0.4, grad=0)
            x += w
    opening = union(rect(0.20, 0.38, 0.80, 0.95), ell(0.5, 0.38, 0.30, 0.26))
    vous = sub(union(rect(0.14, 0.38, 0.86, 0.95), ell(0.5, 0.38, 0.36, 0.32)), opening)
    cv.shape(vous, '#8c8a86', bevel=0.016, gloss=0.25, shadow=0.45, outline=0.6)
    for a in range(196, 350, 22):
        t = math.radians(a)
        cv.mul(line([(0.5 + 0.30 * math.cos(t), 0.38 + 0.26 * math.sin(t)), (0.5 + 0.36 * math.cos(t), 0.38 + 0.32 * math.sin(t))], 0.006), 0.4)
    gate = opening
    cv.shape(gate, hgrad('#5a3a1e', '#3a2412', 0.2, 0.8), bevel=0.012, gloss=0.2, shadow=0, outline=0.6, grad=0)
    cv.mul(lines([[(x, 0.10), (x, 0.96)] for x in (0.26, 0.32, 0.38, 0.44, 0.56, 0.62, 0.68, 0.74)], 0.006) * gate, 0.4)
    cv.over('#120a04', line([(0.5, 0.11), (0.5, 0.96)], 0.012) * gate)
    IR = '#2a2a2e'
    for y in (0.36, 0.84):
        cv.shape(inter(rect(0.0, y - 0.02, 1.0, y + 0.02), gate), IR, bevel=0.008, gloss=0.5, shadow=0.25, outline=0.5)
    sd = Z()
    for y in (0.44, 0.52, 0.72, 0.78):
        for x in np.arange(0.24, 0.78, 0.065):
            sd = union(sd, ell(x + (0.0 if x < 0.5 else 0.018), y, 0.011))
    cv.shape(sd * gate, '#7a7c82', bevel=0.006, gloss=0.8, shadow=0.3, outline=0.5, ow=0.005)
    # the heavy crossbar in iron brackets
    cv.shape(rrect(0.13, 0.585, 0.87, 0.665, 0.01), hgrad('#8a5a2e', '#5a3a1c', 0.13, 0.87), bevel=0.016, gloss=0.35, shadow=0.55, outline=0.7, grad=0)
    for x in (0.16, 0.50, 0.84):
        cv.shape(sub(rect(x - 0.03, 0.57, x + 0.03, 0.68), rect(x - 0.03, 0.585, x + 0.03, 0.665)), IR, bevel=0.006, gloss=0.6, shadow=0.2,
                 outline=0.6)
    return fin(cv, 'copper')


def ring_ingot(cv, x, y, rx, ry, w, SV):
    cv.shape(ring(x, y, rx, ry, w), SV, bevel=0.016, gloss=0.85, shadow=0.45, outline=0.7, grad=0)


def bar_ingot(cv, x0, y0, x1, y1, d, SV):
    top = poly([(x0, y0), (x1, y0), (x1 - d * 0.6, y0 - d), (x0 + d * 0.6, y0 - d)])
    cv.shape(rect(x0, y0, x1, y1), darken('#c8d0d8', 0.15), bevel=0.012, gloss=0.6, shadow=0.45, outline=0.7)
    cv.shape(top, '#f4f8fc', bevel=0.008, gloss=0.8, shadow=0, outline=0.6)


def hz_civic_tribute():
    cv = Canvas(7233)
    K.interior(cv, '#1c0206', '#5c0c16', 0.5, 0.42)
    SV = rgrad(0.40, 0.35, 0.7, '#ffffff', '#7a8492')
    cv.shape(ell(0.5, 0.72, 0.42, 0.17), '#6a4a1c', bevel=0.02, gloss=0.5, shadow=0.6, outline=0.7)
    cv.shape(ell(0.5, 0.70, 0.40, 0.155), '#b8862e', bevel=0.02, gloss=0.6, shadow=0, outline=0.6)
    cv.shape(ell(0.5, 0.695, 0.35, 0.125), '#7a5420', bevel=0.02, depth=-1, gloss=0.3, shadow=0, outline=0.4)
    # bars
    bar_ingot(cv, 0.44, 0.62, 0.74, 0.70, 0.05, SV)
    bar_ingot(cv, 0.50, 0.54, 0.78, 0.62, 0.05, SV)
    bar_ingot(cv, 0.24, 0.66, 0.50, 0.74, 0.045, SV)
    # ring ingots
    ring_ingot(cv, 0.30, 0.58, 0.10, 0.055, 0.04, SV)
    ring_ingot(cv, 0.36, 0.50, 0.10, 0.055, 0.04, SV)
    ring_ingot(cv, 0.27, 0.43, 0.09, 0.05, 0.038, SV)
    cv.shape(ring(0.58, 0.38, 0.095, 0.11, 0.04), SV, bevel=0.016, gloss=0.85, shadow=0.5, outline=0.7, grad=0)
    ring_ingot(cv, 0.68, 0.48, 0.09, 0.05, 0.038, SV)
    for (x, y) in ((0.53, 0.30), (0.74, 0.57)):
        cv.add('#ffffff', union(line([(x - 0.02, y), (x + 0.02, y)], 0.005), line([(x, y - 0.02), (x, y + 0.02)], 0.005)) * 0.6)
    return fin(cv, 'copper')


def hz_civic_marriage_alliances():
    cv = Canvas(7234)
    K.interior(cv, '#10041c', '#4a1a6c', 0.5, 0.50)
    cv.add('#ffd070', rmask(0.5, 0.58, 0.45) ** 2 * 0.25)
    G = rgrad(0.40, 0.48, 0.45, '#fff2a8', '#b07a1c')
    L, Rr, cy, r, w = 0.375, 0.625, 0.62, 0.165, 0.05

    def rng(x):
        cv.shape(ring(x, cy, r, r * 0.96, w), G, bevel=0.022, gloss=0.85, shadow=0.5, outline=0.7, grad=0)
    rng(L)
    rng(Rr)
    layer(cv, rect(0.44, 0.44, 0.56, 0.56), lambda: rng(L))
    for x in (L, Rr):
        cv.add('#ffffff', arc(x, cy, r, r, 205, 250, 0.012) * 0.6)
    # small open crown above
    cm, balls = crown_mask(0.5, 0.36, 0.30, 0.20, 3)
    cv.shape(cm, vgrad('#fff0a0', '#c88c20', 0.16, 0.36), bevel=0.014, gloss=0.8, shadow=0.45, outline=0.7, grad=0)
    cv.shape(balls, '#fff6d0', bevel=0.008, gloss=0.9, shadow=0.2, outline=0.6)
    for x, c in ((0.42, '#d8202a'), (0.5, '#2a7ae0'), (0.58, '#d8202a')):
        cv.shape(ell(x, 0.325, 0.016), c, bevel=0.006, gloss=0.9, shadow=0, outline=0.5, ow=0.005)
    return fin(cv, 'copper')


def hz_civic_treaty_diplomacy():
    cv = Canvas(7235)
    K.interior(cv, '#030a20', '#173064', 0.5, 0.40)
    tab = rrect(0.22, 0.10, 0.78, 0.90, 0.015)
    cv.shape(tab, hgrad('#f4f8fc', '#8a96a4', 0.22, 0.78), bevel=0.02, gloss=0.8, shadow=0.6, outline=0.7, grad=0)
    cv.add('#ffffff', blur(poly([(0.22, 0.10), (0.40, 0.10), (0.22, 0.40)]), 0.03) * tab * 0.25)
    cv.shape(sub(rect(0.25, 0.13, 0.75, 0.87), rect(0.258, 0.138, 0.742, 0.862)), '#5a6676', bevel=0, shadow=0, outline=0)
    eng = Z()
    y = 0.17
    while y < 0.67:
        x = 0.28
        while x < 0.72:
            L = 0.04 + 0.08 * cv.rng.random()
            xe = min(0.72, x + L)
            eng = union(eng, line([(x, y), (xe, y)], 0.007, 0.5))
            x = xe + 0.015
        y += 0.032
    cv.add('#ffffff', shift(eng, 0.003, 0.004) * tab * 0.5)
    cv.mul(eng, 0.5)
    for x in (0.38, 0.62):
        cv.shape(ell(x, 0.775, 0.075), '#b4bcc8', bevel=0.02, depth=-1, gloss=0.4, shadow=0, outline=0.5)
        cv.mul(ring(x, 0.775, 0.055, 0.055, 0.008), 0.4)
        fig = union(ell(x, 0.745, 0.014), poly([(x - 0.022, 0.81), (x + 0.022, 0.81), (x + 0.01, 0.76), (x - 0.01, 0.76)]))
        cv.shape(fig, '#8a96a4', bevel=0.004, depth=-1, shadow=0, outline=0.3)
    return fin(cv, 'copper')


def hz_civic_balance_of_power():
    cv = Canvas(7236)
    K.interior(cv, '#031a0c', '#16603a', 0.5, 0.40)
    BR = hgrad('#fbd884', '#9a6a1c', 0.3, 0.7)
    cv.shape(poly([(0.33, 0.89), (0.67, 0.89), (0.58, 0.81), (0.42, 0.81)]), BR, bevel=0.014, gloss=0.7, shadow=0.55, outline=0.7, grad=0)
    cv.shape(rect(0.483, 0.21, 0.517, 0.82), hgrad('#fbd884', '#9a6a1c', 0.483, 0.517), bevel=0.01, gloss=0.8, shadow=0.45, outline=0.7, grad=0)
    cv.shape(rrect(0.11, 0.245, 0.89, 0.28, 0.012), BR, bevel=0.012, gloss=0.8, shadow=0.45, outline=0.7, grad=0)
    cv.shape(ell(0.5, 0.21, 0.035), '#f0c050', bevel=0.012, gloss=0.8, shadow=0.3, outline=0.7)
    cv.shape(poly([(0.48, 0.31), (0.52, 0.31), (0.5, 0.19)]), '#f8e0a0', bevel=0.004, shadow=0, outline=0.5)
    for px in (0.21, 0.79):
        cv.over('#3a2a10', lines([[(px, 0.27), (px - 0.105, 0.60)], [(px, 0.27), (px + 0.105, 0.60)]], 0.008))
        cv.shape(ell(px, 0.265, 0.018), '#f0c050', bevel=0.006, gloss=0.8, shadow=0, outline=0.6)
        cm, balls = crown_mask(px, 0.60, 0.13, 0.13, 3)
        cv.shape(cm, '#ffe060', bevel=0.01, gloss=0.85, shadow=0.35, outline=0.65)
        cv.shape(balls, '#fff6d0', bevel=0.005, gloss=0.9, shadow=0, outline=0.5, ow=0.005)
        cv.shape(ell(px, 0.575, 0.012), '#d8202a', bevel=0.004, gloss=0.9, shadow=0, outline=0.4, ow=0.004)
        pan = union(inter(ell(px, 0.60, 0.12, 0.075), band(0.60, 1)), rect(px - 0.12, 0.588, px + 0.12, 0.612))
        cv.shape(pan, hgrad('#fbd884', '#8a5a14', px - 0.12, px + 0.12), bevel=0.016, gloss=0.85, shadow=0.5, outline=0.7, grad=0)
    return fin(cv, 'copper')


def hz_civic_gunboat_diplomacy():
    cv = Canvas(7237)
    cv.fill(vgrad('#f2e09a', '#fbf2d2', 0.0, 0.70))
    cv.add('#fff8e0', rmask(0.78, 0.30, 0.5) ** 2 * 0.5)
    K.sea(cv, '#3a6aa8', 0.70)
    BK = '#141418'
    # smoke drawn first so the masts cross it
    sm = Z()
    for i, t in enumerate(np.linspace(0, 1, 9)):
        x = 0.58 - 0.50 * t
        y = 0.25 - 0.12 * t + 0.02 * math.sin(t * 7)
        sm = union(sm, ell(x, y, 0.035 + 0.05 * t, 0.03 + 0.03 * t))
    cv.over('#5a5a60', blur(sm, 0.012) * 0.85)
    cv.over('#8a8a90', blur(sub(sm, shift(sm, 0.0, 0.02)), 0.01) * 0.5)
    rig = Z()
    masts = (0.24, 0.40, 0.75)
    for x, h in zip(masts, (0.19, 0.15, 0.20)):
        rig = union(rig, line([(x, 0.64), (x, h)], 0.014))
        for yy, ww in ((h + 0.06, 0.08), (h + 0.16, 0.10), (h + 0.27, 0.11)):
            rig = union(rig, line([(x - ww, yy), (x + ww, yy)], 0.009))
    rig = union(rig, line([(0.24, 0.19), (0.12, 0.62)], 0.005), line([(0.75, 0.20), (0.95, 0.56)], 0.005), line([(0.24, 0.19), (0.40, 0.15)], 0.005),
                line([(0.40, 0.15), (0.75, 0.20)], 0.005), line([(0.88, 0.62), (0.98, 0.55)], 0.012))
    cv.over(BK, rig)
    cv.over(BK, rect(0.555, 0.28, 0.605, 0.64))
    cv.over(BK, inter(ell(0.49, 0.645, 0.13, 0.135), band(-1, 0.645)))
    cv.over('#4a4a52', union(*[line([(0.49, 0.64), (0.49 + 0.11 * math.cos(math.radians(a)), 0.64 + 0.115 * math.sin(math.radians(a)))], 0.006)
                               for a in (200, 230, 260, 290, 320, 340)]) * 0.8)
    hull = poly([(0.08, 0.60), (0.92, 0.60), (0.86, 0.72), (0.14, 0.72)])
    cv.over(BK, hull)
    cv.over('#3a3a40', line([(0.10, 0.625), (0.90, 0.625)], 0.006))
    cv.over('#2a4a7a', band(0.715, 0.74) * 0.6)
    cv.over('#e0ecf8', blur(lines([[(0.12, 0.73), (0.30, 0.735)], [(0.62, 0.735), (0.86, 0.73)]], 0.008), 0.004) * 0.7)
    return fin(cv, 'copper')


def shield(cv, x, y, r, col):
    cv.shape(ell(x, y, r), '#5a5e66', bevel=0.02, gloss=0.6, shadow=0.55, outline=0.75)
    cv.shape(ell(x, y, r - 0.022), rgrad(x - r * 0.3, y - r * 0.3, r * 1.4, lighten(col, 0.3), darken(col, 0.3)), bevel=0.03, gloss=0.5,
             shadow=0, outline=0.4, grad=0)
    cv.shape(ell(x, y, r * 0.30), '#c8ccd2', bevel=0.022, gloss=0.9, shadow=0.35, outline=0.65)


def hz_civic_collective_security():
    cv = Canvas(7238)
    K.interior(cv, '#141518', '#4a4c52', 0.5, 0.48)
    P = [(0.5, 0.32, '#2a5ad0'), (0.31, 0.64, '#eef0f2'), (0.69, 0.64, '#2a9a48')]
    r = 0.205
    for x, y, c in P:
        shield(cv, x, y, r, c)
    # cycle: blue lies over green as well (draw blue again only where it meets green)
    (ax, ay, ac), (bx, by, bc), (gx, gy, gc) = P
    d_g = np.sqrt((XN - gx) ** 2 + (YN - gy) ** 2)
    d_b = np.sqrt((XN - bx) ** 2 + (YN - by) ** 2)
    clip = ((d_g < d_b) & (YN < 0.62)).astype(np.float32)
    layer(cv, blur(clip, 0.004), lambda: shield(cv, ax, ay, r, ac))
    return fin(cv, 'copper')


def hz_civic_non_alignment():
    cv = Canvas(7239)
    cv.fill(rgrad(0.5, 0.45, 0.8, '#3a3e4a', '#121418'))
    for (x0, x1, tx0, tx1, c) in ((0.09, 0.37, 0.13, 0.41, '#d02a2a'), (0.63, 0.91, 0.59, 0.87, '#2a5ad0')):
        top = poly([(x0, 0.42), (x1, 0.42), (tx1, 0.33), (tx0, 0.33)])
        cv.mul(blur(shift(rect(x0, 0.33, x1, 0.88), 0.02, 0.03), 0.025), 0.5)
        cv.shape(top, lighten(c, 0.35), bevel=0.01, gloss=0.4, shadow=0, outline=0.6)
        cv.shape(rect(x0, 0.42, x1, 0.88), vgrad(c, darken(c, 0.35), 0.42, 0.88), bevel=0.02, gloss=0.4, shadow=0, outline=0.65, grad=0)
    road = poly([(0.40, 0.92), (0.60, 0.92), (0.535, 0.30), (0.465, 0.30)])
    cv.shape(road, vgrad('#d8dce4', '#ffffff', 0.3, 0.92), bevel=0.012, gloss=0.4, shadow=0.4, outline=0.6, grad=0)
    cv.shape(poly([(0.39, 0.32), (0.61, 0.32), (0.5, 0.11)]), '#ffffff', bevel=0.016, gloss=0.5, shadow=0.45, outline=0.65)
    cv.over('#8a909a', lines([[(0.5, 0.40), (0.5, 0.46)], [(0.5, 0.55), (0.5, 0.63)], [(0.5, 0.73), (0.5, 0.84)]], 0.012) * 0.9)
    return fin(cv, 'copper')


def hz_civic_soft_power():
    cv = Canvas(7240)
    K.interior(cv, '#36042c', '#b4207c', 0.5, 0.40)
    rings = Z()
    for r in (0.25, 0.33, 0.41):
        rings = union(rings, arc(0.5, 0.36, r, r, 140, 220, 0.016), arc(0.5, 0.36, r, r, -40, 40, 0.016))
    cv.glow(rings, '#ffffff', 0.02, 0.4)
    cv.shape(rings, '#ffffff', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.35, ow=0.006)
    SV = hgrad('#ffffff', '#7a8290', 0.38, 0.62)
    # yoke, stand and base
    cv.shape(arc(0.5, 0.40, 0.155, 0.17, 0, 180, 0.026), '#9aa2ae', bevel=0.01, gloss=0.8, shadow=0.45, outline=0.7)
    cv.shape(rect(0.485, 0.56, 0.515, 0.82), hgrad('#e8ecf0', '#6a7280', 0.485, 0.515), bevel=0.008, gloss=0.8, shadow=0.4, outline=0.7, grad=0)
    cv.shape(union(ell(0.5, 0.84, 0.17, 0.05), rect(0.33, 0.80, 0.67, 0.84)), SV, bevel=0.016, gloss=0.8, shadow=0.55, outline=0.7, grad=0)
    # the pill-shaped ribbon microphone
    cap = rrect(0.395, 0.14, 0.605, 0.55, 0.10)
    cv.shape(cap, SV, bevel=0.04, gloss=0.85, shadow=0.55, outline=0.75, grad=0)
    gr = Z()
    for y in np.arange(0.17, 0.54, 0.022):
        gr = union(gr, line([(0.39, y), (0.61, y)], 0.006))
    cv.mul(gr * inter(cap, sub(band(0, 1), band(0.325, 0.365))), 0.4)
    cv.shape(rect(0.39, 0.325, 0.61, 0.365), hgrad('#ffffff', '#8a929e', 0.39, 0.61), bevel=0.008, gloss=0.9, shadow=0.2, outline=0.6, grad=0)
    for x in (0.355, 0.645):
        cv.shape(ell(x, 0.40, 0.022), '#c8ced6', bevel=0.008, gloss=0.8, shadow=0.2, outline=0.6)
    return fin(cv, 'copper')


def hz_civic_solar_compact():
    cv = Canvas(7241)
    cv.fill(rgrad(0.5, 0.46, 0.8, '#161c12', '#000000'))
    K.stars(cv, 16)
    cx, cy = 0.5, 0.45
    for r, a in ((0.12, 300), (0.185, 40), (0.25, 200)):
        cv.over('#d8c070', ring(cx, cy, r, r, 0.008) * 0.85)
        t = math.radians(a)
        cv.shape(ell(cx + r * math.cos(t), cy + r * math.sin(t), 0.024), '#e8f0ff', bevel=0.008, gloss=0.8, shadow=0, outline=0.5)
    cv.glow(ell(cx, cy, 0.065), '#ffc030', 0.07, 1.0)
    cv.shape(ell(cx, cy, 0.065), rgrad(cx - 0.02, cy - 0.02, 0.09, '#fff8c0', '#e09018'), bevel=0.02, gloss=0.8, shadow=0, outline=0.5, grad=0)
    # open olive wreath, two branches meeting at the bottom
    LV = '#a8c878'
    for s in (-1, 1):
        a0, a1 = (100, 228) if s < 0 else (80, -48)
        cv.shape(arc(cx, 0.48, 0.355, 0.385, a0, a1, 0.014), '#8a9a58', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.5, ow=0.005)
        lv = Z()
        for t in np.linspace(0.08, 0.95, 7):
            a = math.radians(a0 + (a1 - a0) * t)
            x, y = cx + 0.355 * math.cos(a), 0.48 + 0.385 * math.sin(a)
            tang = -math.degrees(a) + (-90 if s < 0 else 90)
            for k in (-1, 1):
                ox, oy = 0.035 * math.cos(a) * k, 0.035 * math.sin(a) * k
                lv = union(lv, X.leaf(x + ox, y + oy, 0.105, tang + k * 30 * s))
        cv.shape(lv, vgrad('#d8ecb0', '#7a9a48', 0.1, 0.9), bevel=0.012, gloss=0.5, shadow=0.35, outline=0.6, grad=0)
    cv.shape(ell(0.47, 0.885, 0.018), '#d8c070', bevel=0.006, gloss=0.6, shadow=0.2, outline=0.5)
    cv.shape(ell(0.53, 0.885, 0.018), '#d8c070', bevel=0.006, gloss=0.6, shadow=0.2, outline=0.5)
    return fin(cv, 'copper')


ICONS = {k: v for k, v in list(globals().items()) if k.startswith('hz_civic_') and callable(v)}


def _chunk_sheets(keys, per=15):
    """Review sheets of at most `per` icons (true 64 px shown 2x, 48 px, 192 px preview): out/r7_ti_icon_N.png."""
    from PIL import ImageDraw as _D
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
    paths = []
    for si in range(0, len(keys), per):
        ch = keys[si:si + per]
        c = 5
        rows = (len(ch) + c - 1) // c
        sh_ = Image.new('RGB', (c * 340 + 8, rows * 222 + 8), (40, 40, 44))
        d = _D.Draw(sh_)
        for i, k in enumerate(ch):
            x, y = 8 + (i % c) * 340, 8 + (i // c) * 222
            try:
                sm = Image.open(os.path.join(out, 'png', k + '.png')).convert('RGB')
                bg = Image.open(os.path.join(out, 'big', k + '.png')).convert('RGB')
            except Exception:
                continue
            sh_.paste(sm.resize((128, 128), Image.NEAREST), (x, y))
            sh_.paste(sm.resize((48, 48), Image.LANCZOS), (x + 40, y + 140))
            sh_.paste(bg, (x + 136, y))
            d.text((x, y + 198), k[9:52], fill=(220, 220, 220))
        p = os.path.join(out, 'r7_ti_icon_%d.png' % (si // per + 1))
        sh_.save(p)
        paths.append(p)
    return paths


if __name__ == '__main__':
    from sheet import run
    run('icons_r7_ti', 'r7_ti', procs=3, cols=10)
    for p in _chunk_sheets(list(ICONS.keys())):
        print(p)
    print('R7TI_DONE')
