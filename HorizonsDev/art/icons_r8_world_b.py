"""Horizons round 8 "Crescendo" - painter r8-art-world-b: batches WI and WT.

WI: sixteen tile improvements and three routes (`hz_impr_*`), from fish weirs and salt pans to orbital-age works:
    the worked tile seen from above at a slant, fin(cv, 'steel').
WT: life on the greened land of Mars and the Moon: nine improvements (fin(cv, 'steel')), twelve buildings (by body:
    Mars 'copper', Moon 'steel') and two World Wonders, Shackleton Rim Gardens and Hellas Lake District (icon + splash
    from ONE scene function, fin(cv, 'gold', 'gold')).

Every picture is original: shapes, light and colour in code.

Render (from HZ\\art; at most two render processes - round-8 rule):
    python icons_r8_world_b.py [ids]                    icons  -> out/png, out/big, sheets out/r8_world_b_icon_N.png
    $env:PAINT_MODE='splash'; python icons_r8_world_b.py   splashes -> out/splash, sheets out/r8_world_b_splash_N.png
    python icons_r8_world_b.py --sheets                 only rebuild the sheets from the existing pictures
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
import kit_people as KP

ICONS = {}
ICON = (MODE == 'icon')
OW = 0.010          # outline width that survives the 6x reduction of an icon
XL, XR = XMIN - 0.05, XMAX + 0.05


def scene(fn):
    ICONS[fn.__name__] = fn
    return fn


def mw(icon, other):
    """Mode-dependent size: thin things must stay visible after the reduction of an icon."""
    return icon if ICON else other


# ============================================================== mask helpers
def rects(rs, soft=0.6):
    im, d = _P._new()
    for (x0, y0, x1, y1) in rs:
        d.rectangle([_P._px(x0), y0 * U, _P._px(x1), y1 * U], fill=255)
    return _P._arr(im, soft)


def lines(ls, w, soft=0.6):
    im, d = _P._new()
    ww = max(1, int(round(w * U)))
    for seg in ls:
        d.line(_P._p(list(seg)), fill=255, width=ww, joint='curve')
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


def cr(pts, n=10, closed=True):
    """Catmull-Rom spline through control points -> dense point list."""
    P = list(pts)
    m = len(P)
    out = []
    for i in (range(m) if closed else range(m - 1)):
        if closed:
            p0, p1, p2, p3 = P[(i - 1) % m], P[i], P[(i + 1) % m], P[(i + 2) % m]
        else:
            p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, m - 1)]
        for k in range(n):
            t = k / float(n)
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[j] + (p2[j] - p0[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    if not closed:
        out.append(tuple(P[-1]))
    return out


def blob(pts, soft=0.6, n=10):
    return poly(cr(pts, n), soft)


def curve(pts, w, soft=0.6, n=8):
    return line(cr(pts, n, closed=False), w, soft)


def blade(path, w0, w1=0.0):
    """Tapering ribbon polygon along a polyline (leaf blades, fronds). Width goes w0 -> w1."""
    n = len(path)
    left, right = [], []
    for i, (x, y) in enumerate(path):
        a = path[max(0, i - 1)]
        b = path[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L, dx / L
        w = (w0 + (w1 - w0) * i / max(1, n - 1)) / 2
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    return poly(left + right[::-1])


def bez(p0, p1, p2, n=24):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in [i / float(n) for i in range(n + 1)]]


def vmask(y0, y1):
    return np.clip((YN - y0) / max(1e-4, y1 - y0), 0, 1)


def hmask(x0, x1):
    return np.clip((XN - x0) / max(1e-4, x1 - x0), 0, 1)


def dots(pts, r, soft=0.7):
    return ells([(x, y, r, r) for (x, y) in pts], soft)


# ============================================================== painting helpers
def S(cv, m, col, bv=0.015, gloss=0.25, sh=0.3, ol=0.55, ow=None, depth=1.0, grad=0.18):
    """Lit shape with an outline that survives the reduction of an icon."""
    cv.shape(m, col, bevel=bv, gloss=gloss, shadow=sh, outline=ol, ow=OW if ow is None and ICON else (ow or 0.005),
             depth=depth, grad=grad)


def Dt(cv, m, col, bv=0.0, gloss=0.0, ol=0.0):
    """Detail sitting ON another shape: no shadow, little or no outline."""
    cv.shape(m, col, bevel=bv, gloss=gloss, shadow=0, outline=ol, ow=mw(0.007, 0.004))


def skyfill(cv, top, bottom, horizon=0.76, clouds=0.3, cl='#ffffff', scale=5):
    cv.fill(vgrad(top, bottom, 0.0, horizon))
    if clouds:
        n = noise(cv.rng, scale, 3)
        cv.over(cl, np.clip((n - 0.55) * 2.4, 0, 1) * clouds * np.clip(1.15 - YN / max(horizon, 0.01), 0, 1))


def sun(cv, x, y, r, col='#fff4c8', glow='#ffd880', reach=4.5, a=0.75):
    d = np.sqrt((XN - x) ** 2 + (YN - y) ** 2)
    cv.add(glow, np.clip(1 - d / (r * reach), 0, 1) ** 2 * a)
    cv.over(lighten(col, 0.4), ell(x, y, r, soft=1.5))


def ground(cv, y, top, bottom, rough=0.25, scale=14, m=None, y1=1.0):
    """Textured ground from y down (graded top -> bottom), optionally limited to mask m."""
    g = vgrad(top, bottom, y, y1)
    n = noise(cv.rng, scale, 3)
    g = np.clip(g * (1 - rough / 2 + rough * n[..., None]), 0, 1)
    cv.over(g, band(y, 1.05) if m is None else m)


def ground(cv, y, top, bottom, rough=0.25, scale=14, m=None, y1=1.0):  # noqa: F811  (December 2026: the older one above stays as reference)
    return KS.free_ground(cv, y, top, bottom, rough, scale, m, y1)


def ridge(cv, pts, top, bottom=None, y_bottom=1.05, ol=0.0, sh=0.0, bv=0.0, smooth=True, soft=0.8):
    """A filled silhouette from a top profile (x, y points from left to right) down to y_bottom."""
    prof = cr(pts, 8, closed=False) if smooth else list(pts)
    m = poly([(XL, y_bottom)] + [(XL, prof[0][1])] + prof + [(XR, prof[-1][1]), (XR, y_bottom)], soft)
    ys = [p[1] for p in prof]
    col = vgrad(top, bottom or darken(top, 0.3), min(ys), y_bottom)
    if bv or ol or sh:
        cv.shape(m, col, bevel=bv, gloss=0.05, shadow=sh, outline=ol, ow=mw(OW, 0.005), grad=0)
    else:
        cv.over(col, m)
    return m


def haze(cv, y, h, col, a=0.5):
    cv.over(col, np.clip(1 - np.abs(YN - y) / h, 0, 1) * a)


def tufts(cv, rng, x0, x1, y0, y1, n, h, col, w=0.006, lean=0.25, k=1.0):
    """Grass / sedge tufts: short bent strokes, larger toward the viewer."""
    segs = []
    for _ in range(n):
        x = x0 + (x1 - x0) * rng.random()
        y = y0 + (y1 - y0) * rng.random()
        f = 0.5 + 0.5 * (y - y0) / max(1e-3, (y1 - y0)) * k
        hh = h * f * (0.7 + 0.6 * rng.random())
        for j in range(3):
            a = (rng.random() - 0.5) * 2 * lean + (j - 1) * 0.35
            segs.append(((x, y), (x + math.sin(a) * hh * 0.5, y - hh * 0.6), (x + math.sin(a) * hh, y - hh)))
    m = lines(segs, w)
    cv.over(col, m * 0.9)
    return m


def flowers(cv, rng, x0, x1, y0, y1, n, r, cols, centre='#f4c830', persp=True):
    for _ in range(n):
        x = x0 + (x1 - x0) * rng.random()
        y = y0 + (y1 - y0) * rng.random()
        f = (0.45 + 0.55 * (y - y0) / max(1e-3, y1 - y0)) if persp else 1.0
        rr = r * f * (0.8 + 0.4 * rng.random())
        c = cols[int(rng.integers(0, len(cols)))]
        pet = Z()
        for i in range(5):
            a = 2 * math.pi * i / 5 + rng.random()
            pet = union(pet, ell(x + rr * 0.6 * math.cos(a), y + rr * 0.45 * math.sin(a), rr * 0.5, rr * 0.38, soft=0.8))
        cv.shape(pet, c, bevel=0.004, gloss=0.3, shadow=0.15, outline=0.35, ow=mw(0.006, 0.003), sh_off=(0.004, 0.006))
        cv.over(centre, ell(x, y, rr * 0.28, soft=0.8))


class GP(object):
    """Ground plane seen from above at a slant. World X right, Z depth (> 0), Y up; the camera sits h above the
    ground; screen x = cx + f X / Z, y = yh + f (h - Y) / Z (yh = horizon)."""

    def __init__(self, yh=0.25, h=1.0, f=0.55, cx=0.5):
        self.yh, self.h, self.f, self.cx = yh, h, f, cx

    def p(self, X, Z, Y=0.0):
        return (self.cx + self.f * X / Z, self.yh + self.f * (self.h - Y) / Z)

    def z_at(self, y):
        return self.f * self.h / max(1e-4, y - self.yh)

    def quad(self, X0, Z0, X1, Z1, soft=0.6, Y=0.0):
        return poly([self.p(X0, Z0, Y), self.p(X1, Z0, Y), self.p(X1, Z1, Y), self.p(X0, Z1, Y)], soft)

    def scale(self, Z):
        return self.f / Z


# ============================================================== people and animals
def fig(cx, base, s, d=1, arm=0, arm2=0, stride=0.0, lean=0.0, slim=1.0):
    """Mask of a person facing d (+1 right / -1 left). arm / arm2 = front / back arm angle in degrees, 0 = hanging
    down, 90 = forward, 160 = raised; a tuple (upper, fore) bends the elbow; None omits it.
    Returns (mask, front hand, head centre, head radius)."""
    k = slim
    hr = s * 0.085
    hy = base - s * 0.9
    tw = s * 0.13 * k
    lw = s * 0.075 * k
    aw = s * 0.065 * k
    ox = d * lean * s * 0.12
    hx_ = cx + d * lean * s * 0.2
    m = union(ell(hx_, hy, hr),
              poly([(cx - tw + ox, base - s * 0.76), (cx + tw + ox, base - s * 0.76),
                    (cx + tw * 0.75, base - s * 0.42), (cx - tw * 0.75, base - s * 0.42)]),
              ell(cx - tw * 0.72 + ox, base - s * 0.745, tw * 0.3, s * 0.03), ell(cx + tw * 0.72 + ox, base - s * 0.745, tw * 0.3, s * 0.03),
              rect(cx - s * 0.03 + ox, base - s * 0.84, cx + s * 0.03 + ox, base - s * 0.74))
    sx = stride * s
    hx = s * 0.05 * k
    m = union(m, lines([((cx - hx, base - s * 0.45), (cx - hx - sx, base - lw * 0.4)),
                        ((cx + hx, base - s * 0.45), (cx + hx + sx, base - lw * 0.4))], lw))
    hand = None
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
        if sg == 1:
            hand = p
    return m, hand, (hx_, hy), hr


def fig(cx, base, s, d=1, arm=0, arm2=0, stride=0.0, lean=0.0, slim=1.0):  # noqa: F811  (December 2026: the older one above stays as reference)
    m, h1, h2, h, hr = KP.mask_fig(cx, base, s, d, arm, arm2, stride, lean, slim)
    return m, h1, h, hr


def person(cv, cx, base, s, d=1, coat='#4f7a3a', legs='#3a3430', skin='#d8a882', hair='#3a2a1c', arm=0, arm2=0,
           stride=0.0, lean=0.0, sh=0.3, hood=None, mask=False, long_coat=False, gloves=None, back=False):
    """Coloured person. hood: colour of a parka hood (or None); mask: a small breathing mask on the face.
    Returns (front hand, head centre, head radius)."""
    m, hand, (hx, hy), hr = fig(cx, base, s, d, arm, arm2, stride, lean)
    bv = max(0.003, s * 0.035)
    cv.shape(m, legs, bevel=bv, gloss=0.15, shadow=sh, outline=0.55, ow=mw(OW * 0.8, 0.004))
    top = KP.upper(m, base - s * (0.22 if long_coat else 0.43))
    cv.shape(top, coat, bevel=bv, gloss=0.2, shadow=0, outline=0)
    KP.arm_over(cv, m, coat, bv)
    cv.shape(KP.peg_m(hx, hy, hr, d), hair if back else skin, bevel=bv, gloss=0.2, shadow=0, outline=0.45, ow=mw(0.006, 0.003))
    if not back:
        KP.peg_face(cv, hx, hy, hr, d, skin, hair)
    if hand is not None:
        cv.shape(KP.hand_at(hand[0], hand[1], s * 0.04), gloves or skin, bevel=0.003, shadow=0, outline=0.3)
        KP.far_hand(cv, m, gloves or skin)
    if hood:
        hm = sub(ell(hx - d * hr * 0.15, hy - hr * 0.05, hr * 1.35, hr * 1.3), ell(hx + d * hr * 0.35, hy + hr * 0.15, hr * 0.8, hr * 0.85))
        cv.shape(hm, hood, bevel=0.004, gloss=0.2, shadow=0, outline=0.4, ow=mw(0.006, 0.003))
        if not back:
            cv.over(lighten(hood, 0.45), sub(ell(hx + d * hr * 0.3, hy + hr * 0.1, hr * 1.0, hr * 1.05), ell(hx + d * hr * 0.35, hy + hr * 0.15, hr * 0.8, hr * 0.85)) * 0.9)
    elif hair is not None and not back:
        cv.shape(KP.peg_hair(hx, hy, hr, d), hair, bevel=0.004, shadow=0, outline=0.3)
    if mask and not back:
        mk = ell(hx + d * hr * 0.55, hy + hr * 0.35, hr * 0.5, hr * 0.42)
        cv.shape(mk, '#c8d0d8', bevel=0.003, gloss=0.5, shadow=0, outline=0.5, ow=mw(0.006, 0.003))
        cv.over('#6a7480', line([(hx + d * hr * 0.3, hy + hr * 0.6), (hx - d * hr * 0.6, hy + hr * 1.6)], max(0.003, s * 0.02)) * 0.9)
    return hand, (hx, hy), hr


def quad(cv, x, base, s, d=1, body='#7a5a3e', dark=None, leg=0.45, neck=(0.42, -0.55, 0.62, -0.88), head=(0.13, 0.07),
         belly=None, mane=None, tail=0.25, bulk=1.0, head_down=0.0, sh=0.3, horns=None, antlers=None, shag=0.0):
    """A four-legged animal in profile facing d. s = body length; base = ground line under the hooves.
    leg = leg length (fraction of s); neck = (x0, y0, x1, y1) of the neck line in body units; head = (rx, ry).
    Returns the head centre."""
    f = lambda u, v: (x + d * u * s, base + v * s)
    by = -leg - 0.16 * bulk          # body centre height
    ry = 0.17 * bulk
    dark = dark or darken(body, 0.3)
    lw = s * 0.07 * (0.8 + 0.25 * bulk)
    legs_far = lines([(f(-0.32, by + ry * 0.4), f(-0.28, -0.0)), (f(0.30, by + ry * 0.4), f(0.36, -0.0))], lw * 0.9)
    cv.shape(legs_far, dark, bevel=0.003, gloss=0.1, shadow=sh, outline=0.5, ow=mw(0.007, 0.004))
    hx0, hy0, hx1, hy1 = neck
    hy1 = hy1 + head_down
    hx, hy = f(hx1 + head[0] * 0.6, by + hy1 + 0.05)
    bodym = union(ell(f(0, by)[0], f(0, by)[1], 0.5 * s, ry * s),
                  blade([f(hx0 - 0.05, by - 0.02), f((hx0 + hx1) / 2, by + (hy0 + hy1) / 2), f(hx1, by + hy1)], s * 0.2 * bulk, s * 0.11),
                  rot(ell(hx, hy, head[0] * s, head[1] * s), -d * (20 + head_down * 120), hx, hy),
                  lines([(f(-0.28, by + ry * 0.4), f(-0.26, 0.0)), (f(0.33, by + ry * 0.4), f(0.32, 0.0))], lw))
    if tail:
        bodym = union(bodym, curve([f(-0.48, by - 0.06), f(-0.56, by + 0.04), f(-0.58, by + tail)], s * 0.05))
    cv.shape(bodym, body, bevel=min(0.02, s * 0.06), gloss=0.2, shadow=sh, outline=0.55, ow=mw(OW * 0.8, 0.004))
    if shag:
        segs = []
        for i in range(int(30 * shag)):
            u = -0.45 + 0.9 * i / max(1, int(30 * shag) - 1)
            segs.append((f(u, by + ry * 0.6), f(u + 0.02, by + ry * 1.25)))
        cv.over(dark, lines(segs, s * 0.02) * 0.8)
    if belly:
        cv.over(belly, ell(f(0.05, by + ry * 0.55)[0], f(0.05, by + ry * 0.55)[1], 0.36 * s, ry * 0.45 * s) * bodym * 0.85)
    if mane:
        mm = blade([f(hx0 - 0.02, by - ry * 0.9), f((hx0 + hx1) / 2 - 0.03, by + (hy0 + hy1) / 2 - 0.08), f(hx1 - 0.04, by + hy1 - 0.06)], s * 0.08, s * 0.05)
        cv.shape(mm, mane, bevel=0.003, gloss=0.1, shadow=0, outline=0.3)
    cv.over('#100c08', ell(hx + d * head[0] * s * 0.15, hy - head[1] * s * 0.35, max(0.004, s * 0.018), soft=0.6))
    if horns:
        hm = union(curve([(hx - d * head[0] * s * 0.4, hy - head[1] * s * 0.6), (hx - d * head[0] * s * 0.2, hy - head[1] * s * 1.6),
                          (hx + d * head[0] * s * 0.5, hy - head[1] * s * 2.0)], s * 0.025))
        cv.shape(hm, horns, bevel=0.002, gloss=0.4, shadow=0.15, outline=0.4, ow=mw(0.006, 0.003))
    if antlers:
        bx, by_ = hx - d * head[0] * s * 0.5, hy - head[1] * s * 0.7
        segs = []
        for sg, sp in ((1, 1.0), (-1, 0.75)):
            t0 = (bx + d * s * 0.02 * sg, by_)
            t1 = (bx - d * s * 0.10 * sp, by_ - s * 0.20 * sp)
            t2 = (bx - d * s * 0.02 * sp, by_ - s * 0.36 * sp)
            t3 = (bx + d * s * 0.08 * sp, by_ - s * 0.44 * sp)
            segs += [(t0, t1, t2, t3), (t1, (t1[0] + d * s * 0.09 * sp, t1[1] - s * 0.06 * sp)),
                     (t2, (t2[0] - d * s * 0.09 * sp, t2[1] - s * 0.05 * sp)), ((t0[0] + d * s * 0.01, t0[1] - s * 0.04), (t0[0] + d * s * 0.09, t0[1] - s * 0.1))]
        cv.shape(lines(segs, max(0.004, s * 0.022)), antlers, bevel=0.002, gloss=0.3, shadow=0.15, outline=0.45, ow=mw(0.006, 0.003))
    return (hx, hy)


def horse(cv, x, base, s, d=1, body='#e8e2d8', mane='#bdb4a6', graze=False, sh=0.3):
    """Stocky, short-legged, shaggy horse of the cold steppe; s = body length, base = ground under the hooves."""
    f = lambda u, v: (x + d * u * s, base + v * s)
    dark = darken(body, 0.28)
    lw = s * 0.09
    S(cv, lines([(f(-0.3, -0.32), f(-0.27, -0.02)), (f(0.27, -0.32), f(0.31, -0.02))], lw), dark, bv=0.003, gloss=0.1, sh=sh, ol=0.5)
    if graze:
        neck = blade([f(0.3, -0.5), f(0.48, -0.36), f(0.6, -0.14)], s * 0.3, s * 0.16)
        hx, hy, ang = f(0.66, -0.07)[0], f(0.66, -0.07)[1], -d * 70
    else:
        neck = blade([f(0.28, -0.48), f(0.42, -0.66), f(0.5, -0.8)], s * 0.32, s * 0.17)
        hx, hy, ang = f(0.6, -0.8)[0], f(0.6, -0.8)[1], -d * 35
    head = rot(union(ell(hx, hy, s * 0.15, s * 0.075), ell(hx + d * s * 0.1, hy + s * 0.012, s * 0.08, s * 0.062)), ang, hx, hy)
    m = union(ell(*f(0.0, -0.46), s * 0.44, s * 0.2), ell(*f(-0.3, -0.48), s * 0.2, s * 0.2), ell(*f(0.3, -0.46), s * 0.19, s * 0.21), neck, head,
              lines([(f(-0.24, -0.34), f(-0.22, -0.02)), (f(0.22, -0.34), f(0.2, -0.02))], lw))
    S(cv, m, body, bv=min(0.02, s * 0.07), gloss=0.2, sh=sh, ol=0.55)
    cv.over('#2a2420', lines([(f(-0.27, -0.03), f(-0.27, 0.0)), (f(0.31, -0.03), f(0.31, 0.0)), (f(-0.22, -0.03), f(-0.22, 0.0)), (f(0.2, -0.03), f(0.2, 0.0))], lw * 1.05))
    segs = [(f(u, -0.3), f(u + 0.02, -0.22)) for u in np.linspace(-0.4, 0.38, 14)]
    cv.over(darken(body, 0.18), lines(segs, s * 0.025) * 0.8)
    tail = blade([f(-0.5, -0.56), f(-0.6, -0.4), f(-0.6, -0.12)], s * 0.12, s * 0.08)
    S(cv, tail, mane, bv=0.004, gloss=0.15, sh=0.15, ol=0.5)
    mn = blade([f(0.24, -0.62), f(0.38, -0.78) if not graze else f(0.42, -0.5), f(0.5, -0.9) if not graze else f(0.56, -0.26)], s * 0.1, s * 0.06)
    S(cv, mn, mane, bv=0.003, gloss=0.15, sh=0, ol=0.45)
    if not graze:
        cv.over('#100c08', ell(*f(0.58, -0.86), max(0.004, s * 0.022)))
        S(cv, poly([f(0.48, -0.9), f(0.5, -1.0), f(0.54, -0.9)]), body, bv=0.002, sh=0, ol=0.45)


def cow(cv, x, base, s, d=1, body='#2a2624', patch='#f0ece4', horns='#e8e0cc', graze=False, sh=0.3):
    """Small hardy cow; s = body length."""
    f = lambda u, v: (x + d * u * s, base + v * s)
    lw = s * 0.1
    S(cv, lines([(f(-0.32, -0.3), f(-0.3, 0.0)), (f(0.26, -0.3), f(0.3, 0.0))], lw), darken(body, 0.2), bv=0.003, gloss=0.1, sh=sh, ol=0.5)
    trunk = poly([f(-0.5, -0.66), f(0.36, -0.68), f(0.42, -0.5), f(0.38, -0.3), f(-0.48, -0.3), f(-0.54, -0.46)], 0.8)
    hx, hy = f(0.6, -0.32) if graze else f(0.58, -0.56)
    head = union(ell(hx, hy, s * 0.13, s * 0.1), ell(hx + d * s * 0.08, hy + s * 0.05, s * 0.08, s * 0.07))
    neck = blade([f(0.32, -0.55), f(0.48, -0.5 if not graze else -0.38), (hx, hy)], s * 0.26, s * 0.16)
    m = union(trunk, neck, head, lines([(f(-0.26, -0.32), f(-0.24, 0.0)), (f(0.2, -0.32), f(0.18, 0.0))], lw),
              curve([f(-0.52, -0.6), f(-0.58, -0.4), f(-0.56, -0.18)], s * 0.035))
    S(cv, m, body, bv=min(0.018, s * 0.06), gloss=0.25, sh=sh, ol=0.55)
    cv.over(patch, (ells([(f(-0.15, -0.5)[0], f(-0.15, -0.5)[1], s * 0.16, s * 0.1), (f(0.2, -0.36)[0], f(0.2, -0.36)[1], s * 0.12, s * 0.06)]) +
                    ell(hx + d * s * 0.05, hy + s * 0.02, s * 0.06, s * 0.06)) * m * 0.92)
    S(cv, ell(*f(-0.56, -0.17), s * 0.035, s * 0.05), darken(body, 0.2), bv=0.002, sh=0, ol=0.4)
    hm = union(curve([(hx - d * s * 0.04, hy - s * 0.08), (hx - d * s * 0.1, hy - s * 0.18), (hx - d * s * 0.02, hy - s * 0.24)], s * 0.035),
               curve([(hx + d * s * 0.04, hy - s * 0.08), (hx + d * s * 0.1, hy - s * 0.18), (hx + d * s * 0.18, hy - s * 0.2)], s * 0.035))
    S(cv, hm, horns, bv=0.002, gloss=0.4, sh=0.1, ol=0.45)
    cv.over('#0a0806', ell(hx + d * s * 0.02, hy - s * 0.03, max(0.004, s * 0.02)))


def larch(cv, x, base, h, col='#e0a830', trunk='#6a4a30', k=1.0, sh=0.25):
    """Slender conical larch (golden in autumn): a thin trunk and drooping tiers."""
    w = h * 0.2
    S(cv, line([(x, base), (x, base - h)], max(0.004, h * 0.03)), trunk, bv=0.002, sh=sh * 0.6, ol=0.4)
    tiers = []
    n = 6
    for i in range(n):
        t = i / float(n)
        y = base - h * (0.18 + 0.8 * t)
        ww = w * (1 - t) * 1.05 + 0.006
        tiers.append(poly([(x - ww, y + h * 0.05), (x, y - h * 0.12), (x + ww, y + h * 0.05), (x, y + h * 0.02)]))
    m = union(*tiers)
    S(cv, m, col, bv=min(0.012, h * 0.04), gloss=0.2, sh=sh, ol=0.45)
    cv.mul(m * hmask(x - w * 0.2, x + w) * 0.35, 1.0)


def birch(cv, x, base, h, crown='#e8c040', k=1.0, sh=0.25, lean=0.0):
    tw = max(0.006, h * 0.045)
    tr = poly([(x - tw, base), (x - tw * 0.5 + lean, base - h), (x + tw * 0.5 + lean, base - h), (x + tw, base)])
    rng = np.random.default_rng(int(x * 1000 + h * 100))
    S(cv, tr, '#f2f0ea', bv=tw * 0.6, gloss=0.3, sh=sh, ol=0.5)
    marks = [(x - tw + (2 * tw) * rng.random() * 0.5, base - h * (0.1 + 0.8 * rng.random())) for _ in range(6)]
    cv.over('#2a2420', rects([(mx, my, mx + tw * 1.1, my + max(0.003, h * 0.012)) for (mx, my) in marks]) * tr * 0.9)
    es = []
    for i in range(14):
        t = 0.5 + 0.48 * i / 13.0
        side = -1 if i % 2 else 1
        es.append((x + lean * t + side * h * (0.03 + 0.07 * rng.random()) * (1.1 - t), base - h * t, h * (0.035 + 0.025 * rng.random()), h * (0.028 + 0.015 * rng.random())))
    cm = ells(es)
    S(cv, cm, crown, bv=min(0.01, h * 0.03), gloss=0.25, sh=sh, ol=0.4)
    cv.add('#fff2b0', cm * np.clip((noise(rng, 60, 1) - 0.55) * 3, 0, 1) * 0.35)


def pine(cv, x, base, h, col='#2f5a3a', trunk='#5a3a24', sh=0.25):
    S(cv, rect(x - h * 0.03, base - h * 0.2, x + h * 0.03, base), trunk, bv=0.003, sh=sh * 0.6, ol=0.4)
    m = Z()
    for i in range(4):
        y = base - h * (0.15 + 0.22 * i)
        ww = h * (0.26 - 0.05 * i)
        m = union(m, poly([(x - ww, y), (x, y - h * 0.36), (x + ww, y)]))
    S(cv, m, col, bv=min(0.012, h * 0.04), gloss=0.15, sh=sh, ol=0.45)


def bush(cv, x, base, s, col, n=5, rng=None, sh=0.25, ol=0.45):
    rng = rng or np.random.default_rng(int(x * 997 + base * 31))
    m = Z()
    for i in range(n):
        m = union(m, ell(x + (rng.random() - 0.5) * s * 1.2, base - s * (0.25 + 0.3 * rng.random()), s * (0.32 + 0.18 * rng.random()), s * (0.26 + 0.12 * rng.random())))
    S(cv, m, col, bv=min(0.02, s * 0.25), gloss=0.15, sh=sh, ol=ol)
    return m


def hedge(cv, x0, x1, base, h, col='#3f6a34', rng=None):
    rng = rng or np.random.default_rng(int(x0 * 100 + base * 1000))
    pts = [(x0, base)]
    n = max(6, int((x1 - x0) / max(0.01, h * 0.6)))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        pts.append((x, base - h * (0.75 + 0.35 * rng.random())))
    pts.append((x1, base))
    m = poly(pts, 1.0)
    S(cv, m, col, bv=min(0.012, h * 0.3), gloss=0.1, sh=0.25, ol=0.4)
    return m


def earth(cv, cx, cy, r, phase=None, light=(-0.6, -0.35)):
    """Blue-and-white Earth; phase = (lx, ly) light direction to show it half lit."""
    disc = ell(cx, cy, r, soft=1.2)
    col = full3('#2f6fd0')
    n = noise(cv.rng, 2.2 / max(r, 0.05), 4)
    lm = np.clip((n - 0.53) * 7, 0, 1)
    col = col * (1 - lm[..., None]) + C('#5f9a4a') * lm[..., None]
    n2 = noise(cv.rng, 3.5 / max(r, 0.05), 3)
    cm = np.clip((n2 - 0.55) * 4, 0, 1) * 0.85
    col = col * (1 - cm[..., None]) + cm[..., None]
    dx, dy = (XN - cx) / r, (YN - cy) / r
    dz = np.sqrt(np.clip(1 - dx * dx - dy * dy, 0, 1))
    lx, ly = phase or light
    lz = 0.35 if phase else 0.7
    nn = math.sqrt(lx * lx + ly * ly + lz * lz)
    lam = np.clip((dx * lx + dy * ly + dz * lz) / nn, 0, 1)
    shade = 0.04 + 1.05 * lam ** 0.8
    cv.add('#6fb6ff', np.clip(blur(disc, 0.02), 0, 1) * 0.45 * np.clip(lam * 2 + 0.2, 0, 1))
    cv.over(np.clip(col * shade[..., None], 0, 1), disc)
    rim = np.clip(disc - ell(cx, cy, r * 0.96, soft=3.0), 0, 1)
    cv.add('#9fd4ff', rim * np.clip(lam * 1.6, 0, 1) * 0.7)
    return disc


def starfield(cv, n=120, bright=1.0, mask=None):
    rng = cv.rng
    N = int(n * (XMAX - XMIN))
    acc = np.zeros((H, W), np.float32)
    xs = XMIN + (XMAX - XMIN) * rng.random(N)
    ys = rng.random(N)
    b = (0.15 + 0.85 * rng.random(N) ** 3) * bright
    pxs = np.clip((X0 + xs * (U - 1)).astype(int), 0, W - 1)
    pys = np.clip((ys * (U - 1)).astype(int), 0, H - 1)
    np.add.at(acc, (pys, pxs), b.astype(np.float32))
    s = {'icon': 1.6, 'splash': 1.0}.get(MODE, 1.1)
    acc = ndi.gaussian_filter(acc, s) * (2 * math.pi * s * s)
    if mask is not None:
        acc = acc * mask
    cv.add('#f4f0ff', np.clip(acc, 0, 1))


def water(cv, y0, top, bottom, ripple=0.3, scale=26, m=None, glint='#ffffff', y1=1.0):
    """Water surface from y0 down with soft horizontal ripples."""
    g = vgrad(top, bottom, y0, y1)
    wm = band(y0, 1.05) if m is None else m
    cv.over(g, wm)
    n = noise(cv.rng, scale, 2)
    yy = np.clip((YN - y0) / max(1e-3, 1 - y0), 0, 1)
    st = (np.sin((yy ** 0.7) * 60 + n * 6.0) > 0.75).astype(np.float32)
    st = ndi.gaussian_filter(st, (0.7 * U / 384.0, 4.0 * U / 384.0))
    cv.add(glint, st * wm * ripple * 0.5)


# ============================================================== scenes
# ---------------------------------------------------------------- WI: sea shore and coast
def water(cv, y0, top, bottom, ripple=0.3, scale=26, m=None, glint='#ffffff', y1=1.0):  # noqa: F811  (December 2026: the older one above stays as reference)
    noise(cv.rng, scale, 2)
    KS.free_water(cv, y0, top, bottom, y1, glint, ripple, band(y0, 1.05) if m is None else m)


def fish_m(x, y, L, ang=0.0, d=1):
    """Mask of a fish (spindle body, forked tail) facing d, turned by ang degrees (counter-clockwise)."""
    m = union(ell(x, y, L * 0.5, L * 0.17),
              poly([(x - d * L * 0.42, y), (x - d * L * 0.74, y - L * 0.2), (x - d * L * 0.64, y), (x - d * L * 0.74, y + L * 0.2)]))
    return rot(m, ang, x, y) if ang else m


def silver_fish(cv, x, y, L, ang=0.0, d=1, col='#dfe8ee'):
    m = fish_m(x, y, L, ang, d)
    S(cv, m, col, bv=min(0.012, L * 0.12), gloss=0.9, sh=0.25, ol=0.5)
    cv.over('#5a6a7a', m * rot(band(-1, y - L * 0.04), ang, x, y) * 0.55)
    cv.over('#101418', ell(x + d * L * 0.3 * math.cos(math.radians(ang)), y - d * L * 0.3 * math.sin(math.radians(ang)) - L * 0.02, max(0.004, L * 0.04)))
    return m


def splash_drops(cv, rng, x, y, r, n=8, col='#ffffff'):
    pts = []
    for _ in range(n):
        a = math.pi * (1.0 + rng.random())
        d = r * (0.5 + 0.6 * rng.random())
        pts.append((x + d * math.cos(a), y + d * math.sin(a) * 0.8))
    cv.over(col, dots(pts, max(0.004, r * 0.08)) * 0.9)


@scene
def hz_impr_fish_weir():
    cv = Canvas(88101)
    rng = cv.rng
    cv.fill('#5e4e36')
    ground(cv, -0.05, '#7c6a4a', '#5a4832', rough=0.4, scale=9)
    tufts(cv, rng, XL, XR, 0.03, 0.2, 40, 0.05, '#4a5a2a', w=0.006)
    xs = np.linspace(XL, XR, 50)
    edge = [(x, 0.25 + 0.02 * math.sin(x * 9) + 0.012 * math.sin(x * 23)) for x in xs]
    wm = poly([(XL, 1.05)] + edge + [(XR, 1.05)])
    cv.over('#4a3a28', blur(shift(wm, 0, -0.012), 0.01) * 0.6)
    water(cv, 0.24, '#8aa890', '#3a6656', ripple=0.35, m=wm)
    cv.add('#eef2e0', blur(line(edge, 0.006), 0.004) * 0.45)
    # the V of stakes and wattle, its point toward the viewer
    tip = (0.5, 0.74)
    for (x0, y0) in ((0.07, 0.33), (0.93, 0.33)):
        n = 9
        base_pts = [(x0 + (tip[0] - x0) * t, y0 + (tip[1] - y0) * t) for t in np.linspace(0, 0.9, n)]
        hs = [0.04 + 0.075 * (y - 0.33) for (x, y) in base_pts]
        top_pts = [(x, y - h * 0.72) for (x, y), h in zip(base_pts, hs)]
        wat = poly(base_pts + top_pts[::-1])
        S(cv, wat, '#8a6238', bv=0.006, gloss=0.1, sh=0.35, ol=0.6)
        hatch = []
        for (xa, ya), (xb, yb) in zip(base_pts[:-1], base_pts[1:]):
            for k in range(3):
                t = (k + 0.5) / 3.0
                xm, ym = xa + (xb - xa) * t, ya + (yb - ya) * t
                hh = 0.04 + 0.075 * (ym - 0.33)
                hatch.append(((xm - 0.009, ym - hh * 0.06), (xm + 0.009, ym - hh * 0.64)))
        cv.mul(lines(hatch, mw(0.006, 0.003)) * wat, 0.45)
        cv.add('#e8f0e8', lines([((x - 0.014, y + 0.004), (x + 0.014, y + 0.004)) for (x, y) in base_pts], 0.005) * 0.6)
        stakes = rects([(x - 0.009 - 0.012 * (y - 0.33), y - h * 1.1, x + 0.009 + 0.012 * (y - 0.33), y + 0.004) for (x, y), h in zip(base_pts, hs)])
        S(cv, stakes, '#4a3220', bv=0.004, gloss=0.2, sh=0.2, ol=0.55)
    # round basket trap at the point with fish leaping inside
    cx, cy, rx, ry, hh = 0.5, 0.80, 0.13, 0.07, 0.075
    body = union(ell(cx, cy, rx, ry), rect(cx - rx, cy - hh, cx + rx, cy))
    S(cv, body, '#a07440', bv=0.01, gloss=0.15, sh=0.35, ol=0.55)
    cv.mul(lines([((cx + rx * math.sin(a), cy - hh), (cx + rx * math.sin(a), cy + ry * math.cos(a) * 0.95)) for a in np.linspace(-1.3, 1.3, 9)], mw(0.006, 0.003)) * body, 0.4)
    cv.mul(lines([((cx - rx, cy - hh * k), (cx + rx, cy - hh * k)) for k in (0.35, 0.7)], mw(0.005, 0.003)) * body, 0.3)
    mouth = ell(cx, cy - hh, rx * 0.92, ry * 0.85)
    cv.over(vgrad('#1e3a34', '#3a6a5a', cy - hh - ry, cy - hh + ry), mouth)
    S(cv, ring(cx, cy - hh, rx * 0.96, ry * 0.92, 0.014), '#c08a50', bv=0.004, gloss=0.3, sh=0, ol=0.45)
    cv.add('#e8f0e8', ring(cx, cy + 0.006, rx * 1.12, ry * 1.25, 0.006) * 0.5)
    silver_fish(cv, 0.45, cy - hh - 0.075, 0.12, ang=35, d=1)
    silver_fish(cv, 0.565, cy - hh - 0.035, 0.09, ang=-30, d=-1)
    splash_drops(cv, rng, 0.48, cy - hh + 0.005, 0.06, 9)
    return fin(cv, 'steel')


@scene
def hz_impr_salt_pans():
    cv = Canvas(88102)
    rng = cv.rng
    skyfill(cv, '#7ab4e8', '#d8ecf8', 0.13, clouds=0.25)
    water(cv, 0.12, '#3a8ad0', '#2a6ab0', ripple=0.4, scale=40)
    gp = GP(yh=0.12, h=1.0, f=0.42)
    land = poly([(XL, 1.05), (XL, gp.p(0, 6.6)[1]), (XR, gp.p(0, 6.6)[1]), (XR, 1.05)])
    ground(cv, 0.17, '#b88a60', '#8a5a3a', rough=0.25, scale=20, m=land)
    rows = [(0.50, 0.78), (0.84, 1.22), (1.30, 1.95), (2.05, 3.3), (3.45, 6.2)]
    cols = [(-1.75, -0.95), (-0.85, -0.05), (0.05, 0.85), (0.95, 1.75)]
    tints = ['#f6f8f8', '#f2eeee', '#f0d6da', '#eab8c4', '#e4a8bc']
    for ri, (z0, z1) in enumerate(rows[::-1]):
        ri = len(rows) - 1 - ri
        c = tints[ri]
        pm = Z()
        for (x0, x1) in cols:
            pm = union(pm, gp.quad(x0, z0, x1, z1))
        cv.shape(pm, vgrad(lighten(c, 0.3), darken(c, 0.12), gp.p(0, z1)[1], gp.p(0, z0)[1]), bevel=0.01, depth=-0.9, gloss=0.1,
                 shadow=0, outline=0.35, ow=mw(0.008, 0.004), grad=0)
        if ri <= 1:
            n = noise(cv.rng, 40, 2)
            cv.add('#ffffff', np.clip((n - 0.5) * 3, 0, 1) * pm * 0.6)
        else:
            cv.add('#ffffff', pm * vmask(gp.p(0, z0)[1] - 0.03, gp.p(0, z1)[1]) * 0.12)
    # little salt ridges raked up in the near pans
    for (x0, x1) in cols:
        for k in range(3):
            X = x0 + (x1 - x0) * (k + 1) / 4.0
            S(cv, line([gp.p(X, 0.56), gp.p(X, 0.74)], 0.012), '#ffffff', bv=0.004, gloss=0.6, sh=0.15, ol=0.2)
    # cone of salt in front, a worker raking on the right
    cone = union(poly([(0.07, 0.95), (0.25, 0.68), (0.43, 0.95)]), ell(0.25, 0.95, 0.18, 0.035))
    S(cv, cone, '#f8fafc', bv=0.03, gloss=0.5, sh=0.4, ol=0.5)
    cv.over('#b8c8d8', cone * hmask(0.22, 0.42) * 0.55)
    hand, (hx2, hy2), hr = person(cv, 0.76, 0.95, 0.36, d=-1, coat='#e8e2d4', legs='#4a5a7a', skin='#c08a5a', hair=None,
                                  arm=(110, 150), arm2=(80, 120), lean=0.25)
    hx, hy = hand
    S(cv, line([(hx + 0.06, hy - 0.06), (0.36, 0.86)], mw(0.012, 0.006)), '#a8784a', bv=0.003, sh=0.25, ol=0.5)
    S(cv, line([(0.30, 0.89), (0.42, 0.835)], mw(0.016, 0.008)), '#8a5a34', bv=0.003, sh=0.25, ol=0.5)
    S(cv, union(ell(hx2, hy2 - hr * 0.5, hr * 2.4, hr * 0.55), ell(hx2, hy2 - hr * 0.9, hr * 1.0, hr * 0.8)), '#e8d08a', bv=0.004, gloss=0.3, sh=0.2, ol=0.5)
    return fin(cv, 'steel')


@scene
def hz_impr_tide_mill():
    cv = Canvas(88103)
    rng = cv.rng
    skyfill(cv, '#86a8c8', '#dce6ee', 0.16, clouds=0.3)
    ridge(cv, [(XL, 0.14), (0.2, 0.12), (0.5, 0.14), (0.8, 0.11), (XR, 0.13)], '#5a7a5a', '#4a6a4a')
    # the full mill pond behind the dam
    water(cv, 0.17, '#a8c0cc', '#6a8aa0', ripple=0.25, scale=30)
    # low-tide creek in front: mud banks and the falling water
    mud = poly([(XL, 1.05), (XL, 0.6), (0.2, 0.62), (0.34, 0.75), (0.30, 1.05)])
    mud2 = poly([(XR, 1.05), (XR, 0.6), (0.88, 0.63), (0.78, 0.8), (0.86, 1.05)])
    chan = band(0.58, 1.05)
    water(cv, 0.58, '#7a94a4', '#3a5466', ripple=0.3, m=chan)
    for m in (mud, mud2):
        cv.shape(m, vgrad('#7a6650', '#4a3a2c', 0.6, 1.0), bevel=0.012, gloss=0.3, shadow=0.25, outline=0.4, ow=mw(0.008, 0.004), grad=0)
        cv.add('#d8e0e8', blur(sub(m, shift(m, 0.0, 0.01)), 0.003) * 0.3)
    # the dam
    dam = poly([(XL, 0.47), (XR, 0.47), (XR, 0.6), (XL, 0.6)])
    S(cv, dam, vgrad('#a8a49a', '#6a665e', 0.47, 0.6), bv=0.012, gloss=0.1, sh=0.35, ol=0.5, grad=0)
    cv.mul(rects([(x, 0.52 + 0.035 * (int((x - XL) / 0.07) % 2), x + 0.004, 0.555 + 0.035 * (int((x - XL) / 0.07) % 2)) for x in np.arange(XL, XR, 0.07)]) * dam, 0.3)
    cv.mul(band(0.535, 0.541) * dam, 0.35)
    # mill house on the dam
    S(cv, rect(0.14, 0.28, 0.6, 0.56), vgrad('#c8c2b4', '#8a8478', 0.28, 0.56), bv=0.012, gloss=0.1, sh=0.4, ol=0.55, grad=0)
    stones = []
    for j, y in enumerate(np.arange(0.30, 0.55, 0.035)):
        for x in np.arange(0.14 + (0.03 if j % 2 else 0.0), 0.6, 0.06):
            stones.append(((x, y), (x, y + 0.03)))
    cv.mul(lines(stones, 0.003) * rect(0.14, 0.28, 0.6, 0.56), 0.35)
    cv.mul(lines([((0.14, y), (0.6, y)) for y in np.arange(0.30, 0.55, 0.035)], 0.003) * rect(0.14, 0.28, 0.6, 0.56), 0.3)
    S(cv, poly([(0.11, 0.30), (0.37, 0.12), (0.63, 0.30)]), vgrad('#5a6270', '#3a404c', 0.12, 0.3), bv=0.012, gloss=0.25, sh=0.35, ol=0.55, grad=0)
    cv.mul(lines([((0.11 + k * 0.05, 0.30), (0.37 + (k - 5.2) * 0.008, 0.14)) for k in range(11)], 0.003) * poly([(0.11, 0.30), (0.37, 0.12), (0.63, 0.30)]), 0.25)
    for (x, y) in ((0.22, 0.36), (0.44, 0.36)):
        Dt(cv, rect(x, y, x + 0.06, y + 0.07), '#2a2a30', ol=0.4)
        cv.add('#ffe0a0', rect(x + 0.006, y + 0.006, x + 0.054, y + 0.03) * 0.25)
    # sluice gate under the house: the falling tide pours out as foam
    gate = union(rect(0.31, 0.5, 0.43, 0.6), ell(0.37, 0.5, 0.06, 0.04))
    Dt(cv, gate, '#1a2228', ol=0.5)
    pour = poly([(0.32, 0.56), (0.42, 0.56), (0.47, 0.72), (0.27, 0.72)])
    cv.over(vgrad('#dce8f0', '#ffffff', 0.56, 0.72), blur(pour, 0.006) * 0.9)
    n = noise(cv.rng, 30, 2)
    foam = ells([(0.37 + 0.13 * (rng.random() - 0.5) * 2, 0.72 + 0.1 * rng.random(), 0.03 + 0.03 * rng.random(), 0.014) for _ in range(14)], 2.0)
    cv.over('#ffffff', np.clip(foam * (0.6 + 0.6 * n), 0, 1) * 0.85)
    # the big wooden water wheel at the side
    wx, wy, wr = 0.76, 0.5, 0.17
    cv.mul(blur(shift(ell(wx, wy, wr), 0.012, 0.016), 0.012), 0.45)
    spokes = Z()
    for k in range(8):
        a = math.pi * k / 4
        spokes = union(spokes, line([(wx, wy), (wx + wr * 0.9 * math.cos(a), wy + wr * 0.9 * math.sin(a))], mw(0.014, 0.008)))
    S(cv, spokes, '#6a4428', bv=0.004, gloss=0.2, sh=0, ol=0.5)
    S(cv, ring(wx, wy, wr * 0.92, wr * 0.92, 0.035), '#8a5a34', bv=0.01, gloss=0.25, sh=0, ol=0.55)
    pad = Z()
    for k in range(16):
        a = 2 * math.pi * k / 16
        c, s_ = math.cos(a), math.sin(a)
        pad = union(pad, line([(wx + wr * 0.9 * c, wy + wr * 0.9 * s_), (wx + wr * 1.08 * c, wy + wr * 1.08 * s_)], mw(0.022, 0.012)))
    S(cv, pad, '#a06a3a', bv=0.005, gloss=0.2, sh=0, ol=0.5)
    S(cv, ell(wx, wy, 0.03), '#3a3a40', bv=0.01, gloss=0.5, sh=0, ol=0.5)
    cv.over('#ffffff', ells([(wx - 0.05 + 0.1 * rng.random(), wy + wr * 0.95 + 0.04 * rng.random(), 0.03, 0.012) for _ in range(6)], 2.0) * 0.7)
    return fin(cv, 'steel')


@scene
def hz_impr_mussel_bouchots():
    cv = Canvas(88104)
    rng = cv.rng
    skyfill(cv, '#90a4b8', '#dfe6ea', 0.2, clouds=0.35)
    water(cv, 0.17, '#7a96a8', '#7a96a8', ripple=0.3, scale=40)
    gp = GP(yh=0.17, h=1.0, f=0.5)
    sand = band(0.215, 1.05)
    cv.over(vgrad('#c8b898', '#e6d8b4', 0.21, 1.0), sand)
    n = noise(cv.rng, 7, 3)
    wet = np.clip((n - 0.5) * 4, 0, 1) * sand
    cv.over('#9aaab4', wet * 0.55)
    cv.add('#ffffff', np.clip((n - 0.62) * 5, 0, 1) * sand * 0.25)
    cv.over('#d6c8a6', band(0.205, 0.225) * 0.8)
    rowsX = [-1.35, -0.45, 0.45, 1.35]
    poles = [(X, Z) for X in rowsX for Z in np.arange(0.62, 12.0, 0.32)]
    bands = [(6.0, 13), (3.4, 6.0), (2.2, 3.4), (1.5, 2.2), (1.1, 1.5), (0.85, 1.1), (0.6, 0.85)]
    for (za, zb) in bands:
        cl, pl, tip = Z(), Z(), Z()
        for (X, Zz) in poles:
            if not (za <= Zz < zb):
                continue
            x, yb = gp.p(X, Zz)
            k = gp.scale(Zz)
            pw = max(0.0035, 0.045 * k)
            ytop = gp.p(X, Zz, 0.62)[1]
            ycl = gp.p(X, Zz, 0.46)[1]
            cl = union(cl, rrect(x - pw * 1.7, ycl, x + pw * 1.7, yb + pw * 0.4, pw * 1.2))
            pl = union(pl, rect(x - pw * 0.55, ytop, x + pw * 0.55, ycl + pw))
        if cl.max() > 0:
            S(cv, pl, '#8a8478', bv=0.002, gloss=0.2, sh=0.15, ol=0.45)
            S(cv, cl, '#1c2230', bv=0.006, gloss=0.5, sh=0.3, ol=0.5)
            nn = noise(cv.rng, 70, 1)
            cv.add('#4a6a9a', np.clip((nn - 0.55) * 4, 0, 1) * cl * 0.7)
    # flat-bottomed boat on the sand between the middle rows
    bx, by = 0.5, 0.84
    hull = blob([(bx - 0.2, by - 0.02), (bx - 0.12, by - 0.07), (bx + 0.14, by - 0.075), (bx + 0.22, by - 0.04), (bx + 0.18, by + 0.04), (bx - 0.16, by + 0.05)], n=8)
    S(cv, hull, '#7a8a96', bv=0.012, gloss=0.3, sh=0.4, ol=0.6)
    inner = blob([(bx - 0.16, by - 0.02), (bx - 0.1, by - 0.05), (bx + 0.12, by - 0.055), (bx + 0.17, by - 0.03), (bx + 0.14, by + 0.02), (bx - 0.13, by + 0.03)], n=8)
    Dt(cv, inner, '#3e4650', bv=0.008)
    cv.mul(lines([((bx - 0.13 + 0.07 * k, by - 0.05), (bx - 0.13 + 0.07 * k, by + 0.03)) for k in range(5)], 0.004) * inner, 0.35)
    S(cv, rect(bx - 0.04, by - 0.045, bx + 0.05, by - 0.005), '#c89a5a', bv=0.004, gloss=0.2, sh=0.2, ol=0.5)
    return fin(cv, 'steel')


@scene
def hz_impr_shellfish_parks():
    cv = Canvas(88105)
    rng = cv.rng
    gp = GP(yh=-0.12, h=1.0, f=0.62)
    ys = gp.p(0, 2.05)[1]
    cv.fill('#bfb196')
    ground(cv, 0.0, '#c8b898', '#a89878', rough=0.3, scale=18)
    shore = [(x, ys + 0.012 * math.sin(x * 11)) for x in np.linspace(XL, XR, 40)]
    wm = poly([(XL, 1.05)] + shore + [(XR, 1.05)])
    water(cv, ys, '#7aa894', '#3a7266', ripple=0.35, m=wm, scale=30)
    cv.add('#ffffff', blur(line(shore, 0.006), 0.004) * 0.6)
    # tractor and crates on the shore
    S(cv, rects([(0.12, 0.08, 0.2, 0.135), (0.2, 0.09, 0.27, 0.135), (0.15, 0.04, 0.23, 0.085)]), '#a87a48', bv=0.004, gloss=0.15, sh=0.35, ol=0.55)
    S(cv, union(rect(0.62, 0.06, 0.76, 0.12), rect(0.72, 0.02, 0.79, 0.12)), '#c8442a', bv=0.006, gloss=0.4, sh=0.35, ol=0.55)
    Dt(cv, rect(0.735, 0.03, 0.775, 0.065), '#9ad0e8', bv=0.002)
    S(cv, ell(0.76, 0.125, 0.04), '#2a2a2a', bv=0.01, gloss=0.3, sh=0.25, ol=0.55)
    S(cv, ell(0.635, 0.13, 0.025), '#2a2a2a', bv=0.008, gloss=0.3, sh=0.25, ol=0.55)
    # three rows of iron trestles with black mesh bags of oysters
    rowsX = [-0.9, 0.0, 0.9]
    for (za, zb) in ((1.3, 2.0), (0.95, 1.3), (0.6, 0.95)):
        legs, tops, bags = Z(), Z(), Z()
        for X in rowsX:
            for Zz in np.arange(za, zb, 0.16):
                for sx in (-0.13, 0.13):
                    legs = union(legs, line([gp.p(X + sx, Zz), gp.p(X + sx, Zz, 0.14)], max(0.004, 0.02 * gp.scale(Zz))))
            tops = union(tops, poly([gp.p(X - 0.17, za, 0.14), gp.p(X + 0.17, za, 0.14), gp.p(X + 0.17, zb, 0.14), gp.p(X - 0.17, zb, 0.14)]))
            for Zz in np.arange(za + 0.015, zb - 0.02, 0.115):
                bags = union(bags, poly([gp.p(X - 0.15, Zz, 0.2), gp.p(X + 0.15, Zz, 0.2), gp.p(X + 0.15, Zz + 0.09, 0.2), gp.p(X - 0.15, Zz + 0.09, 0.2)]))
        cv.add('#e8f4f0', blur(legs * vmask(0.0, 1.0), 0.004) * 0.25)
        S(cv, legs, '#4a4e52', bv=0.002, gloss=0.3, sh=0.15, ol=0.45)
        S(cv, tops, '#5a5e64', bv=0.004, gloss=0.3, sh=0.3, ol=0.5)
        S(cv, bags, '#1a1c20', bv=0.01, gloss=0.35, sh=0.2, ol=0.5)
        mesh = (np.sin(XN * 260) > 0.6).astype(np.float32) + (np.sin(YN * 260) > 0.6).astype(np.float32)
        cv.add('#6a7a7a', np.clip(mesh, 0, 1) * bags * 0.35)
    # two opened oysters with pearly insides on a wet stone in front
    S(cv, blob([(0.08, 0.99), (0.12, 0.86), (0.4, 0.82), (0.72, 0.84), (0.94, 0.9), (0.96, 0.99)], n=6), '#5a6a66', bv=0.02, gloss=0.5, sh=0.3, ol=0.5)
    for (x, y, s, a) in ((0.32, 0.88, 0.15, 12), (0.68, 0.895, 0.14, -18)):
        outer = [(x - s * 1.05, y + s * 0.05), (x - s * 0.7, y - s * 0.42), (x - s * 0.1, y - s * 0.55), (x + s * 0.55, y - s * 0.42),
                 (x + s * 0.95, y - s * 0.12), (x + s * 0.8, y + s * 0.3), (x + s * 0.1, y + s * 0.45), (x - s * 0.6, y + s * 0.38)]
        sh_m = rot(blob(outer, n=6), a, x, y)
        S(cv, sh_m, '#7a7466', bv=0.012, gloss=0.25, sh=0.45, ol=0.6)
        ridges = [[(x + (px - x) * k, y + (py - y) * k) for (px, py) in outer + outer[:1]] for k in (0.92, 0.84)]
        cv.mul(rot(lines(ridges, mw(0.006, 0.003)), a, x, y) * sh_m, 0.35)
        inner = rot(blob([(x - s * 0.8, y + s * 0.02), (x - s * 0.45, y - s * 0.3), (x + s * 0.3, y - s * 0.32), (x + s * 0.72, y - s * 0.06),
                          (x + s * 0.5, y + s * 0.24), (x - s * 0.3, y + s * 0.26)], n=6), a, x, y)
        cv.shape(inner, rgrad(x - s * 0.3, y - s * 0.2, s * 1.1, '#ffffff', '#b8b4d0'), bevel=0.012, depth=-1.0, gloss=0.7,
                 shadow=0, outline=0.35, ow=mw(0.006, 0.003), grad=0)
        cv.add('#7af0d8', inner * rot(hmask(x - s * 0.2, x + s * 0.8), a, x, y) * 0.22)
        cv.add('#ff9ad8', inner * rot(1 - hmask(x - s * 0.8, x + s * 0.1), a, x, y) * 0.2)
        meat = rot(blob([(x - s * 0.45, y + s * 0.02), (x - s * 0.15, y - s * 0.14), (x + s * 0.35, y - s * 0.1), (x + s * 0.42, y + s * 0.1),
                         (x, y + s * 0.16)], n=6), a, x, y)
        S(cv, meat, '#d8d2c4', bv=0.012, gloss=0.7, sh=0.15, ol=0.3)
        cv.mul(sub(meat, rot(blob([(x - s * 0.36, y + s * 0.02), (x - s * 0.12, y - s * 0.08), (x + s * 0.28, y - s * 0.05), (x + s * 0.32, y + s * 0.08),
                                   (x, y + s * 0.1)], n=6), a, x, y)), 0.3)
    return fin(cv, 'steel')


@scene
def hz_impr_nori_farm():
    cv = Canvas(88106)
    rng = cv.rng
    skyfill(cv, '#9ac0d8', '#e6eef0', 0.14, clouds=0.2)
    ridge(cv, [(XL, 0.12), (0.15, 0.1), (0.45, 0.125), (0.75, 0.095), (XR, 0.12)], '#6a8a7a', '#5a7a6a')
    gp = GP(yh=0.14, h=1.0, f=0.5)
    water(cv, 0.14, '#5aa0a0', '#1e5a66', ripple=0.25, scale=36)
    nets = [(-1.15, -0.08, 1.75, 3.4), (0.08, 1.15, 1.75, 3.4), (-1.15, -0.08, 0.62, 1.6), (0.08, 1.15, 0.62, 1.6)]
    for (x0, x1, z0, z1) in nets:
        nm = gp.quad(x0, z0, x1, z1)
        cv.over('#2a5a5a', nm * 0.35)
        gl = []
        for t in np.linspace(0, 1, 7):
            X = x0 + (x1 - x0) * t
            gl.append((gp.p(X, z0), gp.p(X, z1)))
        for t in np.linspace(0, 1, 7):
            Zz = z0 + (z1 - z0) * t
            gl.append((gp.p(x0, Zz), gp.p(x1, Zz)))
        k = gp.scale((z0 + z1) / 2)
        weed = lines(gl, max(0.005, 0.05 * k))
        cv.over('#5a1e1a', blur(weed, 0.004) * 0.85)
        nn = noise(cv.rng, 50, 2)
        cv.over('#8a3a28', weed * np.clip((nn - 0.4) * 3, 0, 1) * 0.6)
        cv.over('#c8c0a8', lines(gl, max(0.0025, 0.012 * k)) * 0.5)
    cv.add('#ffffff', blur(gp.quad(-1.3, 0.62, 1.3, 3.5), 0.01) * (noise(cv.rng, 30, 2) > 0.62) * 0.18)
    # bamboo poles at the corners and edges of the nets
    pm = Z()
    for (x0, x1, z0, z1) in nets:
        for X in (x0, (x0 + x1) / 2, x1):
            for Zz in (z0, z1):
                pm = union(pm, line([gp.p(X, Zz, -0.05), gp.p(X, Zz, 0.32)], max(0.004, 0.035 * gp.scale(Zz))))
    S(cv, pm, '#e2d08a', bv=0.003, gloss=0.4, sh=0.2, ol=0.5)
    # a small boat lifting the near corner of a net out of the water
    corner = poly([gp.p(0.5, 0.62), gp.p(1.15, 0.62), (0.86, 0.72), (0.70, 0.66)])
    S(cv, corner, '#3a2a22', bv=0.004, gloss=0.2, sh=0.25, ol=0.5)
    cv.over('#7a2e22', lines([((0.62 + 0.04 * k, 0.75 + 0.01 * k), (0.66 + 0.04 * k, 0.69)) for k in range(5)], 0.008) * 0.8)
    hull = blob([(0.66, 0.80), (0.74, 0.74), (0.96, 0.73), (1.0, 0.78), (0.93, 0.85), (0.70, 0.86)], n=8)
    S(cv, hull, '#a8743e', bv=0.012, gloss=0.3, sh=0.35, ol=0.6)
    Dt(cv, blob([(0.71, 0.795), (0.76, 0.76), (0.93, 0.755), (0.95, 0.78), (0.9, 0.82), (0.73, 0.825)], n=8), '#6a4424', bv=0.006)
    person(cv, 0.83, 0.81, 0.17, d=-1, coat='#2a4a6a', legs='#2a2a30', skin='#d0a070', hair='#1a1a1a', arm=(140, 120), arm2=(120, 100), lean=0.2, sh=0.2)
    cv.add('#ffffff', ring(0.83, 0.86, 0.17, 0.03, 0.006) * 0.5)
    return fin(cv, 'steel')


@scene
def hz_impr_kelp_farm():
    cv = Canvas(88107)
    rng = cv.rng
    cv.fill(vgrad('#3ac0d8', '#04245a', 0.0, 1.0))
    surf = [(x, 0.1 + 0.012 * math.sin(x * 17) + 0.008 * math.sin(x * 41 + 1)) for x in np.linspace(XL, XR, 70)]
    sm = poly([(XL, -0.1)] + surf + [(XR, -0.1)])
    cv.over(vgrad('#c8f4ff', '#5ad0e8', 0.0, 0.12), sm)
    cv.add('#ffffff', line(surf, 0.006) * 0.6)
    for k in range(9):
        x = -0.1 + 0.15 * k + 0.05 * rng.random()
        ray = poly([(x - 0.02, 0.1), (x + 0.03, 0.1), (x + 0.2, 1.05), (x + 0.08, 1.05)])
        cv.add('#bff4ff', blur(ray, 0.02) * (0.12 + 0.1 * rng.random()) * vmask(1.0, 0.05))
    # far rope (smaller, hazier) and near rope, held by orange floats at the surface; giant kelp rises from them
    for (ry, s, haze_a, nfr) in ((0.56, 0.6, 0.5, 6), (0.88, 1.0, 0.0, 5)):
        rope = curve([(XL, ry + 0.02), (0.25, ry), (0.6, ry + 0.015), (XR, ry - 0.01)], mw(0.012, 0.006) * s + 0.002)
        fl = Z()
        tl = []
        fy = 0.135 + 0.02 * s
        for x in np.arange(0.1, 1.0, 0.27 if s < 1 else 0.4):
            fl = union(fl, ell(x, fy, 0.05 * s + 0.012, 0.035 * s + 0.008))
            tl.append(((x, fy + 0.03 * s), (x, ry)))
        S(cv, lines(tl, mw(0.005, 0.0025)), '#c8d0c0', bv=0, gloss=0, sh=0, ol=0.3)
        S(cv, fl, '#ff7a1a', bv=0.012, gloss=0.7, sh=0.2, ol=0.55)
        stipes, leaves, bulbs = [], [], []
        for i in range(nfr):
            x0 = 0.08 + 0.84 * (i + 0.5) / nfr + 0.04 * (rng.random() - 0.5)
            hgt = (ry - 0.16) * (0.75 + 0.25 * rng.random())
            ph = rng.random() * 6
            path = [(x0 + 0.03 * s * math.sin(ph + t * 4.5), ry - hgt * t) for t in np.linspace(0, 1, 16)]
            stipes.append(path)
            for j, t in enumerate(np.linspace(0.12, 0.96, 9)):
                px, py = path[int(t * 15)]
                sg = 1 if j % 2 else -1
                L = (0.075 + 0.03 * rng.random()) * s
                tipx, tipy = px + sg * L * 0.85, py - L * 0.75
                leaves.append([(px, py), (px + sg * L * 0.5, py - L * 0.05 - 0.012 * s), (tipx, tipy), (px + sg * L * 0.35, py - L * 0.45)])
                bulbs.append((px + sg * 0.008 * s, py - 0.004))
        lm = polys(leaves)
        col = mix('#c8902a', '#2a6a8a', haze_a) if haze_a else '#c8902a'
        S(cv, union(lm, lines(stipes, mw(0.009, 0.0045) * s + 0.002)), vgrad(lighten(col, 0.35), darken(col, 0.3), 0.12, ry), bv=0.006 * s, gloss=0.35,
          sh=0.25 * s, ol=0.4 * s + 0.15, grad=0)
        cv.add('#fff0a0', lm * vmask(ry, 0.12) * (0.25 - 0.2 * haze_a))
        S(cv, dots(bulbs, 0.008 * s + 0.002), lighten(col, 0.15), bv=0.003, gloss=0.6, sh=0, ol=0.35)
        S(cv, rope, '#d8c890', bv=0.002, gloss=0.3, sh=0.2, ol=0.45)
        if haze_a:
            cv.over('#1a5a90', band(0.16, 0.66) * 0.2)
    return fin(cv, 'steel')


# ---------------------------------------------------------------- WI: snow and ice, desert, Mars, Venus
def lavvu(cv, x, base, h, col='#4a4038', poles='#8a6a4a'):
    w = h * 0.42
    cone = poly([(x - w, base), (x - w * 0.12, base - h * 0.92), (x + w * 0.12, base - h * 0.92), (x + w, base)])
    S(cv, lines([((x - w * 0.05, base - h * 0.85), (x - w * 0.4, base - h * 1.12)), ((x + w * 0.05, base - h * 0.85), (x + w * 0.38, base - h * 1.1)),
                 ((x, base - h * 0.85), (x + w * 0.05, base - h * 1.15))], max(0.004, h * 0.025)), poles, bv=0.002, sh=0.15, ol=0.45)
    S(cv, cone, col, bv=min(0.02, h * 0.06), gloss=0.15, sh=0.35, ol=0.55)
    cv.mul(cone * hmask(x - w * 0.2, x + w), 0.3)
    door = poly([(x - w * 0.18, base), (x - w * 0.02, base - h * 0.42), (x + w * 0.16, base)])
    Dt(cv, door, '#1c1612', ol=0.3)
    cv.add('#ffb060', door * 0.15)


def igloo(cv, x, base, r):
    dome = ell(x, base, r, r * 0.8) * band(-1, base + 0.002)
    S(cv, dome, '#f2f6fa', bv=r * 0.35, gloss=0.4, sh=0.35, ol=0.5, depth=1.3)
    jl = []
    for k in range(1, 4):
        yy = base - r * 0.8 * k / 4.0
        jl.append(((x - r * 2, yy), (x + r * 2, yy)))
    cv.mul(lines(jl, mw(0.004, 0.002)) * dome, 0.25)
    tun = union(ell(x + r * 0.55, base, r * 0.38, r * 0.34) * band(-1, base + 0.002), rect(x + r * 0.3, base - r * 0.34, x + r * 0.8, base))
    S(cv, tun, '#e8eef4', bv=r * 0.15, gloss=0.3, sh=0.2, ol=0.5)
    Dt(cv, ell(x + r * 0.82, base - r * 0.08, r * 0.12, r * 0.2) * band(-1, base), '#2a3448')


@scene
def hz_impr_reindeer_camp():
    cv = Canvas(88108)
    rng = cv.rng
    skyfill(cv, '#3a4a8a', '#f4c08a', 0.46, clouds=0.15, cl='#ffd8b0')
    sun(cv, 0.82, 0.44, 0.06, '#ffcf80', '#ff9a40', 6.0, 0.8)
    ridge(cv, [(XL, 0.44), (0.1, 0.42), (0.35, 0.44), (0.6, 0.41), (0.9, 0.435), (XR, 0.42)], '#8a94b8', '#a8b0cc')
    snow = band(0.45, 1.05)
    cv.over(vgrad('#f0e2d4', '#c8d4ea', 0.45, 1.0), snow)
    n = noise(cv.rng, 6, 3)
    cv.over('#a8b8dc', np.clip((n - 0.5) * 3, 0, 1) * snow * 0.35)
    cv.add('#ffe8c8', np.clip((n - 0.65) * 4, 0, 1) * snow * 0.3)
    # long blue shadows to the left (low sun on the right)
    for (x, y, w) in ((0.22, 0.6, 0.14), (0.47, 0.565, 0.1), (0.3, 0.92, 0.22)):
        cv.mul(blur(ell(x - w * 0.7, y + 0.006, w, 0.014), 0.008), 0.25)
    lavvu(cv, 0.27, 0.6, 0.28, '#4a4038')
    lavvu(cv, 0.53, 0.565, 0.2, '#5a4c40')
    cv.over('#d8d4d0', blur(ells([(0.27 - 0.01 * k, 0.29 - 0.04 * k, 0.02 + 0.008 * k, 0.015 + 0.006 * k) for k in range(4)], 2.0), 0.006) * 0.5)
    # the herd behind, smaller
    for (x, b, s, d, col) in ((0.72, 0.62, 0.13, -1, '#8a6a4c'), (0.86, 0.645, 0.14, 1, '#ece6dc'), (0.64, 0.665, 0.12, 1, '#6a4e38')):
        quad(cv, x, b, s, d=d, body=col, leg=0.42, neck=(0.38, -0.45, 0.6, -0.72), head=(0.12, 0.06), belly='#f2ece4',
             antlers='#d8c8a8', tail=0.1, sh=0.25)
    # in front: a reindeer harnessed to a low wooden sledge
    sx = 0.6
    sled = poly([(sx, 0.86), (0.92, 0.84), (0.93, 0.89), (sx + 0.01, 0.91)])
    S(cv, rect(sx + 0.03, 0.78, 0.9, 0.85), '#7a5a3a', bv=0.006, gloss=0.2, sh=0.3, ol=0.55)
    S(cv, rects([(0.67, 0.74, 0.8, 0.79), (0.72, 0.71, 0.86, 0.755)]), '#8a7a6a', bv=0.006, gloss=0.15, sh=0.25, ol=0.5)
    S(cv, union(curve([(sx - 0.03, 0.83), (sx - 0.01, 0.885), (sx + 0.03, 0.9), (0.95, 0.885)], mw(0.014, 0.007))), '#5a3e26', bv=0.003, sh=0.25, ol=0.55)
    hx, hy = quad(cv, 0.38, 0.92, 0.3, d=-1, body='#7a5a3e', leg=0.42, neck=(0.38, -0.45, 0.6, -0.72), head=(0.12, 0.06),
                  belly='#f2ece4', mane='#f0eae0', antlers='#e2d4b4', tail=0.1, sh=0.35)
    S(cv, lines([((0.42, 0.78), (sx + 0.03, 0.83)), ((0.40, 0.75), (0.47, 0.79))], mw(0.007, 0.004)), '#c8402a', bv=0.002, sh=0.15, ol=0.4)
    return fin(cv, 'steel')


@scene
def hz_impr_seal_camp():
    cv = Canvas(88109)
    rng = cv.rng
    skyfill(cv, '#06102e', '#34507e', 0.48, clouds=0.12, cl='#6a7ab0')
    starfield(cv, 60, 0.8, mask=vmask(0.42, 0.1))
    ice = band(0.47, 1.05)
    cv.over(vgrad('#c8d6ea', '#eef4fa', 0.47, 1.0), ice)
    n = noise(cv.rng, 5, 3)
    cv.over('#9ab0d0', np.clip((n - 0.5) * 3, 0, 1) * ice * 0.35)
    cr_ = lines([((XL, 0.6), (0.3, 0.58), (0.55, 0.62), (XR, 0.59)), ((0.1, 0.75), (0.4, 0.72))], mw(0.004, 0.002))
    cv.mul(blur(cr_, 0.002) * ice, 0.2)
    igloo(cv, 0.22, 0.56, 0.12)
    # dog sledge in the background, right
    S(cv, poly([(0.66, 0.535), (0.92, 0.525), (0.92, 0.545), (0.66, 0.555)]), '#6a4a2e', bv=0.004, sh=0.25, ol=0.5)
    S(cv, rect(0.69, 0.49, 0.88, 0.535), '#8a7a66', bv=0.006, gloss=0.15, sh=0.25, ol=0.5)
    S(cv, curve([(0.64, 0.53), (0.65, 0.555), (0.68, 0.56), (0.94, 0.55)], mw(0.008, 0.004)), '#3a2a1a', bv=0.002, sh=0.2, ol=0.45)
    # the hunter at the breathing hole, harpoon raised; his dog lying beside him
    hole = ell(0.66, 0.88, 0.055, 0.02)
    S(cv, ring(0.66, 0.88, 0.068, 0.028, 0.016), '#f4f8fc', bv=0.006, gloss=0.4, sh=0.2, ol=0.35)
    Dt(cv, hole, '#0a1a30', ol=0.4)
    hand, (hx, hy), hr = person(cv, 0.46, 0.9, 0.56, d=1, coat='#e6dcc4', legs='#c8b89a', skin='#b07a50', hair=None,
                                arm=(150, 165), arm2=(160, 170), lean=0.1, hood='#d8ccb0', long_coat=True, gloves='#8a6a4a')
    cv.over('#f8f4ea', blur(sub(ell(hx, hy, hr * 1.45, hr * 1.4), ell(hx + hr * 0.3, hy + hr * 0.1, hr * 1.0, hr * 1.05)), 0.004) * 0.7)
    ax, ay = hand
    S(cv, line([(ax - 0.05, ay - 0.06), (0.645, 0.82)], mw(0.012, 0.006)), '#9a7a52', bv=0.003, gloss=0.3, sh=0.3, ol=0.55)
    S(cv, poly([(0.635, 0.80), (0.655, 0.80), (0.648, 0.845)]), '#e8e4dc', bv=0.003, gloss=0.6, sh=0.2, ol=0.5)
    # the sledge dog, sitting up beside him: pricked ears, curled tail, pale mask
    dm = dog(cv, 0.2, 0.93, 0.24, d=1, col='#5a5c64', sit=True)
    cv.over('#f4f4f2', union(ell(0.272, 0.782, 0.032, 0.018), ell(0.228, 0.865, 0.03, 0.055)) * dm * 0.95)
    cv.over('#101010', ell(0.252, 0.76, 0.006))
    cv.over('#101010', ell(0.301, 0.773, 0.007))
    return fin(cv, 'steel')


@scene
def hz_impr_polar_station():
    cv = Canvas(88110)
    rng = cv.rng
    cv.fill(vgrad('#02040e', '#0e1e3a', 0.0, 0.62))
    starfield(cv, 110, 0.9, mask=vmask(0.6, 0.3))
    # aurora curtain: vertical streaks under a wavy lower edge
    xs = np.linspace(XL, XR, 80)
    lower = 0.36 + 0.06 * np.sin(xs * 5.0) + 0.03 * np.sin(xs * 13 + 1)
    edge = np.interp(XN, xs, lower)
    streak = 0.5 + 0.5 * np.sin(XN * 70 + 3 * np.sin(XN * 7))
    curtain = np.clip(1 - (edge - YN) / 0.26, 0, 1) * (YN < edge) * (YN > 0.02)
    cv.add('#3aff9a', curtain * (0.35 + 0.65 * streak) * 0.75)
    cv.add('#c8ffe0', np.clip(1 - np.abs(YN - edge) / 0.02, 0, 1) * 0.6)
    cv.add('#ff4a9a', np.clip(1 - np.abs(YN - (edge - 0.24)) / 0.06, 0, 1) * 0.15)
    ice = band(0.62, 1.05)
    cv.over(vgrad('#7a90b8', '#dce6f4', 0.62, 1.0), ice)
    cv.add('#3aff9a', ice * vmask(0.75, 0.62) * 0.12)
    n = noise(cv.rng, 8, 2)
    cv.over('#ffffff', np.clip((n - 0.55) * 3, 0, 1) * ice * 0.25)
    # radio mast, dome, red huts on stilts, weather balloon
    K.mast(cv, 0.13, 0.74, 0.56, col='#c8ccd4', beacon='#ff4a3a')
    S(cv, line([(0.6, 0.48), (0.6, 0.22)], mw(0.004, 0.002)), '#e8e8e8', bv=0, sh=0, ol=0.3)
    S(cv, ell(0.6, 0.15, 0.065, 0.075), '#f4f4f0', bv=0.03, gloss=0.6, sh=0.2, ol=0.5)
    S(cv, rect(0.585, 0.22, 0.615, 0.245), '#c8c8c8', bv=0.004, sh=0.1, ol=0.45)
    for (x0, x1, top, bot, legs_y) in ((0.24, 0.6, 0.55, 0.68, 0.77), (0.62, 0.84, 0.6, 0.7, 0.79)):
        legs = rects([(x0 + 0.02 + k * (x1 - x0 - 0.05) / 3.0, bot, x0 + 0.035 + k * (x1 - x0 - 0.05) / 3.0, legs_y) for k in range(4)])
        S(cv, legs, '#6a6e78', bv=0.003, sh=0.25, ol=0.5)
        S(cv, rrect(x0, top, x1, bot, 0.01), '#c8302a', bv=0.012, gloss=0.35, sh=0.4, ol=0.6)
        Dt(cv, rect(x0, top, x1, top + 0.015), '#f0f0f0')
        cv.add('#ffd070', rects([(x, top + 0.035, x + 0.035, top + 0.07) for x in np.arange(x0 + 0.03, x1 - 0.04, 0.07)]) * 0.9)
    S(cv, ell(0.73, 0.6, 0.065) * band(-1, 0.603), '#f6f6f2', bv=0.02, gloss=0.6, sh=0.2, ol=0.5)
    return fin(cv, 'steel')


@scene
def hz_impr_solar_fuel_array():
    cv = Canvas(88111)
    rng = cv.rng
    skyfill(cv, '#6a9ad8', '#f6ead0', 0.3, clouds=0.1)
    sun(cv, 0.2, 0.08, 0.04, '#fffbe8', '#fff0c0', 5.0, 0.6)
    gp = GP(yh=0.3, h=1.6, f=0.5)
    ground(cv, 0.3, '#ecca8a', '#c89a5a', rough=0.2, scale=12)
    haze(cv, 0.3, 0.05, '#f6ead0', 0.6)
    # white tank farm on the horizon at the right, fed by a pipe from the field
    S(cv, line([(0.5, 0.33), (0.74, 0.3)], mw(0.008, 0.004)), '#eef2f4', bv=0.002, gloss=0.5, sh=0.15, ol=0.4)
    for (x, r) in ((0.9, 0.055), (0.79, 0.05)):
        S(cv, rects([(x - r * 0.7, 0.3 - r * 0.6, x - r * 0.55, 0.31), (x + r * 0.55, 0.3 - r * 0.6, x + r * 0.7, 0.31)]), '#8a8e94', bv=0.002, sh=0.15, ol=0.4)
        S(cv, ell(x, 0.3 - r * 1.05, r), '#f6f6f4', bv=r * 0.45, gloss=0.6, sh=0.25, ol=0.5)
    S(cv, union(rect(0.62, 0.22, 0.68, 0.31), ell(0.65, 0.22, 0.03, 0.01)), '#eceef0', bv=0.008, gloss=0.5, sh=0.25, ol=0.5)
    gp = GP(yh=0.3, h=1.0, f=0.5, cx=0.44)
    rowsX = [-2.0, -1.2, -0.4, 0.4, 1.2, 2.0]
    for RX in sorted(rowsX, key=lambda v: -abs(v)):
        z0, z1 = 0.5, 45.0
        lo, hi = RX - 0.27, RX + 0.27
        pan = poly([gp.p(lo, z0, 0.08), gp.p(hi, z0, 0.34), gp.p(hi, z1, 0.34), gp.p(lo, z1, 0.08)])
        cv.mul(blur(poly([gp.p(hi, z0), gp.p(hi + 0.22, z0), gp.p(hi + 0.22, z1), gp.p(hi, z1)]), 0.003), 0.3)
        S(cv, lines([(gp.p(hi - 0.02, Zz, 0.0), gp.p(hi - 0.02, Zz, 0.33)) for Zz in np.arange(0.6, 6.0, 0.45)], mw(0.006, 0.003)), '#5a5e66', bv=0, sh=0, ol=0.35)
        S(cv, pan, hgrad('#6a8ad8', '#0e1c58', gp.p(lo, 1.0)[0], gp.p(hi, 1.0)[0]) if RX < 0 else hgrad('#2a46a0', '#7a9ae0', gp.p(lo, 1.0)[0], gp.p(hi, 1.0)[0]),
          bv=0.004, gloss=0.6, sh=0.2, ol=0.6, grad=0)
        seams = [(gp.p(lo, Zz, 0.08), gp.p(hi, Zz, 0.34)) for Zz in np.arange(0.55, 12.0, 0.4)]
        cv.over('#b8c8ee', lines(seams, mw(0.004, 0.002)) * pan * 0.55)
        cv.over('#b8c8ee', line([gp.p(RX, z0, 0.21), gp.p(RX, z1, 0.21)], mw(0.003, 0.0015)) * pan * 0.4)
        S(cv, line([gp.p(lo - 0.03, z0, 0.06), gp.p(lo - 0.03, z1, 0.06)], mw(0.008, 0.004)), '#f2f4f6', bv=0.002, gloss=0.6, sh=0.15, ol=0.45)
        bub = [gp.p(lo - 0.03, Zz, 0.06) for Zz in (0.62, 0.8, 1.05, 1.4, 1.9, 2.6, 3.6, 5.0)]
        cv.add('#7ae8ff', ells([(bx, by, max(0.003, 0.008 * (by - 0.3) * 3), max(0.003, 0.008 * (by - 0.3) * 3)) for (bx, by) in bub]) * 0.95)
    # a leaf faintly etched on a near panel
    lx, ly = 0.645, 0.74
    leaf = X.leaf(lx, ly, 0.17, ang=-60)
    cv.add('#d8ecff', sub(leaf, X.leaf(lx, ly, 0.13, ang=-60)) * 0.7)
    cv.add('#d8ecff', line([(lx - 0.03, ly + 0.06), (lx + 0.03, ly - 0.06)], mw(0.005, 0.0025)) * 0.55)
    return fin(cv, 'steel')


@scene
def hz_impr_regolith_brickworks():
    cv = Canvas(88112)
    rng = cv.rng
    skyfill(cv, '#c89a88', '#f2d6c4', 0.42, clouds=0.15, cl='#fff0e8')
    ridge(cv, [(XL, 0.4), (0.2, 0.37), (0.45, 0.4), (0.7, 0.36), (XR, 0.39)], '#b06a48', '#a05a3a')
    ground(cv, 0.41, '#c06a40', '#7a3a1e', rough=0.35, scale=12)
    for _ in range(14):
        x, y = randx(rng), 0.45 + 0.5 * rng.random()
        r = 0.006 + 0.012 * (y - 0.4)
        S(cv, ell(x, y, r * 1.4, r), '#6a3420', bv=r * 0.5, gloss=0.2, sh=0.3, ol=0.3)
    # half-built barrel vault of rust-red bricks at the back right
    vx, vb, vw, vh = 0.73, 0.62, 0.42, 0.32
    outer = ell(vx, vb, vw / 2, vh) * band(-1, vb)
    inner = ell(vx, vb, vw / 2 - 0.05, vh - 0.05) * band(-1, vb + 0.01)
    arch_m = sub(outer, inner)
    built = arch_m * union((XN < vx + 0.05).astype(np.float32), (YN > vb - vh * 0.55).astype(np.float32))
    S(cv, built, '#b04a2c', bv=0.01, gloss=0.2, sh=0.4, ol=0.55)
    rows_ = []
    for y in np.arange(vb - vh, vb, 0.022):
        rows_.append(((vx - vw, y), (vx + vw, y)))
    rad = []
    for a in np.linspace(180, 360, 15):
        r_ = math.radians(a)
        rad.append(((vx + (vw / 2 - 0.05) * math.cos(r_), vb + (vh - 0.05) * math.sin(r_)), (vx + vw / 2 * math.cos(r_), vb + vh * math.sin(r_))))
    cv.mul(lines(rad, mw(0.004, 0.002)) * built, 0.4)
    Dt(cv, inner * band(vb - vh, vb), '#3a1a10')
    loose = rects([(vx + 0.06 + 0.026 * k, vb - vh * 0.6 - 0.02 * (k % 2), vx + 0.083 + 0.026 * k, vb - vh * 0.6 + 0.012 - 0.02 * (k % 2)) for k in range(3)])
    S(cv, loose, '#c0583a', bv=0.003, gloss=0.2, sh=0.3, ol=0.5)
    # the robotic press on caterpillar tracks
    S(cv, rrect(0.08, 0.66, 0.5, 0.76, 0.04), '#2e3034', bv=0.012, gloss=0.3, sh=0.45, ol=0.6)
    S(cv, ells([(0.13 + 0.077 * k, 0.71, 0.027, 0.027) for k in range(5)]), '#6a6e76', bv=0.008, gloss=0.4, sh=0, ol=0.45)
    cv.mul(lines([((0.1 + 0.025 * k, 0.665), (0.1 + 0.025 * k, 0.68)) for k in range(16)], 0.003), 0.4)
    S(cv, rrect(0.1, 0.42, 0.48, 0.67, 0.02), vgrad('#c8ccd2', '#8a9098', 0.42, 0.67), bv=0.016, gloss=0.4, sh=0.4, ol=0.6, grad=0)
    S(cv, poly([(0.16, 0.42), (0.2, 0.33), (0.36, 0.33), (0.4, 0.42)]), '#a8acb4', bv=0.01, gloss=0.3, sh=0.3, ol=0.55)
    cv.over('#a04a2c', poly([(0.2, 0.34), (0.36, 0.34), (0.34, 0.36), (0.22, 0.36)]) * 0.9)
    Dt(cv, rect(0.16, 0.48, 0.3, 0.56), '#2a2e36', bv=0.004, ol=0.4)
    cv.add('#ffb050', rect(0.175, 0.5, 0.2, 0.52) * 0.9)
    cv.add('#7af0ff', rect(0.215, 0.5, 0.285, 0.54) * 0.35)
    S(cv, rect(0.33, 0.46, 0.46, 0.62), '#70767e', bv=0.008, gloss=0.4, sh=0.2, ol=0.5)
    S(cv, rect(0.48, 0.56, 0.6, 0.6), '#5a5e66', bv=0.004, gloss=0.3, sh=0.25, ol=0.5)
    S(cv, rect(0.53, 0.535, 0.585, 0.56), '#c0583a', bv=0.003, gloss=0.2, sh=0.15, ol=0.5)
    # pallet stack of fresh bricks
    st = []
    for row in range(5):
        for k in range(3):
            off = 0.018 if row % 2 else 0.0
            x = 0.55 + off + k * 0.07
            y = 0.86 - row * 0.034
            st.append((x, y - 0.03, x + 0.065, y))
    S(cv, rect(0.53, 0.86, 0.79, 0.885), '#8a6a44', bv=0.004, gloss=0.1, sh=0.4, ol=0.5)
    S(cv, rects(st), '#b4502e', bv=0.006, gloss=0.25, sh=0.3, ol=0.55)
    return fin(cv, 'steel')


@scene
def hz_impr_aerostat_habitat():
    cv = Canvas(88113)
    rng = cv.rng
    skyfill(cv, '#c8641c', '#f6d488', 0.7, clouds=0.25, cl='#ffe0a0')
    sun(cv, 0.14, 0.12, 0.05, '#fff6d8', '#ffd890', 6.0, 0.5)
    for i in range(5):
        yb = 0.66 + i * 0.07
        prof = yb + (noise(cv.rng, 3 + i, 2)[0, :] - 0.5) * 0.06
        m = ndi.gaussian_filter((YN >= prof[None, :]).astype(np.float32), 2.0)
        cv.over(mix('#f8eab0', '#d8a850', 0.15 + i * 0.16), m * 0.92)
        cv.add('#fff8e0', m * np.clip(1 - (YN - prof[None, :]) / 0.02, 0, 1) * 0.35)
    # gangways and the gondola town hanging under the big envelope
    truss = lines([((0.28, 0.46), (0.42, 0.42)), ((0.58, 0.42), (0.74, 0.47)), ((0.3, 0.5), (0.4, 0.58)), ((0.7, 0.51), (0.6, 0.58))], mw(0.012, 0.006))
    S(cv, truss, '#a8a090', bv=0.003, gloss=0.3, sh=0.2, ol=0.5)
    cab = lines([((0.4, 0.5), (0.36, 0.6)), ((0.5, 0.52), (0.5, 0.58)), ((0.6, 0.5), (0.64, 0.6))], mw(0.005, 0.0025))
    S(cv, cab, '#6a6458', bv=0, sh=0.15, ol=0.35)
    town = poly([(0.3, 0.58), (0.7, 0.58), (0.64, 0.7), (0.36, 0.7)])
    S(cv, town, vgrad('#b8e4f0', '#5a90a8', 0.58, 0.7), bv=0.01, gloss=0.7, sh=0.35, ol=0.6, grad=0)
    cv.mul(lines([((0.31, 0.62), (0.69, 0.62)), ((0.33, 0.66), (0.67, 0.66))], 0.004) * town, 0.35)
    cv.mul(lines([((x, 0.58), (x - 0.01 * (x - 0.5) / 0.2, 0.7)) for x in np.arange(0.34, 0.68, 0.04)], 0.003) * town, 0.3)
    cv.add('#ffe8a0', rects([(x, 0.6, x + 0.02, 0.612) for x in np.arange(0.35, 0.64, 0.05)] + [(x, 0.64, x + 0.018, 0.652) for x in np.arange(0.37, 0.62, 0.05)]) * town * 0.9)
    S(cv, rect(0.3, 0.575, 0.7, 0.59), '#d8d0b8', bv=0.004, gloss=0.4, sh=0, ol=0.45)
    for (x, y, r) in ((0.2, 0.47, 0.12), (0.8, 0.48, 0.13), (0.5, 0.3, 0.21)):
        cv.mul(blur(shift(ell(x, y, r), 0.015, 0.02), 0.02), 0.25)
        S(cv, ell(x, y, r), rgrad(x - r * 0.4, y - r * 0.45, r * 1.6, '#fff4d0', '#b88a3a'), bv=r * 0.3, gloss=0.6, sh=0, ol=0.55, grad=0)
        cv.mul(arc(x, y, r * 0.98, r * 0.3, 0, 180, mw(0.006, 0.003)) * ell(x, y, r), 0.25)
        cv.mul(arc(x, y, r * 0.35, r * 0.98, 270, 450, mw(0.006, 0.003)) * ell(x, y, r), 0.2)
    S(cv, rects([(0.43, 0.085, 0.47, 0.1), (0.5, 0.08, 0.55, 0.095)]), '#2a3a6a', bv=0.003, gloss=0.6, sh=0.15, ol=0.45)
    return fin(cv, 'steel')


# ---------------------------------------------------------------- WI: Mercury, the ice moons, Titan, routes
def hexapod(cv, x, y, s, d=1, col='#e0b030', arm=False, partial=False):
    """Small six-legged mining machine in gold foil; s = body length."""
    legs = []
    for k in (-1, 0, 1):
        bx = x + k * s * 0.32
        legs.append(((bx, y), (bx - s * 0.18 + k * s * 0.1, y - s * 0.12), (bx - s * 0.26 + k * s * 0.12, y + s * 0.32)))
        legs.append(((bx, y), (bx + s * 0.16 + k * s * 0.1, y - s * 0.1), (bx + s * 0.22 + k * s * 0.12, y + s * 0.34)))
    if partial:
        legs = legs[:3]
    cv.mul(blur(ell(x + s * 0.5, y + s * 0.38, s * 0.7, s * 0.1), 0.006), 0.6)
    S(cv, lines(legs, max(0.004, s * 0.06)), '#5a5a60', bv=0.002, gloss=0.4, sh=0.1, ol=0.45)
    body = ell(x, y - s * 0.05, s * 0.5, s * 0.24)
    if partial:
        S(cv, ring(x, y - s * 0.05, s * 0.46, s * 0.21, max(0.005, s * 0.08)), '#a8a8ae', bv=0.002, gloss=0.4, sh=0.1, ol=0.45)
        cv.over(col, ell(x - s * 0.2, y - s * 0.02, s * 0.2, s * 0.14) * 0.9)
        return body
    S(cv, body, rgrad(x - s * 0.2, y - s * 0.2, s * 0.7, '#fff2b0', col), bv=s * 0.15, gloss=0.8, sh=0, ol=0.5, grad=0)
    cv.mul(lines([((x - s * 0.3, y - s * 0.2), (x - s * 0.1, y + s * 0.1)), ((x + s * 0.1, y - s * 0.24), (x + s * 0.3, y + s * 0.05))], max(0.002, s * 0.025)) * body, 0.3)
    S(cv, ell(x + d * s * 0.42, y - s * 0.1, s * 0.12, s * 0.1), '#2a2e3a', bv=0.003, gloss=0.6, sh=0, ol=0.4)
    if arm:
        S(cv, curve([(x + d * s * 0.3, y - s * 0.15), (x + d * s * 0.7, y - s * 0.55), (x + d * s * 1.05, y - s * 0.3)], max(0.004, s * 0.06)), '#8a8a92', bv=0.002, gloss=0.4, sh=0.1, ol=0.45)
        cv.glow(ell(x + d * s * 1.07, y - s * 0.28, s * 0.05), '#9ae0ff', 0.02, 0.9)
    return body


@scene
def hz_impr_replicator_mine():
    cv = Canvas(88114)
    rng = cv.rng
    cv.fill(vgrad('#000000', '#08080c', 0.0, 0.38))
    starfield(cv, 30, 0.4, mask=vmask(0.36, 0.2))
    d = np.sqrt((XN - 0.17) ** 2 + (YN - 0.13) ** 2)
    cv.add('#fff6e0', np.clip(1 - d / 0.55, 0, 1) ** 2.4 * 0.95)
    cv.over('#ffffff', ell(0.17, 0.13, 0.11, soft=2.0))
    ground(cv, 0.37, '#b4aea4', '#5e5a54', rough=0.3, scale=12)
    cv.add('#fff6e0', band(0.37, 0.45) * vmask(0.46, 0.37) * 0.25)
    for _ in range(9):
        x, y = randx(rng), 0.42 + 0.5 * rng.random()
        rx = 0.02 + 0.05 * (y - 0.36)
        cm = ell(x, y, rx, rx * 0.35, soft=1.0)
        cv.mul(cm, 0.35)
        cv.add('#ffffff', sub(shift(cm, 0.0, 0.006), cm) * 0.3)
    # the stepped open pit: bright ledges, black risers (the Sun is low behind it)
    cx, cy = 0.5, 0.64
    for k in range(5):
        rx, ry, yo = 0.43 - 0.08 * k, 0.21 - 0.038 * k, 0.03 * k
        e = ell(cx, cy + yo, rx, ry)
        cv.over(vgrad(darken('#c8c2b6', 0.12 * k), darken('#8a847a', 0.12 * k), cy + yo - ry, cy + yo + ry), e)
        riser = e * (1 - shift(e, 0.0, 0.032)) * band(-1, cy + yo)
        cv.over('#060606', riser * 0.92)
        cv.add('#fff6e0', sub(e, shift(e, 0.0, -0.006)) * band(cy + yo, 2) * 0.35)
    cv.over('#020202', ell(cx, cy + 0.15, 0.08, 0.035))
    for (x, y, s, dd) in ((0.3, 0.6, 0.06, 1), (0.66, 0.6, 0.055, -1), (0.42, 0.72, 0.06, 1), (0.62, 0.735, 0.05, -1), (0.2, 0.69, 0.055, 1)):
        hexapod(cv, x, y, s, d=dd)
    # in front: a machine builds a copy of itself beside its solar collector
    S(cv, rect(0.83, 0.74, 0.845, 0.9), '#8a8a92', bv=0.003, gloss=0.4, sh=0.4, ol=0.5)
    dish = rot(ell(0.83, 0.71, 0.1, 0.045), 30, 0.83, 0.71)
    cv.mul(blur(shift(dish, 0.03, 0.05), 0.01), 0.5)
    S(cv, dish, '#e8e8ec', bv=0.012, gloss=0.6, sh=0, ol=0.55, depth=-1.0)
    cv.add('#ffffff', rot(ell(0.81, 0.705, 0.06, 0.02), 30, 0.83, 0.71) * 0.4)
    hexapod(cv, 0.34, 0.86, 0.15, d=1, arm=True)
    hexapod(cv, 0.6, 0.88, 0.13, d=-1, partial=True)
    return fin(cv, 'steel')


@scene
def hz_impr_ice_borehole():
    cv = Canvas(88115)
    rng = cv.rng
    cv.fill(vgrad('#010208', '#0a1024', 0.0, 0.4))
    starfield(cv, 90, 0.8, mask=vmask(0.4, 0.2))
    K.planet(cv, 0.74, 0.34, 0.2, 'jupiter')
    # the surface (top of the slab) and the cut-away face below it
    top = poly([(XL, 0.37), (XR, 0.37), (XR, 0.56), (XL, 0.56)])
    cv.over(vgrad('#c8d6e2', '#f2f6fa', 0.37, 0.56), top)
    lin = lines([((XL, 0.42), (0.3, 0.45), (0.6, 0.41), (XR, 0.44)), ((XL, 0.5), (0.2, 0.48), (0.55, 0.53), (XR, 0.49)),
                 ((0.1, 0.39), (0.3, 0.4))], mw(0.006, 0.003))
    cv.over('#a86a48', blur(lin, 0.002) * 0.75)
    face = band(0.56, 0.8)
    cv.over(vgrad('#a8d4ec', '#5a9ac8', 0.56, 0.8), face)
    n = noise(cv.rng, 10, 3)
    cv.add('#e8f6ff', np.clip((n - 0.55) * 3, 0, 1) * face * 0.35)
    strata = lines([((XL, y + 0.01 * math.sin(y * 50)), (XR, y)) for y in (0.6, 0.66, 0.73)], mw(0.004, 0.002))
    cv.mul(strata * face, 0.2)
    cr_ = lines([((0.2, 0.56), (0.24, 0.62), (0.21, 0.7)), ((0.75, 0.56), (0.72, 0.64), (0.78, 0.76))], mw(0.005, 0.0025))
    cv.mul(cr_, 0.35)
    cv.add('#ffffff', band(0.555, 0.565) * 0.6)
    oc = poly([(XL, 1.05)] + [(x, 0.8 + 0.008 * math.sin(x * 20)) for x in np.linspace(XL, XR, 40)] + [(XR, 1.05)])
    cv.over(vgrad('#0e3a78', '#020a24', 0.8, 1.0), oc)
    # glowing shaft down through the ice into the dark water
    sx = 0.43
    cv.glow(line([(sx, 0.56), (sx, 0.9)], 0.01), '#7ae8ff', 0.03, 0.9)
    S(cv, line([(sx, 0.56), (sx, 0.88)], mw(0.012, 0.006)), '#c8f4ff', bv=0.003, gloss=0.6, sh=0, ol=0.35)
    cv.glow(ell(sx, 0.91, 0.03), '#7ae8ff', 0.06, 1.0)
    S(cv, rrect(sx - 0.016, 0.88, sx + 0.016, 0.94, 0.01), '#e8f0f4', bv=0.006, gloss=0.6, sh=0, ol=0.5)
    # the drilling tower on the surface
    S(cv, rect(sx - 0.07, 0.47, sx + 0.07, 0.53), '#d8dce2', bv=0.008, gloss=0.4, sh=0.4, ol=0.55)
    m = union(line([(sx - 0.05, 0.47), (sx, 0.12)], mw(0.01, 0.005)), line([(sx + 0.05, 0.47), (sx, 0.12)], mw(0.01, 0.005)))
    for k in (0.2, 0.4, 0.6, 0.8):
        y = 0.47 - 0.35 * k
        w_ = 0.05 * (1 - k)
        m = union(m, line([(sx - w_, y), (sx + w_, y)], mw(0.007, 0.0035)), line([(sx - w_, y), (sx + 0.05 * (1 - k + 0.2), y - 0.07)], mw(0.006, 0.003)))
    S(cv, m, '#e8ecf0', bv=0.002, gloss=0.4, sh=0.3, ol=0.55)
    cv.glow(ell(sx, 0.12, 0.012), '#ff6a4a', 0.02, 0.9)
    S(cv, rect(0.56, 0.5, 0.66, 0.54), '#8a96a8', bv=0.005, gloss=0.3, sh=0.35, ol=0.5)
    return fin(cv, 'steel')


@scene
def hz_impr_dune_quarry():
    cv = Canvas(88116)
    rng = cv.rng
    skyfill(cv, '#9a5016', '#e89a48', 0.42, clouds=0.2, cl='#f0b060')
    cv.fill(cv.img)
    ground(cv, 0.41, '#5a3a22', '#2e1c10', rough=0.25, scale=10)
    for k, y in enumerate((0.44, 0.48, 0.53, 0.6, 0.69, 0.81, 0.97)):
        amp = 0.004 + 0.003 * k
        pts = [(x, y + amp * math.sin(x * 4 + k)) for x in np.linspace(XL, XR, 40)]
        dune = poly(pts + [(XR, y + 0.04 + 0.02 * k), (XL, y + 0.04 + 0.02 * k)])
        cv.over(vgrad('#8a5a32', '#3a2414', y - 0.01, y + 0.03 + 0.02 * k), dune)
        cv.add('#e8a058', line(pts, 0.004 + 0.002 * k) * 0.45)
    # hopper on legs pouring into a waiting crawler
    S(cv, lines([((0.6, 0.5), (0.58, 0.7)), ((0.76, 0.5), (0.78, 0.7))], mw(0.012, 0.006)), '#5a5e66', bv=0.003, sh=0.3, ol=0.5)
    S(cv, poly([(0.54, 0.36), (0.82, 0.36), (0.72, 0.52), (0.64, 0.52)]), vgrad('#a8acb4', '#6a6e78', 0.36, 0.52), bv=0.012, gloss=0.4, sh=0.35, ol=0.55, grad=0)
    cv.over('#4a2e1a', ell(0.68, 0.37, 0.13, 0.02) * 0.9)
    stream = poly([(0.665, 0.52), (0.695, 0.52), (0.71, 0.66), (0.65, 0.66)])
    cv.over('#6a4426', blur(stream, 0.004) * 0.95)
    S(cv, rrect(0.5, 0.66, 0.9, 0.76, 0.02), '#d0a040', bv=0.012, gloss=0.35, sh=0.4, ol=0.6)
    cv.over('#5a3a20', ell(0.66, 0.665, 0.13, 0.025) * 0.95)
    S(cv, rect(0.8, 0.6, 0.9, 0.67), '#c89838', bv=0.008, gloss=0.4, sh=0.2, ol=0.55)
    Dt(cv, rect(0.82, 0.615, 0.88, 0.64), '#3a3a40', ol=0.3)
    S(cv, rrect(0.5, 0.75, 0.9, 0.81, 0.03), '#2e2e32', bv=0.008, gloss=0.3, sh=0.35, ol=0.55)
    cv.mul(lines([((0.52 + 0.025 * k, 0.755), (0.52 + 0.025 * k, 0.805)) for k in range(16)], 0.003), 0.4)
    # the big tracked scoop working a dune at the left
    S(cv, line([(0.26, 0.6), (0.6, 0.38)], mw(0.016, 0.008)), '#7a7e86', bv=0.003, gloss=0.4, sh=0.2, ol=0.5)
    S(cv, rrect(0.07, 0.72, 0.43, 0.8, 0.03), '#2e2e32', bv=0.008, gloss=0.3, sh=0.4, ol=0.6)
    cv.mul(lines([((0.09 + 0.025 * k, 0.725), (0.09 + 0.025 * k, 0.795)) for k in range(14)], 0.003), 0.4)
    S(cv, rrect(0.11, 0.56, 0.4, 0.73, 0.02), vgrad('#e0b048', '#a87a28', 0.56, 0.73), bv=0.014, gloss=0.4, sh=0.35, ol=0.6, grad=0)
    Dt(cv, rect(0.3, 0.59, 0.37, 0.64), '#2a2e38', ol=0.3)
    cv.add('#ffe0a0', rect(0.31, 0.6, 0.36, 0.615) * 0.4)
    S(cv, line([(0.17, 0.6), (0.11, 0.48)], mw(0.03, 0.015)), '#8a8e96', bv=0.004, gloss=0.4, sh=0.3, ol=0.55)
    bw = ell(0.12, 0.45, 0.07)
    S(cv, bw, '#c89838', bv=0.01, gloss=0.4, sh=0.3, ol=0.6)
    for k in range(8):
        a = 2 * math.pi * k / 8
        S(cv, ell(0.12 + 0.07 * math.cos(a), 0.45 + 0.07 * math.sin(a), 0.02), '#6a6e76', bv=0.004, gloss=0.3, sh=0, ol=0.45)
    cv.over('#4a2e1a', ells([(0.08 + 0.05 * rng.random(), 0.5 + 0.04 * rng.random(), 0.02, 0.012) for _ in range(5)], 1.5) * 0.8)
    haze(cv, 0.42, 0.25, '#e89a48', 0.35)
    cv.over('#d08a40', vmask(0.75, 0.0) * 0.18)
    return fin(cv, 'steel')


@scene
def hz_impr_hop_network():
    cv = Canvas(88117)
    rng = cv.rng
    cv.fill(vgrad('#000000', '#05060c', 0.0, 0.5))
    starfield(cv, 120, 0.9, mask=vmask(0.5, 0.3))
    ground(cv, 0.5, '#b0b0aa', '#5e5e5a', rough=0.3, scale=12)
    for _ in range(10):
        x, y = randx(rng), 0.53 + 0.45 * rng.random()
        rx = 0.015 + 0.06 * (y - 0.5)
        cm = ell(x, y, rx, rx * 0.33, soft=1.0)
        cv.mul(cm, 0.3)
        cv.add('#ffffff', sub(shift(cm, 0.0, 0.005), cm) * 0.3)
    # far pad with a dome beside it, the dotted ballistic arc
    S(cv, ell(0.86, 0.535, 0.05, 0.012), '#d8d8d4', bv=0.003, gloss=0.3, sh=0.2, ol=0.45)
    S(cv, ell(0.76, 0.535, 0.04, 0.032) * band(-1, 0.536), '#e8eef4', bv=0.012, gloss=0.6, sh=0.25, ol=0.5)
    arcpts = bez((0.36, 0.5), (0.6, -0.2), (0.86, 0.52), 40)
    dts = [p for i, p in enumerate(arcpts[2:-1]) if i % 2 == 0]
    cv.glow(dots(dts, 0.008), '#ffd84a', 0.01, 0.6)
    S(cv, dots(dts, mw(0.009, 0.004)), '#ffd84a', bv=0.002, gloss=0.4, sh=0, ol=0.3)
    # near pad, the craft lifting off on its plume
    pad = ell(0.38, 0.84, 0.3, 0.09)
    S(cv, pad, '#cfcfc8', bv=0.012, gloss=0.3, sh=0.3, ol=0.5)
    Dt(cv, ring(0.38, 0.84, 0.2, 0.06, 0.012), '#f0c030')
    cv.add('#ffffff', blur(ell(0.38, 0.83, 0.2, 0.05), 0.03) * 0.6)
    plume = poly([(0.355, 0.6), (0.405, 0.6), (0.47, 0.82), (0.29, 0.82)])
    cv.add('#fff0c0', blur(plume, 0.02) * 0.8)
    cv.add('#ffffff', blur(poly([(0.37, 0.6), (0.39, 0.6), (0.41, 0.72), (0.35, 0.72)]), 0.008) * 0.9)
    lx, ly, s = 0.38, 0.5, 0.16
    legs = lines([((lx - s * 0.3, ly + s * 0.1), (lx - s * 0.7, ly + s * 0.65)), ((lx + s * 0.3, ly + s * 0.1), (lx + s * 0.7, ly + s * 0.65)),
                  ((lx - s * 0.12, ly + s * 0.2), (lx - s * 0.25, ly + s * 0.72)), ((lx + s * 0.12, ly + s * 0.2), (lx + s * 0.25, ly + s * 0.72))], mw(0.008, 0.004))
    S(cv, legs, '#a8a8b0', bv=0.002, gloss=0.4, sh=0, ol=0.5)
    S(cv, ells([(lx - s * 0.7, ly + s * 0.66, s * 0.09, s * 0.03), (lx + s * 0.7, ly + s * 0.66, s * 0.09, s * 0.03),
                (lx - s * 0.25, ly + s * 0.73, s * 0.08, s * 0.03), (lx + s * 0.25, ly + s * 0.73, s * 0.08, s * 0.03)]), '#c8c8d0', bv=0.002, gloss=0.4, sh=0, ol=0.45)
    S(cv, poly([(lx - s * 0.42, ly + s * 0.25), (lx + s * 0.42, ly + s * 0.25), (lx + s * 0.36, ly - s * 0.05), (lx - s * 0.36, ly - s * 0.05)]),
      rgrad(lx - s * 0.2, ly, s * 0.6, '#fff0a0', '#c8901a'), bv=0.01, gloss=0.8, sh=0, ol=0.55, grad=0)
    S(cv, union(rrect(lx - s * 0.3, ly - s * 0.45, lx + s * 0.3, ly - s * 0.03, s * 0.06), ell(lx, ly - s * 0.45, s * 0.3, s * 0.12)), '#f4f4f6', bv=0.012, gloss=0.6, sh=0, ol=0.55)
    Dt(cv, ell(lx + s * 0.08, ly - s * 0.3, s * 0.08, s * 0.07), '#3a5a8a', bv=0.003, gloss=0.6, ol=0.4)
    return fin(cv, 'steel')


@scene
def hz_impr_tether_relay():
    cv = Canvas(88118)
    rng = cv.rng
    cv.fill(vgrad('#000208', '#040a1e', 0.0, 1.0))
    starfield(cv, 110, 0.9)
    earth(cv, 0.42, 1.82, 1.04, light=(-0.4, -0.9))
    K.planet(cv, 0.84, 0.15, 0.07, 'moon')
    # a second, distant tether near the Moon
    S(cv, line([(0.7, 0.3), (0.84, 0.24)], mw(0.005, 0.0025)), '#c8ccd4', bv=0, sh=0, ol=0.3)
    S(cv, ell(0.77, 0.27, 0.01), '#e8ecf0', bv=0.004, gloss=0.6, sh=0, ol=0.4)
    # the turning tether: ghosts of its sweep, the cable, the hub and the tip stations
    hx, hy, L, a0 = 0.38, 0.5, 0.36, 28
    # the sweep of the turning cable: two faint fans trailing behind it
    for sg in (1, -1):
        base_a = a0 if sg > 0 else a0 + 180
        fan = pie(hx, hy, L, -(base_a), -(base_a - 38))
        cv.add('#5a7ac0', fan * 0.14)
    cv.add('#8aaae8', ring(hx, hy, L, L, mw(0.005, 0.0025)) * 0.3 * (np.sin(np.arctan2(YN - hy, XN - hx) * 24) > 0))
    a = math.radians(a0)
    p0 = (hx - L * math.cos(a), hy + L * math.sin(a))
    p1 = (hx + L * math.cos(a), hy - L * math.sin(a))
    S(cv, line([p0, p1], mw(0.014, 0.007)), '#e8ecf4', bv=0.004, gloss=0.6, sh=0, ol=0.5)
    S(cv, ell(hx, hy, 0.05), '#c8ccd4', bv=0.016, gloss=0.6, sh=0, ol=0.55)
    S(cv, ring(hx, hy, 0.05, 0.05, 0.012), '#8a96a8', bv=0.004, gloss=0.5, sh=0, ol=0.45)
    cv.over('#3a4a6a', ell(hx, hy, 0.016))
    for (px, py) in (p0, p1):
        S(cv, rot(rrect(px - 0.04, py - 0.025, px + 0.04, py + 0.025, 0.01), a0, px, py), '#a8b0bc', bv=0.008, gloss=0.5, sh=0, ol=0.55)
        cv.add('#ffd860', ell(px, py, 0.008) * 0.9)
    # the cargo capsule just released from the tip, on its way to the far tether
    tr = bez((p1[0] + 0.03, p1[1] - 0.02), (0.6, 0.16), (0.74, 0.28), 24)
    cv.add('#ffd860', dots([p for i, p in enumerate(tr[4:]) if i % 3 == 0], mw(0.005, 0.0025)) * 0.85)
    cx, cy = p1[0] + 0.05, p1[1] - 0.045
    cap = rot(rrect(cx - 0.03, cy - 0.014, cx + 0.03, cy + 0.014, 0.012), 28, cx, cy)
    S(cv, cap, '#f4f4f0', bv=0.008, gloss=0.7, sh=0, ol=0.55)
    cv.over('#e0a030', rot(rect(cx + 0.012, cy - 0.014, cx + 0.03, cy + 0.014), 28, cx, cy) * cap * 0.9)
    return fin(cv, 'steel')


def depot(cv, x, y, r, arm_ang=-30):
    a = math.radians(arm_ang)
    ca, sa = math.cos(a), math.sin(a)
    arms = lines([((x - ca * r * 1.7, y - sa * r * 1.7), (x + ca * r * 1.7, y + sa * r * 1.7))], max(0.004, r * 0.12))
    S(cv, arms, '#a8acb4', bv=0.002, gloss=0.4, sh=0, ol=0.45)
    for sg in (-1, 1):
        S(cv, ell(x + sg * ca * r * 1.75, y + sg * sa * r * 1.75, r * 0.2), '#d8dce2', bv=r * 0.08, gloss=0.5, sh=0, ol=0.45)
    S(cv, ell(x, y, r), rgrad(x - r * 0.45, y - r * 0.45, r * 1.7, '#ffffff', '#7a8494'), bv=r * 0.25, gloss=0.6, sh=0, ol=0.5, grad=0)
    cv.over('#c8a040', band(y - r * 0.08, y + r * 0.08) * ell(x, y, r) * 0.7)


@scene
def hz_impr_depot_lane():
    cv = Canvas(88119)
    rng = cv.rng
    cv.fill(vgrad('#010206', '#06081a', 0.0, 1.0))
    starfield(cv, 130, 0.9)
    d = np.sqrt((XN - 0.14) ** 2 + (YN - 0.13) ** 2)
    cv.add('#ffe6a0', np.clip(1 - d / 0.2, 0, 1) ** 2 * 0.7)
    cv.over('#fffbe8', ell(0.14, 0.13, 0.025, soft=1.5))
    lane = bez((XL, 1.0), (0.3, 0.52), (XR, 0.06), 60)
    cv.glow(line(lane, 0.004), '#7ab0ff', 0.015, 0.5)
    cv.add('#9ac8ff', line(lane, mw(0.004, 0.002)) * 0.5)

    def at(t):
        return lane[int(t * (len(lane) - 1))]
    for (t, r) in ((0.93, 0.022), (0.83, 0.04), (0.68, 0.075)):
        x, y = at(t)
        depot(cv, x, y, r, -32)
    # a ship approaching the middle depot
    ax, ay = at(0.6)
    ax, ay = ax - 0.02, ay + 0.06
    cv.glow(ell(ax - 0.05, ay + 0.03, 0.02), '#7ae0ff', 0.03, 0.9)
    S(cv, rot(rrect(ax - 0.04, ay - 0.01, ax + 0.04, ay + 0.01, 0.008), 32, ax, ay), '#e8ecf0', bv=0.004, gloss=0.6, sh=0, ol=0.5)
    # the nearest depot with a ship docked at its arm
    x, y = at(0.36)
    x, y = x + 0.02, y
    depot(cv, x, y, 0.15, -32)
    sx, sy = x - math.cos(math.radians(-32)) * 0.15 * 2.2, y - math.sin(math.radians(-32)) * 0.15 * 2.2
    ship = rot(union(rrect(sx - 0.1, sy - 0.03, sx + 0.06, sy + 0.03, 0.02), poly([(sx - 0.1, sy - 0.022), (sx - 0.14, sy - 0.04), (sx - 0.14, sy + 0.04), (sx - 0.1, sy + 0.022)])), 32, sx, sy)
    S(cv, ship, '#dfe4ea', bv=0.012, gloss=0.6, sh=0, ol=0.55)
    cv.over('#3a5a9a', rot(rects([(sx - 0.07 + 0.03 * k, sy - 0.03, sx - 0.06 + 0.03 * k, sy + 0.03) for k in range(4)]), 32, sx, sy) * ship * 0.6)
    return fin(cv, 'steel')


# ---------------------------------------------------------------- WT: improvements on green Mars and the green Moon
GREEN_SKIES = {
    # top, bottom of a greened Mars sky (thicker air: pinks, butterscotch, a first blue)
    'pink': ('#c89090', '#f2d0c0'),
    'salmon': ('#c87a6a', '#f6c4a8'),
    'rose_blue': ('#7a9ad0', '#ecbcb0'),
    'butter_blue': ('#8ab0d8', '#f2d29a'),
    'pale': ('#c0b8c4', '#f4e2d4'),
    'hazy': ('#b89a90', '#ecd2bc'),
}


def mars_sky(cv, kind, horizon, clouds=0.25, cl='#fff4ec'):
    top, bottom = GREEN_SKIES[kind]
    skyfill(cv, top, bottom, horizon, clouds=clouds, cl=cl)


def rosette(cx, cy, r, lobes=11, k=0.22):
    pts = []
    for i in range(lobes * 4):
        t = 2 * math.pi * i / (lobes * 4)
        rr = r * (1 - k + k * abs(math.cos(t * lobes / 2.0)))
        pts.append((cx + rr * math.cos(t), cy + rr * math.sin(t) * 0.8))
    return poly(pts, 0.8)


@scene
def hz_impr_pioneer_crust():
    cv = Canvas(88201)
    rng = cv.rng
    cv.fill('#a65a3a')
    n = noise(cv.rng, 9, 4)
    cv.img = np.clip(cv.img * (0.75 + 0.5 * n[..., None]), 0, 1)
    grit = np.clip((noise(cv.rng, 90, 1) - 0.6) * 4, 0, 1)
    cv.over('#d08a60', grit * 0.4)
    # dark knobbly crust
    crust = np.clip((noise(cv.rng, 4, 4) - 0.47) * 6, 0, 1)
    cv.over('#2a2a1c', crust * 0.92)
    cv.over('#4e5a2a', crust * np.clip((noise(cv.rng, 12, 2) - 0.45) * 3, 0, 1) * 0.8)
    knob = np.clip((noise(cv.rng, 40, 1) - 0.55) * 5, 0, 1) * crust
    cv.add('#8a9a5a', knob * 0.35)
    cv.mul(shift(knob, 0.004, 0.005) * (1 - knob), 0.35)
    # lichen rosettes and moss cushions
    for (x, y, r, col) in ((0.22, 0.62, 0.075, '#f2c830'), (0.62, 0.78, 0.06, '#f08a2a'), (0.42, 0.42, 0.05, '#f2d040'),
                           (0.8, 0.56, 0.045, '#e8742a'), (0.14, 0.86, 0.05, '#e8b830'), (0.5, 0.92, 0.04, '#f2c830')):
        m = rosette(x, y, r, lobes=10 + int(r * 60))
        S(cv, m, col, bv=r * 0.3, gloss=0.3, sh=0.3, ol=0.45)
        cv.mul(ring(x, y, r * 0.55, r * 0.45, r * 0.18) * m, 0.25)
        cv.over(darken(col, 0.35), ell(x, y, r * 0.22, r * 0.18) * 0.8)
    for (x, y, r) in ((0.34, 0.74, 0.05), (0.7, 0.4, 0.04), (0.86, 0.82, 0.045), (0.3, 0.3, 0.035), (0.56, 0.6, 0.035)):
        mm = Z()
        for _ in range(6):
            mm = union(mm, ell(x + (rng.random() - 0.5) * r * 1.4, y + (rng.random() - 0.5) * r * 0.8, r * 0.45, r * 0.38))
        S(cv, mm, '#5aa83a', bv=r * 0.35, gloss=0.35, sh=0.35, ol=0.45)
        cv.add('#c8f080', np.clip((noise(cv.rng, 60, 1) - 0.6) * 4, 0, 1) * mm * 0.5)
    # a gloved hand scattering grey-green pellets
    pel = [(0.5 + 0.28 * t - 0.03 * math.sin(t * 9), 0.36 + 0.42 * t * t + 0.02 * rng.random()) for t in np.linspace(0.05, 0.75, 16)]
    S(cv, dots([(x - 0.12, y - 0.04) for (x, y) in pel[::2]] + pel, mw(0.012, 0.006)), '#8a9a84', bv=0.004, gloss=0.5, sh=0.4, ol=0.45)
    cuff = poly([(0.78, 0.0), (0.98, 0.0), (0.98, 0.14), (0.86, 0.2)])
    S(cv, cuff, '#3a5a8a', bv=0.012, gloss=0.3, sh=0.4, ol=0.55)
    palm = rot(ell(0.74, 0.24, 0.1, 0.075), -35, 0.74, 0.24)
    fing = lines([((0.68, 0.26), (0.6, 0.3)), ((0.69, 0.29), (0.62, 0.35)), ((0.72, 0.31), (0.67, 0.38)), ((0.76, 0.31), (0.73, 0.38))], 0.034)
    thumb = line([(0.7, 0.2), (0.63, 0.19)], 0.034)
    S(cv, union(palm, fing, thumb), '#e8862a', bv=0.02, gloss=0.3, sh=0.45, ol=0.55)
    cv.mul(lines([((0.68, 0.26), (0.62, 0.29)), ((0.69, 0.29), (0.64, 0.33))], 0.004), 0.3)
    return fin(cv, 'steel')


@scene
def hz_impr_tundra_meadow():
    cv = Canvas(88202)
    rng = cv.rng
    mars_sky(cv, 'pink', 0.3, clouds=0.3)
    sun(cv, 0.78, 0.12, 0.025, '#fff6e8', '#ffe0c8', 4.0, 0.4)
    ridge(cv, [(XL, 0.29), (0.1, 0.26), (0.3, 0.28), (0.55, 0.24), (0.8, 0.27), (XR, 0.25)], '#b0604a', '#9a5040')
    haze(cv, 0.29, 0.03, '#f2d0c0', 0.5)
    ground(cv, 0.3, '#b4c890', '#6a9450', rough=0.3, scale=16)
    haze(cv, 0.31, 0.04, '#e8d8c0', 0.35)
    for k, (y0, y1, n_, h) in enumerate(((0.31, 0.45, 220, 0.025), (0.42, 0.62, 160, 0.05), (0.58, 0.85, 110, 0.085), (0.8, 1.02, 70, 0.12))):
        for (x, y) in [(randx(rng), y0 + (y1 - y0) * rng.random()) for _ in range(n_ // 6)]:
            cv.over('#5a7a40', ell(x, y, h * 0.5, h * 0.18, soft=1.5) * 0.45)
        tufts(cv, rng, XL, XR, y0, y1, n_, h, mix('#c8dca0', '#6a9a48', k / 3.0), w=mw(0.004 + 0.001 * k, 0.002 + 0.0007 * k))
    flowers(cv, rng, XL, XR, 0.36, 0.6, 40, 0.012, ['#ffffff', '#ffffff', '#f6e040'])
    flowers(cv, rng, XL, XR, 0.6, 0.8, 14, 0.022, ['#ffffff', '#fff8f0', '#f8e040'])
    # big sedge tussocks and arctic flowers in front: white mountain avens, yellow poppies
    for (x, y, s) in ((0.12, 0.93, 0.13), (0.88, 0.9, 0.12), (0.5, 1.0, 0.12)):
        segs = [((x + (rng.random() - 0.5) * s * 0.6, y), (x + (rng.random() - 0.5) * s * 1.6, y - s * (0.6 + 0.5 * rng.random()))) for _ in range(16)]
        S(cv, lines(segs, mw(0.007, 0.0035)), '#8ab060', bv=0, gloss=0.2, sh=0.25, ol=0.4)
    for (x, y, r, kind) in ((0.3, 0.86, 0.045, 'aven'), (0.68, 0.82, 0.042, 'poppy'), (0.42, 0.94, 0.05, 'poppy'), (0.78, 0.97, 0.05, 'aven'),
                            (0.2, 0.74, 0.03, 'aven'), (0.58, 0.72, 0.028, 'poppy')):
        S(cv, line([(x, y + r * 0.6), (x + r * 0.2, y + r * 2.4)], mw(0.006, 0.003)), '#5a8a3a', bv=0, sh=0.15, ol=0.35)
        if kind == 'aven':
            pet = Z()
            for i in range(8):
                a = 2 * math.pi * i / 8
                pet = union(pet, ell(x + r * 0.55 * math.cos(a), y + r * 0.42 * math.sin(a), r * 0.36, r * 0.24))
            S(cv, pet, '#fbfbf6', bv=r * 0.2, gloss=0.4, sh=0.3, ol=0.45)
            S(cv, ell(x, y, r * 0.3, r * 0.24), '#f2c42a', bv=r * 0.15, gloss=0.5, sh=0, ol=0.4)
        else:
            cup = union(ell(x - r * 0.4, y, r * 0.5, r * 0.55), ell(x + r * 0.4, y, r * 0.5, r * 0.55), ell(x, y - r * 0.25, r * 0.55, r * 0.5))
            S(cv, cup, '#f8d82a', bv=r * 0.3, gloss=0.5, sh=0.3, ol=0.45)
            cv.over('#e0a020', ell(x, y + r * 0.1, r * 0.2, r * 0.16) * 0.9)
    return fin(cv, 'steel')


@scene
def hz_impr_boreal_woodland():
    cv = Canvas(88203)
    rng = cv.rng
    mars_sky(cv, 'salmon', 0.52, clouds=0.2)
    m = ridge(cv, [(XL, 0.5), (0.0, 0.42), (0.3, 0.18), (0.42, 0.16), (0.6, 0.26), (0.85, 0.38), (XR, 0.45)], '#a85a40', '#8a4a34', soft=1.0)
    cv.mul(m * hmask(0.32, 0.9), 0.25)
    haze(cv, 0.45, 0.12, '#f6c4a8', 0.45)
    slope = poly([(XL, 1.05), (XL, 0.62), (0.3, 0.56), (0.7, 0.5), (XR, 0.47), (XR, 1.05)], 1.0)
    cv.over(vgrad('#7aa04a', '#3e6a2c', 0.47, 1.0), slope)
    cv.over('#2e4a22', np.clip((noise(cv.rng, 20, 2) - 0.5) * 3, 0, 1) * slope * 0.3)
    for (x, b, h) in ((0.86, 0.5, 0.2), (0.72, 0.52, 0.17)):
        pine(cv, x, b, h, col='#2e4e34')
    trees = [('larch', 0.12, 0.74, 0.46), ('birch', 0.3, 0.8, 0.5), ('larch', 0.46, 0.7, 0.5), ('birch', 0.6, 0.86, 0.6),
             ('larch', 0.78, 0.8, 0.52), ('larch', 0.92, 0.9, 0.44)]
    for kind, x, b, h in sorted(trees, key=lambda t: t[2]):
        if kind == 'larch':
            larch(cv, x, b, h, col='#e8a82a')
        else:
            birch(cv, x, b, h, crown='#f2c83a')
    tufts(cv, rng, XL, XR, 0.86, 1.0, 50, 0.05, '#4a7a34', w=mw(0.005, 0.003))
    return fin(cv, 'steel')


@scene
def hz_impr_crater_lake():
    cv = Canvas(88204)
    rng = cv.rng
    mars_sky(cv, 'pale', 0.17, clouds=0.25)
    ridge(cv, [(XL, 0.16), (0.2, 0.14), (0.5, 0.165), (0.8, 0.13), (XR, 0.15)], '#b06a50', '#9a5a44')
    ground(cv, 0.17, '#8ab060', '#4e7a34', rough=0.35, scale=14)
    cx, cy, rx, ry = 0.5, 0.56, 0.42, 0.27
    rim = sub(ell(cx, cy, rx, ry), ell(cx, cy + 0.01, rx * 0.8, ry * 0.76))
    S(cv, rim, vgrad('#c87a54', '#8a4a32', cy - ry, cy + ry), bv=0.04, gloss=0.2, sh=0.4, ol=0.5, grad=0)
    rock = np.clip((noise(cv.rng, 22, 2) - 0.5) * 3, 0, 1)
    cv.mul(rock * rim, 0.25)
    cv.over('#6a9a44', rim * np.clip((noise(cv.rng, 8, 2) - 0.55) * 4, 0, 1) * 0.7)
    lake = ell(cx, cy + 0.015, rx * 0.8, ry * 0.75)
    cv.shape(lake, vgrad('#4a8ad0', '#0e2a6a', cy - ry * 0.7, cy + ry * 0.8), bevel=0.03, depth=-1.0, gloss=0.2, shadow=0, outline=0.4,
             ow=mw(0.008, 0.004), grad=0)
    cv.add('#ffffff', lake * np.clip((noise(cv.rng, 30, 2) - 0.6) * 3, 0, 1) * 0.25)
    cv.add('#f4e0d0', ell(cx - 0.08, cy - 0.06, 0.16, 0.05, soft=6.0) * lake * 0.3)
    # reeds and a small wooden jetty on the near shore
    for x0 in (0.18, 0.66):
        segs = []
        for _ in range(14):
            x = x0 + 0.16 * rng.random()
            y = cy + ry * 0.62 + 0.03 * rng.random() - abs(x - cx) * 0.18
            segs.append(((x, y), (x + 0.01 * (rng.random() - 0.5), y - 0.06 - 0.03 * rng.random())))
        S(cv, lines(segs, mw(0.006, 0.003)), '#4a8a2a', bv=0, gloss=0.2, sh=0.2, ol=0.4)
        cv.over('#6a4a2a', dots([s_[1] for s_ in segs[::2]], mw(0.006, 0.003)) * 0.9)
    S(cv, lines([((0.47, 0.86), (0.47, 0.73)), ((0.55, 0.86), (0.55, 0.73))], mw(0.01, 0.005)), '#5a3a22', bv=0, sh=0.3, ol=0.5)
    deck = poly([(0.45, 0.88), (0.57, 0.88), (0.555, 0.7), (0.465, 0.7)])
    S(cv, deck, '#b8864e', bv=0.006, gloss=0.25, sh=0.4, ol=0.55)
    cv.mul(lines([((0.45, y), (0.57, y)) for y in np.arange(0.715, 0.88, 0.022)], 0.003) * deck, 0.35)
    return fin(cv, 'steel')


def house(cv, x, base, w, h, wall='#a8784a', roof='#6a3a2e', stone=False, porch=True, d=1):
    """Small house with a steep roof and a glassed storm porch."""
    body = rect(x - w / 2, base - h, x + w / 2, base)
    S(cv, body, vgrad(lighten(wall, 0.1), darken(wall, 0.2), base - h, base), bv=0.008, gloss=0.15, sh=0.4, ol=0.55, grad=0)
    if stone:
        cv.mul(lines([((x - w / 2, y), (x + w / 2, y)) for y in np.arange(base - h + 0.02, base, 0.022)], 0.003) * body, 0.25)
    else:
        cv.mul(lines([((xx, base - h), (xx, base)) for xx in np.arange(x - w / 2 + 0.015, x + w / 2, 0.018)], 0.003) * body, 0.25)
    rf = poly([(x - w * 0.62, base - h + 0.008), (x, base - h - w * 0.75), (x + w * 0.62, base - h + 0.008)])
    S(cv, rf, roof, bv=0.01, gloss=0.25, sh=0.3, ol=0.55)
    cv.mul(rf * hmask(x - w * 0.1, x + w * 0.6), 0.25)
    S(cv, rect(x + w * 0.22, base - h - w * 0.62, x + w * 0.34, base - h - w * 0.28), '#7a7068', bv=0.004, sh=0.2, ol=0.5)
    cv.add('#ffd890', rect(x - w * 0.36, base - h * 0.75, x - w * 0.12, base - h * 0.45) * 0.85)
    if porch:
        px = x + d * w * 0.18
        pm = rect(px - w * 0.2, base - h * 0.62, px + w * 0.2, base)
        S(cv, pm, vgrad('#d8f0fa', '#7ab0c8', base - h * 0.62, base), bv=0.004, gloss=0.8, sh=0.2, ol=0.55, grad=0)
        cv.add('#ffffff', poly([(px - w * 0.18, base - h * 0.6), (px - w * 0.08, base - h * 0.6), (px - w * 0.18, base - h * 0.3)]) * 0.5)
        cv.over('#6a4a30', rect(px - w * 0.06, base - h * 0.45, px + w * 0.06, base) * 0.5)
        S(cv, poly([(px - w * 0.24, base - h * 0.6), (px, base - h * 0.75), (px + w * 0.24, base - h * 0.6)]), '#d8e4ea', bv=0.003, gloss=0.6, sh=0.15, ol=0.5)


def dog(cv, x, base, s, d=1, col='#6a4a32', light='#e8dcc8', sit=False):
    f = lambda u, v: (x + d * u * s, base + v * s)
    if sit:
        m = union(ell(*f(0.0, -0.3), s * 0.22, s * 0.3), ell(*f(0.18, -0.68), s * 0.15, s * 0.13), poly([f(0.12, -0.78), f(0.14, -0.95), f(0.2, -0.8)]),
                  poly([f(0.2, -0.78), f(0.24, -0.95), f(0.28, -0.78)]), ell(*f(0.33, -0.64), s * 0.1, s * 0.06),
                  lines([(f(0.08, -0.3), f(0.12, 0.0)), (f(-0.14, -0.1), f(0.05, 0.0))], s * 0.08), curve([f(-0.2, -0.15), f(-0.4, -0.35), f(-0.3, -0.55)], s * 0.09))
    else:
        m = union(ell(*f(0.0, -0.42), s * 0.36, s * 0.14), ell(*f(0.38, -0.6), s * 0.12, s * 0.1), ell(*f(0.5, -0.56), s * 0.09, s * 0.05),
                  poly([f(0.32, -0.66), f(0.34, -0.8), f(0.4, -0.66)]),
                  lines([(f(-0.25, -0.4), f(-0.3, 0.0)), (f(-0.15, -0.4), f(-0.1, 0.0)), (f(0.2, -0.4), f(0.16, 0.0)), (f(0.28, -0.4), f(0.34, 0.0))], s * 0.07),
                  curve([f(-0.33, -0.46), f(-0.48, -0.62), f(-0.45, -0.75)], s * 0.07))
    S(cv, m, col, bv=min(0.012, s * 0.08), gloss=0.25, sh=0.3, ol=0.55)
    cv.over(light, m * band(base - s * 0.45, 2) * (0.6 if not sit else 0.0))
    return m


@scene
def hz_impr_open_air_township():
    cv = Canvas(88205)
    rng = cv.rng
    mars_sky(cv, 'rose_blue', 0.5, clouds=0.3)
    ridge(cv, [(XL, 0.46), (0.15, 0.42), (0.45, 0.45), (0.75, 0.4), (XR, 0.44)], '#b8705a', '#a06050')
    haze(cv, 0.46, 0.05, '#ecbcb0', 0.5)
    ground(cv, 0.47, '#8ab45a', '#4a7a32', rough=0.3, scale=14)
    house(cv, 0.2, 0.58, 0.16, 0.1, wall='#b08850', roof='#5a3a34', d=1)
    house(cv, 0.8, 0.6, 0.18, 0.11, wall='#a8a094', roof='#3a3e4a', stone=True, d=-1)
    house(cv, 0.5, 0.56, 0.14, 0.09, wall='#9a6a42', roof='#6a2e2a', d=1)
    house(cv, 0.36, 0.7, 0.2, 0.13, wall='#a87244', roof='#4a2e2a', d=1)
    house(cv, 0.68, 0.74, 0.2, 0.13, wall='#b0aa9e', roof='#7a3a2e', stone=True, d=-1)
    path = poly([(0.42, 1.05), (0.62, 1.05), (0.56, 0.76), (0.52, 0.76)])
    cv.over('#c8b090', path * 0.9)
    tufts(cv, rng, XL, XR, 0.82, 1.0, 50, 0.04, '#4a7a30', w=mw(0.005, 0.003))
    person(cv, 0.4, 0.97, 0.3, d=1, coat='#c8402a', legs='#3a3a44', skin='#d8a882', hair=None, arm=(40, 70), arm2=-15, stride=0.25,
           hood='#a8302a', mask=True, gloves='#2a2a2a')
    S(cv, line([(0.455, 0.78), (0.6, 0.86)], mw(0.004, 0.002)), '#2a2a2a', bv=0, sh=0, ol=0.2)
    dog(cv, 0.66, 0.97, 0.16, d=1, col='#5a4a3a')
    return fin(cv, 'steel')


def apple_tree(cv, x, base, s, rng, fruit='#d82a1e', leaf='#4a8a34'):
    trunk = union(curve([(x, base), (x - s * 0.06, base - s * 0.25), (x + s * 0.03, base - s * 0.45)], s * 0.1),
                  curve([(x - s * 0.03, base - s * 0.3), (x - s * 0.22, base - s * 0.5)], s * 0.06),
                  curve([(x + s * 0.02, base - s * 0.38), (x + s * 0.24, base - s * 0.55)], s * 0.06))
    S(cv, trunk, '#6a4a34', bv=0.004, gloss=0.2, sh=0.3, ol=0.5)
    cm = Z()
    for _ in range(7):
        cm = union(cm, ell(x + (rng.random() - 0.5) * s * 0.7, base - s * (0.6 + 0.22 * rng.random()), s * (0.2 + 0.08 * rng.random()), s * (0.16 + 0.06 * rng.random())))
    S(cv, cm, leaf, bv=min(0.02, s * 0.1), gloss=0.2, sh=0.3, ol=0.45)
    pts = []
    for _ in range(14):
        a, rr = rng.random() * 6.283, s * 0.36 * math.sqrt(rng.random())
        pts.append((x + rr * math.cos(a), base - s * 0.68 + rr * math.sin(a) * 0.65))
    S(cv, dots(pts, max(0.006, s * 0.045)), fruit, bv=0.004, gloss=0.8, sh=0.15, ol=0.45)


@scene
def hz_impr_frost_hardy_orchard():
    cv = Canvas(88206)
    rng = cv.rng
    mars_sky(cv, 'pale', 0.42, clouds=0.3)
    ridge(cv, [(XL, 0.42), (0.05, 0.36), (0.3, 0.24), (0.55, 0.3), (0.85, 0.36), (XR, 0.4)], '#b4644a', '#9a5040', soft=1.0)
    haze(cv, 0.4, 0.06, '#f4e2d4', 0.4)
    ground(cv, 0.43, '#9ab868', '#5a8a3c', rough=0.3, scale=14)
    hedge(cv, XL, XR, 0.5, 0.08, col='#2e5a2c', rng=rng)
    for (x, b, s) in ((0.92, 0.58, 0.16), (0.76, 0.62, 0.2), (0.56, 0.68, 0.26), (0.3, 0.8, 0.34)):
        cv.mul(blur(ell(x + s * 0.15, b + 0.005, s * 0.45, s * 0.08), 0.01), 0.3)
        apple_tree(cv, x, b, s, rng)
    tufts(cv, rng, XL, XR, 0.8, 1.0, 40, 0.04, '#4a7a30', w=mw(0.005, 0.003))
    S(cv, dots([(0.62, 0.92), (0.66, 0.95), (0.12, 0.94)], 0.016), '#d82a1e', bv=0.004, gloss=0.8, sh=0.25, ol=0.45)
    return fin(cv, 'steel')


@scene
def hz_impr_open_sky_fields():
    cv = Canvas(88207)
    rng = cv.rng
    mars_sky(cv, 'salmon', 0.34, clouds=0.25)
    ridge(cv, [(XL, 0.33), (0.2, 0.31), (0.5, 0.33), (0.8, 0.3), (XR, 0.32)], '#b0604a', '#9a5040')
    haze(cv, 0.33, 0.03, '#f6c4a8', 0.5)
    gp = GP(yh=0.34, h=1.0, f=0.5, cx=0.56)
    cv.over('#7a5a3a', band(0.34, 1.05))
    strips = [(-2.6, -1.6, 'g'), (-1.6, -0.95, 'p'), (-0.95, -0.15, 'g'), (-0.15, 0.45, 'p'), (0.45, 1.3, 'g'), (1.3, 1.9, 'p'), (1.9, 2.8, 'g')]
    for (x0, x1, kind) in strips:
        m = gp.quad(x0, 0.5, x1, 40)
        if kind == 'g':
            cv.over(vgrad('#f2d070', '#c8941e', 0.34, 1.0), m)
            n = noise(cv.rng, 40, 2)
            cv.add('#fff0b0', m * np.clip((n - 0.55) * 3, 0, 1) * 0.35)
        else:
            cv.over(vgrad('#6a5236', '#4a3420', 0.34, 1.0), m)
            rows = lines([(gp.p(x0 + (x1 - x0) * t, 0.5), gp.p(x0 + (x1 - x0) * t, 40)) for t in np.linspace(0.15, 0.85, 4)], mw(0.02, 0.01))
            cv.over('#4a9a3a', rows * m)
            cv.add('#a8e080', rows * m * np.clip((noise(cv.rng, 50, 1) - 0.5) * 3, 0, 1) * 0.3)
    # ears of barley in the very front
    segs = []
    for _ in range(26):
        x = 0.62 + 0.35 * rng.random()
        y = 0.86 + 0.14 * rng.random()
        segs.append(((x, y + 0.04), (x + 0.01, y - 0.05)))
    S(cv, lines(segs, mw(0.012, 0.006)), '#e8c050', bv=0.003, gloss=0.4, sh=0.2, ol=0.4)
    hedge(cv, XL, 0.2, 0.42, 0.045, col='#2e5a2c', rng=rng)
    hx, hy = gp.p(0.85, 9)
    S(cv, union(rect(hx - 0.03, hy - 0.035, hx + 0.03, hy), rect(hx + 0.01, hy - 0.055, hx + 0.03, hy - 0.035)), '#c83a2a', bv=0.004, gloss=0.4, sh=0.3, ol=0.5)
    cv.over('#f6e8b0', ells([(hx - 0.045, hy - 0.02, 0.02, 0.012)], 2.0) * 0.6)
    return fin(cv, 'steel')


def barn(cv, x0, x1, base, h, col='#a83a2a', roof='#4a3a34'):
    w = x1 - x0
    body = rect(x0, base - h, x1, base)
    S(cv, body, vgrad(lighten(col, 0.1), darken(col, 0.2), base - h, base), bv=0.008, gloss=0.15, sh=0.4, ol=0.55, grad=0)
    cv.mul(lines([((xx, base - h), (xx, base)) for xx in np.arange(x0 + 0.012, x1, 0.016)], 0.003) * body, 0.25)
    rf = poly([(x0 - 0.02, base - h + 0.005), (x0 + 0.04, base - h - h * 0.6), (x1 - 0.04, base - h - h * 0.6), (x1 + 0.02, base - h + 0.005)])
    S(cv, rf, roof, bv=0.008, gloss=0.25, sh=0.3, ol=0.55)
    for xx in np.arange(x0 + 0.03, x1 - 0.04, 0.07):
        Dt(cv, rect(xx, base - h * 0.62, xx + 0.035, base - h * 0.3), '#f2e6c8', ol=0.3)


@scene
def hz_impr_steppe_farmstead():
    cv = Canvas(88208)
    rng = cv.rng
    mars_sky(cv, 'hazy', 0.42, clouds=0.25)
    ridge(cv, [(XL, 0.42), (0.1, 0.3), (0.3, 0.26), (0.55, 0.33), (0.8, 0.36), (XR, 0.4)], '#b4583e', '#983e2e', soft=1.0)
    haze(cv, 0.4, 0.06, '#ecd2bc', 0.4)
    ground(cv, 0.43, '#9ac060', '#5a8a38', rough=0.3, scale=14)
    for (y, col) in ((0.45, '#c8a848'), (0.475, '#7ab04a'), (0.5, '#d8b858')):
        cv.over(col, band(y, y + 0.022) * 0.85)
    barn(cv, 0.06, 0.56, 0.62, 0.11, col='#a8402c', roof='#4a3a34')
    S(cv, union(poly([(0.6, 0.52), (0.92, 0.52), (0.95, 0.56), (0.57, 0.56)]), rects([(0.61, 0.56, 0.625, 0.64), (0.89, 0.56, 0.905, 0.64)])), '#6a4a34', bv=0.006, gloss=0.2, sh=0.35, ol=0.55)
    S(cv, rects([(0.63, 0.575, 0.7, 0.64), (0.71, 0.575, 0.78, 0.64), (0.79, 0.575, 0.88, 0.64), (0.67, 0.53, 0.75, 0.575), (0.76, 0.53, 0.84, 0.575)]), '#e2b84a', bv=0.006, gloss=0.3, sh=0.25, ol=0.5)
    tufts(cv, rng, XL, XR, 0.66, 1.0, 70, 0.04, '#4a7a30', w=mw(0.005, 0.003))
    horse(cv, 0.6, 0.79, 0.22, d=-1, body='#8a5a36', mane='#2e2018', graze=True)
    cow(cv, 0.82, 0.86, 0.24, d=-1, body='#6a3a24', patch='#f2ece2', graze=True)
    horse(cv, 0.26, 0.95, 0.34, d=1, body='#ece6dc', mane='#b8ae9e')
    cow(cv, 0.74, 0.99, 0.3, d=-1, body='#262220', patch='#f0ece4')
    return fin(cv, 'steel')


@scene
def hz_impr_regolith_gardens():
    cv = Canvas(88209)
    rng = cv.rng
    cv.fill(vgrad('#040a2a', '#1a2e6a', 0.0, 0.3))
    starfield(cv, 50, 0.6, mask=vmask(0.28, 0.0))
    earth(cv, 0.74, 0.2, 0.15, light=(-0.7, -0.3))
    ground(cv, 0.3, '#a8a8a4', '#6a6a66', rough=0.3, scale=12)
    haze(cv, 0.3, 0.03, '#4a6ab0', 0.4)
    gp = GP(yh=0.3, h=1.0, f=0.5, cx=0.48)
    for (x0, x1) in ((-1.6, -0.75), (-0.6, 0.25), (0.4, 1.25)):
        for (z0, z1) in ((0.62, 0.98), (1.12, 1.62), (1.82, 2.7), (3.0, 4.6)):
            m = gp.quad(x0, z0, x1, z1)
            S(cv, m, '#9a9a96', bv=0.006, gloss=0.2, sh=0.25, ol=0.45)
            inner = gp.quad(x0 + 0.06, z0 + 0.03, x1 - 0.06, z1 - 0.04)
            cv.shape(inner, '#3a2e26', bevel=0.004, depth=-0.8, gloss=0.05, shadow=0, outline=0.3, ow=mw(0.006, 0.003), grad=0)
            k = gp.scale((z0 + z1) / 2)
            pts = []
            for X in np.linspace(x0 + 0.16, x1 - 0.16, 4):
                for Zz in np.linspace(z0 + 0.08, z1 - 0.1, 3):
                    pts.append(gp.p(X, Zz))
            pl = Z()
            for (px, py) in pts:
                r = 0.06 * k
                pl = union(pl, ell(px - r * 0.5, py - r * 0.3, r, r * 0.7), ell(px + r * 0.5, py - r * 0.3, r, r * 0.7), ell(px, py - r * 0.8, r * 0.9, r * 0.8))
            S(cv, pl, '#5ad83a', bv=min(0.01, 0.03 * k), gloss=0.4, sh=0.25, ol=0.45)
    return fin(cv, 'steel')


# ---------------------------------------------------------------- WT: buildings (Mars 'copper', Moon 'steel')
def glass_tank(cv, x, base, w, h, liquid='#5ae05a', glowc='#7aff6a', rng=None):
    rng = rng or np.random.default_rng(int(x * 1000))
    body = union(rect(x - w / 2, base - h, x + w / 2, base), ell(x, base, w / 2, w * 0.14))
    cv.glow(body, glowc, 0.05, 0.45)
    S(cv, body, vgrad('#c8f0d8', '#7ab894', base - h, base), bv=w * 0.3, gloss=0.8, sh=0.35, ol=0.55, grad=0)
    liq = body * band(base - h * 0.85, 2)
    cv.over(liquid, liq * 0.75)
    cv.add(glowc, liq * hmask(x + w / 2, x - w / 2) * 0.35)
    for _ in range(7):
        bx, by = x + (rng.random() - 0.5) * w * 0.6, base - h * (0.1 + 0.7 * rng.random())
        cv.add('#ffffff', ring(bx, by, w * 0.05, w * 0.05, max(0.003, w * 0.02)) * 0.6)
    cv.add('#ffffff', rect(x - w * 0.36, base - h * 0.95, x - w * 0.24, base - h * 0.05) * 0.4)
    S(cv, union(rect(x - w * 0.56, base - h - 0.02, x + w * 0.56, base - h + 0.012), rect(x - w * 0.56, base - 0.008, x + w * 0.56, base + 0.02)), '#9aa4b0', bv=0.006, gloss=0.5, sh=0.2, ol=0.5)


@scene
def hz_biocrust_inoculum_works():
    cv = Canvas(88301)
    rng = cv.rng
    cv.fill(vgrad('#6a2e1e', '#a84a2c', 0.0, 0.7))
    win = rrect(0.08, 0.08, 0.92, 0.4, 0.02)
    cv.over(vgrad('#d89a7a', '#f2c8a8', 0.08, 0.4), win)
    cv.over('#b0583a', poly([(0.08, 0.4), (0.08, 0.3), (0.3, 0.26), (0.55, 0.31), (0.8, 0.25), (0.92, 0.29), (0.92, 0.4)]) * win)
    cv.mul(lines([((0.36, 0.08), (0.36, 0.4)), ((0.64, 0.08), (0.64, 0.4))], mw(0.012, 0.006)), 0.6)
    cv.over('#4a5058', sub(rrect(0.065, 0.065, 0.935, 0.415, 0.025), win) * 0.9)
    cv.over(vgrad('#6a6e76', '#3a3e46', 0.7, 1.0), band(0.7, 1.05))
    for (x, h) in ((0.18, 0.5), (0.38, 0.56), (0.58, 0.5)):
        glass_tank(cv, x, 0.74, 0.15, h, rng=rng)
    S(cv, lines([((0.18, 0.22), (0.18, 0.18), (0.58, 0.18), (0.58, 0.22)), ((0.38, 0.16), (0.38, 0.18))], mw(0.012, 0.006)), '#a8b0ba', bv=0.003, gloss=0.5, sh=0.2, ol=0.5)
    # drying rack with trays of dark-green flakes
    S(cv, lines([((0.7, 0.5), (0.7, 0.86)), ((0.92, 0.5), (0.92, 0.86))], mw(0.012, 0.006)), '#8a929c', bv=0.003, gloss=0.4, sh=0.3, ol=0.5)
    for y in (0.54, 0.65, 0.76):
        tr = poly([(0.66, y), (0.96, y), (0.94, y + 0.045), (0.68, y + 0.045)])
        S(cv, tr, '#b8c0c8', bv=0.004, gloss=0.4, sh=0.3, ol=0.5)
        fl = tr * band(y - 0.01, y + 0.025)
        cv.over('#2e4a22', fl * 0.95)
        cv.add('#6a9a3a', fl * np.clip((noise(cv.rng, 70, 1) - 0.5) * 3, 0, 1) * 0.6)
    # a sack of inoculum pellets with a lichen sign
    sack = blob([(0.2, 0.97), (0.17, 0.82), (0.22, 0.72), (0.3, 0.69), (0.4, 0.72), (0.45, 0.82), (0.42, 0.97)], n=8)
    S(cv, sack, '#e2d6b8', bv=0.03, gloss=0.2, sh=0.45, ol=0.55)
    cv.mul(lines([((0.25, 0.72), (0.27, 0.8)), ((0.37, 0.72), (0.35, 0.8))], 0.004) * sack, 0.25)
    lm = rosette(0.31, 0.86, 0.055, lobes=9, k=0.3)
    S(cv, lm, '#d8a82a', bv=0.008, gloss=0.3, sh=0, ol=0.5)
    cv.over('#6a8a2a', ell(0.31, 0.86, 0.02, 0.016))
    pel = [(0.47 + 0.07 * rng.random(), 0.93 + 0.05 * rng.random()) for _ in range(9)]
    S(cv, dots(pel, mw(0.01, 0.005)), '#7a8a6a', bv=0.003, gloss=0.4, sh=0.3, ol=0.45)
    return fin(cv, 'copper')


@scene
def hz_topsoil_composting_yards():
    cv = Canvas(88302)
    rng = cv.rng
    mars_sky(cv, 'pink', 0.3, clouds=0.2)
    ridge(cv, [(XL, 0.29), (0.25, 0.27), (0.6, 0.29), (XR, 0.26)], '#b0604a', '#9a5040')
    ground(cv, 0.3, '#7ab04a', '#4a7a30', rough=0.3, scale=16)
    gp = GP(yh=0.3, h=1.0, f=0.5, cx=0.42)
    yard = poly([gp.p(-2.5, 0.5), gp.p(2.0, 0.5), gp.p(2.0, 4.5), gp.p(-2.5, 4.5)])
    cv.over(vgrad('#8a6a4a', '#5a4430', 0.36, 1.0), yard)
    rows = [-1.5, -0.6, 0.3, 1.2]
    for X in rows[::-1]:
        top_line = [gp.p(X, Zz, 0.22) for Zz in np.linspace(0.55, 4.3, 20)]
        left = [gp.p(X - 0.3, Zz) for Zz in np.linspace(0.55, 4.3, 20)]
        right = [gp.p(X + 0.3, Zz) for Zz in np.linspace(0.55, 4.3, 20)]
        wr = poly(left + right[::-1], 0.8)
        cv.shape(wr, vgrad('#4a3424', '#2a1c12', 0.34, 1.0), bevel=0.02, gloss=0.15, shadow=0.35, outline=0.5, ow=mw(0.008, 0.004), grad=0)
        cv.add('#8a6a4a', wr * np.clip((noise(cv.rng, 50, 1) - 0.5) * 3, 0, 1) * 0.3)
        for Zz in (0.8, 1.5, 2.6):
            sx, sy = gp.p(X, Zz, 0.25)
            k = gp.scale(Zz)
            st = ells([(sx + 0.02 * k * j, sy - 0.05 * k * (j + 1), 0.05 * k * (1 + 0.4 * j), 0.035 * k * (1 + 0.3 * j)) for j in range(4)], 3.0)
            cv.over('#f4f0ec', st * 0.45)
    # the windrow turner straddling a row
    tx, ty = gp.p(-0.6, 1.0)
    k = gp.scale(1.0)
    frame = union(rect(tx - 0.42 * k, ty - 0.42 * k, tx + 0.42 * k, ty - 0.3 * k), rect(tx - 0.42 * k, ty - 0.42 * k, tx - 0.32 * k, ty),
                  rect(tx + 0.32 * k, ty - 0.42 * k, tx + 0.42 * k, ty))
    S(cv, frame, '#e0a028', bv=0.01, gloss=0.4, sh=0.4, ol=0.6)
    S(cv, rect(tx + 0.12 * k, ty - 0.56 * k, tx + 0.36 * k, ty - 0.42 * k), '#d09020', bv=0.006, gloss=0.4, sh=0.2, ol=0.55)
    Dt(cv, rect(tx + 0.16 * k, ty - 0.53 * k, tx + 0.32 * k, ty - 0.46 * k), '#7ac0d8', bv=0.002)
    S(cv, ells([(tx - 0.37 * k, ty, 0.08 * k, 0.06 * k), (tx + 0.37 * k, ty, 0.08 * k, 0.06 * k)]), '#2a2a2a', bv=0.004, gloss=0.3, sh=0.2, ol=0.5)
    cv.over('#f4f0ec', ells([(tx + 0.05 * k * j, ty - 0.5 * k - 0.07 * k * j, 0.08 * k + 0.02 * j, 0.05 * k) for j in range(4)], 3.0) * 0.5)
    # a heap of crushed red rock
    heap = union(poly([(0.62, 0.97), (0.8, 0.7), (0.98, 0.97)]), ell(0.8, 0.97, 0.18, 0.04))
    S(cv, heap, '#c05a34', bv=0.03, gloss=0.2, sh=0.4, ol=0.55)
    cv.over('#7a2e18', heap * hmask(0.78, 0.98) * 0.4)
    S(cv, dots([(0.66 + 0.28 * rng.random(), 0.78 + 0.18 * rng.random()) for _ in range(14)], 0.009), '#d8784a', bv=0.003, gloss=0.3, sh=0, ol=0.3)
    return fin(cv, 'copper')


def hive(cv, x, base, w, h, col='#f4f2ee'):
    body = rect(x - w / 2, base - h, x + w / 2, base)
    S(cv, body, vgrad('#ffffff', '#c8c4bc', base - h, base), bv=0.006, gloss=0.3, sh=0.4, ol=0.55, grad=0)
    cv.mul(lines([((x - w / 2, base - h * k), (x + w / 2, base - h * k)) for k in (0.36, 0.7)], max(0.003, w * 0.03)) * body, 0.3)
    S(cv, rect(x - w * 0.6, base - h - w * 0.14, x + w * 0.6, base - h + w * 0.02), '#8a929c', bv=0.004, gloss=0.4, sh=0.2, ol=0.5)
    Dt(cv, rect(x - w * 0.2, base - h * 0.12, x + w * 0.2, base - h * 0.05), '#2a2420')
    S(cv, rect(x - w * 0.5, base, x + w * 0.5, base + h * 0.12), '#6a5a48', bv=0.003, sh=0.25, ol=0.45)


def bee(cv, x, y, r):
    cv.add('#ffffff', ells([(x - r * 0.5, y - r * 0.9, r * 0.7, r * 0.45), (x + r * 0.5, y - r * 0.9, r * 0.7, r * 0.45)], 0.8) * 0.6)
    b = ell(x, y, r * 1.1, r * 0.75)
    S(cv, b, '#e8b020', bv=r * 0.3, gloss=0.6, sh=0, ol=0.6)
    cv.over('#1a1410', b * (np.sin((XN - x) / max(r, 1e-3) * 4.5) > 0.3) * 0.85)


@scene
def hz_pollinator_apiaries():
    cv = Canvas(88303)
    rng = cv.rng
    mars_sky(cv, 'butter_blue', 0.42, clouds=0.25)
    ridge(cv, [(XL, 0.4), (0.3, 0.36), (0.6, 0.39), (XR, 0.35)], '#b06a50', '#9a5a44')
    ground(cv, 0.42, '#9ac464', '#5a9038', rough=0.3, scale=16)
    hedge(cv, XL, XR, 0.47, 0.05, col='#3a6a30', rng=rng)
    for (x, b, w) in ((0.12, 0.6, 0.11), (0.28, 0.585, 0.1), (0.43, 0.57, 0.09), (0.56, 0.56, 0.08)):
        hive(cv, x, b, w, w * 1.05)
    tufts(cv, rng, XL, XR, 0.6, 1.0, 80, 0.05, '#4a8a30', w=mw(0.005, 0.003))
    flowers(cv, rng, XL, 0.5, 0.64, 0.98, 14, 0.035, ['#f6d830', '#f8e040', '#ffffff'])
    for (x, y) in ((0.2, 0.68), (0.33, 0.77), (0.12, 0.84), (0.44, 0.66), (0.38, 0.9)):
        bee(cv, x, y, 0.016)
    # a frame of golden comb held up in front
    fx0, fy0, fx1, fy1 = 0.52, 0.5, 0.95, 0.86
    fr = rect(fx0, fy0, fx1, fy1)
    S(cv, fr, '#b8864e', bv=0.008, gloss=0.3, sh=0.45, ol=0.6)
    comb = rect(fx0 + 0.025, fy0 + 0.035, fx1 - 0.025, fy1 - 0.02)
    cv.over(vgrad('#ffd060', '#d88a10', fy0, fy1), comb)
    k = 2 * math.pi / mw(0.034, 0.02)
    hexm = Z()
    for a in (0, 60, 120):
        r_ = math.radians(a)
        hexm = hexm + np.cos(k * ((XN - 0.7) * math.cos(r_) + (YN - 0.6) * math.sin(r_)))
    walls = np.clip((0.0 - hexm) * 1.2, 0, 1)
    cv.over('#a86a10', walls * comb * 0.7)
    cv.add('#fff4c0', np.clip((hexm - 1.6) * 2, 0, 1) * comb * 0.5)
    S(cv, rect(fx0 - 0.03, fy0 - 0.02, fx1 + 0.03, fy0 + 0.02), '#a8784a', bv=0.006, gloss=0.3, sh=0.3, ol=0.6)
    for hx in (fx0 - 0.02, fx1 + 0.0):
        S(cv, ell(hx + 0.01, fy0 + 0.01, 0.035, 0.03), '#e8c8a0', bv=0.01, gloss=0.3, sh=0.3, ol=0.55)
    bee(cv, 0.66, 0.66, 0.014)
    bee(cv, 0.8, 0.74, 0.014)
    return fin(cv, 'copper')


@scene
def hz_open_air_promenade():
    cv = Canvas(88304)
    rng = cv.rng
    mars_sky(cv, 'butter_blue', 0.44, clouds=0.3)
    ridge(cv, [(XL, 0.44), (0.0, 0.36), (0.2, 0.4), (0.4, 0.44)], '#7aa84a', '#5a8a38')
    ridge(cv, [(0.6, 0.44), (0.8, 0.37), (1.0, 0.41), (XR, 0.38)], '#7aa84a', '#5a8a38')
    # the domed city at the end of the avenue, its gate open
    dm = ell(0.5, 0.45, 0.26, 0.2) * band(-1, 0.452)
    cv.shape(dm, vgrad('#e8f4fa', '#9ac0d4', 0.25, 0.45), bevel=0.04, depth=1.4, gloss=0.8, shadow=0.3, outline=0.5, ow=mw(0.008, 0.004), grad=0)
    cv.mul(union(arc(0.5, 0.45, 0.13, 0.2, 180, 360, 0.004), arc(0.5, 0.45, 0.26, 0.1, 180, 360, 0.004)) * dm, 0.2)
    cv.over('#a8b0b8', rects([(0.38, 0.38, 0.42, 0.45), (0.46, 0.33, 0.52, 0.45), (0.56, 0.37, 0.6, 0.45)]) * dm * 0.6)
    gate = union(rect(0.44, 0.38, 0.56, 0.455), ell(0.5, 0.38, 0.06, 0.04))
    S(cv, gate, '#c8ccd2', bv=0.006, gloss=0.4, sh=0.2, ol=0.55)
    Dt(cv, union(rect(0.465, 0.395, 0.535, 0.455), ell(0.5, 0.395, 0.035, 0.025)), '#ffe8b0', bv=0.002)
    ground(cv, 0.452, '#8ab858', '#4e8034', rough=0.3, scale=14)
    av = poly([(0.47, 0.452), (0.53, 0.452), (0.95, 1.05), (0.05, 1.05)])
    cv.over(vgrad('#c8bca8', '#a89c88', 0.45, 1.0), av)
    cv.mul(lines([((0.5 - 0.45 * t, 0.452 + 0.6 * t), (0.5 + 0.45 * t, 0.452 + 0.6 * t)) for t in (0.08, 0.17, 0.3, 0.47, 0.7, 0.97)], mw(0.004, 0.002)) * av, 0.25)
    for t in (0.18, 0.4, 0.75):
        for sg in (-1, 1):
            x = 0.5 + sg * (0.035 + 0.5 * t)
            b = 0.452 + 0.6 * t
            hgt = 0.06 + 0.32 * t
            S(cv, line([(x, b), (x, b - hgt * 0.5)], max(0.004, 0.012 * t + 0.002)), '#6a4a34', bv=0.002, sh=0.25, ol=0.45)
            bush(cv, x, b - hgt * 0.4, hgt * 0.45, '#5aa04a', n=4, sh=0.2)
            if t > 0.3:
                bx = x - sg * 0.06 * t
                S(cv, union(rect(bx - 0.06 * t, b - 0.035 * t, bx + 0.06 * t, b - 0.02 * t), rect(bx - 0.06 * t, b - 0.07 * t, bx + 0.06 * t, b - 0.06 * t)), '#8a5a34', bv=0.002, sh=0.25, ol=0.45)
    person(cv, 0.42, 0.95, 0.3, d=1, coat='#3a5a8a', legs='#2a2a34', skin='#d8a882', hair='#4a3022', arm=10, arm2=-12, stride=0.18, mask=True, long_coat=True)
    person(cv, 0.6, 0.98, 0.32, d=-1, coat='#a8402a', legs='#2e2a2a', skin='#b07a50', hair='#1a1a1a', arm=-10, arm2=14, stride=0.2, mask=True, long_coat=True)
    person(cv, 0.56, 0.66, 0.13, d=1, coat='#c8a040', legs='#2a2a34', skin='#d8a882', hair='#4a3022', arm=8, arm2=-8, stride=0.15, mask=True, sh=0.2)
    return fin(cv, 'copper')


@scene
def hz_regolith_soil_laboratory():
    cv = Canvas(88305)
    rng = cv.rng
    cv.fill(vgrad('#2a3442', '#4a5666', 0.0, 0.6))
    win = ell(0.24, 0.22, 0.12)
    cv.over(vgrad('#000006', '#0a1030', 0.1, 0.3), win)
    cv.over('#8a8a86', win * band(0.25, 1))
    earth(cv, 0.28, 0.18, 0.035)
    S(cv, ring(0.24, 0.22, 0.125, 0.125, 0.025), '#8a96a6', bv=0.008, gloss=0.5, sh=0.3, ol=0.55)
    # grow lamps
    for x in (0.5, 0.78):
        S(cv, line([(x, 0.0), (x, 0.2)], mw(0.008, 0.004)), '#6a7480', bv=0.002, sh=0, ol=0.4)
        cv.add('#ffe8f4', blur(poly([(x - 0.06, 0.24), (x + 0.06, 0.24), (x + 0.16, 0.62), (x - 0.16, 0.62)]), 0.03) * 0.3)
        S(cv, poly([(x - 0.09, 0.26), (x - 0.06, 0.2), (x + 0.06, 0.2), (x + 0.09, 0.26)]), '#c8d0d8', bv=0.006, gloss=0.5, sh=0.25, ol=0.55)
        cv.glow(rect(x - 0.08, 0.255, x + 0.08, 0.27), '#ffd8f0', 0.02, 0.9)
    # the bench
    cv.over(vgrad('#c8ccd0', '#8a8e94', 0.62, 1.0), band(0.62, 1.05))
    S(cv, rect(XL, 0.6, XR, 0.65), '#e8ecf0', bv=0.006, gloss=0.4, sh=0.3, ol=0.5)
    for (x0, x1) in ((0.36, 0.62), (0.66, 0.94)):
        tray = rect(x0, 0.53, x1, 0.6)
        S(cv, tray, '#3a3e46', bv=0.006, gloss=0.3, sh=0.35, ol=0.55)
        cv.over('#9a9a96', rect(x0 + 0.01, 0.53, x1 - 0.01, 0.56) * 0.95)
        cv.add('#ffffff', rect(x0 + 0.01, 0.53, x1 - 0.01, 0.56) * np.clip((noise(cv.rng, 80, 1) - 0.55) * 3, 0, 1) * 0.3)
        pl = Z()
        for xx in np.linspace(x0 + 0.03, x1 - 0.03, 4):
            pl = union(pl, line([(xx, 0.54), (xx, 0.49)], mw(0.006, 0.003)), ell(xx - 0.018, 0.485, 0.02, 0.011), ell(xx + 0.018, 0.48, 0.02, 0.011))
        S(cv, pl, '#5ae03a', bv=0.004, gloss=0.5, sh=0.2, ol=0.5)
    # microscope on the left of the bench
    mic = union(rect(0.08, 0.58, 0.28, 0.61), curve([(0.12, 0.58), (0.1, 0.45), (0.17, 0.36)], 0.035), rect(0.15, 0.5, 0.26, 0.52),
                rot(rect(0.17, 0.3, 0.21, 0.44), -20, 0.19, 0.37))
    S(cv, mic, '#e8ecf0', bv=0.01, gloss=0.5, sh=0.4, ol=0.6)
    S(cv, rot(rect(0.165, 0.27, 0.215, 0.3), -20, 0.19, 0.37), '#3a3e46', bv=0.004, gloss=0.4, sh=0, ol=0.5)
    S(cv, rect(0.18, 0.44, 0.22, 0.5), '#3a3e46', bv=0.004, gloss=0.4, sh=0, ol=0.5)
    # a sample tube with a crescent label, in a rack, in front
    S(cv, rect(0.62, 0.84, 0.94, 0.88), '#8a96a6', bv=0.004, gloss=0.4, sh=0.35, ol=0.5)
    for x in (0.68, 0.78, 0.88):
        tb = union(rect(x - 0.025, 0.68, x + 0.025, 0.86), ell(x, 0.86, 0.025, 0.012))
        S(cv, tb, '#e8f4fa', bv=0.008, gloss=0.8, sh=0.3, ol=0.55)
        cv.over('#9a9a96', tb * band(0.78, 0.9) * 0.9)
    lab = rect(0.755, 0.71, 0.805, 0.77)
    Dt(cv, lab, '#f4f0e0', ol=0.4)
    cv.over('#2a4a8a', sub(ell(0.78, 0.74, 0.018), ell(0.787, 0.735, 0.015)))
    return fin(cv, 'steel')


@scene
def hz_fortnight_mirror_array():
    cv = Canvas(88306)
    rng = cv.rng
    cv.fill(vgrad('#000004', '#04081a', 0.0, 1.0))
    starfield(cv, 120, 0.8)
    mx, my, rx_, ry_, ang = 0.42, 0.3, 0.26, 0.2, 24
    # the Moon below: night over almost all of it, a thin sunlit crescent on the right
    cx, cy, r = 0.44, 1.2, 0.6
    disc = ell(cx, cy, r, soft=1.5)
    n = noise(cv.rng, 6, 4)
    cv.over(np.clip(full3('#2e3038') * (0.55 + 0.6 * n[..., None]), 0, 1), disc)
    dd = np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2)
    crescent = disc * np.clip(((XN - cx) * 0.8 - (YN - cy) * 0.6 - r * 0.72) / 0.05, 0, 1)
    cv.add('#d8d8d0', crescent * 0.9)
    cv.add('#c8d8ff', np.clip(1 - np.abs(dd - r) / 0.012, 0, 1) * 0.25)
    # sunlight coming in from the upper right, and the soft cone the mirror throws onto the night side
    cv.add('#fff4c8', blur(poly([(XR, -0.1), (XR, 0.12), (mx + 0.1, my + 0.06), (mx + 0.05, my - 0.12)]), 0.03) * 0.18)
    tx, ty = 0.36, 0.76
    cone = poly([(mx - rx_ * 0.8, my + 0.05), (mx + rx_ * 0.75, my + 0.12), (tx + 0.17, ty), (tx - 0.17, ty)])
    cv.add('#ffe8a0', blur(cone, 0.03) * 0.3)
    patch = ell(tx, ty + 0.025, 0.21, 0.065) * disc
    cv.over('#2a5a24', patch * 0.95)
    cv.add('#8ae860', patch * np.clip((noise(cv.rng, 30, 2) - 0.42) * 3, 0, 1) * 0.65)
    cv.add('#ffe8a0', blur(ell(tx, ty + 0.025, 0.21, 0.065), 0.02) * disc * 0.35)
    # the thin circular mirror, three-quarter view: segmented silver petals on a light frame
    face = rot(ell(mx, my, rx_, ry_), ang, mx, my)
    cv.glow(face, '#ffffff', 0.03, 0.35)
    S(cv, face, agrad('#ffffff', '#6a7890', 35), bv=0.008, gloss=0.9, sh=0, ol=0.55, grad=0)
    cv.add('#ffffff', rot(ell(mx + rx_ * 0.35, my - ry_ * 0.3, rx_ * 0.3, ry_ * 0.18), ang, mx, my) * 0.55)
    spokes = [((mx, my), (mx + rx_ * math.cos(t), my + ry_ * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 13)[:-1]]
    cv.mul(rot(lines(spokes, mw(0.005, 0.0025)), ang, mx, my) * face, 0.35)
    cv.mul(rot(union(ring(mx, my, rx_ * 0.62, ry_ * 0.62, mw(0.005, 0.0025)), ring(mx, my, rx_ * 0.3, ry_ * 0.3, mw(0.005, 0.0025))), ang, mx, my) * face, 0.3)
    S(cv, rot(ring(mx, my, rx_, ry_, mw(0.012, 0.006)), ang, mx, my), '#b8c0cc', bv=0.003, gloss=0.6, sh=0, ol=0.5)
    S(cv, ell(mx, my, 0.022), '#5a6272', bv=0.008, gloss=0.5, sh=0, ol=0.5)
    # the reflected Sun: a hard white glint on the mirror's face
    gx, gy = mx + rx_ * 0.38, my - ry_ * 0.3
    cv.glow(ell(gx, gy, 0.02), '#ffffff', 0.04, 0.9)
    cv.add('#ffffff', union(line([(gx - 0.07, gy), (gx + 0.07, gy)], mw(0.005, 0.0025)), line([(gx, gy - 0.07), (gx, gy + 0.07)], mw(0.005, 0.0025))) * 0.8)
    cv.add('#ffffff', ell(gx, gy, 0.012) * 1.0)
    return fin(cv, 'steel')


@scene
def hz_earthrise_gardens():
    cv = Canvas(88307)
    rng = cv.rng
    cv.fill(vgrad('#040c34', '#1c3a8a', 0.0, 0.62))
    starfield(cv, 50, 0.6, mask=vmask(0.5, 0.1))
    earth(cv, 0.62, 0.27, 0.22, phase=(-1.0, -0.15))
    ridge(cv, [(XL, 0.6), (0.2, 0.56), (0.5, 0.6), (0.8, 0.55), (XR, 0.58)], '#8a8a8e', '#6a6a70')
    haze(cv, 0.58, 0.05, '#5a7ad0', 0.35)
    hill = poly([(XL, 1.05), (XL, 0.66), (0.3, 0.62), (0.7, 0.68), (XR, 0.74), (XR, 1.05)], 1.0)
    cv.over(vgrad('#9a9a96', '#5a5a58', 0.62, 1.0), hill)
    for k in range(5):
        y = 0.68 + 0.065 * k
        pts = [(x, y - 0.05 * math.sin((x + 0.2) * 2.4) + 0.02 * k * x) for x in np.linspace(XL, XR, 30)]
        terr = poly(pts + [(XR, pts[-1][1] + 0.045), (XL, pts[0][1] + 0.045)], 1.0) * hill
        S(cv, terr, vgrad('#7ad85a', '#3a9a3a', y - 0.05, y + 0.05), bv=0.012, gloss=0.25, sh=0.35, ol=0.5, grad=0)
        cv.over('#b8b8b0', line([(x, yy + 0.04) for (x, yy) in pts], mw(0.008, 0.004)) * hill * 0.9)
        cv.add('#c8f8a0', terr * np.clip((noise(cv.rng, 40, 1) - 0.55) * 3, 0, 1) * 0.3)
    path = curve([(0.62, 1.05), (0.56, 0.86), (0.66, 0.74), (0.6, 0.64)], mw(0.035, 0.018))
    cv.over('#d8d0c0', path * hill * 0.9)
    S(cv, union(rect(0.24, 0.8, 0.4, 0.815), rect(0.24, 0.775, 0.4, 0.785), rects([(0.25, 0.815, 0.26, 0.845), (0.38, 0.815, 0.39, 0.845)])), '#8a5a34', bv=0.002, gloss=0.3, sh=0.35, ol=0.55)
    for (x, b, s) in ((0.1, 0.72, 0.1), (0.86, 0.82, 0.12)):
        bush(cv, x, b, s, '#4aa83a', n=5, rng=rng)
    return fin(cv, 'steel')


@scene
def hz_open_sky_granary():
    cv = Canvas(88308)
    rng = cv.rng
    mars_sky(cv, 'salmon', 0.5, clouds=0.25)
    ridge(cv, [(XL, 0.5), (0.05, 0.4), (0.3, 0.44), (0.55, 0.36), (0.85, 0.42), (XR, 0.46)], '#b85a3c', '#9a4630', soft=1.0)
    haze(cv, 0.48, 0.05, '#f6c4a8', 0.4)
    ground(cv, 0.5, '#e0bc58', '#b88a2a', rough=0.25, scale=16)
    cv.over('#7ab04a', band(0.5, 0.53) * 0.8)
    track = poly([(0.0, 1.05), (0.34, 1.05), (0.6, 0.62), (0.52, 0.62)])
    cv.over('#b08a6a', track * 0.9)
    # tall pale elevators with their head house
    for (x, w, top) in ((0.6, 0.11, 0.14), (0.72, 0.11, 0.14), (0.84, 0.11, 0.16)):
        S(cv, union(rect(x - w / 2, top, x + w / 2, 0.64), ell(x, top, w / 2, 0.018)), vgrad('#f4f0e8', '#c0b8aa', top, 0.64), bv=w * 0.35, gloss=0.4, sh=0.4, ol=0.55, grad=0)
        cv.mul(lines([((x - w / 2, y), (x + w / 2, y)) for y in np.arange(top + 0.06, 0.64, 0.07)], 0.003), 0.15)
    S(cv, rect(0.56, 0.06, 0.9, 0.15), '#e8e2d6', bv=0.008, gloss=0.3, sh=0.3, ol=0.55)
    S(cv, rect(0.66, 0.0, 0.74, 0.07), '#dcd6ca', bv=0.006, gloss=0.3, sh=0.2, ol=0.5)
    S(cv, line([(0.56, 0.12), (0.4, 0.5)], mw(0.016, 0.008)), '#a8a49c', bv=0.003, gloss=0.3, sh=0.3, ol=0.5)
    S(cv, rect(0.36, 0.5, 0.46, 0.66), '#d8d2c4', bv=0.006, gloss=0.3, sh=0.35, ol=0.55)
    Dt(cv, rect(0.38, 0.56, 0.44, 0.66), '#3a3430', ol=0.3)
    # the truck tipping golden grain into the pit
    tx, ty = 0.26, 0.86
    S(cv, ells([(tx - 0.14, ty, 0.045, 0.045), (tx + 0.04, ty, 0.045, 0.045), (tx + 0.13, ty, 0.045, 0.045)]), '#2a2a2a', bv=0.01, gloss=0.3, sh=0.4, ol=0.55)
    S(cv, rect(tx - 0.2, ty - 0.06, tx + 0.18, ty - 0.02), '#4a4e56', bv=0.004, gloss=0.3, sh=0.2, ol=0.5)
    S(cv, union(rect(tx + 0.06, ty - 0.16, tx + 0.18, ty - 0.04), poly([(tx + 0.18, ty - 0.16), (tx + 0.22, ty - 0.1), (tx + 0.22, ty - 0.04), (tx + 0.18, ty - 0.04)])), '#2a6aa8', bv=0.01, gloss=0.4, sh=0.3, ol=0.55)
    Dt(cv, poly([(tx + 0.13, ty - 0.15), (tx + 0.175, ty - 0.15), (tx + 0.205, ty - 0.105), (tx + 0.13, ty - 0.105)]), '#a8d8f0', bv=0.002)
    body = rot(rect(tx - 0.2, ty - 0.2, tx + 0.04, ty - 0.07), 22, tx + 0.04, ty - 0.07)
    S(cv, body, '#c84a2a', bv=0.01, gloss=0.3, sh=0.35, ol=0.6)
    stream = poly([(tx - 0.2, ty - 0.24), (tx - 0.15, ty - 0.19), (tx - 0.12, ty - 0.02), (tx - 0.22, ty - 0.02)])
    cv.over('#f2c440', blur(stream, 0.006))
    heap = union(ell(tx - 0.17, ty + 0.0, 0.1, 0.035), poly([(tx - 0.28, ty + 0.01), (tx - 0.17, ty - 0.06), (tx - 0.06, ty + 0.01)]))
    S(cv, heap, '#f0c040', bv=0.012, gloss=0.4, sh=0.3, ol=0.5)
    cv.add('#fff4c0', np.clip((noise(cv.rng, 80, 1) - 0.55) * 3, 0, 1) * union(heap, stream) * 0.4)
    return fin(cv, 'copper')


def odd_tree(cv, x, base, h, rng, col='#9ac8a8', trunk='#b8b4a8', lean=0.0):
    """Tall slender low-gravity tree: a very long thin trunk and a high, drawn-out, slightly twisted crown."""
    tw = max(0.004, h * 0.022)
    path = [(x + lean * t * t * h + 0.012 * math.sin(t * 5 + x * 9) * h, base - h * t) for t in np.linspace(0, 0.92, 12)]
    S(cv, blade(path, tw * 2.2, tw), trunk, bv=tw * 0.5, gloss=0.3, sh=0.3, ol=0.5)
    cm = Z()
    for i in range(6):
        t = 0.48 + 0.08 * i
        px, py = path[min(11, int(t * 12))]
        cm = union(cm, ell(px + (rng.random() - 0.5) * h * 0.12, py - h * 0.04, h * (0.07 + 0.025 * (3 - abs(i - 2.5))), h * 0.055))
    cm = union(cm, ell(path[-1][0], path[-1][1] - h * 0.04, h * 0.05, h * 0.09))
    S(cv, cm, col, bv=min(0.015, h * 0.04), gloss=0.35, sh=0.3, ol=0.45)
    cv.add('#e8fff0', cm * hmask(x + h * 0.1, x - h * 0.1) * 0.15)


@scene
def hz_low_gravity_arboretum():
    cv = Canvas(88309)
    rng = cv.rng
    cv.fill(vgrad('#020820', '#14286a', 0.0, 0.66))
    starfield(cv, 50, 0.6, mask=vmask(0.6, 0.1))
    earth(cv, 0.5, 0.22, 0.17, light=(-0.6, -0.4))
    ground(cv, 0.64, '#8a9a84', '#4e5e4a', rough=0.3, scale=14)
    haze(cv, 0.64, 0.04, '#4a6ab0', 0.4)
    av = poly([(0.47, 0.64), (0.53, 0.64), (0.82, 1.05), (0.18, 1.05)])
    cv.over('#b8b8b0', av * 0.85)
    cv.mul(lines([((0.5 - 0.32 * t, 0.64 + 0.41 * t), (0.5 + 0.32 * t, 0.64 + 0.41 * t)) for t in (0.15, 0.35, 0.62, 0.95)], 0.003) * av, 0.2)
    for t in (0.06, 0.16, 0.32, 0.6):
        for sg in (-1, 1):
            x = 0.5 + sg * (0.07 + 0.42 * t)
            b = 0.64 + 0.41 * t
            odd_tree(cv, x, b, 0.2 + 0.85 * t, rng, col='#9ac8b0' if sg < 0 else '#a8d0b8', lean=-sg * 0.04)
    return fin(cv, 'steel')


@scene
def hz_martian_timber_mill():
    cv = Canvas(88310)
    rng = cv.rng
    mars_sky(cv, 'salmon', 0.4, clouds=0.2)
    slope = poly([(XL, 0.62), (XL, 0.3), (0.3, 0.24), (0.7, 0.34), (XR, 0.4), (XR, 0.62)], 1.0)
    cv.over(vgrad('#5a8a3a', '#3a6a2a', 0.24, 0.62), slope)
    for i in range(16):
        x = -0.05 + 1.1 * i / 15 + 0.03 * (rng.random() - 0.5)
        prof_y = 0.27 + 0.1 * abs(x - 0.32) + 0.04 * rng.random()
        if rng.random() < 0.5:
            larch(cv, x, prof_y + 0.12, 0.16, col='#d8a030', sh=0.15)
        else:
            pine(cv, x, prof_y + 0.12, 0.15, col='#2e5a34', sh=0.15)
    ground(cv, 0.6, '#8a7a5a', '#5a4a34', rough=0.3, scale=16)
    # the open sawmill shed
    S(cv, rects([(0.12, 0.42, 0.14, 0.66), (0.5, 0.42, 0.52, 0.66), (0.3, 0.42, 0.32, 0.66)]), '#6a4a30', bv=0.003, sh=0.35, ol=0.55)
    rf = poly([(0.06, 0.45), (0.2, 0.33), (0.5, 0.33), (0.58, 0.45)])
    S(cv, rf, '#5a4a40', bv=0.01, gloss=0.25, sh=0.4, ol=0.55)
    cv.over('#2a2018', rect(0.14, 0.45, 0.5, 0.66) * 0.7)
    S(cv, rect(0.15, 0.56, 0.49, 0.6), '#8a8e96', bv=0.004, gloss=0.4, sh=0.2, ol=0.5)
    blade_m = sub(ell(0.32, 0.55, 0.06), ell(0.32, 0.55, 0.015))
    S(cv, blade_m, '#d8dce2', bv=0.008, gloss=0.8, sh=0.2, ol=0.55)
    cv.mul(lines([((0.32, 0.55), (0.32 + 0.06 * math.cos(a), 0.55 + 0.06 * math.sin(a))) for a in np.linspace(0, 6.28, 13)], 0.003) * blade_m, 0.3)
    S(cv, rect(0.18, 0.58, 0.46, 0.6), '#e8b860', bv=0.003, gloss=0.3, sh=0.15, ol=0.5)
    # logs, end-on, and a big stack of fresh golden planks
    for (x, y, r) in ((0.62, 0.66, 0.045), (0.71, 0.66, 0.045), (0.8, 0.66, 0.045), (0.665, 0.585, 0.045), (0.755, 0.585, 0.045)):
        S(cv, ell(x, y, r), '#8a5a34', bv=0.006, gloss=0.2, sh=0.35, ol=0.55)
        S(cv, ell(x, y, r * 0.82), '#e8c078', bv=0.004, gloss=0.2, sh=0, ol=0.3)
        cv.mul(ring(x, y, r * 0.45, r * 0.45, 0.004), 0.3)
    st = []
    for row in range(6):
        y = 0.94 - row * 0.034
        st.append((0.1 + 0.012 * (row % 2), y - 0.03, 0.78 - 0.012 * (row % 2), y))
    S(cv, rects(st), vgrad('#f6d890', '#d8a048', 0.74, 0.94), bv=0.006, gloss=0.35, sh=0.4, ol=0.55, grad=0)
    cv.over('#a87430', lines([((0.1 + 0.11 * k, 0.74), (0.1 + 0.11 * k, 0.94)) for k in range(1, 7)], 0.003) * 0.5)
    S(cv, rects([(0.16, 0.94, 0.22, 0.97), (0.62, 0.94, 0.68, 0.97)]), '#5a4030', bv=0.003, sh=0.3, ol=0.5)
    return fin(cv, 'copper')


@scene
def hz_martian_forest_service():
    cv = Canvas(88311)
    rng = cv.rng
    skyfill(cv, '#6a9ad0', '#e8d0c0', 0.5, clouds=0.3)
    ridge(cv, [(XL, 0.5), (0.2, 0.44), (0.5, 0.48), (0.8, 0.42), (XR, 0.46)], '#a86048', '#904c38')
    for i in range(14):
        x = XL + 0.05 + (XMAX - XMIN) * i / 13.0
        pine(cv, x, 0.62 + 0.02 * rng.random(), 0.18 + 0.05 * rng.random(), col='#2e6a3a' if i % 2 else '#3a7a3a', sh=0.1)
    # lookout tower above the treetops
    tw = lines([((0.66, 0.66), (0.7, 0.22)), ((0.86, 0.66), (0.82, 0.22)), ((0.66, 0.66), (0.82, 0.44)), ((0.86, 0.66), (0.7, 0.44)),
                ((0.7, 0.44), (0.82, 0.22)), ((0.82, 0.44), (0.7, 0.22)), ((0.68, 0.44), (0.84, 0.44))], mw(0.012, 0.006))
    S(cv, tw, '#7a5434', bv=0.003, gloss=0.2, sh=0.35, ol=0.55)
    S(cv, rect(0.67, 0.14, 0.85, 0.22), '#8a6040', bv=0.006, gloss=0.2, sh=0.3, ol=0.55)
    Dt(cv, rect(0.69, 0.155, 0.83, 0.19), '#bfe4f4', bv=0.002)
    S(cv, poly([(0.64, 0.15), (0.76, 0.08), (0.88, 0.15)]), '#4a3a30', bv=0.006, gloss=0.25, sh=0.3, ol=0.55)
    ground(cv, 0.64, '#6a9a44', '#3e6a2c', rough=0.3, scale=14)
    # the log station
    cab = rect(0.08, 0.56, 0.5, 0.76)
    S(cv, cab, '#8a5a34', bv=0.008, gloss=0.2, sh=0.45, ol=0.6)
    cv.mul(lines([((0.08, y), (0.5, y)) for y in np.arange(0.575, 0.76, 0.026)], mw(0.005, 0.0025)) * cab, 0.45)
    cv.add('#c8925a', lines([((0.08, y - 0.008), (0.5, y - 0.008)) for y in np.arange(0.575, 0.76, 0.026)], 0.003) * cab * 0.4)
    S(cv, ells([(0.08, y, 0.013, 0.012) for y in np.arange(0.565, 0.76, 0.026)] + [(0.5, y, 0.013, 0.012) for y in np.arange(0.565, 0.76, 0.026)]), '#d8a868', bv=0.003, gloss=0.2, sh=0, ol=0.45)
    S(cv, poly([(0.04, 0.58), (0.29, 0.44), (0.54, 0.58)]), '#3a5a3a', bv=0.01, gloss=0.25, sh=0.4, ol=0.6)
    Dt(cv, rect(0.13, 0.62, 0.21, 0.69), '#ffd890', ol=0.4)
    Dt(cv, rect(0.36, 0.62, 0.44, 0.76), '#4a2e1c', ol=0.4)
    # the ranger with a seedling
    hand, (hx, hy), hr = person(cv, 0.68, 0.97, 0.36, d=-1, coat='#3a7a3a', legs='#4a3a2a', skin='#d8a882', hair='#5a3a22',
                                arm=(70, 100), arm2=(60, 95), mask=True)
    px, py = hand
    S(cv, poly([(px - 0.045, py - 0.03), (px + 0.03, py - 0.03), (px + 0.02, py + 0.035), (px - 0.035, py + 0.035)]), '#a8582e', bv=0.006, gloss=0.3, sh=0.3, ol=0.55)
    S(cv, union(line([(px - 0.008, py - 0.03), (px - 0.008, py - 0.12)], mw(0.008, 0.004)), ell(px - 0.03, py - 0.1, 0.028, 0.014), ell(px + 0.015, py - 0.12, 0.028, 0.014),
               ell(px - 0.01, py - 0.15, 0.02, 0.025)), '#4ab83a', bv=0.006, gloss=0.4, sh=0.2, ol=0.5)
    S(cv, union(ell(hx, hy - hr * 0.6, hr * 1.25, hr * 0.5), ell(hx, hy - hr * 0.9, hr * 0.9, hr * 0.6)), '#5a6a3a', bv=0.004, gloss=0.3, sh=0.15, ol=0.5)
    return fin(cv, 'copper')


@scene
def hz_crater_lake_hatchery():
    cv = Canvas(88312)
    rng = cv.rng
    mars_sky(cv, 'rose_blue', 0.3, clouds=0.25)
    ridge(cv, [(XL, 0.3), (0.15, 0.24), (0.35, 0.26), (0.6, 0.22), (0.85, 0.27), (XR, 0.25)], '#b8644a', '#9a5040')
    ground(cv, 0.3, '#86ae58', '#4e7a34', rough=0.3, scale=14)
    lake = ell(0.32, 0.62, 0.55, 0.22)
    cv.shape(lake, vgrad('#5a9ae0', '#123a7a', 0.42, 0.84), bevel=0.02, depth=-1.0, gloss=0.2, shadow=0, outline=0.4, ow=mw(0.008, 0.004), grad=0)
    cv.add('#ffffff', lake * np.clip((noise(cv.rng, 30, 2) - 0.6) * 3, 0, 1) * 0.25)
    S(cv, sub(ell(0.32, 0.62, 0.58, 0.245), ell(0.32, 0.62, 0.55, 0.22)) * band(-1, 0.62), '#b8644a', bv=0.006, gloss=0.2, sh=0.2, ol=0.4)
    # round hatchery tanks on the shore
    for (x, b, r) in ((0.78, 0.5, 0.075), (0.9, 0.56, 0.065), (0.72, 0.62, 0.085)):
        body = union(rect(x - r, b - r * 0.7, x + r, b), ell(x, b, r, r * 0.35))
        S(cv, body, vgrad('#d8dce2', '#8a929c', b - r, b + r * 0.3), bv=r * 0.3, gloss=0.5, sh=0.4, ol=0.55, grad=0)
        top = ell(x, b - r * 0.7, r, r * 0.35)
        S(cv, top, '#c8ccd2', bv=0.004, gloss=0.4, sh=0, ol=0.5)
        cv.over('#2a6aa8', ell(x, b - r * 0.7, r * 0.82, r * 0.26) * 0.95)
        cv.add('#c8e8ff', ell(x - r * 0.3, b - r * 0.76, r * 0.3, r * 0.08) * 0.5)
    # the worker pouring small silver fish from a bucket into the lake
    hand, (hx, hy), hr = person(cv, 0.5, 0.98, 0.42, d=-1, coat='#2e6a8a', legs='#3a3a44', skin='#c88a5a', hair='#2a1a14',
                                arm=(100, 130), arm2=(80, 110), lean=0.2, mask=True)
    bx, by = hand[0] - 0.02, hand[1] - 0.005
    bk = rot(poly([(bx - 0.05, by - 0.04), (bx + 0.05, by - 0.04), (bx + 0.04, by + 0.05), (bx - 0.04, by + 0.05)]), -55, bx, by)
    S(cv, bk, '#d8dce2', bv=0.008, gloss=0.6, sh=0.3, ol=0.55)
    cv.over('#5a9ae0', blur(poly([(bx - 0.06, by - 0.01), (bx - 0.02, by - 0.04), (bx - 0.12, by + 0.12), (bx - 0.18, by + 0.1)]), 0.008) * 0.75)
    for (fx, fy, ang) in ((bx - 0.08, by + 0.03, -60), (bx - 0.12, by + 0.09, -40), (bx - 0.05, by + 0.08, -75), (bx - 0.16, by + 0.14, -30)):
        silver_fish(cv, fx, fy, 0.045, ang=ang, d=-1)
    splash_drops(cv, rng, bx - 0.17, by + 0.18, 0.04, 7)
    cv.add('#ffffff', ring(bx - 0.17, by + 0.19, 0.05, 0.015, 0.005) * 0.6)
    return fin(cv, 'copper')


# ---------------------------------------------------------------- WT: the two World Wonders (icon + splash)
@scene
def hz_shackleton_rim_gardens():
    cv = Canvas(88401)
    rng = cv.rng
    hz_y = 0.34
    cv.fill(vgrad('#000002', '#05070f', 0.0, hz_y))
    starfield(cv, 90, 0.7, mask=vmask(hz_y - 0.02, 0.1))
    earth(cv, 0.84 if not WIDE else 1.08, 0.24, mw(0.045, 0.03), light=(-0.8, -0.3))
    # the Sun sitting right on the horizon at the left, its long golden light
    sx, sy = (0.07 if not WIDE else -0.1), hz_y - 0.006
    d = np.sqrt((XN - sx) ** 2 + ((YN - sy) * 1.8) ** 2)
    cv.add('#ffd890', np.clip(1 - d / 1.0, 0, 1) ** 2.2 * 0.55)
    ridge(cv, [(XL, hz_y + 0.008), (0.1, hz_y - 0.018), (0.35, hz_y - 0.004), (0.6, hz_y - 0.025), (0.9, hz_y - 0.008), (XR, hz_y - 0.02)], '#8a8a88', '#5a5a5a')
    haze(cv, hz_y - 0.012, 0.035, '#6a9ae8', 0.5)
    cv.over('#fff0c0', ell(sx, sy, mw(0.04, 0.022), mw(0.03, 0.017), soft=2.0))
    cv.add('#fff4d0', np.clip(1 - np.abs(YN - sy) / 0.012, 0, 1) * np.clip(1 - np.abs(XN - sx) / 0.7, 0, 1) * 0.6)
    ground(cv, hz_y + 0.004, '#a8a49c', '#4a4844', rough=0.3, scale=12)
    sunlit = np.clip(1 - np.abs(XN - sx) / 1.6, 0, 1) ** 2      # smooth fall-off of the grazing light away from the Sun
    cv.add('#ffd890', band(hz_y, 1.05) * sunlit * 0.22)
    # the huge crater seen at a slant, in total black shadow, its raised rim lit gold from the left
    cx, cy, rx, ry = 0.53, 0.66, mw(0.33, 0.5), mw(0.16, 0.17)
    rw, rh = mw(0.11, 0.12), mw(0.075, 0.08)
    outer = ell(cx, cy, rx + rw, ry + rh)
    crater = ell(cx, cy + 0.01, rx, ry)
    rim = sub(outer, crater)
    cv.mul(blur(shift(outer, 0.18, 0.012), 0.02) * (1 - outer), 0.45)
    S(cv, rim, '#8e8a84', bv=0.03, gloss=0.2, sh=0.35, ol=0.5)
    t_ = np.clip((XN - (cx - rx - rw)) / (2 * (rx + rw)), 0, 1)
    lit = 1 - t_ * t_ * (3 - 2 * t_)                              # smoothstep: full gold at the left end, none at the right
    cv.add('#ffcf70', rim * (0.25 + 0.75 * lit) * 0.5)
    cv.mul(rim * (1 - lit), 0.3)
    cv.over('#000000', crater)
    cv.add('#8ad0ff', ell(cx + rx * 0.15, cy + ry * 0.25, rx * 0.12, ry * 0.06, soft=2.0) * 0.45)
    cv.add('#ffffff', ell(cx + rx * 0.15, cy + ry * 0.25, rx * 0.03, ry * 0.015, soft=1.0) * 0.8)
    # terraced gardens following the rim all the way round
    for k, col in enumerate(('#3e8e36', '#4aa83e', '#5cc04c')):
        r0x, r0y = rx + rw * (0.16 + 0.27 * k), ry + rh * (0.16 + 0.27 * k)
        terr = sub(ell(cx, cy - 0.003 * k, r0x + rw * 0.17, r0y + rh * 0.17), ell(cx, cy - 0.003 * k, r0x, r0y))
        cv.shape(terr, col, bevel=0.005, gloss=0.4, shadow=0.25, outline=0.35, ow=mw(0.006, 0.003), grad=0)
        cv.add('#ffe08a', terr * (0.3 + 0.7 * lit) * 0.45)
        cv.mul(terr * (1 - lit), 0.25)
    # glasshouses on the crest, each with a long shadow to the right; a path along the outer rim
    path = [(cx + (rx + rw * 1.06) * math.cos(t), cy + (ry + rh * 1.06) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 80)]
    cv.over('#e8dcc4', line(path, mw(0.009, 0.005)) * 0.8)
    n_gh = mw(7, 12)
    for i in range(n_gh):
        t = 2 * math.pi * (i + 0.3) / n_gh
        gx, gy = cx + (rx + rw * 0.55) * math.cos(t), cy + (ry + rh * 0.55) * math.sin(t)
        w = mw(0.026, 0.02) * (0.75 + 0.45 * (gy - (cy - ry - rh)) / (2 * (ry + rh)))
        cv.mul(blur(poly([(gx, gy - w * 0.2), (gx + w * 5, gy), (gx + w * 5, gy + w * 0.3), (gx, gy + w * 0.2)]), 0.004), 0.4)
        m = union(rect(gx - w, gy - w * 0.7, gx + w, gy), ell(gx, gy - w * 0.7, w, w * 0.55) * band(-1, gy - w * 0.7))
        S(cv, m, vgrad('#f0faff', '#8ac0d8', gy - w * 1.3, gy), bv=0.004, gloss=0.9, sh=0.2, ol=0.5, grad=0)
        cv.add('#ffe8b0', m * 0.3)
    if not ICON:
        for (t, s, dd, coat) in ((2.2, 0.07, 1, '#e8e2d4'), (2.0, 0.065, 1, '#c8d8e8'), (1.1, 0.07, -1, '#e8d8c0'), (0.9, 0.065, -1, '#d8e0ec')):
            px, py = cx + (rx + rw * 1.06) * math.cos(t), cy + (ry + rh * 1.06) * math.sin(t)
            cv.mul(blur(poly([(px, py - 0.004), (px + 0.3, py), (px + 0.3, py + 0.008), (px, py + 0.004)]), 0.004), 0.35)
            person(cv, px, py + 0.004, s, d=dd, coat=coat, legs='#4a4a54', skin='#d8a882', hair='#4a3022', arm=8, arm2=-8, stride=0.18, mask=True, sh=0.15,
                   long_coat=True)
    return fin(cv, 'gold', 'gold')


@scene
def hz_hellas_lake_district():
    cv = Canvas(88402)
    rng = cv.rng
    hz_y = 0.32
    skyfill(cv, '#9ac0e4', '#f2cc8a', hz_y, clouds=0.25, cl='#fff4e4')
    sx, sy = (0.12 if not WIDE else -0.12), hz_y - 0.04
    sun(cv, sx, sy, mw(0.022, 0.014), '#fff6e0', '#ffd890', 7.0, 0.55)
    # the far basin walls: a faint line of red cliffs
    ridge(cv, [(XL, hz_y - 0.02), (0.05, hz_y - 0.045), (0.2, hz_y - 0.03), (0.4, hz_y - 0.05), (0.6, hz_y - 0.035), (0.85, hz_y - 0.055), (XR, hz_y - 0.03)], '#c8826a', '#b87058')
    haze(cv, hz_y - 0.02, 0.04, '#f2cc8a', 0.45)
    ground(cv, hz_y, '#88b064', '#3e6a2c', rough=0.3, scale=14)
    haze(cv, hz_y + 0.01, 0.05, '#e8d8b8', 0.35)
    gp = GP(yh=hz_y, h=1.0, f=0.5, cx=0.5)
    # the chain of lakes, winding from far to near
    lakes = [(-1.8, 9.0, 1.4, 2.5), (0.9, 5.5, 1.0, 1.6), (-0.6, 3.0, 0.9, 0.9), (0.5, 1.7, 0.75, 0.5), (-0.3, 1.0, 0.75, 0.28)]
    if WIDE:
        lakes = [(-4.5, 7.0, 1.6, 2.0)] + lakes + [(2.8, 4.0, 0.9, 1.0)]
    for (X, Zc, ax, az) in lakes:
        pts = []
        for i in range(36):
            t = 2 * math.pi * i / 36
            wob = 1 + 0.12 * math.sin(3 * t + X)
            pts.append(gp.p(X + ax * wob * math.cos(t), max(0.35, Zc + az * wob * math.sin(t))))
        lm = poly(pts, 0.8)
        cv.shape(lm, vgrad('#7ab0e8', '#1a4a9a', gp.p(0, Zc + az)[1], gp.p(0, Zc - az)[1] + 0.02), bevel=0.006, depth=-1.0, gloss=0.2, shadow=0, outline=0.35,
                 ow=mw(0.006, 0.003), grad=0)
        cv.add('#fff0d0', lm * np.clip((noise(cv.rng, 40, 2) - 0.6) * 3, 0, 1) * 0.3)
    # larch woods and reed beds between the lakes
    for _ in range(mw(26, 60)):
        X = (rng.random() - 0.5) * (5.0 if not WIDE else 9.0)
        Zz = 0.8 + 9.0 * rng.random() ** 1.6
        x, b = gp.p(X, Zz)
        if b < hz_y + 0.015 or x < XMIN - 0.05 or x > XMAX + 0.05:
            continue
        hh = 0.26 * gp.scale(Zz) / 0.5
        if hh < 0.012:
            continue
        larch(cv, x, b, hh, col='#c8a038' if rng.random() < 0.4 else '#5a8a3a', sh=0.15)
    # the town of steep-roofed houses on the nearest shore, a jetty with sailboats
    town = [(0.7, 0.66, 0.07, 0.045), (0.8, 0.68, 0.075, 0.05), (0.9, 0.665, 0.065, 0.045), (0.75, 0.74, 0.085, 0.055), (0.88, 0.76, 0.09, 0.06)]
    if WIDE:
        town += [(1.0, 0.7, 0.07, 0.045), (1.1, 0.75, 0.085, 0.055), (0.98, 0.79, 0.09, 0.06)]
    for (x, b, w, h) in sorted(town, key=lambda t: t[1]):
        house(cv, x, b, w, h, wall=['#c8a070', '#b8b0a4', '#a87048'][int(x * 10) % 3], roof=['#6a2e2a', '#3a3e4a', '#7a4a2a'][int(x * 7) % 3],
              stone=(int(x * 10) % 3 == 1), porch=not ICON, d=-1)
    S(cv, poly([(0.48, 0.84), (0.66, 0.8), (0.67, 0.815), (0.49, 0.855)]), '#9a6a3e', bv=0.004, gloss=0.2, sh=0.35, ol=0.55)
    for (bx, by, s) in ((0.52, 0.8, 0.09), (0.6, 0.78, 0.075)):
        S(cv, poly([(bx - s * 0.5, by), (bx + s * 0.5, by), (bx + s * 0.35, by + s * 0.2), (bx - s * 0.4, by + s * 0.2)]), '#f2ece0', bv=0.004, gloss=0.3, sh=0.3, ol=0.55)
        S(cv, poly([(bx, by - s * 1.3), (bx, by - s * 0.05), (bx + s * 0.55, by - s * 0.05)]), '#fff8ee', bv=0.006, gloss=0.3, sh=0.25, ol=0.5)
        S(cv, poly([(bx - 0.006, by - s * 1.1), (bx - 0.006, by - s * 0.1), (bx - s * 0.4, by - s * 0.1)]), '#e8c86a', bv=0.006, gloss=0.3, sh=0.25, ol=0.5)
    if not ICON:
        for (px, s, dd, coat) in ((0.3, 0.13, 1, '#a8402a'), (0.36, 0.12, 1, '#3a5a8a'), (0.06, 0.13, -1, '#c89a3a')):
            person(cv, px, 0.97, s, d=dd, coat=coat, legs='#3a3a44', skin='#d8a882', hair='#3a2a1c', arm=8, arm2=-8, stride=0.18, mask=True, sh=0.2, long_coat=True)
        reedl = [((x, 0.99), (x + 0.01 * (rng.random() - 0.5), 0.92 - 0.04 * rng.random())) for x in np.linspace(XMIN, 0.25, 40)]
        S(cv, lines(reedl, 0.004), '#5a8a2a', bv=0, sh=0.15, ol=0.35)
    return fin(cv, 'gold', 'gold')


# @@END@@


# ============================================================== render + contact sheets
SPLASH_IDS = ['hz_shackleton_rim_gardens', 'hz_hellas_lake_district']
SHEET_PER = 15


def make_sheets(keys, outdir, name='icon'):
    """Icon sheets: each cell shows the 192 px preview, the true 64 px icon, 32 px, and 64 px doubled.
    Splash sheets: 480 x 320 thumbnails, three per row, at most nine per sheet."""
    from PIL import Image, ImageDraw
    outs = []
    if MODE == 'splash':
        ok = [k for k in keys if os.path.exists(os.path.join(outdir, 'splash', k + '.png'))]
        for si in range(0, len(ok), 9):
            chunk = ok[si:si + 9]
            cols = min(3, len(chunk))
            rows = int(math.ceil(len(chunk) / float(cols)))
            sh = Image.new('RGB', (cols * 488 + 8, rows * 340 + 8), (40, 40, 44))
            d = ImageDraw.Draw(sh)
            for i, k in enumerate(chunk):
                im = Image.open(os.path.join(outdir, 'splash', k + '.png')).convert('RGB').resize((480, 320), Image.LANCZOS)
                x, y = 8 + (i % cols) * 488, 8 + (i // cols) * 340
                sh.paste(im, (x, y))
                d.text((x, y + 322), k[:60], fill=(220, 220, 220))
            p = os.path.join(outdir, 'r8_world_b_%s_%d.png' % (name, si // 9 + 1))
            sh.save(p)
            outs.append(p)
        return outs
    ok = [k for k in keys if os.path.exists(os.path.join(outdir, 'big', k + '.png'))]
    cols = 5
    cw, chh = 208, 292
    for si in range(0, len(ok), SHEET_PER):
        chunk = ok[si:si + SHEET_PER]
        rows = int(math.ceil(len(chunk) / float(cols)))
        sh = Image.new('RGB', (cols * cw + 8, rows * chh + 8), (40, 40, 44))
        d = ImageDraw.Draw(sh)
        for i, k in enumerate(chunk):
            x, y = 8 + (i % cols) * cw, 8 + (i // cols) * chh
            sh.paste(Image.open(os.path.join(outdir, 'big', k + '.png')).convert('RGB'), (x, y))
            sm = Image.open(os.path.join(outdir, 'png', k + '.png')).convert('RGB')
            sh.paste(sm, (x, y + 198))
            sh.paste(sm.resize((32, 32), Image.LANCZOS), (x + 72, y + 230))
            sh.paste(sm.resize((128, 128), Image.NEAREST).resize((64, 64), Image.NEAREST), (x + 112, y + 198))
            d.text((x, y + 266), k[:32], fill=(220, 220, 220))
        p = os.path.join(outdir, 'r8_world_b_%s_%d.png' % (name, si // SHEET_PER + 1))
        sh.save(p)
        outs.append(p)
    return outs


if __name__ == '__main__':
    from multiprocessing import Pool
    from sheet import _work
    HERE = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(HERE, 'out')
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    allkeys = SPLASH_IDS if MODE == 'splash' else list(ICONS.keys())
    keys = [k for k in args if k in ICONS] or allkeys
    if '--sheets' not in sys.argv:
        procs = int(os.environ.get('PAINT_PROCS', '2'))
        with Pool(max(1, min(procs, len(keys)))) as p:
            res = p.map(_work, [('icons_r8_world_b', k, out) for k in keys], chunksize=1)
        for k, e in res:
            if e:
                print('ERROR in', k, '\n', e)
        print('rendered %d, errors %d' % (sum(1 for k, e in res if not e), sum(1 for k, e in res if e)))
    if args:
        for p in make_sheets(keys, out, name='fix'):
            print(p)
    else:
        for p in make_sheets(allkeys, out, name=MODE):
            print(p)
    print('DONE')
