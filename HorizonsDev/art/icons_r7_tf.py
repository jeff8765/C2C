"""Horizons round 7 "Tapestry", batch TF: the Furrow (farming). Painter TF.

7 technology emblems (fin 'azure'), 9 buildings (bronze before the Industrial era, steel from it on) and
5 wonders (icon + splash from ONE scene function; World 'gold', National 'silver').

No letters or digits anywhere: where a brief asked for a letter N (nitrogen) the pictures show the N2 molecule
(two linked spheres) instead; the "numbered" plot posts are plain white posts; the IRRI laboratory has no flag.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r2_fw_a import rects, lines, ells, polys, glowdot, fig, bez, blade, birds
from icons_r6_outbound import human, rotf
from icons_r4_qa import cattle
import kit_people as KP
import kit_scenery as KS

ICON = (MODE == 'icon')


# ============================================================== helpers
def mw(a, b):
    """Mode-dependent size (thin things must survive the 6x reduction of an icon)."""
    return a if ICON else b


def ellpts(cx, cy, rx, ry, ang=0.0, n=18):
    """Points of an ellipse whose rx axis points at ang degrees (counter-clockwise on screen)."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    out = []
    for t in np.linspace(0, 2 * math.pi, n, endpoint=False):
        u, v = rx * math.cos(t), ry * math.sin(t)
        out.append((cx + u * ca + v * sa, cy - u * sa + v * ca))
    return out


def spiral(cx, cy, r0, r1, a0, a1, n=40):
    """Points of a spiral; angles in degrees clockwise on screen from +x."""
    out = []
    for i in range(n + 1):
        t = i / float(n)
        r = r0 + (r1 - r0) * t
        a = math.radians(a0 + (a1 - a0) * t)
        out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out


def _cum(path):
    d = [0.0]
    for i in range(1, len(path)):
        d.append(d[-1] + math.hypot(path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1]))
    return d


def at(path, t):
    """Point and unit tangent at fraction t of the length of a polyline."""
    d = _cum(path)
    L = d[-1] * min(1.0, max(0.0, t))
    for i in range(1, len(path)):
        if d[i] >= L or i == len(path) - 1:
            seg = (d[i] - d[i - 1]) or 1e-9
            f = min(1.0, max(0.0, (L - d[i - 1]) / seg))
            x = path[i - 1][0] + (path[i][0] - path[i - 1][0]) * f
            y = path[i - 1][1] + (path[i][1] - path[i - 1][1]) * f
            return x, y, (path[i][0] - path[i - 1][0]) / seg, (path[i][1] - path[i - 1][1]) / seg
    return path[-1][0], path[-1][1], 1.0, 0.0


def blade_pts(path, w0, w1=0.0):
    n = len(path)
    left, right = [], []
    for i, (x, y) in enumerate(path):
        a = path[max(0, i - 1)]
        b = path[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L, dx / L
        w = (w0 + (w1 - w0) * i / (n - 1)) / 2
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    return left + right[::-1]


def cbez(p0, p1, p2, p3, n=24):
    out = []
    for i in range(n + 1):
        t = i / float(n)
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def cyl(x0, x1, col, hi=0.3, amb=0.42, spec=0.3):
    """Colour field of a vertical cylinder spanning x0..x1, lit from the left."""
    t = np.clip((XN - x0) / max(1e-6, x1 - x0), 0, 1)
    u = t * 2 - 1
    nz = np.sqrt(np.clip(1 - u * u, 0, 1))
    lam = np.clip(-0.5 * u + 0.85 * nz, 0, 1)
    out = C(col) * (amb + (1 - amb) * lam)[..., None]
    out = out + spec * np.exp(-((t - hi) / 0.09) ** 2)[..., None]
    return np.clip(out, 0, 1)


def stonework(cv, mask, x0, x1, y0, y1, rowh, col, mortar, seed=0, bevel=None, ow=None, tint=0.25):
    """Fill mask with rows of rounded field stones."""
    rng = np.random.default_rng(seed)
    es = []
    y = y0
    while y < y1:
        h = rowh * (0.8 + 0.4 * rng.random())
        x = x0 - rng.random() * rowh
        while x < x1:
            w = rowh * (1.0 + 0.9 * rng.random())
            es.append((x + w / 2, y + h / 2, w / 2 * 0.93, h / 2 * 0.88))
            x += w
        y += h
    sm = ells(es, soft=0.8) * mask
    cv.over(mortar, mask)
    n = noise(cv.rng, 1.0 / max(rowh, 0.01), 2)
    colf = C(col) * (1 - tint / 2 + tint * n)[..., None]
    cv.shape(sm, np.clip(colf, 0, 1), bevel=bevel or rowh * 0.3, gloss=0.12, shadow=0, outline=0.3,
             ow=ow or mw(0.006, 0.003), grad=0.1)
    return sm


def ear_geom(path, g, awn=1.0, taper=0.4):
    """Wheat ear along path (base -> tip): two alternating sets of grain polygons and the awn segments."""
    d = _cum(path)
    L = d[-1]
    n = max(3, int(L / (g * 0.5)))
    A, B, aw = [], [], []
    for i in range(n):
        t = (i + 0.55) / n
        x, y, tx, ty = at(path, t)
        nx, ny = -ty, tx
        th = math.degrees(math.atan2(-ty, tx))
        k = 1 - taper * max(0.0, (t - 0.65) / 0.35)
        for sg in (-1, 1):
            ang = th - sg * 26
            ca, sa = math.cos(math.radians(ang)), -math.sin(math.radians(ang))
            gx = x + nx * sg * 0.24 * g * k + ca * 0.22 * g
            gy = y + ny * sg * 0.24 * g * k + sa * 0.22 * g
            pts = ellpts(gx, gy, 0.50 * g * k, 0.31 * g * k, ang, 14)
            (A if (i + (sg > 0)) % 2 == 0 else B).append(pts)
            if awn:
                a2 = math.radians(th - sg * 16)
                ex, ey = gx + ca * 0.45 * g * k, gy + sa * 0.45 * g * k
                aw.append(((ex, ey), (ex + math.cos(a2) * awn * 1.3 * g, ey - math.sin(a2) * awn * 1.3 * g)))
    x, y, tx, ty = at(path, 1.0)
    th = math.degrees(math.atan2(-ty, tx))
    A.append(ellpts(x + tx * 0.15 * g, y + ty * 0.15 * g, 0.42 * g * (1 - taper * 0.6), 0.26 * g, th, 14))
    if awn:
        aw.append(((x, y), (x + tx * awn * 1.5 * g, y + ty * awn * 1.5 * g)))
    return A, B, aw


def draw_ear(cv, path, g, col='#eab83c', awn=1.0, awncol=None, ow=None, rachis=True, sh=0.2):
    ow = ow or mw(0.009, 0.004)
    A, B, aw = ear_geom(path, g, awn)
    if rachis:
        cv.shape(line(path, g * 0.18), darken(col, 0.3), bevel=0, shadow=0, outline=0.3, ow=ow * 0.6)
    if aw:
        cv.shape(lines(aw, max(g * 0.07, mw(0.007, 0.0025))), awncol or lighten(col, 0.15), bevel=0, shadow=0.1,
                 outline=0.3, ow=ow * 0.5)
    cv.shape(polys(B), darken(col, 0.15), bevel=g * 0.22, gloss=0.3, shadow=sh, outline=0.55, ow=ow)
    cv.shape(polys(A), col, bevel=g * 0.22, gloss=0.45, shadow=0, outline=0.55, ow=ow)


def rice_geom(x, base, s, rng, nblades=7, npan=3, droop=1.0, spread=0.5, pan=True):
    """Rice clump: blade polygons, panicle stem polylines and grain polygons."""
    blades, stems, grains = [], [], []
    for i in range(nblades):
        a = (i / max(1, nblades - 1) - 0.5) * 2 * spread + (rng.random() - 0.5) * 0.2
        h = s * (0.75 + 0.3 * rng.random())
        ex, ey = x + a * s * 0.7, base - h
        blades.append(blade_pts(bez((x, base), (x + a * s * 0.12, base - h * 0.6), (ex + a * s * 0.18, ey + s * 0.10 * abs(a)), 12),
                                s * 0.06, 0.0))
    if pan:
        for j in range(npan):
            sd = 1 if j % 2 == 0 else -1
            top = (x + sd * s * (0.05 + 0.06 * j), base - s * (0.80 + 0.12 * rng.random()))
            stems.append(bez((x, base), (x + sd * s * 0.02, base - s * 0.5), top, 10))
            tip = (top[0] + sd * s * 0.30, top[1] + s * 0.32 * droop)
            main = bez(top, (top[0] + sd * s * 0.24, top[1] - s * 0.10), tip, 12)
            stems.append(main)
            for t in np.linspace(0.12, 1.0, 7):
                px, py, tx, ty = at(main, t)
                ang = math.degrees(math.atan2(-ty, tx))
                grains.append(ellpts(px, py, s * 0.036, s * 0.021, ang, 10))
                if t < 0.9:
                    bx, by = px + sd * s * 0.025, py + s * 0.075
                    stems.append([(px, py), (bx, by)])
                    grains.append(ellpts(bx, by + s * 0.01, s * 0.032, s * 0.019, -90 + sd * 15, 10))
    return blades, stems, grains


def draw_rice(cv, geoms, leaf='#4cb83a', grain='#e2b648', stemc='#9aa040', ow=None, sh=0.2):
    ow = ow or mw(0.008, 0.0035)
    bl, st, gr = [], [], []
    for (b, s_, g) in geoms:
        bl += b
        st += s_
        gr += g
    if bl:
        half = len(bl) // 2
        cv.shape(polys(bl[::2]), darken(leaf, 0.15), bevel=0.006, gloss=0.2, shadow=sh, outline=0.5, ow=ow)
        cv.shape(polys(bl[1::2]), leaf, bevel=0.006, gloss=0.3, shadow=0, outline=0.5, ow=ow)
    if st:
        cv.shape(lines(st, mw(0.010, 0.0035)), stemc, bevel=0, shadow=0, outline=0.35, ow=ow * 0.6)
    if gr:
        cv.shape(polys(gr), grain, bevel=0.005, gloss=0.4, shadow=0.15, outline=0.5, ow=ow * 0.8)


def hat(cv, kind, hx, hy, hr, col, d=1):
    ow = mw(0.006, 0.0028)
    if kind == 'top':
        m = union(rect(hx - hr * 0.8, hy - hr * 2.5, hx + hr * 0.8, hy - hr * 0.6), ell(hx, hy - hr * 0.62, hr * 1.35, hr * 0.28))
    elif kind == 'cone':
        m = poly([(hx - hr * 2.3, hy - hr * 0.25), (hx, hy - hr * 1.9), (hx + hr * 2.3, hy - hr * 0.25)])
    elif kind == 'straw':
        m = union(ell(hx, hy - hr * 0.55, hr * 1.9, hr * 0.4), ell(hx, hy - hr * 0.9, hr * 0.95, hr * 0.75) * (YN < hy - hr * 0.55))
    elif kind == 'board':
        m = union(poly([(hx - hr * 1.6, hy - hr * 1.1), (hx, hy - hr * 1.5), (hx + hr * 1.6, hy - hr * 1.1), (hx, hy - hr * 0.75)]),
                  rect(hx - hr * 0.85, hy - hr * 1.15, hx + hr * 0.85, hy - hr * 0.55))
    else:   # flat cap / bowler-ish
        m = union(ell(hx, hy - hr * 0.55, hr * 1.05, hr * 0.6) * (YN < hy - hr * 0.3), ell(hx + d * hr * 0.6, hy - hr * 0.38, hr * 0.75, hr * 0.2))
    cv.shape(m, col, bevel=hr * 0.3, gloss=0.3, shadow=0, outline=0.5, ow=ow)


def man(cv, cx, base, s, d=1, coat='#2a2a36', legs='#d8c8a0', skin='#e0b494', hair='#5a3a22', hatk='top', hatc='#1e1c20',
        arm=0, arm2=0, stride=0.0, lean=0.0, back=False, sh=0.25):
    m, hand, (hx, hy), hr = human(cv, cx, base, s, d, body=coat, skin=skin, hair=hair, arm=arm, arm2=arm2, stride=stride,
                                  lean=lean, back=back, legs=legs, sh=sh)
    if hatk:
        hat(cv, hatk, hx, hy, hr, hatc, d)
    return hand, (hx, hy), hr


def kneeler(cv, cx, base, s, d=1, shirt='#f2f2ee', pants='#3a4a5a', skin='#a87850', hatk='straw', hatc='#e6cc8a'):
    ow = mw(0.006, 0.003)
    lw = s * 0.085
    hip = (cx, base - s * 0.24)
    legs = lines([(hip, (cx + d * s * 0.04, base - s * 0.03), (cx - d * s * 0.18, base - s * 0.03)),
                   (hip, (cx + d * s * 0.20, base - s * 0.27), (cx + d * s * 0.19, base - s * 0.01))], lw)
    cv.shape(legs, pants, bevel=s * 0.02, gloss=0.15, shadow=0.25, outline=0.5, ow=ow)
    shp = (cx + d * s * 0.13, base - s * 0.58)
    torso = poly([(hip[0] - d * s * 0.08, hip[1] + s * 0.03), (hip[0] + d * s * 0.07, hip[1] + s * 0.03),
                  (shp[0] + d * s * 0.08, shp[1] + s * 0.03), (shp[0] - d * s * 0.09, shp[1] - s * 0.02)])
    cv.shape(torso, shirt, bevel=s * 0.03, gloss=0.2, shadow=0, outline=0.5, ow=ow)
    hx, hy, hr = shp[0] + d * s * 0.07, shp[1] - s * 0.09, s * 0.085
    cv.shape(KP.peg_m(hx, hy, hr, d), skin, bevel=s * 0.02, gloss=0.2, shadow=0, outline=0.45, ow=ow)
    KP.peg_face(cv, hx, hy, hr, d, skin, None)
    hand = (shp[0] + d * s * 0.25, base - s * 0.20)
    cv.shape(line([shp, (shp[0] + d * s * 0.16, shp[1] + s * 0.18), hand], s * 0.065), shirt, bevel=s * 0.015, shadow=0, outline=0.45, ow=ow)
    cv.shape(KP.hand_at(hand[0], hand[1], s * 0.035), skin, bevel=0.003, shadow=0, outline=0.3, ow=ow)
    if hatk:
        hat(cv, hatk, hx, hy, hr, hatc, d)
    return hand


def ram_side(cv, cx, base, s, d=-1, wool='#efe6cf', face='#1e1a18', horns=True, horn='#cdb07a', ow=None, sh=0.3, hk=1.0):
    """A ram in side view facing d (-1 left / +1 right); s = body length; base = hoof line."""
    ow = ow or mw(0.009, 0.004)
    f = lambda u: cx + d * u * s
    rng = np.random.default_rng(int(abs(cx * 1000 + base * 100)) + 7)
    lw = s * 0.07
    far = lines([((f(0.20), base - s * 0.32), (f(0.21), base - s * 0.01)), ((f(-0.20), base - s * 0.32), (f(-0.21), base - s * 0.01))], lw)
    cv.shape(far, darken(face, 0.3), bevel=0.003, gloss=0.2, shadow=sh, outline=0.5, ow=ow)
    by = base - s * 0.50
    es = [(cx, by, s * 0.44, s * 0.23)]
    for k in range(16):
        t = 2 * math.pi * k / 16.0
        es.append((cx + s * 0.42 * math.cos(t), by + s * 0.21 * math.sin(t), s * 0.075, s * 0.075))
    es.append((f(0.34), base - s * 0.66, s * 0.13, s * 0.12))
    es.append((f(-0.47), by - s * 0.05, s * 0.05, s * 0.06))
    wm = ells(es)
    cv.shape(wm, wool, bevel=s * 0.09, gloss=0.15, shadow=sh, outline=0.55, ow=ow)
    cv.mul(wm * np.clip((noise(cv.rng, 1.0 / (0.035 * s), 1) - 0.5) * 3, 0, 1), 0.16)
    near = lines([((f(0.30), base - s * 0.32), (f(0.31), base - s * 0.01)), ((f(-0.30), base - s * 0.32), (f(-0.31), base - s * 0.01))], lw)
    cv.shape(near, face, bevel=0.003, gloss=0.2, shadow=0, outline=0.5, ow=ow)
    hx, hy = f(0.52), base - s * 0.74
    hang = math.degrees(math.atan2(-0.75, d))
    head = union(polys([ellpts(hx + d * s * 0.05, hy + s * 0.04, s * 0.15, s * 0.075, hang)]), ell(hx - d * s * 0.01, hy - s * 0.01, s * 0.085, s * 0.075))
    ear = polys([ellpts(hx - d * s * 0.07, hy - s * 0.0, s * 0.075, s * 0.028, -15 if d < 0 else 195)])
    cv.shape(ear, face, bevel=0.003, gloss=0.2, shadow=0, outline=0.5, ow=ow)
    cv.shape(head, face, bevel=s * 0.04, gloss=0.3, shadow=0.15, outline=0.55, ow=ow)
    cv.shape(ell(hx - d * s * 0.04, hy - s * 0.075, s * 0.07, s * 0.045), wool, bevel=s * 0.02, gloss=0.2, shadow=0, outline=0.45, ow=ow)
    if horns:
        hcx, hcy = hx - d * s * 0.03, hy + s * 0.015
        th = [(-95 + 330 * t) for t in np.linspace(0, 1, 36)]
        pts = []
        for i, a in enumerate(th):
            t = i / 35.0
            r = s * hk * (0.105 + 0.03 * math.sin(math.pi * t) - 0.065 * t)
            aa = a if d < 0 else 180 - a
            pts.append((hcx + r * math.cos(math.radians(aa)), hcy + r * math.sin(math.radians(aa))))
        hm = poly(blade_pts(pts, s * 0.075 * hk, s * 0.024 * hk))
        cv.shape(hm, horn, bevel=s * 0.025, gloss=0.35, shadow=0.15, outline=0.55, ow=ow)
        rid = []
        for i in range(3, 34, 3):
            x, y, tx, ty = at(pts, i / 35.0)
            w = s * 0.04
            rid.append(((x - ty * w, y + tx * w), (x + ty * w, y - tx * w)))
        cv.over(darken(horn, 0.4), lines(rid, mw(0.006, 0.002)) * hm * 0.55)
    cv.add('#ffffff', ell(hx + d * s * 0.03, hy - s * 0.02, s * 0.012) * 0.7)
    return wm


def rosette(cv, x, y, r, col, button='#f2d26a', tails=True, ow=None):
    ow = ow or mw(0.008, 0.004)
    if tails:
        tl = []
        for sg in (-1, 1):
            tl.append([(x + sg * r * 0.05, y), (x + sg * r * 0.5, y), (x + sg * r * 0.88, y + r * 2.0),
                       (x + sg * r * 0.64, y + r * 1.78), (x + sg * r * 0.40, y + r * 2.05)])
        cv.shape(polys(tl), darken(col, 0.1), bevel=r * 0.08, gloss=0.3, shadow=0.3, outline=0.55, ow=ow)
    ruff = star(x, y, r, n=22, inner=0.86, rot=0.0)
    cv.shape(ruff, col, bevel=r * 0.18, gloss=0.35, shadow=0.3, outline=0.55, ow=ow)
    pl = [((x + r * 0.45 * math.cos(a), y + r * 0.45 * math.sin(a)), (x + r * 0.98 * math.cos(a), y + r * 0.98 * math.sin(a)))
          for a in np.linspace(0, 2 * math.pi, 44, endpoint=False)[::2]]
    cv.mul(lines(pl, mw(0.006, r * 0.03)) * ruff, 0.3)
    cv.shape(star(x, y, r * 0.68, n=16, inner=0.88, rot=0.1), lighten(col, 0.25), bevel=r * 0.1, gloss=0.3, shadow=0, outline=0.45, ow=ow)
    cv.shape(ell(x, y, r * 0.38), button, bevel=r * 0.15, gloss=0.7, shadow=0.15, outline=0.5, ow=ow)


def molecule(cv, cx, cy, r, col='#5ab4ff', bond='#f4f8ff', ow=None, ang=0.0, col2=None):
    """The N2 molecule: two spheres joined by a triple bond (stands in for the letter N)."""
    ow = ow or mw(0.008, 0.004)
    gap = r * 1.5
    P = rotf(cx, cy, ang)
    bl = [(P(-gap * 0.5 - r * 0.3, dy), P(gap * 0.5 + r * 0.3, dy)) for dy in (-r * 0.36, 0.0, r * 0.36)]
    cv.shape(lines(bl, max(r * 0.16, mw(0.008, 0.003))), bond, bevel=0, shadow=0.15, outline=0.45, ow=ow)
    for sx in (-1, 1):
        x, y = P(sx * (gap * 0.5 + r * 0.82), 0)
        cv.shape(ell(x, y, r), col if sx < 0 else (col2 or col), bevel=r * 0.6, gloss=0.7, shadow=0.2, outline=0.55, ow=ow)


def cow_field(cv, pts, s, cols=('#7a4a2a', '#2a2420', '#a8683a', '#5a3a26')):
    for i, (x, b, d, g) in enumerate(pts):
        cattle(cv, x, b, s, d=d, col=cols[i % len(cols)], graze=g)


def hurdle(cv, x0, x1, base, h, col='#b08a58', ow=None):
    """A wattle hurdle panel (woven hazel) between x0 and x1."""
    ow = ow or mw(0.006, 0.003)
    n = max(3, int((x1 - x0) / (h * 0.45)))
    stakes = [((x0 + (x1 - x0) * i / n, base), (x0 + (x1 - x0) * i / n, base - h)) for i in range(n + 1)]
    rails = [((x0, base - h * f), (x1, base - h * f)) for f in (0.2, 0.42, 0.64, 0.86)]
    cv.shape(lines(rails, h * 0.12), col, bevel=h * 0.04, gloss=0.2, shadow=0.25, outline=0.5, ow=ow)
    cv.shape(lines(stakes, h * 0.09), darken(col, 0.2), bevel=h * 0.03, gloss=0.2, shadow=0, outline=0.5, ow=ow)


def plough(cv, x, base, s, d=1, wood='#8a5a30', iron='#4a4a52', ow=None):
    """A Victorian iron-and-wood plough in side view, pointing d."""
    ow = ow or mw(0.008, 0.004)
    f = lambda u: x + d * u * s
    cv.shape(lines([((f(-0.05), base - s * 0.12), (f(-0.42), base - s * 0.55)), ((f(0.02), base - s * 0.16), (f(-0.36), base - s * 0.58))], s * 0.035),
             wood, bevel=s * 0.01, gloss=0.2, shadow=0.25, outline=0.5, ow=ow)
    cv.shape(line([(f(-0.16), base - s * 0.26), (f(0.25), base - s * 0.30), (f(0.55), base - s * 0.24)], s * 0.045), iron,
             bevel=s * 0.012, gloss=0.4, shadow=0.2, outline=0.5, ow=ow)
    mb = poly([(f(0.04), base - s * 0.27), (f(0.24), base - s * 0.07), (f(0.34), base), (f(-0.10), base), (f(-0.06), base - s * 0.16)])
    cv.shape(mb, lighten(iron, 0.15), bevel=s * 0.03, gloss=0.6, shadow=0.2, outline=0.55, ow=ow)
    cv.shape(ring(f(0.52), base - s * 0.09, s * 0.085, s * 0.085, s * 0.03), iron, bevel=s * 0.008, gloss=0.4, shadow=0.15, outline=0.5, ow=ow)
    cv.shape(line([(f(0.52), base - s * 0.09), (f(0.50), base - s * 0.25)], s * 0.025), iron, bevel=0, shadow=0, outline=0.4, ow=ow)


def plots(cv, hz, y_near, vx=0.5, kx=3.0, kz=0.0, tilt=0.0, pal=('#5a9a34',), seed=1, path=0.05, pathcol='#b8a878',
          haze='#dfe8ee', hazek=10.0, tex=0.25, streak=0.0, fade_near=None):
    """Fields on a ground plane seen in perspective. Plot boundaries are paths of width `path` (a fraction of a plot).
    kx = plots per unit of ground across, kz = plots per unit of depth (0 = long strips). Returns (u, v, iu, iv, mask)."""
    dy = np.maximum(YN - hz, 1e-3)
    z = 1.0 / dy
    xw = (XN - vx) * z
    if tilt:
        a = math.radians(tilt)
        xw, z2 = xw * math.cos(a) - z * math.sin(a), xw * math.sin(a) + z * math.cos(a)
    else:
        z2 = z
    u = xw * kx
    iu = np.floor(u).astype(np.int64)
    if kz:
        v = z2 * kz
        iv = np.floor(v).astype(np.int64)
    else:
        v = z2
        iv = np.zeros_like(iu)
    h = (iu * 374761393 + iv * 668265263 + seed * 1442695) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    P_ = np.stack([C(c) for c in pal])
    col = P_[(h % len(pal)).astype(int)]
    tx = noise(cv.rng, 40, 2)
    col = col * (1 - tex / 2 + tex * tx)[..., None]
    if streak:
        st = np.sin(u * 40 * math.pi) * 0.5 + 0.5
        col = col * (1 - streak * 0.5 + streak * st)[..., None]
    gu = np.hypot(*np.gradient(u)) + 1e-6
    du = np.abs(u - np.round(u))
    pm = np.clip((path - du) / gu + 0.5, 0, 1) * np.clip(1.2 - gu * 4, 0, 1)
    if kz:
        gv = np.hypot(*np.gradient(v)) + 1e-6
        dv = np.abs(v - np.round(v))
        pm = np.maximum(pm, np.clip((path - dv) / gv + 0.5, 0, 1) * np.clip(1.2 - gv * 4, 0, 1))
    col = col * (1 - pm[..., None]) + C(pathcol) * pm[..., None]
    hw = np.exp(-dy * hazek)[..., None]
    col = col * (1 - hw) + C(haze) * hw
    m = np.clip((YN - hz) * U + 0.5, 0, 1) * np.clip((y_near - YN) * U + 0.5, 0, 1)
    cv.over(np.clip(col, 0, 1), m)
    return u, v, iu, iv, m


def ground_xy(hz, vx, u, zv, kx, kz=1.0):
    """Screen point of ground coordinates (u across in plot units, zv depth in plot units) for plots() without tilt."""
    z = zv / kz
    return vx + (u / kx) / z, hz + 1.0 / z


# ============================================================== technology emblems
def hz_tech_terrace_farming():
    cv = Canvas(70101)
    K.parchment(cv, '#e4d2a2')
    tops = [(0.10, 0.34, 0.25), (0.34, 0.56, 0.39), (0.56, 0.76, 0.53), (0.76, 0.91, 0.67)]
    bot = 0.87
    pts = [(0.09, bot), (0.09, 0.30)]
    pts += [(0.12, 0.25)]
    for (x0, x1, y) in tops:
        pts += [(max(x0, 0.12), y), (x1, y)]
    pts += [(0.91, bot)]
    body = poly(pts)
    cv.shape(body, vgrad('#8c6038', '#5a3a22', 0.25, 0.87), bevel=0.03, gloss=0.1, shadow=0.4, outline=0.6)
    strata = np.clip((np.sin(YN * 70 + noise(cv.rng, 6, 2) * 8) - 0.55) * 2.5, 0, 1)
    cv.mul(body * strata, 0.22)
    peb = ells([(0.18, 0.62, 0.025, 0.016), (0.42, 0.74, 0.02, 0.013), (0.26, 0.80, 0.028, 0.016), (0.62, 0.81, 0.02, 0.012),
                (0.16, 0.42, 0.018, 0.012), (0.48, 0.58, 0.02, 0.012)])
    cv.shape(peb * body, '#a89a86', bevel=0.008, gloss=0.3, shadow=0, outline=0.4, ow=0.008)
    # stone retaining walls on each riser
    for i in range(len(tops)):
        x0, x1, y = tops[i]
        yn = tops[i + 1][2] if i + 1 < len(tops) else bot
        wm = rect(x1 - 0.05, y, x1 + 0.002, yn) * body
        stonework(cv, wm, x1 - 0.06, x1 + 0.01, y, yn, 0.034, '#a4a29a', '#55524c', seed=11 + i, bevel=0.01, ow=0.008)
    # green terrace tops with crop tufts
    gm = Z()
    for (x0, x1, y) in tops:
        gm = union(gm, rect(max(x0, 0.10), y - 0.012, x1, y + 0.032))
    gm = gm * body + rect(0.09, 0.24, 0.92, 0.88) * 0
    cv.shape(gm * body, '#5aa83c', bevel=0.012, gloss=0.25, shadow=0.15, outline=0.45, ow=0.008)
    tf = []
    for (x0, x1, y) in tops:
        for x in np.linspace(max(x0, 0.10) + 0.035, x1 - 0.075, 3 if x1 - x0 > 0.18 else 2):
            for dx, h in ((-0.018, 0.045), (0.0, 0.065), (0.018, 0.045)):
                tf.append(((x, y - 0.006), (x + dx, y - h)))
    cv.shape(lines(tf, 0.014), '#2f7a2a', bevel=0, shadow=0.1, outline=0.35, ow=0.006)
    # water spilling over each wall into the step below
    wl = []
    for i in range(len(tops) - 1):
        x0, x1, y = tops[i]
        yn = tops[i + 1][2]
        wl.append(bez((x1 - 0.02, y + 0.004), (x1 + 0.04, y + 0.006), (x1 + 0.035, yn + 0.004), 16))
    wm = lines(wl, 0.026)
    cv.glow(wm, '#7fd0ff', 0.02, 0.5)
    cv.shape(wm, '#3f9ee0', bevel=0.01, gloss=0.6, shadow=0, outline=0.45, ow=0.007)
    cv.add('#ffffff', lines([[(p[0] - 0.004, p[1]) for p in l] for l in wl], 0.007) * 0.7)
    pools = ells([(tops[i + 1][0] + 0.05, tops[i + 1][2] + 0.002, 0.045, 0.012) for i in range(len(tops) - 1)])
    cv.shape(pools, '#5fb8f0', bevel=0.004, gloss=0.7, shadow=0, outline=0.35, ow=0.006)
    return fin(cv, 'azure')


def hz_tech_horse_collar():
    cv = Canvas(70102)
    K.parchment(cv, '#dccaa0')
    outer = union(ell(0.5, 0.47, 0.24, 0.33), ell(0.5, 0.66, 0.28, 0.22))
    inner = union(ell(0.5, 0.52, 0.10, 0.23), ell(0.5, 0.66, 0.135, 0.15))
    collar = sub(outer, inner)
    cv.shape(collar, '#7a4424', bevel=0.09, depth=1.3, gloss=0.35, shadow=0.45, outline=0.65)
    pad = sub(union(ell(0.5, 0.52, 0.15, 0.27), ell(0.5, 0.66, 0.185, 0.19)), inner)
    cv.shape(pad, '#b47a48', bevel=0.04, gloss=0.3, shadow=0, outline=0.4, ow=0.008)
    st = [(0.5 + 0.205 * math.cos(a), 0.56 + 0.30 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
    cv.over('#4a2412', ells([(x, y, 0.007, 0.007) for (x, y) in st if y < 0.80]) * collar * 0.5)
    # wooden hames along both sides, iron terrets and trace hooks
    for sg in (-1, 1):
        p = bez((0.5 + sg * 0.15, 0.13), (0.5 + sg * 0.37, 0.50), (0.5 + sg * 0.20, 0.90), 20)
        hm = poly(blade_pts(p, 0.06, 0.045))
        cv.shape(hm, '#dcaa4c', bevel=0.022, gloss=0.5, shadow=0.35, outline=0.6)
        cv.over('#9a6a24', lines([[(x + sg * 0.008, y) for (x, y) in p[2:-2]]], 0.006) * hm * 0.5)
        cv.shape(ell(0.5 + sg * 0.15, 0.125, 0.028), '#e8c060', bevel=0.012, gloss=0.8, shadow=0.2, outline=0.55)
        tx, ty = 0.5 + sg * 0.265, 0.31
        cv.shape(ring(tx + sg * 0.025, ty - 0.02, 0.035, 0.035, 0.016), '#8a8e96', bevel=0.006, gloss=0.6, shadow=0.25, outline=0.55, ow=0.008)
        hx, hy = 0.5 + sg * 0.30, 0.58
        cv.shape(rrect(hx - 0.03, hy - 0.035, hx + 0.03, hy + 0.035, 0.01), '#7a7e86', bevel=0.01, gloss=0.5, shadow=0.2, outline=0.55, ow=0.008)
        cv.shape(arc(hx + sg * 0.05, hy, 0.03, 0.03, 90 + sg * 90, 270 + sg * 90 + 60 * sg, 0.015), '#8a8e96', bevel=0.004, gloss=0.5,
                 shadow=0.2, outline=0.55, ow=0.008)
    cv.shape(rrect(0.33, 0.135, 0.67, 0.175, 0.01), '#4a2a16', bevel=0.012, gloss=0.3, shadow=0.25, outline=0.6)
    cv.shape(rrect(0.46, 0.125, 0.54, 0.185, 0.008), '#9a9ea6', bevel=0.01, gloss=0.6, shadow=0.15, outline=0.6, ow=0.008)
    cv.shape(rrect(0.33, 0.86, 0.67, 0.89, 0.01), '#6a6e76', bevel=0.01, gloss=0.5, shadow=0.25, outline=0.6)
    return fin(cv, 'azure')


def hz_tech_selective_breeding():
    cv = Canvas(70103)
    K.parchment(cv, '#e6d6a8')
    # the pedigree scroll, curling, behind the ram
    P = rotf(0.70, 0.22, 18)
    sheet_ = polys([[P(-0.17, -0.07), P(0.17, -0.07), P(0.17, 0.07), P(-0.17, 0.07)]])
    cv.shape(sheet_, '#f4ead0', bevel=0.012, gloss=0.2, shadow=0.35, outline=0.55)
    cv.over('#8a7a5a', lines([(P(-0.12, v), P(0.10 - 0.05 * (i % 2), v)) for i, v in enumerate((-0.035, -0.012, 0.011, 0.034))], 0.007) * sheet_ * 0.6)
    for u in (-0.18, 0.18):
        cv.shape(polys([ellpts(*P(u, 0.0), 0.03, 0.085, 18 + 0.0, 18)]), '#e8dcb8', bevel=0.014, gloss=0.4, shadow=0.15, outline=0.55)
    sx, sy = P(0.10, 0.075)
    cv.shape(union(poly([(sx - 0.02, sy), (sx - 0.04, sy + 0.08), (sx - 0.015, sy + 0.065)]), poly([(sx + 0.01, sy), (sx + 0.025, sy + 0.08), (sx, sy + 0.068)])),
             '#c0302a', bevel=0.006, shadow=0.15, outline=0.5)
    cv.shape(ell(sx, sy, 0.03), '#b02a24', bevel=0.012, gloss=0.5, shadow=0.2, outline=0.55)
    # gilded plinth
    cv.shape(rrect(0.11, 0.77, 0.89, 0.87, 0.012), '#9a6a2a', bevel=0.02, gloss=0.4, shadow=0.4, outline=0.6)
    cv.shape(rrect(0.16, 0.70, 0.84, 0.78, 0.012), '#e0aa3c', bevel=0.022, gloss=0.6, shadow=0.2, outline=0.6)
    cv.add('#fff4c0', rect(0.18, 0.705, 0.82, 0.715) * 0.4)
    ram_side(cv, 0.53, 0.715, 0.66, d=-1, hk=1.3)
    return fin(cv, 'azure')


def hz_tech_mineral_fertilizers():
    cv = Canvas(70104)
    K.interior(cv, '#26303c', '#7a8c9e', cy=0.36)
    # dark soil mound
    soil = ell(0.52, 0.98, 0.62, 0.22)
    cv.shape(soil, '#3e2818', bevel=0.04, gloss=0.1, shadow=0.3, outline=0.5)
    cl = noise(cv.rng, 30, 2)
    cv.add('#7a5a3a', soil * np.clip((cl - 0.6) * 4, 0, 1) * 0.5)
    # the shoot
    sx, sy = 0.80, 0.80
    tip = (0.79, 0.52)
    cv.shape(line(bez((sx, sy + 0.02), (0.82, 0.66), tip), 0.024), '#4aa83a', bevel=0.008, shadow=0.2, outline=0.6)
    lf = union(X.leaf(tip[0] - 0.06, tip[1] - 0.02, 0.17, -40), X.leaf(tip[0] + 0.055, tip[1] - 0.045, 0.15, -140))
    cv.shape(lf, '#62cc4a', bevel=0.016, gloss=0.4, shadow=0.25, outline=0.6)
    # the sack, tipped over, mouth to the lower right
    P = rotf(0.36, 0.42, -32)
    outline_ = [(-0.24, 0.0), (-0.215, -0.11), (-0.10, -0.158), (0.04, -0.15), (0.12, -0.09), (0.205, -0.125), (0.205, 0.125),
                (0.12, 0.09), (0.04, 0.15), (-0.10, 0.158), (-0.215, 0.11)]
    sack = poly([P(u, v) for (u, v) in outline_])
    weave = (np.sin((XN + YN) * 260) * np.sin((XN - YN) * 260) * 0.5 + 0.5)
    sc = C('#dccb9e') * (0.92 + 0.12 * weave)[..., None]
    cv.shape(sack, np.clip(sc, 0, 1), bevel=0.06, gloss=0.15, shadow=0.45, outline=0.65)
    stripe = poly([P(-0.12, -0.2), P(-0.07, -0.2), P(-0.07, 0.2), P(-0.12, 0.2)]) * sack
    cv.over('#a8342a', stripe * 0.85)
    cv.mul(lines([(P(0.06, -0.11), P(0.14, -0.05)), (P(0.06, 0.11), P(0.14, 0.05)), (P(0.0, -0.06), P(0.12, -0.02))], 0.008) * sack, 0.35)
    mouth = polys([ellpts(*P(0.205, 0.0), 0.045, 0.13, -32, 24)])
    cv.shape(mouth, '#5a4a36', bevel=0.01, depth=-1, shadow=0, outline=0.55)
    cv.shape(polys([ellpts(*P(0.21, 0.015), 0.03, 0.10, -32, 20)]), '#f6f6f2', bevel=0.02, gloss=0.4, shadow=0, outline=0.3)
    # stream of white granules onto a pile
    mx, my = P(0.23, 0.02)
    path = bez((mx, my), (mx + 0.10, my + 0.02), (0.60, 0.74), 30)
    rng = cv.rng
    gs = []
    for k in range(70):
        t = rng.random() ** 0.8
        x, y, tx, ty = at(path, t)
        sp = 0.012 + 0.05 * t
        o = (rng.random() - 0.5) * 2 * sp
        r = 0.009 + 0.006 * rng.random()
        gs.append((x - ty * o, y + tx * o, r, r))
    pile = ell(0.60, 0.79, 0.15, 0.065) * (YN < 0.80)
    cv.shape(pile, '#ececE6', bevel=0.03, gloss=0.3, shadow=0.3, outline=0.55)
    for k in range(40):
        a = rng.random() * math.pi
        rr = rng.random() ** 0.5
        gs.append((0.60 + math.cos(a) * 0.14 * rr, 0.79 - math.sin(a) * 0.055 * rr, 0.009, 0.009))
    cv.shape(ells(gs), '#fbfbf8', bevel=0.006, gloss=0.6, shadow=0.2, outline=0.4, ow=0.007)
    return fin(cv, 'azure')


def hz_tech_nitrogen_fixation():
    cv = Canvas(70105)
    K.interior(cv, '#16202c', '#566e84', cy=0.40)
    # stand and legs
    cv.shape(rrect(0.20, 0.835, 0.66, 0.875, 0.01), '#4a525c', bevel=0.012, gloss=0.3, shadow=0.4, outline=0.6)
    cv.shape(rects([(0.29, 0.70, 0.32, 0.84), (0.405, 0.70, 0.435, 0.84), (0.52, 0.70, 0.55, 0.84)]), '#5a626c', bevel=0.008, gloss=0.3,
             shadow=0.25, outline=0.55)
    # outlet pipe and valve wheel (behind the glass)
    cv.shape(rect(0.55, 0.585, 0.72, 0.62), cyl(0.55, 0.72, '#9aa6b2') * 0 + vgrad('#c8d2dc', '#6a7682', 0.585, 0.62), bevel=0.008,
             gloss=0.4, shadow=0.3, outline=0.6)
    cv.shape(ring(0.635, 0.555, 0.04, 0.04, 0.014), '#c03a2a', bevel=0.005, gloss=0.5, shadow=0.2, outline=0.55, ow=0.008)
    cv.shape(line([(0.635, 0.555), (0.635, 0.59)], 0.012), '#8a929c', bevel=0, shadow=0, outline=0.4, ow=0.006)
    # the vessel
    body = union(rect(0.27, 0.24, 0.57, 0.70), ell(0.42, 0.245, 0.15, 0.075), ell(0.42, 0.70, 0.15, 0.055))
    cv.shape(body, cyl(0.27, 0.57, '#aeb8c4'), bevel=0.02, gloss=0.3, shadow=0.45, outline=0.65)
    for (y0, y1) in ((0.295, 0.34), (0.625, 0.665)):
        fl = rect(0.25, y0, 0.59, y1)
        cv.shape(fl, cyl(0.25, 0.59, '#8c96a2'), bevel=0.01, gloss=0.4, shadow=0.2, outline=0.6)
        cv.shape(ells([(x, (y0 + y1) / 2, 0.011, 0.011) for x in np.linspace(0.28, 0.56, 7)]), '#d8dee6', bevel=0.006, gloss=0.7,
                 shadow=0, outline=0.4, ow=0.006)
    molecule(cv, 0.42, 0.48, 0.05, '#4aa8ff', '#1a2c44', ang=40, ow=0.012)
    # pressure gauge on a stub
    cv.shape(rect(0.22, 0.37, 0.28, 0.39), '#8a929c', bevel=0.005, shadow=0.2, outline=0.5, ow=0.008)
    cv.shape(ell(0.19, 0.38, 0.065), '#2a2e34', bevel=0.012, gloss=0.5, shadow=0.35, outline=0.6)
    cv.shape(ell(0.19, 0.38, 0.05), '#f2f0e8', bevel=0.008, gloss=0.3, shadow=0, outline=0.3)
    tk = [((0.19 + 0.04 * math.cos(math.radians(a)), 0.38 + 0.04 * math.sin(math.radians(a))),
           (0.19 + 0.05 * math.cos(math.radians(a)), 0.38 + 0.05 * math.sin(math.radians(a)))) for a in range(135, 406, 45)]
    cv.over('#2a2a2a', lines(tk, 0.008) * 0.8)
    cv.shape(line([(0.19, 0.38), (0.225, 0.355)], 0.009), '#d0302a', bevel=0, shadow=0, outline=0.3, ow=0.005)
    # glass outlet with ice-blue drops into a beaker
    gpath = [(0.715, 0.60), (0.76, 0.60), (0.775, 0.62), (0.78, 0.66), (0.78, 0.69)]
    gm = line(gpath, 0.032)
    cv.over('#cfeaf8', gm * 0.55)
    cv.over('#3a5a74', np.clip(blur(gm, 0.004) * 2 - gm * 1.4, 0, 1) * 0.8)
    cv.add('#ffffff', line([(p[0] - 0.006, p[1] - 0.006) for p in gpath[:3]], 0.006) * 0.6)
    for (y, r) in ((0.725, 0.016), (0.765, 0.012)):
        dm = X.drop(0.78, y, r * 2.6)
        cv.glow(dm, '#9fe8ff', 0.015, 0.6)
        cv.shape(dm, '#8fdcff', bevel=0.008, gloss=0.8, shadow=0, outline=0.45, ow=0.007)
    bk = poly([(0.70, 0.80), (0.86, 0.80), (0.85, 0.875), (0.71, 0.875)])
    cv.over('#d8eef8', bk * 0.4)
    cv.over('#7fd4ff', bk * (YN > 0.835) * 0.8)
    cv.over('#2a4a64', np.clip(blur(bk, 0.004) * 2 - bk * 1.4, 0, 1) * 0.8)
    cv.add('#ffffff', rect(0.715, 0.81, 0.725, 0.865) * 0.5)
    return fin(cv, 'azure')


def hz_tech_green_revolution():
    cv = Canvas(70106)
    cv.fill(vgrad('#3f86d0', '#e8eccf', 0.0, 0.95))
    cv.add('#fff4c8', rgrad(0.72, 0.22, 0.45, '#ffffff', '#000000')[..., 0] * 0.35)
    cv.shape(ell(0.55, 1.0, 0.55, 0.13), '#5a3e24', bevel=0.03, gloss=0.1, shadow=0.2, outline=0.5)
    cv.over('#6aa8d8', ell(0.62, 0.90, 0.20, 0.035) * 0.8)
    rng = np.random.default_rng(5)
    g = rice_geom(0.62, 0.89, 0.42, rng, nblades=8, pan=False, spread=0.55)
    draw_rice(cv, [g], leaf='#46c83a')
    # the stalk and the short, heavy ear curving over the seedling
    stalk = bez((0.24, 0.95), (0.27, 0.55), (0.37, 0.34), 20)
    cv.shape(line(stalk, 0.03), '#c89a3a', bevel=0.01, gloss=0.3, shadow=0.3, outline=0.6)
    lf = poly(blade_pts(bez((0.26, 0.72), (0.15, 0.62), (0.13, 0.48), 14), 0.045, 0.0))
    cv.shape(lf, '#b8a840', bevel=0.012, gloss=0.3, shadow=0.25, outline=0.55)
    draw_ear(cv, bez((0.37, 0.35), (0.50, 0.14), (0.68, 0.33), 30), 0.078, '#eab634', awn=0.45)
    return fin(cv, 'azure')


def hz_tech_precision_agriculture():
    cv = Canvas(70107)
    cv.fill(vgrad('#0c1628', '#1c3452'))
    cx, cy, r = 0.48, 0.56, 0.33
    disc = ell(cx, cy, r, soft=1.0)
    a = math.radians(32)
    w = (XN * math.cos(a) + YN * math.sin(a)) * 46
    rows = (np.sin(w) * 0.5 + 0.5)
    zones = noise(cv.rng, 4, 2)
    base = C('#3c9638') * (1 - zones[..., None] * 0.6) + C('#8cc84a') * (zones[..., None] * 0.6)
    field = base * (0.80 + 0.30 * rows)[..., None]
    cv.over(np.clip(field, 0, 1), disc)
    cv.mul(disc * np.clip((np.hypot(XN - cx, YN - cy) / r - 0.6) * 2.2, 0, 1), 0.45)
    cell = 0.075
    dx = np.abs(((XN - cx) / cell) - np.round((XN - cx) / cell)) * cell
    dy_ = np.abs(((YN - cy) / cell) - np.round((YN - cy) / cell)) * cell
    gm = np.clip(1 - np.minimum(dx, dy_) / 0.004, 0, 1) * disc
    cv.add('#58f0ff', gm * 0.55)
    cv.over('#ffd84a', rect(cx - cell * 1.5, cy - cell * 0.5, cx - cell * 0.5, cy + cell * 0.5, soft=1.0) * 0.45)
    # reticle
    rim = ring(cx, cy, r, r, 0.022)
    cv.shape(rim, '#e8faff', bevel=0.008, gloss=0.5, shadow=0.3, outline=0.6)
    cv.shape(ring(cx, cy, r * 0.42, r * 0.42, 0.011), '#e8faff', bevel=0, gloss=0, shadow=0.2, outline=0.5)
    ch = [((cx - r, cy), (cx - r * 0.2, cy)), ((cx + r * 0.2, cy), (cx + r, cy)), ((cx, cy - r), (cx, cy - r * 0.2)), ((cx, cy + r * 0.2), (cx, cy + r))]
    cv.shape(lines(ch, 0.014), '#e8faff', bevel=0, shadow=0.2, outline=0.55, ow=0.008)
    tk = [((cx + r * 1.03 * math.cos(t), cy + r * 1.03 * math.sin(t)), (cx + r * 1.12 * math.cos(t), cy + r * 1.12 * math.sin(t)))
          for t in np.linspace(0, 2 * math.pi, 16, endpoint=False) if abs(math.sin(2 * t)) > 0.3]
    cv.shape(lines(tk, 0.012), '#9ff0ff', bevel=0, shadow=0, outline=0.4, ow=0.006)
    cv.shape(ell(cx, cy, 0.016), '#ff5a4a', bevel=0.006, gloss=0.6, shadow=0, outline=0.5, ow=0.006)
    # the satellite and its beam
    sx, sy = 0.80, 0.17
    cv.add('#58f0ff', poly([(sx - 0.01, sy + 0.02), (sx + 0.01, sy + 0.02), (cx + 0.06, cy - 0.02), (cx - 0.02, cy - 0.06)], soft=3) * 0.18)
    P = rotf(sx, sy, -20)
    pan = polys([[P(-0.15, -0.025), P(-0.045, -0.025), P(-0.045, 0.025), P(-0.15, 0.025)], [P(0.045, -0.025), P(0.15, -0.025), P(0.15, 0.025), P(0.045, 0.025)]])
    cv.shape(pan, '#2a4fb3', bevel=0.006, gloss=0.6, shadow=0.2, outline=0.6, ow=0.008)
    cv.over('#8ab0ff', lines([(P(u, -0.025), P(u, 0.025)) for u in (-0.115, -0.08, 0.08, 0.115)], 0.005) * pan * 0.6)
    cv.shape(polys([[P(-0.045, -0.04), P(0.045, -0.04), P(0.045, 0.04), P(-0.045, 0.04)]]), '#e8c050', bevel=0.012, gloss=0.6, shadow=0.2, outline=0.6)
    return fin(cv, 'azure')


# ============================================================== buildings
def _qollqa(cv, cx, base, r, h, roofh, seed=0):
    yt = base - h
    wall = union(rect(cx - r, yt, cx + r, base), ell(cx, base, r, r * 0.25))
    cv.mul(blur(shift(wall, 0.02, 0.01), 0.015), 0.4)
    cv.shape(wall, '#9a968c', bevel=0.004, gloss=0, shadow=0, outline=0.6, ow=mw(0.012, 0.004))
    sm = stonework(cv, wall, cx - r, cx + r, yt, base + r * 0.25, max(0.022, h * 0.17), '#b4ae9e', '#5a564e', seed=seed,
                   bevel=max(0.006, h * 0.04), tint=0.35)
    cv.mul(wall * np.clip(np.abs(XN - cx) / r, 0, 1) ** 2.2 * (XN > cx - r * 0.3), 0.5)
    cv.over('#2a2420', rect(cx - r * 0.16, yt + h * 0.28, cx + r * 0.16, yt + h * 0.62) * 0.9)
    roof = union(poly([(cx - r * 1.2, yt + h * 0.06), (cx, yt - roofh), (cx + r * 1.2, yt + h * 0.06)]), ell(cx, yt + h * 0.04, r * 1.2, r * 0.22))
    th = noise(cv.rng, 1.0 / max(r * 0.12, 0.004), 1)
    rc = C('#ddb85a') * (0.85 + 0.25 * th)[..., None]
    cv.shape(roof, np.clip(rc, 0, 1), bevel=r * 0.12, gloss=0.15, shadow=0.35, outline=0.6, ow=mw(0.012, 0.004))
    st = [((cx, yt - roofh), (cx + r * 1.2 * math.cos(math.radians(a)), yt + h * 0.04 + r * 0.22 * math.sin(math.radians(a)))) for a in range(10, 171, 14)]
    cv.mul(lines(st, mw(0.006, 0.002)) * roof, 0.25)
    cv.mul(roof * np.clip((XN - cx) / (r * 1.2), 0, 1) ** 1.5, 0.35)
    cv.shape(ell(cx, yt - roofh + r * 0.04, r * 0.07, r * 0.09), '#b08a3a', bevel=0.004, shadow=0, outline=0.5, ow=mw(0.008, 0.003))


def hz_qollqa_storehouses():
    cv = Canvas(70201)
    K.sky(cv, 'day', horizon=0.62, clouds=0.25)
    K.mountains(cv, 0.50, '#6f7f92', n=3, height=0.28)
    K.hills(cv, 0.47, '#4f8a42', amp=0.04)
    slope = poly([(XMIN, 0.60), (0.2, 0.55), (0.6, 0.47), (XMAX, 0.40), (XMAX, 1.0), (XMIN, 1.0)], soft=1.0)
    cv.over(vgrad('#6aa84a', '#3e7a34', 0.40, 0.8), slope)
    _qollqa(cv, 0.84, 0.52, 0.075, 0.09, 0.12, seed=3)
    _qollqa(cv, 0.12, 0.60, 0.05, 0.065, 0.085, seed=4)
    # the terrace edge: a retaining wall of fitted stones under a grass lip
    tw = rect(XMIN, 0.78, XMAX, 1.0)
    stonework(cv, tw, XMIN, XMAX, 0.78, 1.0, 0.05, '#a8a294', '#4e4a42', seed=8, tint=0.3)
    cv.shape(rect(XMIN, 0.755, XMAX, 0.79), '#5e9a44', bevel=0.012, gloss=0.2, shadow=0.35, outline=0.5)
    _qollqa(cv, 0.45, 0.775, 0.21, 0.25, 0.30, seed=5)
    return fin(cv, 'bronze')


def hz_farrier():
    cv = Canvas(70202)
    K.interior(cv, '#120b07', '#5c3418', cx=0.42, cy=0.52)
    cv.add('#ff7a20', rgrad(0.10, 0.95, 0.6, '#ffffff', '#000000')[..., 0] * 0.25)
    # anvil
    anv = poly([(0.10, 0.615), (0.30, 0.595), (0.82, 0.595), (0.82, 0.665), (0.66, 0.68), (0.61, 0.76), (0.72, 0.80), (0.75, 0.87),
                (0.29, 0.87), (0.32, 0.80), (0.43, 0.76), (0.40, 0.68), (0.30, 0.67), (0.19, 0.645)])
    cv.shape(anv, '#3e3e46', bevel=0.03, gloss=0.4, shadow=0.5, outline=0.7)
    cv.add('#c8ccd8', rect(0.30, 0.597, 0.82, 0.607) * 0.45)
    cv.add('#ff9a3a', rect(0.30, 0.60, 0.82, 0.67) * anv * rgrad(0.52, 0.60, 0.25, '#ffffff', '#000000')[..., 0] * 0.45)
    # glowing horseshoe
    hs = rot(arc(0.40, 0.34, 0.15, 0.17, 125, 415, 0.08), 22, 0.40, 0.34)
    cv.glow(hs, '#ff7a1a', 0.06, 1.0)
    cv.shape(hs, rgrad(0.40, 0.30, 0.25, '#ffe27a', '#f0601a'), bevel=0.03, gloss=0.6, shadow=0.3, outline=0.55)
    holes = []
    for a in (160, 195, 230, 310, 345, 380):
        t = math.radians(a)
        holes.append((0.40 + 0.15 * math.cos(t), 0.34 + 0.17 * math.sin(t), 0.011, 0.011))
    cv.over('#8a2a08', rot(ells(holes), 22, 0.40, 0.34) * 0.9)
    # hammer crossing it
    hstart, hend = (0.15, 0.58), (0.68, 0.22)
    cv.shape(line([hstart, hend], 0.045), '#8a5630', bevel=0.016, gloss=0.3, shadow=0.45, outline=0.65)
    cv.shape(line([hstart, (0.27, 0.50)], 0.052), '#4a2a16', bevel=0.016, gloss=0.3, shadow=0, outline=0.6)
    cv.mul(lines([((0.18 + 0.022 * i, 0.555 - 0.015 * i), (0.20 + 0.022 * i, 0.585 - 0.015 * i)) for i in range(5)], 0.006), 0.4)
    ang = math.degrees(math.atan2(-(hend[1] - hstart[1]), hend[0] - hstart[0]))
    P = rotf(hend[0], hend[1], ang + 90)
    head = polys([[P(-0.13, -0.045), P(0.10, -0.045), P(0.13, -0.035), P(0.13, 0.035), P(0.10, 0.045), P(-0.13, 0.045)]])
    cv.shape(head, '#6a6e78', bevel=0.022, gloss=0.6, shadow=0.4, outline=0.65)
    # sparks
    rng = cv.rng
    sp = []
    for k in range(26):
        a = math.radians(-160 + 140 * rng.random())
        d0, d1 = 0.03 + 0.05 * rng.random(), 0.10 + 0.20 * rng.random()
        ox, oy = 0.50, 0.56
        sp.append(((ox + d0 * math.cos(a), oy + d0 * math.sin(a)), (ox + d1 * math.cos(a), oy + d1 * math.sin(a) + 0.04 * (d1 ** 2) * 10)))
    sm = lines(sp, 0.008)
    cv.glow(sm, '#ff9a2a', 0.02, 0.9)
    cv.add('#ffe08a', sm)
    return fin(cv, 'bronze')


def _ram_head_front(cv, cx, cy, k=1.0):
    s = lambda v: v * k
    wool = '#efe4c8'
    fleece = [(cx, cy + s(0.40), s(0.30), s(0.17))]
    for t in np.linspace(math.pi, 2 * math.pi, 9):
        fleece.append((cx + s(0.28) * math.cos(t), cy + s(0.40) + s(0.15) * math.sin(t), s(0.07), s(0.07)))
    fm = ells(fleece)
    cv.shape(fm, wool, bevel=s(0.06), gloss=0.15, shadow=0.35, outline=0.6)
    cv.mul(fm * np.clip((noise(cv.rng, 34 / k, 1) - 0.5) * 3, 0, 1), 0.15)
    # ears under the horns
    for sg in (-1, 1):
        cv.shape(polys([ellpts(cx + sg * s(0.17), cy + s(0.04), s(0.085), s(0.032), -sg * 18)]), '#e8d8bc', bevel=s(0.015), gloss=0.2,
                 shadow=0.2, outline=0.55)
    face = union(ell(cx, cy - s(0.02), s(0.115), s(0.12)), poly([(cx - s(0.11), cy), (cx + s(0.11), cy), (cx + s(0.068), cy + s(0.23)),
                                                                   (cx - s(0.068), cy + s(0.23))]), ell(cx, cy + s(0.23), s(0.072), s(0.06)))
    cv.shape(face, '#f4ecda', bevel=s(0.05), gloss=0.25, shadow=0.3, outline=0.6)
    cv.mul(face * np.clip(np.abs(XN - cx) / s(0.12), 0, 1) ** 2, 0.25)
    cv.over('#c8a49a', ell(cx, cy + s(0.255), s(0.05), s(0.03)) * 0.9)
    cv.over('#4a2a26', ells([(cx - s(0.025), cy + s(0.255), s(0.012), s(0.008)), (cx + s(0.025), cy + s(0.255), s(0.012), s(0.008))]))
    for sg in (-1, 1):
        ex, ey = cx + sg * s(0.075), cy + s(0.02)
        cv.shape(ell(ex, ey, s(0.024), s(0.018)), '#d8a040', bevel=0.004, gloss=0.6, shadow=0, outline=0.6, ow=mw(0.008, 0.004))
        cv.over('#1a1410', rect(ex - s(0.018), ey - s(0.005), ex + s(0.018), ey + s(0.005)))
    poll = [(cx + s(0.10) * math.cos(t), cy - s(0.12) + s(0.05) * math.sin(t), s(0.05), s(0.045)) for t in np.linspace(math.pi, 2 * math.pi, 6)]
    cv.shape(ells(poll), wool, bevel=s(0.03), gloss=0.15, shadow=0.15, outline=0.5)
    # curled horns
    for sg in (-1, 1):
        hcx, hcy = cx + sg * s(0.165), cy - s(0.06)
        pts = []
        for i, t in enumerate(np.linspace(0, 1, 40)):
            a = -55 - 345 * t
            r = s(0.115 - 0.07 * t)
            aa = a if sg < 0 else 180 - a
            pts.append((hcx + r * math.cos(math.radians(aa)), hcy + r * math.sin(math.radians(aa))))
        hm = poly(blade_pts(pts, s(0.075), s(0.022)))
        cv.shape(hm, '#d4b37e', bevel=s(0.025), gloss=0.4, shadow=0.3, outline=0.6)
        rid = []
        for i in range(2, 38, 3):
            x, y, tx, ty = at(pts, i / 39.0)
            w = s(0.04)
            rid.append(((x - ty * w, y + tx * w), (x + ty * w, y - tx * w)))
        cv.over('#7a5a30', lines(rid, mw(0.007, 0.0025)) * hm * 0.5)


def hz_pedigree_stock_farm():
    cv = Canvas(70203)
    K.sky(cv, 'day', ground='#5aa040', horizon=0.62, clouds=0.3)
    K.hills(cv, 0.58, '#4a8a3c', amp=0.03)
    cv.shape(lines([((XMIN, 0.52), (XMAX, 0.52)), ((XMIN, 0.60), (XMAX, 0.60))], 0.022), '#9a7448', bevel=0.006, gloss=0.2, shadow=0.3, outline=0.5)
    posts = [(x - 0.016, 0.47, x + 0.016, 0.66) for x in np.arange(XMIN + 0.05, XMAX, 0.24)]
    cv.shape(rects(posts), '#8a6438', bevel=0.008, gloss=0.2, shadow=0.3, outline=0.55)
    _ram_head_front(cv, 0.37, 0.47, 1.05)
    rosette(cv, 0.77, 0.27, 0.115, '#d42a2a', '#f2d26a')
    return fin(cv, 'bronze')


def hz_agricultural_show_ground():
    cv = Canvas(70204)
    K.sky(cv, 'day', ground='#52a443', horizon=0.64, clouds=0.3)
    tl = ells([(x, 0.62, 0.06, 0.05) for x in np.arange(XMIN, XMAX + 0.1, 0.09)])
    cv.shape(tl, '#3a7a36', bevel=0.02, gloss=0.1, shadow=0.1, outline=0.4)
    # the striped show marquee
    tcx = 0.70
    walls = rect(0.52, 0.49, 0.88, 0.67)
    stripes = (np.floor((XN - 0.52) / 0.045) % 2)
    wc = C('#2e8a4a') * (1 - stripes[..., None]) + C('#f6f6f0') * stripes[..., None]
    cv.shape(walls, wc, bevel=0.006, gloss=0.1, shadow=0.35, outline=0.6)
    cv.over('#1e2a20', poly([(0.67, 0.67), (0.70, 0.56), (0.73, 0.67)]) * 0.9)
    roof = poly([(0.48, 0.51), (tcx, 0.30), (0.92, 0.51)])
    ang = np.arctan2(XN - tcx, YN - 0.30)
    rs = (np.floor(ang / 0.16) % 2)
    rc = C('#2e8a4a') * (1 - rs[..., None]) + C('#f6f6f0') * rs[..., None]
    cv.shape(roof, rc, bevel=0.012, gloss=0.2, shadow=0.3, outline=0.6)
    val = ells([(x, 0.51, 0.024, 0.022) for x in np.arange(0.50, 0.92, 0.045)]) * (YN > 0.505)
    cv.shape(val, '#2e8a4a', bevel=0.005, gloss=0.2, shadow=0, outline=0.5, ow=0.008)
    cv.shape(line([(tcx, 0.31), (tcx, 0.21)], 0.012), '#5a4a3a', bevel=0, shadow=0, outline=0.4, ow=0.006)
    cv.shape(poly([(tcx + 0.004, 0.21), (tcx + 0.10, 0.235), (tcx + 0.004, 0.26)]), '#f2c83a', bevel=0.006, gloss=0.3, shadow=0.2, outline=0.5)
    # white post-and-rail fence in front, the rosette pinned to its post
    cv.shape(lines([((XMIN, 0.58), (XMAX, 0.58)), ((XMIN, 0.76), (XMAX, 0.76))], 0.035), '#f4f4f0', bevel=0.012, gloss=0.3, shadow=0.4, outline=0.6)
    cv.shape(rect(0.85, 0.50, 0.90, 0.92), '#eeeee8', bevel=0.012, gloss=0.3, shadow=0.4, outline=0.6)
    post = union(rect(0.28, 0.30, 0.40, 0.94), poly([(0.28, 0.30), (0.34, 0.26), (0.40, 0.30)]))
    cv.shape(post, cyl(0.28, 0.40, '#f6f6f2'), bevel=0.014, gloss=0.3, shadow=0.45, outline=0.65)
    rosette(cv, 0.34, 0.42, 0.155, '#2a5ad8', '#f6f2e6')
    return fin(cv, 'bronze')


def hz_soil_analysis_laboratory():
    cv = Canvas(70205)
    cv.fill(vgrad('#e2eaf0', '#a8b8c6', 0.0, 0.8))
    tiles = np.clip(1 - np.minimum(np.abs(((XN / 0.12) % 1) - 0.5), np.abs(((YN / 0.12) % 1) - 0.5)) * 0, 0, 1)
    gx = np.abs(XN / 0.12 - np.round(XN / 0.12)) * 0.12
    gy = np.abs(YN / 0.12 - np.round(YN / 0.12)) * 0.12
    cv.mul(np.clip(1 - np.minimum(gx, gy) / 0.003, 0, 1) * (YN < 0.80), 0.12)
    cv.shape(band(0.80, 1.02), vgrad('#6a7480', '#3a424c', 0.80, 1.0), bevel=0.01, gloss=0.3, shadow=0, outline=0.5)
    cv.add('#ffffff', band(0.80, 0.81) * 0.4)
    # test tube in a small rack
    cv.shape(rrect(0.64, 0.74, 0.88, 0.80, 0.01), '#9aa6b2', bevel=0.012, gloss=0.4, shadow=0.4, outline=0.6)
    cv.shape(rects([(0.65, 0.52, 0.675, 0.76), (0.845, 0.52, 0.87, 0.76)]), '#8a96a2', bevel=0.006, gloss=0.4, shadow=0.2, outline=0.55)
    tube = union(rect(0.725, 0.30, 0.795, 0.70), ell(0.76, 0.70, 0.035, 0.035))
    cv.over('#cfe8f4', tube * 0.45)
    liq = tube * (YN > 0.52)
    cv.over('#3fa8c8', liq * 0.9)
    cv.add('#bff0ff', ell(0.76, 0.52, 0.035, 0.008) * 0.6)
    cv.over('#2a4458', np.clip(blur(tube, 0.004) * 2 - tube * 1.4, 0, 1) * 0.85)
    cv.add('#ffffff', rect(0.733, 0.32, 0.743, 0.68) * 0.55)
    cv.shape(rrect(0.715, 0.285, 0.805, 0.31, 0.008), '#dfe8ee', bevel=0.006, gloss=0.4, shadow=0, outline=0.5, ow=0.008)
    cv.shape(rect(0.64, 0.52, 0.88, 0.55), '#9aa6b2', bevel=0.008, gloss=0.4, shadow=0.25, outline=0.55)
    # the flask of layered soil with a seedling growing out of its neck
    cx = 0.40
    fl = poly([(cx - 0.055, 0.30), (cx + 0.055, 0.30), (cx + 0.055, 0.46), (cx + 0.26, 0.79), (cx + 0.24, 0.82), (cx - 0.24, 0.82),
               (cx - 0.26, 0.79), (cx - 0.055, 0.46)])
    inner = poly([(cx - 0.04, 0.31), (cx + 0.04, 0.31), (cx + 0.04, 0.465), (cx + 0.235, 0.79), (cx + 0.22, 0.805), (cx - 0.22, 0.805),
                  (cx - 0.235, 0.79), (cx - 0.04, 0.465)])
    cv.mul(blur(shift(fl, 0.02, 0.01), 0.015) * (1 - fl), 0.35)
    cv.over('#eef8fc', fl * 0.45)
    for (y0, y1, c) in ((0.585, 0.65, '#3e2818'), (0.65, 0.725, '#6e4a2c'), (0.725, 0.81, '#a87c48')):
        cv.over(c, inner * (YN >= y0) * (YN < y1))
    cv.over('#d8c4a0', inner * np.clip((noise(cv.rng, 60, 1) - 0.72) * 6, 0, 1) * (YN > 0.66) * 0.7)
    roots = [((cx, 0.59), (cx - 0.03, 0.64), (cx - 0.08, 0.69)), ((cx, 0.59), (cx + 0.02, 0.65), (cx + 0.07, 0.70)), ((cx, 0.60), (cx, 0.68))]
    cv.over('#f0e2c0', lines(roots, 0.007) * inner * 0.8)
    cv.over('#24384a', np.clip(blur(fl, 0.004) * 2 - fl * 1.4, 0, 1) * 0.9)
    cv.add('#ffffff', poly([(cx - 0.04, 0.47), (cx - 0.025, 0.47), (cx - 0.17, 0.75), (cx - 0.20, 0.75)]) * 0.45)
    cv.shape(rrect(cx - 0.07, 0.285, cx + 0.07, 0.31, 0.008), '#e8f2f8', bevel=0.006, gloss=0.5, shadow=0, outline=0.55, ow=0.008)
    tip = (cx + 0.005, 0.18)
    cv.shape(line(bez((cx, 0.59), (cx - 0.015, 0.40), tip), 0.022), '#4aa83a', bevel=0.006, shadow=0.15, outline=0.6)
    lf = union(X.leaf(tip[0] - 0.065, tip[1] - 0.015, 0.17, -38), X.leaf(tip[0] + 0.06, tip[1] - 0.04, 0.16, -142))
    cv.shape(lf, '#62cc4a', bevel=0.016, gloss=0.4, shadow=0.25, outline=0.6)
    return fin(cv, 'steel')


def hz_ammonia_synthesis_plant():
    cv = Canvas(70206)
    cv.fill(vgrad('#4a82c4', '#dfe8ee', 0.0, 0.82))
    cv.over('#ffffff', np.clip((noise(cv.rng, 5, 3) - 0.55) * 2.4, 0, 1) * 0.3 * (YN < 0.7))
    cv.shape(band(0.82, 1.02), vgrad('#9a9a94', '#5e5e5a', 0.82, 1.0), bevel=0, shadow=0, outline=0.4)
    # back pipe rack
    cv.shape(lines([((XMIN, 0.70), (XMAX, 0.70)), ((XMIN, 0.735), (XMAX, 0.735))], 0.02), '#7a8a9a', bevel=0.006, gloss=0.4, shadow=0.2, outline=0.5)
    # the converter on the right
    rv = union(rect(0.64, 0.46, 0.86, 0.82), ell(0.75, 0.46, 0.11, 0.05))
    cv.shape(rv, cyl(0.64, 0.86, '#a8b2bc'), bevel=0.012, gloss=0.3, shadow=0.4, outline=0.6)
    cv.mul(lines([((0.64, y), (0.86, y)) for y in (0.56, 0.66, 0.76)], 0.006) * rv, 0.35)
    cv.shape(rect(0.775, 0.33, 0.80, 0.45), '#8a96a2', bevel=0.006, gloss=0.3, shadow=0.2, outline=0.55)
    # steam
    K.puff(cv, 0.80, 0.31, 0.07, n=5, col='#f4f6f8', drift=(0.012, -0.05), a=0.95)
    K.puff(cv, 0.86, 0.16, 0.06, n=3, col='#ffffff', drift=(0.02, -0.03), a=0.85)
    # pipes linking to the tall column
    pm = union(line([(0.48, 0.40), (0.60, 0.40), (0.60, 0.52), (0.645, 0.52)], 0.032), line([(0.48, 0.62), (0.645, 0.62)], 0.03),
               line([(0.20, 0.82), (0.20, 0.50), (0.36, 0.50)], 0.03))
    cv.shape(pm, '#5a86b8', bevel=0.01, gloss=0.5, shadow=0.35, outline=0.6)
    cv.shape(rects([(0.585, 0.385, 0.615, 0.415), (0.185, 0.66, 0.215, 0.69)]), '#c0302a', bevel=0.006, gloss=0.5, shadow=0, outline=0.55)
    # tall pressure column
    col_ = union(rect(0.355, 0.15, 0.485, 0.78), ell(0.42, 0.15, 0.065, 0.035))
    cv.shape(col_, cyl(0.355, 0.485, '#b8c2cc'), bevel=0.012, gloss=0.3, shadow=0.45, outline=0.65)
    cv.mul(lines([((0.355, y), (0.485, y)) for y in np.arange(0.24, 0.76, 0.085)], 0.007) * col_, 0.35)
    cv.shape(rect(0.31, 0.255, 0.53, 0.27), '#d0a030', bevel=0.004, gloss=0.4, shadow=0.25, outline=0.55, ow=0.008)
    cv.shape(lines([((0.31, 0.205), (0.53, 0.205))] + [((x, 0.205), (x, 0.26)) for x in (0.32, 0.52)], 0.007), '#d0a030', bevel=0,
             shadow=0, outline=0.4, ow=0.006)
    cv.shape(lines([((0.50, 0.27), (0.50, 0.78)), ((0.525, 0.27), (0.525, 0.78))] + [((0.50, y), (0.525, y)) for y in np.arange(0.30, 0.78, 0.04)], 0.006),
             '#4a525c', bevel=0, shadow=0.2, outline=0.4, ow=0.006)
    # plinth and the molecule plate
    cv.shape(rect(0.30, 0.78, 0.55, 0.84), '#c8c4b8', bevel=0.01, gloss=0.2, shadow=0.35, outline=0.6)
    cv.shape(rrect(0.33, 0.66, 0.51, 0.76, 0.01), '#2a5aa8', bevel=0.01, gloss=0.4, shadow=0.25, outline=0.6)
    molecule(cv, 0.42, 0.71, 0.026, '#f4f8ff', '#f4f8ff')
    return fin(cv, 'steel')


def hz_tube_well_station():
    cv = Canvas(70207)
    K.sky(cv, 'day', horizon=0.50, clouds=0.3)
    tl = ells([(x, 0.49, 0.05, 0.035) for x in np.arange(XMIN, XMAX + 0.1, 0.07)])
    cv.shape(tl, '#3a7a3a', bevel=0.012, gloss=0.1, shadow=0, outline=0.35)
    # rice field: rows of seedlings in water, converging to the horizon
    fm = band(0.50, 1.02)
    a = (XN - 0.5) / np.maximum(YN - 0.47, 0.01)
    rows = np.clip((np.sin(a * 22) - 0.1) * 2, 0, 1)
    fc = C('#7ec84a') * rows[..., None] + C('#6aa8c0') * (1 - rows[..., None])
    fc = fc * (0.75 + 0.35 * np.clip((YN - 0.5) * 3, 0, 1))[..., None]
    cv.over(np.clip(fc, 0, 1), fm)
    cv.over('#5cc040', fm * np.clip(1 - (YN - 0.50) / 0.08, 0, 1) * 0.6)
    # concrete channel running into the field
    ch = poly([(0.62, 0.74), (0.66, 0.86), (XMAX + 0.05, 0.62), (XMAX + 0.05, 0.585)])
    cv.shape(ch, '#b8b4aa', bevel=0.01, gloss=0.2, shadow=0.3, outline=0.55)
    cv.shape(poly([(0.64, 0.765), (0.665, 0.835), (XMAX + 0.05, 0.61), (XMAX + 0.05, 0.595)]), '#4aa0d8', bevel=0.006, gloss=0.6, shadow=0,
             outline=0.3, ow=0.006)
    # basin
    cv.shape(rect(0.46, 0.73, 0.70, 0.88), vgrad('#c8c4ba', '#8a867e', 0.73, 0.88), bevel=0.012, gloss=0.2, shadow=0.45, outline=0.6)
    cv.shape(ell(0.58, 0.745, 0.11, 0.022), '#5ab4e8', bevel=0.004, gloss=0.6, shadow=0, outline=0.4, ow=0.008)
    # the well head: concrete pad, steel pipe, pump with motor, spout
    cv.shape(rect(0.14, 0.80, 0.42, 0.88), vgrad('#c8c4ba', '#8a867e', 0.80, 0.88), bevel=0.012, gloss=0.2, shadow=0.45, outline=0.6)
    cv.shape(rect(0.245, 0.40, 0.315, 0.81), cyl(0.245, 0.315, '#9aa4ae'), bevel=0.008, gloss=0.3, shadow=0.35, outline=0.6)
    cv.shape(rect(0.225, 0.74, 0.335, 0.77), '#7a848e', bevel=0.006, gloss=0.4, shadow=0.2, outline=0.55, ow=0.008)
    cv.shape(rrect(0.17, 0.27, 0.39, 0.43, 0.02), cyl(0.17, 0.39, '#8e9aa6'), bevel=0.02, gloss=0.4, shadow=0.4, outline=0.65)
    cv.shape(rrect(0.19, 0.17, 0.37, 0.28, 0.03), cyl(0.19, 0.37, '#4f7a9a'), bevel=0.02, gloss=0.5, shadow=0.3, outline=0.65)
    cv.mul(lines([((0.21, y), (0.35, y)) for y in (0.20, 0.225, 0.25)], 0.006), 0.35)
    cv.shape(rect(0.36, 0.33, 0.53, 0.38), cyl(0.36, 0.53, '#9aa4ae') * 0 + vgrad('#c4ccd4', '#6a747e', 0.33, 0.38), bevel=0.008, gloss=0.4,
             shadow=0.35, outline=0.6)
    cv.shape(rect(0.52, 0.315, 0.55, 0.395), '#7a848e', bevel=0.006, gloss=0.4, shadow=0.2, outline=0.6)
    # the gush of water
    wpath = bez((0.55, 0.355), (0.64, 0.36), (0.62, 0.75), 24)
    wm = poly(blade_pts(wpath, 0.07, 0.10))
    cv.glow(wm, '#bfeaff', 0.025, 0.6)
    wc = C('#7cc8f0') * (0.85 + 0.3 * noise(cv.rng, 30, 2))[..., None]
    cv.shape(wm, np.clip(wc, 0, 1), bevel=0.02, gloss=0.6, shadow=0.2, outline=0.45)
    cv.add('#ffffff', line([(p[0] - 0.012, p[1]) for p in wpath[2:20]], 0.012) * 0.6)
    rng = cv.rng
    dr = [(0.62 + (rng.random() - 0.5) * 0.18, 0.72 - rng.random() * 0.06, 0.009, 0.009) for _ in range(14)]
    cv.shape(ells(dr), '#e8f8ff', bevel=0.004, gloss=0.6, shadow=0, outline=0.3, ow=0.006)
    return fin(cv, 'steel')


def hz_high_yield_seed_farm():
    cv = Canvas(70208)
    K.sky(cv, 'noon', horizon=0.56, clouds=0.3)
    fm = band(0.56, 1.02)
    a = (XN - 0.5) / np.maximum(YN - 0.54, 0.01)
    rows = np.clip((np.sin(a * 16) - 0.0) * 2, 0, 1)
    fc = C('#5ab040') * rows[..., None] + C('#7a5a36') * (1 - rows[..., None])
    fc = fc * (0.75 + 0.35 * np.clip((YN - 0.56) * 3, 0, 1))[..., None]
    cv.over(np.clip(fc, 0, 1), fm)
    cv.over('#7ab84a', fm * np.clip(1 - (YN - 0.56) / 0.06, 0, 1) * 0.7)
    # bulging seed sack, rolled open at the top, full of golden grain
    cx = 0.62
    sack = union(ell(cx, 0.72, 0.215, 0.185), poly([(cx - 0.17, 0.48), (cx + 0.17, 0.48), (cx + 0.21, 0.70), (cx - 0.21, 0.70)]))
    weave = (np.sin((XN + YN) * 230) * np.sin((XN - YN) * 230) * 0.5 + 0.5)
    sc = C('#a27848') * (0.9 + 0.15 * weave)[..., None]
    cv.shape(sack, np.clip(sc, 0, 1), bevel=0.07, gloss=0.15, shadow=0.45, outline=0.65)
    cv.mul(lines([((cx - 0.10, 0.55), (cx - 0.07, 0.68)), ((cx + 0.12, 0.56), (cx + 0.10, 0.66))], 0.008) * sack, 0.3)
    cv.shape(ell(cx, 0.48, 0.185, 0.05), '#8a6238', bevel=0.02, gloss=0.2, shadow=0, outline=0.6)
    gr = ell(cx, 0.475, 0.155, 0.036)
    cv.shape(gr, '#e8b640', bevel=0.012, gloss=0.3, shadow=0, outline=0.5)
    rng = cv.rng
    gs = [ellpts(cx + (rng.random() - 0.5) * 0.28, 0.475 + (rng.random() - 0.5) * 0.05, 0.016, 0.009, rng.random() * 180, 10) for _ in range(28)]
    cv.shape(polys(gs) * gr, '#f6cc58', bevel=0.005, gloss=0.6, shadow=0, outline=0.45, ow=0.006)
    cv.shape(polys([ellpts(cx + 0.20 + (rng.random() - 0.5) * 0.08, 0.90 + rng.random() * 0.02, 0.014, 0.008, rng.random() * 180, 10) for _ in range(5)]),
             '#f0c050', bevel=0.004, gloss=0.6, shadow=0.2, outline=0.45, ow=0.006)
    # the heavy ear of wheat
    stalk = bez((0.20, 0.97), (0.23, 0.66), (0.27, 0.44), 20)
    cv.shape(line(stalk, 0.028), '#c8a040', bevel=0.01, gloss=0.3, shadow=0.35, outline=0.6)
    lf = poly(blade_pts(bez((0.215, 0.80), (0.32, 0.72), (0.38, 0.62), 14), 0.042, 0.0))
    cv.shape(lf, '#8aa83a', bevel=0.012, gloss=0.3, shadow=0.25, outline=0.55)
    draw_ear(cv, bez((0.27, 0.45), (0.28, 0.27), (0.38, 0.15), 30), 0.074, '#f0bc3a', awn=0.55)
    return fin(cv, 'steel')


def hz_agronomic_data_center():
    cv = Canvas(70209)
    hz = 0.40
    cv.fill(vgrad('#5a8ccc', '#f0e2c8', 0.0, hz))
    tl = ells([(x, hz - 0.004, 0.04, 0.02) for x in np.arange(XMIN, XMAX + 0.1, 0.05)])
    cv.over('#3a6a4a', tl * (YN < hz + 0.01))
    pal = ('#4fa83a', '#7cc04a', '#e2c440', '#3a8a3a', '#a8c84a', '#d89a30', '#4a9ad0', '#6cb848', '#c8d050')
    u, v, iu, iv, m = plots(cv, hz, 1.02, vx=0.5, kx=1.6, kz=0.55, tilt=24, pal=pal, seed=3, path=0.03, pathcol='#3a4a30',
                            haze='#e8e4d4', hazek=14, tex=0.2)
    # the low data building on the horizon
    bx = 0.80
    cv.shape(rect(bx - 0.10, hz - 0.045, bx + 0.10, hz + 0.008), '#eef2f4', bevel=0.004, gloss=0.2, shadow=0.2, outline=0.5, ow=0.008)
    cv.over('#2a5a8a', rect(bx - 0.09, hz - 0.03, bx + 0.09, hz - 0.015))
    cv.shape(line([(bx + 0.06, hz - 0.045), (bx + 0.06, hz - 0.075)], 0.008), '#c8ccd0', bevel=0, shadow=0, outline=0.4, ow=0.005)
    cv.shape(ell(bx + 0.06, hz - 0.08, 0.018, 0.012), '#f2f4f6', bevel=0.004, gloss=0.4, shadow=0, outline=0.45, ow=0.006)
    # scan footprint and beam
    sx, sy = 0.44, 0.31
    fp = poly([(0.27, 0.66), (0.60, 0.62), (0.68, 0.80), (0.26, 0.86)], soft=1.0)
    cv.add('#58f0ff', poly([(sx - 0.02, sy), (sx + 0.02, sy), (0.68, 0.80), (0.26, 0.86), (0.27, 0.66), (0.60, 0.62)], soft=3) * 0.12)
    cv.add('#58f0ff', fp * 0.25)
    cv.shape(np.clip(blur(fp, 0.002) * 2.2 - fp * 1.0, 0, 1) * 0 + sub(fp, poly([(0.285, 0.672), (0.593, 0.635), (0.665, 0.79), (0.275, 0.845)], soft=1.0)),
             '#a8faff', bevel=0, shadow=0, outline=0.35, ow=0.006)
    # the drone
    rot_c = [(0.29, 0.20), (0.59, 0.20), (0.31, 0.30), (0.57, 0.30)]
    cv.shape(lines([((sx, 0.25), p) for p in rot_c], 0.022), '#3a3e46', bevel=0.006, gloss=0.4, shadow=0.35, outline=0.6)
    for (x, y) in rot_c:
        cv.over('#d8dee6', ell(x, y - 0.012, 0.085, 0.022, soft=3) * 0.55)
        cv.shape(ell(x, y - 0.004, 0.02, 0.016), '#2a2e34', bevel=0.006, gloss=0.5, shadow=0, outline=0.5, ow=0.008)
    cv.shape(rrect(sx - 0.075, 0.21, sx + 0.075, 0.29, 0.03), '#eef0f2', bevel=0.022, gloss=0.6, shadow=0.35, outline=0.65)
    cv.shape(ell(sx, 0.305, 0.03, 0.024), '#2a2e34', bevel=0.008, gloss=0.6, shadow=0.15, outline=0.55)
    glowdot(cv, sx + 0.008, 0.31, 0.009, '#58f0ff', g=2.5)
    glowdot(cv, sx - 0.05, 0.235, 0.006, '#5aff7a', g=2.5)
    return fin(cv, 'steel')


# ============================================================== wonders
# ---------------------------------------------------- Ifugao Rice Terraces
def _ifugao_house(cv, x, base, s):
    ow = mw(0.008, 0.003)
    cv.shape(rects([(x - 0.18 * s, base - 0.45 * s, x - 0.13 * s, base), (x + 0.13 * s, base - 0.45 * s, x + 0.18 * s, base)]), '#4a3220',
             bevel=0.003, gloss=0.2, shadow=0.25, outline=0.5, ow=ow)
    cv.shape(rect(x - 0.24 * s, base - 0.62 * s, x + 0.24 * s, base - 0.43 * s), '#5e4028', bevel=0.004, gloss=0.2, shadow=0.2, outline=0.55, ow=ow)
    roof = poly([(x - 0.40 * s, base - 0.52 * s), (x - 0.03 * s, base - 1.25 * s), (x + 0.03 * s, base - 1.25 * s), (x + 0.40 * s, base - 0.52 * s)])
    cv.shape(roof, '#9a8458', bevel=0.02 * s, gloss=0.15, shadow=0.3, outline=0.55, ow=ow)
    cv.mul(roof * (XN > x), 0.35)
    cv.mul(lines([((x + k * 0.07 * s, base - 0.52 * s), (x, base - 1.22 * s)) for k in range(-5, 6)], mw(0.006, 0.0018)) * roof, 0.2)


def _ifugao(cv):
    rng = np.random.default_rng(12)
    cv.fill(vgrad('#6a9cd4', '#f6e2c4', 0.0, 0.45))
    cv.add('#fff0d0', rgrad(0.80 if ICON else 1.0, 0.18, 0.45, '#ffffff', '#000000')[..., 0] * 0.4)
    # far blue ridges
    for (y, c, amp) in ((0.26, '#8aa6c4', 0.05), (0.31, '#6f8eaa', 0.06)):
        K.hills(cv, y, c, amp=amp, seed_scale=3)
    curv = 0.95 if ICON else 0.50
    xc = 0.55 if ICON else 0.5
    # forest crown on the mountain top, the terraces below following its contour
    rid = 0.21 if ICON else 0.20
    crest = lambda x: rid + curv * (x - xc) ** 2
    fr = np.clip((YN - crest(XN)) * U / 1.5, 0, 1)
    crowns = ells([(x, crest(x) + 0.004, 0.032 + 0.02 * rng.random(), 0.028) for x in np.arange(XMIN, XMAX + 0.05, 0.03)])
    fm = union(fr, crowns)
    ft = noise(cv.rng, 30, 2)
    cv.shape(fm, np.clip(C('#2e5e2c') * (0.75 + 0.45 * ft)[..., None], 0, 1), bevel=0.01, gloss=0.1, shadow=0, outline=0.4)
    # the terraces: nested curves round the mountain, back to front
    n = 9 if ICON else 15
    y0, y1 = (rid + 0.08, 0.98) if ICON else (rid + 0.07, 0.86)
    ys = [y0 + (y1 - y0) * (i / (n - 1.0)) ** 1.3 for i in range(n)]
    wob = noise(cv.rng, 2.5, 2)
    pat = 'gwgygdwgyw' if ICON else 'gwgydgwyggwdgyw'
    tex = noise(cv.rng, 90 if not ICON else 60, 1)
    profs = []
    for i in range(n):
        row = wob[min(H - 1, int((i + 0.5) / n * H)), :]
        profs.append(ys[i] + curv * (1 + 0.25 * math.sin(i * 1.7)) * (XN[0, :] - xc - 0.04 * math.sin(i * 0.9)) ** 2 + (row - 0.5) * mw(0.03, 0.06))
    for i in range(n):
        prof = profs[i][None, :]
        sp = (ys[i + 1] - ys[i]) if i < n - 1 else (ys[i] - ys[i - 1])
        m = np.clip((YN - prof) * U / 1.2 + 0.5, 0, 1)
        kind = pat[i % len(pat)]
        dd = np.clip((YN - prof) / max(sp, 1e-3), 0, 1)
        if kind == 'w':
            col = C('#c4dcf0') * (1 - dd[..., None] * 0.4) + C('#86b0da') * (dd[..., None] * 0.4)
            col = col + 0.12 * np.clip((np.sin(YN * 400 + tex * 6) - 0.7) * 3, 0, 1)[..., None]
            dots = np.clip((tex - 0.62) * 5, 0, 1)
            col = col * (1 - dots[..., None] * 0.6) + C('#6ab83a') * dots[..., None] * 0.6
        else:
            c = {'g': '#5cbc3c', 'y': '#a8cc48', 'd': '#3e9a34'}[kind]
            col = C(c) * (0.82 + 0.3 * tex)[..., None] * (1.08 - 0.2 * dd)[..., None]
        cv.mul(np.clip((YN - (prof - 0.012)) * U / 1.2 + 0.5, 0, 1) * (1 - m), 0.25)
        cv.over(np.clip(col, 0, 1), m)
        wk = 0.24
        wm = m * np.clip((prof + sp * wk - YN) * U / 1.2 + 0.5, 0, 1)
        wc = C('#7a5a34') * (0.8 + 0.35 * tex)[..., None]
        wc = wc * (1 - 0.4 * np.clip((tex - 0.55) * 4, 0, 1))[..., None] + C('#4e8a30') * (0.4 * np.clip((tex - 0.55) * 4, 0, 1))[..., None]
        cv.over(np.clip(wc, 0, 1), wm)
        cv.add('#e8e0b8', m * np.clip(1 - np.abs(YN - prof) * U / mw(1.5, 2.0), 0, 1) * 0.55)

    def yat(i, x):
        return float(profs[i][min(W - 1, max(0, int(X0 + x * (U - 1))))])
    if not ICON:
        # mist low on the far slopes
        cv.add('#ffffff', np.clip((noise(cv.rng, 4, 3) - 0.45) * 2, 0, 1) * np.clip(1 - np.abs(YN - 0.40) / 0.06, 0, 1) * 0.25)
        for (i, x, s) in ((2, 0.30, 0.08), (3, 0.78, 0.09), (5, 0.10, 0.11), (6, 0.93, 0.12), (1, 0.56, 0.07), (10, 1.05, 0.14), (8, 0.0, 0.13)):
            _ifugao_house(cv, x, yat(i, x) + 0.004, s)
        # farmers knee-deep in the lowest paddy
        for (x, d, lean, col) in ((0.30, 1, 0.45, '#3a4a6a'), (0.46, -1, 0.5, '#8a3a2a'), (0.64, 1, 0.4, '#2a5a4a'), (0.80, -1, 0.5, '#5a4a7a')):
            wl = yat(n - 1, x) + 0.075
            keep = cv.img.copy()
            m_, hand, (hx, hy), hr = human(cv, x, wl + 0.045, 0.17, d, body=col, skin='#9a6a44', hair='#1a1410', arm=(40, 15), arm2=(25, 5),
                                           lean=lean, legs='#2a2a30')
            hat(cv, 'cone', hx, hy, hr, '#e2c890', d)
            bm = np.clip((YN - wl) * U + 0.5, 0, 1)[..., None]
            cv.img = cv.img * (1 - bm) + keep * bm
            cv.add('#ffffff', ring(x, wl, 0.04, 0.008, 0.003) * 0.6)
        rng2 = np.random.default_rng(3)
        sd = [rice_geom(x, yat(n - 1, x) + 0.11 + 0.025 * rng2.random(), 0.035, rng2, nblades=5, pan=False) for x in np.arange(XMIN + 0.02, XMAX, 0.05)
              if abs(x - 0.55) > 0.32 or rng2.random() < 0.3]
        draw_rice(cv, sd, leaf='#62c840', sh=0.1)
        # forested spurs framing the view at both sides
        for sg in (-1, 1):
            xe = XMIN - 0.05 if sg < 0 else XMAX + 0.05
            pts = [(xe, 0.22), (xe - sg * 0.10, 0.30), (xe - sg * 0.17, 0.52), (xe - sg * 0.13, 0.78), (xe - sg * 0.20, 1.02), (xe, 1.02)]
            sp_ = poly(pts, soft=1.0)
            cr_ = ells([(px + sg * 0.01 * k, py, 0.04, 0.035) for k, (px, py) in enumerate(bez(pts[1], pts[2], pts[3], 10) + bez(pts[3], (pts[3][0] - sg * 0.04, 0.9), pts[4], 6))])
            fm2 = union(sp_, cr_)
            cv.shape(fm2, np.clip(C('#24502a') * (0.7 + 0.5 * noise(cv.rng, 30, 2))[..., None], 0, 1), bevel=0.02, gloss=0.1, shadow=0.4, outline=0.5, ow=0.004)
            rr = np.random.default_rng(40 + sg)
            tc = [(xe - sg * 0.2 * rr.random(), 0.26 + 0.76 * rr.random(), 0.025 + 0.02 * rr.random(), 0.022 + 0.015 * rr.random()) for _ in range(70)]
            cv.shape(ells(tc) * fm2, np.clip(C('#2f6a32') * (0.75 + 0.5 * noise(cv.rng, 40, 2))[..., None], 0, 1), bevel=0.012, gloss=0.15,
                     shadow=0.25, outline=0.4, ow=0.003)
    else:
        _ifugao_house(cv, 0.84, yat(2, 0.84) + 0.004, 0.10)


def hz_ifugao_rice_terraces():
    cv = Canvas(70301)
    _ifugao(cv)
    return fin(cv, 'gold', 'gold')


# ---------------------------------------------------- Holkham Hall
def _palladian(cv, cx, base, s, st='#eadcb4'):
    ow = mw(0.010, 0.004)
    win = []
    for sg in (-1, 1):
        x0, x1 = sorted((cx + sg * 0.36 * s, cx + sg * 0.60 * s))
        lx0, lx1 = sorted((cx + sg * 0.27 * s, cx + sg * 0.37 * s))
        cv.shape(rect(lx0, base - 0.13 * s, lx1, base), darken(st, 0.06), bevel=0.004, gloss=0.1, shadow=0.3, outline=0.55, ow=ow)
        cv.shape(rect(x0, base - 0.20 * s, x1, base), st, bevel=0.006, gloss=0.15, shadow=0.35, outline=0.6, ow=ow)
        wc = (x0 + x1) / 2
        cv.shape(poly([(wc - 0.09 * s, base - 0.20 * s), (wc, base - 0.255 * s), (wc + 0.09 * s, base - 0.20 * s)]), lighten(st, 0.1), bevel=0.004,
                 gloss=0.2, shadow=0.1, outline=0.55, ow=ow)
        for k in range(3):
            wx = x0 + (x1 - x0) * (k + 0.5) / 3
            win += [(wx - 0.016 * s, base - 0.155 * s, wx + 0.016 * s, base - 0.105 * s), (wx - 0.014 * s, base - 0.07 * s, wx + 0.014 * s, base - 0.035 * s)]
        win += [((lx0 + lx1) / 2 - 0.014 * s, base - 0.09 * s, (lx0 + lx1) / 2 + 0.014 * s, base - 0.04 * s)]
    cv.shape(poly([(cx - 0.20 * s, base - 0.24 * s), (cx - 0.15 * s, base - 0.275 * s), (cx + 0.15 * s, base - 0.275 * s), (cx + 0.20 * s, base - 0.24 * s)]),
             '#7a8088', bevel=0.004, gloss=0.2, shadow=0.2, outline=0.5, ow=ow)
    cv.shape(rect(cx - 0.28 * s, base - 0.24 * s, cx + 0.28 * s, base), st, bevel=0.006, gloss=0.15, shadow=0.4, outline=0.6, ow=ow)
    for sg in (-1, 1):
        t0, t1 = sorted((cx + sg * 0.19 * s, cx + sg * 0.285 * s))
        cv.shape(rect(t0, base - 0.29 * s, t1, base), lighten(st, 0.04), bevel=0.006, gloss=0.15, shadow=0.25, outline=0.6, ow=ow)
        tc = (t0 + t1) / 2
        cv.shape(poly([(t0 - 0.006 * s, base - 0.29 * s), (tc, base - 0.335 * s), (t1 + 0.006 * s, base - 0.29 * s)]), '#8a9098', bevel=0.004,
                 gloss=0.2, shadow=0, outline=0.55, ow=ow)
        win += [(tc - 0.03 * s, base - 0.20 * s, tc - 0.014 * s, base - 0.13 * s), (tc - 0.01 * s, base - 0.215 * s, tc + 0.01 * s, base - 0.13 * s),
                (tc + 0.014 * s, base - 0.20 * s, tc + 0.03 * s, base - 0.13 * s), (tc - 0.012 * s, base - 0.075 * s, tc + 0.012 * s, base - 0.035 * s)]
        win += [(cx + sg * 0.16 * s - 0.014 * s, base - 0.19 * s, cx + sg * 0.16 * s + 0.014 * s, base - 0.13 * s),
                (cx + sg * 0.16 * s - 0.012 * s, base - 0.075 * s, cx + sg * 0.16 * s + 0.012 * s, base - 0.035 * s)]
    cv.over('#3a3c46', rects(win) * 0.92)
    cv.add('#8ab0d0', rects(win) * (YN < base - 0.10 * s) * 0.15)
    # hexastyle portico on a rusticated base
    cv.shape(rect(cx - 0.135 * s, base - 0.075 * s, cx + 0.135 * s, base), darken(st, 0.1), bevel=0.004, gloss=0.1, shadow=0.3, outline=0.6, ow=ow)
    cv.mul(lines([((cx - 0.135 * s, base - 0.0375 * s * k), (cx + 0.135 * s, base - 0.0375 * s * k)) for k in (1,)], mw(0.006, 0.002)), 0.3)
    cv.over(darken(st, 0.45), rect(cx - 0.12 * s, base - 0.215 * s, cx + 0.12 * s, base - 0.075 * s))
    colsx = [cx + (-0.105 + 0.042 * i) * s for i in range(6)]
    cv.shape(rects([(x - 0.012 * s, base - 0.215 * s, x + 0.012 * s, base - 0.075 * s) for x in colsx]), lighten(st, 0.12), bevel=0.006 * s + 0.002,
             gloss=0.3, shadow=0.3, outline=0.55, ow=ow)
    cv.shape(rect(cx - 0.13 * s, base - 0.235 * s, cx + 0.13 * s, base - 0.212 * s), lighten(st, 0.06), bevel=0.004, gloss=0.2, shadow=0.2, outline=0.55, ow=ow)
    cv.shape(poly([(cx - 0.14 * s, base - 0.235 * s), (cx, base - 0.30 * s), (cx + 0.14 * s, base - 0.235 * s)]), lighten(st, 0.1), bevel=0.006,
             gloss=0.25, shadow=0.15, outline=0.6, ow=ow)
    cv.over(darken(st, 0.2), poly([(cx - 0.105 * s, base - 0.240 * s), (cx, base - 0.283 * s), (cx + 0.105 * s, base - 0.240 * s)]) * 0.5)


def hz_holkham_hall():
    cv = Canvas(70302)
    if ICON:
        K.sky(cv, 'day', ground='#5aa846', horizon=0.66, clouds=0.25)
        K.tree(cv, 0.06, 0.68, 0.34, leaf='#3a7a34')
        K.tree(cv, 0.95, 0.68, 0.36, leaf='#3f8236')
        _palladian(cv, 0.5, 0.69, 0.92)
        cv.over('#4a9a3c', band(0.67, 1.0) * np.clip((YN - 0.67) * 40, 0, 1) * 0.0)
        ram_side(cv, 0.68, 0.87, 0.30, d=-1, wool='#f2ead6', face='#6a4a36', horns=False)
        return fin(cv, 'gold', 'gold')
    K.sky(cv, 'day', ground='#5aa846', horizon=0.58, clouds=0.3)
    for (x, s, c) in ((-0.18, 0.46, '#3a7434'), (-0.02, 0.36, '#467e3a'), (1.18, 0.48, '#3a7434'), (1.04, 0.34, '#467e3a'), (0.03, 0.26, '#2f6a30')):
        K.tree(cv, x, 0.585, s, leaf=c)
    _palladian(cv, 0.5, 0.585, 1.0)
    # the great brick barn at one side
    bx0, bx1, bb = 0.88, 1.32, 0.70
    cv.shape(poly([(bx0 - 0.02, bb - 0.10), (bx0 + 0.08, bb - 0.20), (bx1 - 0.08, bb - 0.20), (bx1 + 0.02, bb - 0.10)]), '#6a5a54', bevel=0.006,
             gloss=0.2, shadow=0.3, outline=0.55, ow=0.004)
    cv.shape(rect(bx0, bb - 0.105, bx1, bb), '#a8553a', bevel=0.004, gloss=0.1, shadow=0.35, outline=0.6, ow=0.004)
    cv.over('#3a2218', rects([(1.04, bb - 0.09, 1.12, bb), (bx0 + 0.03, bb - 0.07, bx0 + 0.05, bb - 0.04), (bx1 - 0.06, bb - 0.07, bx1 - 0.04, bb - 0.04)]) * 0.9)
    # sheep pens of wattle hurdles with the crowd behind
    rng = np.random.default_rng(21)
    crowd = [(-0.20, 1, '#2a2a36', '#d8c8a0', 'top'), (-0.08, -1, '#4a3424', '#c8b890', 'top'), (0.06, 1, '#2a3a2e', '#d8c8a0', 'top'),
             (0.17, 1, '#e2dcc8', '#6a5a46', 'flat'), (0.30, -1, '#22222c', '#e0d4b0', 'top'), (0.40, -1, '#5a3a2a', '#d0c4a0', 'top'),
             (0.49, 1, '#2a2a36', '#d8c8a0', 'top')]
    for (x, d, coat, leg, hk) in crowd:
        man(cv, x, 0.80, 0.19, d, coat=coat, legs=leg, hatk=hk, hatc='#1e1c20' if hk == 'top' else '#5a4a3a', arm=rng.integers(0, 40),
            arm2=0, sh=0.2)
    hurdle(cv, -0.26, 0.42, 0.815, 0.045)
    for (x, d) in ((-0.20, 1), (-0.07, -1), (0.06, 1), (0.18, -1), (0.31, 1)):
        ram_side(cv, x, 0.89 + 0.01 * ((x * 10) % 2), 0.14, d=d, wool='#f0e8d4', face='#6a4a36', horns=False, sh=0.2)
    hurdle(cv, -0.27, 0.43, 0.905, 0.05)
    # the shearer clipping a fat ram
    ram_side(cv, 0.66, 0.95, 0.24, d=-1, wool='#f2ead6', face='#6a4a36', horns=False)
    cv.over('#fbf6ea', ells([(0.62, 0.96, 0.035, 0.012), (0.70, 0.965, 0.03, 0.01)]) * 0.9)
    hand, (hx, hy), hr = man(cv, 0.80, 0.965, 0.21, -1, coat='#e8e2d2', legs='#5a4a3a', hatk='flat', hatc='#6a5a46', arm=(110, 150), arm2=(90, 140), lean=0.55)
    if hand is not None:
        cv.shape(lines([((hand[0], hand[1]), (hand[0] - 0.035, hand[1] + 0.012)), ((hand[0], hand[1] + 0.006), (hand[0] - 0.034, hand[1] + 0.02))], 0.004),
                 '#9aa0a8', bevel=0, shadow=0, outline=0.4, ow=0.003)
    for (x, d, coat) in ((0.56, 1, '#2a2a36'), (0.93, -1, '#3a2a22')):
        man(cv, x, 0.93, 0.22, d, coat=coat, legs='#d8c8a0', hatk='top', arm=20)
    # servants carrying a table for the dinner
    tx0, tx1, ty = 1.02, 1.17, 0.80
    for (x, d) in ((0.99, 1), (1.20, 1)):
        man(cv, x, 0.93, 0.20, d, coat='#6a2a2a', legs='#e8e2d2', hatk=None, arm=(80, 60), stride=0.12)
    cv.shape(rect(tx0 - 0.02, ty, tx1 + 0.02, ty + 0.015), '#8a5a34', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.55, ow=0.003)
    cv.shape(rects([(tx0, ty + 0.015, tx0 + 0.008, ty + 0.07), (tx1 - 0.008, ty + 0.015, tx1, ty + 0.07)]), '#6a4426', bevel=0.002, shadow=0.15, outline=0.5, ow=0.003)
    return fin(cv, 'gold', 'gold')


# ---------------------------------------------------- Rothamsted
ROTH = ('#c8b040', '#7aa83a', '#d8c058', '#5a9a34', '#a8b848', '#e0c868', '#8ab040', '#b89a38', '#6a9a3a')


def _wheat_stalk(cv, x, base, top, g, lean=0.02, col='#ecbc3c', leaf='#8aa83a'):
    stalk = bez((x, base), (x + lean * 0.5, (base + top) / 2), (x + lean, top + g * 3.6), 16)
    cv.shape(line(stalk, max(g * 0.32, mw(0.02, 0.004))), '#c8a040', bevel=0.006, gloss=0.3, shadow=0.35, outline=0.6, ow=mw(0.009, 0.004))
    lm = poly(blade_pts(bez((x + lean * 0.2, base - (base - top) * 0.35), (x + 0.10 * (base - top), base - (base - top) * 0.45),
                            (x + 0.20 * (base - top), base - (base - top) * 0.32), 14), g * 0.55, 0.0))
    cv.shape(lm, leaf, bevel=0.008, gloss=0.3, shadow=0.25, outline=0.55, ow=mw(0.009, 0.004))
    draw_ear(cv, bez((x + lean, top + g * 3.6), (x + lean * 1.2, top + g * 1.8), (x + lean * 1.8, top), 26), g, col, awn=0.8)


def hz_rothamsted_experimental_station():
    cv = Canvas(70303)
    hz = 0.50 if ICON else 0.47
    K.sky(cv, 'day', horizon=hz, clouds=0.3)
    tl = ells([(x, hz - 0.005, 0.045, 0.03) for x in np.arange(XMIN, XMAX + 0.1, 0.06)])
    cv.shape(tl, '#3e6e3a', bevel=0.01, gloss=0.1, shadow=0, outline=0.35, ow=mw(0.008, 0.003))
    if ICON:
        plots(cv, hz, 1.02, vx=0.42, kx=1.9, pal=ROTH, seed=5, path=0.06, pathcol='#8a9a5a', haze='#d8e4e8', hazek=9, tex=0.25, streak=0.25)
        cv.shape(rects([(0.12, 0.62, 0.15, 0.70), (0.80, 0.60, 0.83, 0.67)]), '#f6f6f2', bevel=0.006, gloss=0.3, shadow=0.3, outline=0.6)
        _wheat_stalk(cv, 0.57, 1.0, 0.13, 0.065, lean=0.03)
        return fin(cv, 'gold', 'gold')
    # Rothamsted Manor among trees on the left
    for (x, s, c) in ((-0.25, 0.30, '#3a6a36'), (0.32, 0.22, '#46783c'), (0.40, 0.28, '#3a6a36')):
        K.tree(cv, x, hz + 0.005, s, leaf=c)
    mx, mb = 0.06, hz + 0.004
    cv.shape(rect(mx - 0.20, mb - 0.11, mx + 0.20, mb), '#a85a3e', bevel=0.004, gloss=0.1, shadow=0.3, outline=0.6, ow=0.004)
    for gx in (mx - 0.13, mx + 0.0, mx + 0.13):
        cv.shape(poly([(gx - 0.05, mb - 0.11), (gx - 0.05, mb - 0.15), (gx - 0.02, mb - 0.16), (gx, mb - 0.19), (gx + 0.02, mb - 0.16),
                       (gx + 0.05, mb - 0.15), (gx + 0.05, mb - 0.11)]), '#b0603e', bevel=0.004, gloss=0.15, shadow=0.2, outline=0.6, ow=0.004)
        cv.over('#e8e0cc', rect(gx - 0.02, mb - 0.135, gx + 0.02, mb - 0.115) * 0.9)
        cv.over('#2a2a30', rect(gx - 0.016, mb - 0.132, gx + 0.016, mb - 0.118) * 0.8)
    cv.shape(poly([(mx - 0.20, mb - 0.11), (mx - 0.17, mb - 0.135), (mx + 0.17, mb - 0.135), (mx + 0.20, mb - 0.11)]), '#5a4a48', bevel=0.003,
             shadow=0, outline=0.5, ow=0.003)
    chs = [(x - 0.008, mb - 0.24, x + 0.008, mb - 0.15) for x in (mx - 0.175, mx - 0.155, mx + 0.065, mx + 0.085, mx + 0.175)]
    cv.shape(rects(chs), '#9a4a34', bevel=0.003, gloss=0.15, shadow=0.15, outline=0.6, ow=0.003)
    win = []
    for k in range(7):
        wx = mx - 0.17 + k * 0.0567
        win += [(wx - 0.012, mb - 0.09, wx + 0.012, mb - 0.06), (wx - 0.012, mb - 0.045, wx + 0.012, mb - 0.015)]
    cv.over('#e8e0cc', rects(win) * 0.95)
    cv.over('#2e3038', rects([(a + 0.003, b + 0.003, c - 0.003, d - 0.003) for (a, b, c, d) in win]) * 0.9)
    # the long experimental strips, each its own height and shade
    yn = 0.80
    vx, kx = 0.55, 2.4
    plots(cv, hz, yn, vx=vx, kx=kx, pal=ROTH, seed=5, path=0.06, pathcol='#8a9a5a', haze='#d8e4e8', hazek=9, tex=0.25, streak=0.25)
    rng = np.random.default_rng(9)
    dyn = yn - hz
    fronts, posts = [], []
    for iu in range(-12, 13):
        xa, xb = vx + (iu + 0.06) / kx * dyn, vx + (iu + 0.94) / kx * dyn
        if xb < XMIN - 0.1 or xa > XMAX + 0.1:
            continue
        h = 0.015 + 0.045 * rng.random()
        c = ROTH[(iu * 5 + 11) % len(ROTH)]
        fm = rect(xa, yn - h, xb, yn + 0.004)
        cv.shape(fm, darken(c, 0.12), bevel=0.003, gloss=0.1, shadow=0.25, outline=0.4, ow=0.003)
        cv.over(darken(c, 0.4), fm * np.clip((np.sin(XN * 900) - 0.4) * 2, 0, 1) * 0.35)
        cv.over(lighten(c, 0.25), rect(xa, yn - h - 0.006, xb, yn - h + 0.004) * np.clip(np.sin(XN * 700) * 0.5 + 0.5, 0, 1) * 0.8)
        px = vx + iu / kx * dyn
        posts.append((px - 0.006, yn - 0.065, px + 0.006, yn + 0.01))
    cv.shape(band(yn, yn + 0.04), '#c8b48a', bevel=0.004, gloss=0.1, shadow=0.2, outline=0.4, ow=0.003)
    cv.shape(band(yn + 0.035, 1.02), vgrad('#6aa84a', '#3e7a34', yn + 0.03, 1.0), bevel=0, shadow=0.2, outline=0.4)
    cv.shape(rects(posts), '#f8f8f4', bevel=0.003, gloss=0.4, shadow=0.35, outline=0.6, ow=0.003)
    # two Victorian gentlemen, one with a notebook
    hand, _, _ = man(cv, 0.22, 0.96, 0.24, 1, coat='#1e1e26', legs='#3a3a44', hatk='top', arm=(60, 120), arm2=0)
    if hand is not None:
        cv.shape(rect(hand[0] - 0.012, hand[1] - 0.022, hand[0] + 0.014, hand[1] + 0.008), '#f6f2e6', bevel=0.003, gloss=0.2, shadow=0.2,
                 outline=0.55, ow=0.003)
    man(cv, 0.34, 0.965, 0.25, -1, coat='#2a2420', legs='#4a4038', hatk='top', hair='#8a8a8a', arm=(40, 10), arm2=20)
    # a labourer weighing sheaves on a hanging scale
    ax, ay = 0.84, 0.56
    cv.shape(lines([((0.70, 0.97), (ax, ay)), ((0.96, 0.97), (ax, ay)), ((0.86, 0.93), (ax, ay))], 0.012), '#7a5a34', bevel=0.003, gloss=0.2,
             shadow=0.3, outline=0.55, ow=0.003)
    cv.shape(line([(ax, ay), (ax, ay + 0.05)], 0.004), '#3a3a3e', bevel=0, shadow=0, outline=0.3, ow=0.002)
    cv.shape(line([(ax - 0.10, ay + 0.06), (ax + 0.08, ay + 0.045)], 0.008), '#4a4a50', bevel=0.002, gloss=0.4, shadow=0.2, outline=0.5, ow=0.003)
    cv.shape(rect(ax + 0.05, ay + 0.045, ax + 0.07, ay + 0.075), '#3a3a40', bevel=0.003, gloss=0.4, shadow=0.15, outline=0.5, ow=0.003)
    cv.shape(line([(ax - 0.06, ay + 0.06), (ax - 0.06, ay + 0.10)], 0.003), '#3a3a3e', bevel=0, shadow=0, outline=0.3, ow=0.002)
    _sheaf(cv, ax - 0.06, ay + 0.10, 0.15)
    man(cv, 1.0, 0.965, 0.23, -1, coat='#d8d0b8', legs='#6a5a44', hatk='flat', hatc='#5a4a38', arm=(150, 160), arm2=10)
    for (x, s) in ((1.14, 0.12), (1.21, 0.11), (-0.12, 0.11), (-0.20, 0.12)):
        _sheaf(cv, x, 0.86, s, stand=True)
    return fin(cv, 'gold', 'gold')


def _sheaf(cv, x, top, s, stand=False):
    """A tied sheaf of wheat: hanging from its top (stand=False) or standing with its butts on the ground at top + s."""
    ow = mw(0.008, 0.003)
    y0 = top
    body = poly([(x - 0.12 * s, y0 + 0.30 * s), (x + 0.12 * s, y0 + 0.30 * s), (x + 0.08 * s, y0 + 0.55 * s), (x + 0.16 * s, y0 + s),
                 (x - 0.16 * s, y0 + s), (x - 0.08 * s, y0 + 0.55 * s)])
    cv.shape(body, '#d8b050', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.55, ow=ow)
    cv.mul(lines([((x + k * 0.03 * s, y0 + 0.32 * s), (x + k * 0.045 * s, y0 + 0.98 * s)) for k in range(-4, 5)], 0.0018) * body, 0.3)
    heads = ells([(x + k * 0.06 * s, y0 + 0.18 * s - abs(k) * 0.02 * s, 0.04 * s, 0.13 * s) for k in range(-3, 4)])
    cv.shape(heads, '#e8c058', bevel=0.004, gloss=0.4, shadow=0.15, outline=0.55, ow=ow)
    cv.shape(rect(x - 0.10 * s, y0 + 0.50 * s, x + 0.10 * s, y0 + 0.56 * s), '#8a6a30', bevel=0.002, shadow=0, outline=0.4, ow=ow)


# ---------------------------------------------------- International Rice Research Institute
def hz_international_rice_research_institute():
    cv = Canvas(70304)
    if ICON:
        K.interior(cv, '#1e4a46', '#b4e0d0', cy=0.42)
        # rack back bar and tubes
        cv.shape(rrect(0.12, 0.83, 0.88, 0.88, 0.01), '#e8eef2', bevel=0.012, gloss=0.4, shadow=0.45, outline=0.6)
        cv.shape(rects([(0.13, 0.56, 0.16, 0.85), (0.84, 0.56, 0.87, 0.85)]), '#d0d8de', bevel=0.008, gloss=0.4, shadow=0.3, outline=0.55)
        rng = np.random.default_rng(4)
        for (x, w, top, big) in ((0.25, 0.085, 0.50, False), (0.75, 0.085, 0.50, False), (0.50, 0.13, 0.40, True)):
            tube = union(rect(x - w / 2, top, x + w / 2, 0.80), ell(x, 0.80, w / 2, w / 2))
            cv.over('#e6f4f8', tube * 0.45)
            cv.over('#9ad8a0', tube * (YN > (0.66 if big else 0.68)) * 0.75)
            if not big:
                g = rice_geom(x, 0.67, 0.18, rng, nblades=5, pan=False, spread=0.35)
                draw_rice(cv, [g], leaf='#56c040')
            cv.over('#24404a', np.clip(blur(tube, 0.004) * 2 - tube * 1.4, 0, 1) * 0.85)
            cv.add('#ffffff', rect(x - w / 2 + 0.01, top + 0.02, x - w / 2 + 0.022, 0.78) * 0.55)
        g = rice_geom(0.50, 0.66, 0.50, rng, nblades=8, npan=4, droop=1.1, spread=0.45)
        draw_rice(cv, [g], leaf='#4ec03a', grain='#ecbc3c', stemc='#a8a040')
        cv.shape(rect(0.12, 0.56, 0.88, 0.61), '#f4f8fa', bevel=0.012, gloss=0.5, shadow=0.35, outline=0.6)
        cv.over('#9aa8b0', ells([(x, 0.585, w / 2 + 0.004, 0.012) for (x, w) in ((0.25, 0.085), (0.75, 0.085), (0.50, 0.13))]) * 0.6)
        return fin(cv, 'gold', 'gold')
    hz = 0.52
    cv.fill(vgrad('#3f86d0', '#e6f0f0', 0.0, hz))
    cv.over('#ffffff', np.clip((noise(cv.rng, 4, 3) - 0.55) * 2.4, 0, 1) * 0.45 * (YN < hz - 0.05))
    # Mount Makiling: a forested volcano
    xs = np.linspace(XMIN, XMAX, 60)
    top = [hz - 0.02 - 0.32 * math.exp(-((x - 0.66) / 0.42) ** 2) - 0.05 * math.exp(-((x - 0.92) / 0.10) ** 2) - 0.04 * math.exp(-((x - 0.48) / 0.08) ** 2)
           for x in xs]
    mt = poly([(XMIN - 0.1, hz + 0.02)] + KS.crest([(float(a), float(b)) for a, b in list(zip(xs, top))[::4]], 6, rough=0.13, depth=3) + [(XMAX + 0.1, hz + 0.02)], soft=1.0)
    noise(cv.rng, 28, 3)
    KS.woods(cv, mt, '#3c7446', 0.0135, 6, grow=2.4, y0=0.36, other='#5c9448', share=0.30)
    KS.rock_face(cv, mt, 6, ribs=1.15)
    cv.over('#c2d8e0', mt * np.clip(0.62 - (YN - 0.16) * 1.9, 0.10, 0.50))
    cv.add('#ffffff', np.clip((noise(cv.rng, 6, 3) - 0.5) * 2.5, 0, 1) * np.clip(1 - np.abs(YN - 0.26) / 0.05, 0, 1) * 0.5 * mt)
    cv.add('#e8f0f0', np.clip(1 - np.abs(YN - hz + 0.02) / 0.05, 0, 1) * 0.45)
    tl = ells([(x, hz - 0.004, 0.03, 0.025) for x in np.arange(XMIN, XMAX + 0.1, 0.04)])
    cv.shape(tl, '#3a6e3a', bevel=0.006, gloss=0.1, shadow=0, outline=0.35, ow=0.003)
    # the low laboratory at the edge of the fields
    lx0, lx1, lb = -0.24, 0.30, hz + 0.03
    cv.shape(rect(lx0, lb - 0.075, lx1, lb), '#f2f2ee', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.6, ow=0.004)
    cv.shape(rect(lx0 - 0.015, lb - 0.088, lx1 + 0.015, lb - 0.073), '#d8dad6', bevel=0.003, gloss=0.3, shadow=0.3, outline=0.6, ow=0.004)
    cv.over('#3a5a74', rect(lx0 + 0.01, lb - 0.058, lx1 - 0.01, lb - 0.035))
    cv.over('#f2f2ee', rects([(x, lb - 0.058, x + 0.006, lb - 0.035) for x in np.arange(lx0 + 0.04, lx1 - 0.01, 0.04)]))
    cv.over('#2a2e34', rect(0.10, lb - 0.03, 0.14, lb))
    # experimental paddies in many shades of green, stakes in the water
    pal = ('#5cbc3c', '#3e9a34', '#8ccc4a', '#6ab040', '#4aa848', '#a8d050', '#7ac844')
    vx, kx, kz = 0.55, 2.2, 2.0
    plots(cv, hz + 0.03, 1.03, vx=vx, kx=kx, kz=kz, pal=pal, seed=8, path=0.05, pathcol='#8a7a50', haze='#d8e8ea', hazek=12, tex=0.35)
    hz2 = hz + 0.03
    tex = noise(cv.rng, 120, 1)
    cv.add('#cfe6f6', np.clip((np.sin(YN * 600 + tex * 5) - 0.85) * 5, 0, 1) * (YN > hz2) * 0.25)
    st = []
    for iu in range(-8, 9):
        for jz in range(1, 9):
            x, y = ground_xy(hz2, vx, iu + 0.5, jz + 0.5, kx, kz)
            if XMIN < x < XMAX and 0.60 < y < 0.86:
                h = 0.25 * (y - hz2)
                st.append(((x, y), (x, y - h)))
    cv.shape(lines(st, 0.0035), '#f2eee2', bevel=0, shadow=0.2, outline=0.45, ow=0.002)
    # front plot: short heavy-headed rice, scientists in white shirts measuring
    rng = np.random.default_rng(14)
    geoms = [rice_geom(x + 0.01 * rng.random(), 0.97 + 0.02 * rng.random(), 0.11, rng, nblades=6, npan=3, droop=1.2) for x in np.arange(XMIN + 0.02, XMAX, 0.085)
             if not (0.12 < x < 0.32 or 0.66 < x < 0.86)]
    draw_rice(cv, geoms, leaf='#58c040', grain='#e6b844', stemc='#a8a040')
    kneeler(cv, 0.20, 0.975, 0.21, 1, shirt='#f6f6f2', pants='#3a4a5a', skin='#a87450', hatk='straw', hatc='#e6cc8a')
    hand = kneeler(cv, 0.76, 0.975, 0.21, -1, shirt='#f6f6f2', pants='#4a4a42', skin='#8a5a3a', hatk='straw', hatc='#dcc080')
    g2 = [rice_geom(0.31, 0.975, 0.11, rng, nblades=6, npan=3, droop=1.2), rice_geom(0.66, 0.975, 0.11, rng, nblades=6, npan=3, droop=1.2)]
    draw_rice(cv, g2, leaf='#58c040', grain='#e6b844', stemc='#a8a040')
    cv.shape(rect(0.635, 0.84, 0.645, 0.975), '#f0c830', bevel=0.002, gloss=0.4, shadow=0.25, outline=0.55, ow=0.003)
    cv.over('#2a2a2a', rects([(0.635, y, 0.641, y + 0.002) for y in np.arange(0.85, 0.97, 0.012)]) * 0.7)
    hand2, _, _ = man(cv, 0.44, 0.97, 0.26, 1, coat='#f6f6f2', legs='#3a3a44', skin='#b07a52', hair='#1a1410', hatk='straw', hatc='#e8cc88',
                      arm=(70, 110), arm2=0)
    if hand2 is not None:
        cv.shape(rect(hand2[0] - 0.006, hand2[1] - 0.03, hand2[0] + 0.026, hand2[1] + 0.012), '#c8a878', bevel=0.003, gloss=0.2, shadow=0.2,
                 outline=0.55, ow=0.003)
        cv.over('#f6f4ee', rect(hand2[0] - 0.002, hand2[1] - 0.024, hand2[0] + 0.022, hand2[1] + 0.008))
    return fin(cv, 'gold', 'gold')


# ---------------------------------------------------- Royal Agricultural College
def _wheatsheaf(cv, cx, cy, s, col='#f2c440', band_='#c0302a', butt=0.30):
    ow = mw(0.008, 0.003)
    stalks = []
    for k in range(-5, 6):
        stalks.append(((cx + k * 0.012 * s, cy), (cx + k * 0.05 * s * butt / 0.30, cy + butt * s)))
        stalks.append(((cx + k * 0.012 * s, cy), (cx + k * 0.035 * s, cy - 0.18 * s)))
    cv.shape(lines(stalks, max(0.012 * s, mw(0.010, 0.003))), darken(col, 0.12), bevel=0.003, gloss=0.3, shadow=0.3, outline=0.55, ow=ow)
    for k in (-3, -2, -1, 0, 1, 2, 3):
        a = math.radians(90 - k * 14)
        x0, y0 = cx + k * 0.035 * s, cy - 0.17 * s
        x1, y1 = x0 + math.cos(a) * 0.26 * s, y0 - math.sin(a) * 0.26 * s
        draw_ear(cv, [(x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2), (x1, y1)], 0.06 * s, col, awn=0.6, rachis=False, sh=0.15)
    cv.shape(rrect(cx - 0.11 * s, cy - 0.025 * s, cx + 0.11 * s, cy + 0.03 * s, 0.01 * s), band_, bevel=0.01 * s, gloss=0.4, shadow=0.2, outline=0.6, ow=ow)


def hz_royal_agricultural_college():
    cv = Canvas(70305)
    if ICON:
        K.interior(cv, '#360a0e', '#a02a2a', cy=0.45)
        sh = [(0.21, 0.29), (0.79, 0.29), (0.79, 0.56)] + bez((0.79, 0.56), (0.78, 0.80), (0.5, 0.91), 12)[1:] + bez((0.5, 0.91), (0.22, 0.80), (0.21, 0.56), 12)[1:]
        cv.shape(poly(sh), '#e8b840', bevel=0.03, gloss=0.6, shadow=0.5, outline=0.7)
        shi = [(0.245, 0.32), (0.755, 0.32), (0.755, 0.56)] + bez((0.755, 0.56), (0.745, 0.77), (0.5, 0.87), 12)[1:] + bez((0.5, 0.87), (0.255, 0.77), (0.245, 0.56), 12)[1:]
        sm = poly(shi)
        cv.shape(sm, vgrad('#3a9a48', '#1e6a2e', 0.32, 0.87), bevel=0.03, depth=0.8, gloss=0.3, shadow=0, outline=0.5)
        _wheatsheaf(cv, 0.5, 0.50, 0.78, butt=0.19)
        # the plough below the sheaf
        plough(cv, 0.475, 0.835, 0.27, d=1, wood='#f2c440', iron='#e8b43a', ow=0.012)
        # crown
        cr = union(rect(0.39, 0.205, 0.61, 0.255), poly([(0.39, 0.21), (0.375, 0.13), (0.43, 0.18), (0.45, 0.12), (0.5, 0.17), (0.55, 0.12), (0.57, 0.18),
                                                          (0.625, 0.13), (0.61, 0.21)]))
        cv.shape(poly([(0.40, 0.21), (0.42, 0.155), (0.58, 0.155), (0.60, 0.21)]), '#b02030', bevel=0.012, gloss=0.4, shadow=0.3, outline=0.55)
        cv.shape(cr, '#f2c440', bevel=0.014, gloss=0.7, shadow=0.35, outline=0.6)
        cv.shape(ells([(x, y, 0.016, 0.016) for (x, y) in ((0.375, 0.125), (0.45, 0.115), (0.5, 0.15), (0.55, 0.115), (0.625, 0.125))]), '#f8e6a0',
                 bevel=0.008, gloss=0.8, shadow=0.15, outline=0.5, ow=0.008)
        cv.shape(ells([(x, 0.23, 0.012, 0.012) for x in (0.43, 0.5, 0.57)]), '#3a8a4a', bevel=0.006, gloss=0.7, shadow=0, outline=0.45, ow=0.007)
        return fin(cv, 'silver', 'silver')
    K.sky(cv, 'day', ground='#5aa846', horizon=0.64, clouds=0.3)
    K.hills(cv, 0.60, '#6a9a50', amp=0.025)
    cow_field(cv, [(-0.16, 0.635, 1, True), (-0.04, 0.64, -1, True), (1.06, 0.635, -1, True), (1.16, 0.645, 1, False)], 0.075)
    st, roof = '#dccca0', '#6a6a72'
    ow = 0.004
    # long range with gables, the tall gabled tower in the middle
    base = 0.65
    cv.shape(rect(-0.08, base - 0.16, 1.08, base), st, bevel=0.004, gloss=0.1, shadow=0.35, outline=0.6, ow=ow)
    cv.shape(poly([(-0.10, base - 0.16), (-0.06, base - 0.22), (1.06, base - 0.22), (1.10, base - 0.16)]), roof, bevel=0.004, gloss=0.2, shadow=0.1,
             outline=0.55, ow=ow)
    win = []
    for gx in (0.0, 0.22, 0.78, 1.0):
        cv.shape(rect(gx - 0.07, base - 0.20, gx + 0.07, base), lighten(st, 0.05), bevel=0.004, gloss=0.1, shadow=0.3, outline=0.6, ow=ow)
        cv.shape(poly([(gx - 0.085, base - 0.195), (gx, base - 0.31), (gx + 0.085, base - 0.195)]), roof, bevel=0.004, gloss=0.2, shadow=0.1, outline=0.55, ow=ow)
        cv.shape(poly([(gx - 0.07, base - 0.20), (gx, base - 0.29), (gx + 0.07, base - 0.20)]), st, bevel=0.003, gloss=0.1, shadow=0, outline=0.5, ow=ow)
        win += [(gx - 0.04, base - 0.15, gx + 0.04, base - 0.10), (gx - 0.04, base - 0.075, gx + 0.04, base - 0.025), (gx - 0.012, base - 0.245, gx + 0.012, base - 0.21)]
        cv.shape(rect(gx + 0.03, base - 0.37, gx + 0.05, base - 0.27), st, bevel=0.003, gloss=0.1, shadow=0.15, outline=0.55, ow=ow)
    for x in np.arange(0.31, 0.71, 0.06):
        if abs(x - 0.5) > 0.08:
            win += [(x - 0.018, base - 0.13, x + 0.018, base - 0.09), (x - 0.018, base - 0.065, x + 0.018, base - 0.025)]
    tx0, tx1 = 0.43, 0.57
    cv.shape(rect(tx0, base - 0.40, tx1, base), lighten(st, 0.06), bevel=0.005, gloss=0.15, shadow=0.35, outline=0.6, ow=ow)
    cv.shape(poly([(tx0 - 0.012, base - 0.40), (0.5, base - 0.60), (tx1 + 0.012, base - 0.40)]), roof, bevel=0.005, gloss=0.25, shadow=0.1, outline=0.6, ow=ow)
    cv.shape(poly([(tx0, base - 0.40), (0.5, base - 0.53), (tx1, base - 0.40)]), st, bevel=0.003, gloss=0.1, shadow=0, outline=0.5, ow=ow)
    cv.shape(rects([(tx0 - 0.012, base - 0.43, tx0 + 0.008, base - 0.36), (tx1 - 0.008, base - 0.43, tx1 + 0.012, base - 0.36)]), st, bevel=0.003,
             gloss=0.15, shadow=0.15, outline=0.55, ow=ow)
    win += [(0.475, base - 0.33, 0.525, base - 0.25), (0.48, base - 0.47, 0.52, base - 0.43), (0.48, base - 0.20, 0.52, base - 0.15)]
    cv.over('#2e3240', rects(win) * 0.92)
    cv.over(st, rects([(a + (c - a) / 2 - 0.002, b, a + (c - a) / 2 + 0.002, d) for (a, b, c, d) in win]) * 0.9)
    cv.over(st, rects([(a, b + (d - b) * 0.4, c, b + (d - b) * 0.4 + 0.003) for (a, b, c, d) in win]) * 0.8)
    door = union(rect(0.47, base - 0.09, 0.53, base), ell(0.5, base - 0.09, 0.03, 0.035) * (YN < base - 0.09))
    cv.over('#3a2a20', door)
    # lawn, a hedge, the professor with his plough and the students
    cv.shape(band(base, 1.02), vgrad('#6ab04a', '#3e7c34', base, 1.0), bevel=0, shadow=0.15, outline=0.4)
    cv.shape(rect(-0.06, base - 0.004, 1.06, base + 0.012), '#c8bc98', bevel=0.002, shadow=0, outline=0.4, ow=0.003)
    hedge = union(rect(0.70, 0.76, XMAX + 0.05, 0.84), ells([(x, 0.765, 0.03, 0.02) for x in np.arange(0.70, XMAX + 0.05, 0.035)]))
    ht = noise(cv.rng, 50, 2)
    cv.shape(hedge, np.clip(C('#2f6a2c') * (0.8 + 0.4 * ht)[..., None], 0, 1), bevel=0.01, gloss=0.1, shadow=0.35, outline=0.55, ow=ow)
    plough(cv, 0.98, 0.93, 0.22, d=-1)
    man(cv, 1.12, 0.93, 0.22, -1, coat='#1e1e26', legs='#3a3a44', hair='#9a9a9a', hatk='top', arm=(60, 100), arm2=(30, 60))
    for (x, d, coat, b) in ((0.82, 1, '#2a2a3a', 0.95), (0.90, 1, '#3a2a22', 0.965), (0.76, 1, '#2a3428', 0.94)):
        man(cv, x, b, 0.20, d, coat=coat, legs='#4a4440', hatk='board', hatc='#1a1a20', arm=10)
    for (x, d, coat, b) in ((0.10, 1, '#2a2a3a', 0.90), (0.18, 1, '#3a2a26', 0.91), (0.38, -1, '#22242e', 0.95), (-0.12, 1, '#2e3428', 0.93)):
        hand, _, _ = man(cv, x, b, 0.21, d, coat=coat, legs='#4a4440', hatk='board', hatc='#1a1a20', arm=(30, 80), arm2=-15, stride=0.15)
        if hand is not None:
            cv.shape(rect(hand[0] - 0.012, hand[1] - 0.02, hand[0] + 0.012, hand[1] + 0.006), '#7a2a24', bevel=0.003, gloss=0.3, shadow=0.2,
                     outline=0.55, ow=0.003)
    return fin(cv, 'silver', 'silver')


ICONS = {
    'hz_tech_terrace_farming': hz_tech_terrace_farming,
    'hz_tech_horse_collar': hz_tech_horse_collar,
    'hz_tech_selective_breeding': hz_tech_selective_breeding,
    'hz_tech_mineral_fertilizers': hz_tech_mineral_fertilizers,
    'hz_tech_nitrogen_fixation': hz_tech_nitrogen_fixation,
    'hz_tech_green_revolution': hz_tech_green_revolution,
    'hz_tech_precision_agriculture': hz_tech_precision_agriculture,
    'hz_qollqa_storehouses': hz_qollqa_storehouses,
    'hz_farrier': hz_farrier,
    'hz_pedigree_stock_farm': hz_pedigree_stock_farm,
    'hz_agricultural_show_ground': hz_agricultural_show_ground,
    'hz_soil_analysis_laboratory': hz_soil_analysis_laboratory,
    'hz_ammonia_synthesis_plant': hz_ammonia_synthesis_plant,
    'hz_tube_well_station': hz_tube_well_station,
    'hz_high_yield_seed_farm': hz_high_yield_seed_farm,
    'hz_agronomic_data_center': hz_agronomic_data_center,
    'hz_ifugao_rice_terraces': hz_ifugao_rice_terraces,
    'hz_holkham_hall': hz_holkham_hall,
    'hz_rothamsted_experimental_station': hz_rothamsted_experimental_station,
    'hz_international_rice_research_institute': hz_international_rice_research_institute,
    'hz_royal_agricultural_college': hz_royal_agricultural_college,
}

SPLASH = ['hz_ifugao_rice_terraces', 'hz_holkham_hall', 'hz_rothamsted_experimental_station',
          'hz_international_rice_research_institute', 'hz_royal_agricultural_college']

if __name__ == '__main__':
    from sheet import run
    keys = None
    if len(sys.argv) <= 1 and MODE == 'splash':
        keys = SPLASH
    run('icons_r7_tf', 'r7_tf' if MODE == 'splash' else 'r7_tf_' + MODE, keys=keys, procs=3)
