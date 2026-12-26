"""Horizons round 6 "Atlas", batch AA - Spirit of the Age.

10 event pictures (256 px, `event` mode, fin(cv)): the moment an age turns, one per era, Ancient .. Stellar.
30 spirit emblems (64 px `icon` mode, fin(cv, 'gold')): three per era, chosen in the era's popup.

THE SCHEME OF THE SPIRIT EMBLEMS
Every emblem is a WINDOW set into a SURROUND inside the gold frame. The surround (material + window shape) belongs to
the era and is the same for its three spirits; the field inside the window (its colour) and the emblem on it belong
to the spirit, so the three of an era differ in colour and shape but are obviously of one age. Read in order, the ten
surrounds run from heavy earth to open space:

  era          surround material                                      window shape
  Ancient      sun-baked terracotta clay, four bronze bosses          rounded tablet (pillow)
  Classical    white veined marble, a keystone                        round (Roman) arch
  Medieval     lead came holding jewel glass (ruby, blue, gold)       pointed (Gothic) arch
  Renaissance  engraved copperplate, hatching, scroll corners          oval cartouche, gilt bead
  Industrial   riveted cast iron, brass bead                          chamfered plate
  Atomic       polished chrome bands, red enamel bead                 Art Deco stepped corners
  Information  dark smoked glass, glowing cyan bezel                  rounded screen (squircle)
  Nanotech     graphene: silver honeycomb on black, sea-green glow    hexagon
  Transhuman   mother-of-pearl, violet / rose / cyan sheen            circle (a lens)
  Stellar      open black space, gold star dust, a gold rule          the whole square (the walls are gone)

Fields per era (spirit 1 / 2 / 3):
  Ancient      furrowed brown earth / deep sea blue / lamp-dark umber
  Classical    sky over olive fields / night blue / Pompeian red
  Medieval     dark stone and jewel glass / heraldic green / plaster and timber
  Renaissance  ocean blue / warm ochre / midnight
  Industrial   smoky orange / pale morning, red brick / banker's green
  Atomic       signal red / pale enamel blue / dark steel
  Information  deep navy / pale sky / deep forest green
  Nanotech     spring green / teal / clean workshop grey
  Transhuman   ink navy / warm gold / black space
  Stellar      black with the Sun / Martian dusk / dark rock under stars

THE TEN EVENT PICTURES
Each is one moment of its age, in that age's own light: a farmers' dawn; noon in a forum; dusk over a walled town and
a lit cloister window; the gold of a painter's workshop; a furnace-orange industrial evening; lamp light round a
radio; a city at night netted in light; a silver harbour by day; violet night at a station window; and black space
with the Sun ringed by collectors. People are small and plain (no faces drawn).

The figure, geometry and sky helpers below are copied from icons_r5_sa_ev.py (round 5, finished) so that this module
stands alone.

Render:  PAINT_MODE=icon python build_art.py render <ids>       PAINT_MODE=event python build_art.py render <ids>
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from PIL import Image
from paint import *
import paint as _P
import kit as K
import kit_extra as X
import kit_people as KP

ICONS = {}


# ============================================================== helpers (from icons_r5_sa_ev.py)
def reg(f):
    ICONS[f.__name__] = f
    return f


# ============================================================== batch masks (one PIL image for many primitives)
def rects(rs, soft=0.6):
    im, d = _P._new()
    for (x0, y0, x1, y1) in rs:
        d.rectangle([_P._px(min(x0, x1)), min(y0, y1) * U, _P._px(max(x0, x1)), max(y0, y1) * U], fill=255)
    return _P._arr(im, soft)


def lines(ls, w, soft=0.6):
    im, d = _P._new()
    ww = max(1, int(round(w * U)))
    for seg in ls:
        d.line(_P._p(list(seg)), fill=255, width=ww)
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


def hmask(x0, x1):
    return np.clip((XN - x0) / (x1 - x0), 0, 1)


def vmask(y0, y1):
    return np.clip((YN - y0) / (y1 - y0), 0, 1)


def rmask(cx, cy, r):
    return np.clip(1 - np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2) / r, 0, 1)


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


# ============================================================== geometry
def rp(p, c, deg):
    """Rotate point p about c by deg degrees CLOCKWISE on screen."""
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    dx, dy = p[0] - c[0], p[1] - c[1]
    return (c[0] + dx * ca - dy * sa, c[1] + dx * sa + dy * ca)


def tfm(pts, x, y, s, ang=0.0, flip=1, sy=None):
    """Local points -> picture: mirror u by flip, scale (s, sy), rotate ang deg clockwise, move to (x, y)."""
    sy = s if sy is None else sy
    return [rp((x + flip * u * s, y + v * sy), (x, y), ang) for (u, v) in pts]


def cr(pts, n=6, closed=False):
    """Catmull-Rom spline through the points."""
    P = list(pts)
    if len(P) < 3:
        return P
    P = ([P[-1]] + P + [P[0], P[1]]) if closed else ([P[0]] + P + [P[-1]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / float(n)
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    if not closed:
        out.append(P[-2])
    return out


def spoly(pts, n=6, soft=0.6):
    """Smooth closed shape through the points."""
    return poly(cr(pts, n, True), soft)


def sline(pts, w, n=6, soft=0.6):
    """Smooth round-capped stroke through the points."""
    return line(cr(pts, n) if len(pts) > 2 else list(pts), w, soft)


def ellp(cx, cy, rx, ry=None, ang=0.0, n=40, soft=0.6):
    """Ellipse mask rotated ang degrees clockwise."""
    ry = rx if ry is None else ry
    pts = [rp((cx + rx * math.cos(t), cy + ry * math.sin(t)), (cx, cy), ang) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    return poly(pts, soft)


def arcpts(cx, cy, rx, ry, a0, a1, n=20):
    """Points on an ellipse arc; angles in degrees clockwise on screen from +x (270 = top)."""
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / float(n))),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / float(n)))) for i in range(n + 1)]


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
        L.append((x + nx * w, y + ny * w))
        R_.append((x - nx * w, y - ny * w))
    return poly(L + R_[::-1], soft)


def rough(m, rng, amt=0.6, scale=24, w=0.01):
    """Roughen the outline of mask m (rock edges, torn cloth)."""
    nz = noise(rng, scale, 3)
    return np.clip((blur(m, w) - 0.5 + (nz - 0.5) * amt) * 7 + 0.5, 0, 1)


# ============================================================== colour fields, light
def vstops(stops):
    """Vertical multi-stop gradient [(y, colour), ...] -> H x W x 3."""
    ys = np.array([s_[0] for s_ in stops], np.float64)
    cs = np.array([C(s_[1]) for s_ in stops], np.float64)
    yr = YN[:, 0].astype(np.float64)
    rows = np.stack([np.interp(yr, ys, cs[:, k]) for k in range(3)], -1).astype(np.float32)
    return np.ascontiguousarray(np.broadcast_to(rows[:, None, :], (H, W, 3)))


def hstops(stops):
    """Horizontal multi-stop gradient [(x, colour), ...] -> H x W x 3."""
    xs = np.array([s_[0] for s_ in stops], np.float64)
    cs = np.array([C(s_[1]) for s_ in stops], np.float64)
    xr = XN[0, :].astype(np.float64)
    cols = np.stack([np.interp(xr, xs, cs[:, k]) for k in range(3)], -1).astype(np.float32)
    return np.ascontiguousarray(np.broadcast_to(cols[None, :, :], (H, W, 3)))


def lmix(a, b, t):
    """Per-pixel mix of two colours (or colour arrays) by a mask t."""
    a = a if isinstance(a, np.ndarray) and a.ndim == 3 else C(a)
    b = b if isinstance(b, np.ndarray) and b.ndim == 3 else C(b)
    t = np.clip(t, 0, 1)[..., None]
    return a * (1 - t) + b * t


def anoise(rng, sx, sy, octaves=3, persistence=0.5):
    """Smooth value noise in 0..1 with sx cells per unit across and sy cells per unit down (streaky if sy >> sx)."""
    out = np.zeros((H, W), np.float32)
    amp, tot = 1.0, 0.0
    for _ in range(octaves):
        g = rng.random((max(2, int(sy * H / U) + 2), max(2, int(sx * W / U) + 2))).astype(np.float32)
        im = Image.fromarray((g * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
        out += amp * np.asarray(im, np.float32) / 255.0
        tot += amp
        amp *= persistence
        sx *= 2
        sy *= 2
    return out / tot


def rim(cv, m, col, lx, ly, a=0.6, w=0.006):
    """Light the edge of mask m that faces direction (lx, ly)."""
    cv.add(col, np.clip(sub(m, shift(m, -lx * w, -ly * w)), 0, 1) * a)


def ridge(rng, y, amp, cells=5, octaves=3, sharp=False):
    """1-D ridge profile (one y per pixel column) round y."""
    xs = XN[0, :]
    out = np.zeros(W, np.float32)
    a, tot, c = 1.0, 0.0, float(cells)
    for _ in range(octaves):
        n = int(c * (XMAX - XMIN + 0.4)) + 2
        gx = np.linspace(XMIN - 0.2, XMAX + 0.2, n)
        v = np.interp(xs, gx, rng.random(n)).astype(np.float32)
        if not sharp:
            v = ndi.gaussian_filter1d(v, max(1.0, (W / float(n - 1)) * 0.3))
        out += a * v
        tot += a
        a *= 0.5
        c *= 2.3
    return y - (out / tot - 0.5) * 2 * amp


def below(prof, soft=0.8):
    m = (YN >= prof[None, :]).astype(np.float32)
    return ndi.gaussian_filter(m, soft * U / 384.0)


def bump(rng, scale=6, octaves=4, lx=-0.6, ly=-0.8, k=0.5, h=None):
    """Relief shading factor (around 1) of a noise height field lit from (lx, ly): rock, bark, cloth."""
    h = noise(rng, scale, octaves) if h is None else h
    gy, gx = np.gradient(h)
    f = (gx * lx + gy * ly) * (U / float(scale)) * 1.6
    return 1 + k * np.clip(f, -1.5, 1.5)


def layer(cv, m, top, bot, y0, y1, tex=None, rng=None, tk=0.25):
    """Fill mask m with a vertical gradient (top..bot over y0..y1), optionally textured."""
    g = vgrad(top, bot, y0, y1)
    if tex is not None:
        g = g * (1 - tk / 2 + tk * tex)[..., None]
    cv.over(np.clip(g, 0, 1), m)


def mist(cv, y, h, col, a=0.5, rng=None, streak=True):
    """Soft horizontal band of mist centred on y (half-height h), broken up by streaky noise."""
    m = np.clip(1 - np.abs(YN - y) / h, 0, 1) ** 1.5
    if streak and rng is not None:
        m = m * (0.55 + 0.6 * anoise(rng, 2.0, 16, 2))
    cv.over(col, np.clip(m, 0, 1) * a)


def cloak_poly(at, s, d=-1, length=0.7, drop=0.3, wave=0.05, n=4, rng=None):
    """Polygon of a cloak fastened at `at` and streaming horizontally toward d in the wind (ragged trailing edge)."""
    x0, y0 = at
    L = length * s
    top = [(x0 + d * L * t, y0 - s * 0.03 * math.sin(t * math.pi) + s * wave * math.sin(t * 7.0) * t) for t in np.linspace(0.0, 1.0, 7)]
    tip = top[-1]
    bot = []
    for i in range(n + 1):
        t = 1 - i / float(n)
        yy = y0 + s * drop * (1 - t) ** 0.8 + s * 0.06 + s * 0.035 * ((i % 2) - 0.5)
        bot.append((x0 + d * L * t * 0.97, yy))
    return top + [(tip[0] + d * s * 0.02, tip[1] + s * 0.05)] + bot + [(x0 - d * s * 0.03, y0 + s * drop + s * 0.06)]


# ============================================================== sky pieces
def starfield(cv, n, y0=0.0, y1=1.0, a=1.0, region=None, big=0.07, col='#eef2ff'):
    """Stars in three brightness classes plus a few big ones with a halo. `a` may be a mask (fade to the horizon)."""
    rng = cv.rng
    small = [[], [], []]
    bigs = []
    for _ in range(int(n * (XMAX - XMIN))):
        x = XMIN + (XMAX - XMIN) * rng.random()
        y = y0 + (y1 - y0) * rng.random()
        if region is not None and not region(x, y):
            continue
        if rng.random() < big:
            r = 0.0028 + 0.002 * rng.random()
            bigs.append((x, y, r, r))
        else:
            r = 0.0015 + 0.0016 * rng.random()
            small[int(rng.random() * 3)].append((x, y, r, r))
    for i, b in enumerate(small):
        if b:
            cv.add(col, ells(b, soft=0.7) * (0.32 + 0.24 * i) * a)
    if bigs:
        m = ells(bigs, soft=0.8)
        cv.add('#c0d2ff', np.clip(blur(m, 0.006) * 2.2, 0, 1) * a)
        cv.add('#ffffff', m * a)


PLEI = [(0.0, 0.0, 1.0), (-0.6, 0.04, 0.8), (-0.56, -0.15, 0.55), (0.5, -0.18, 0.8), (0.36, -0.48, 0.72),
        (0.3, 0.24, 0.72), (0.74, -0.6, 0.62)]


def pleiades(cv, x, y, s=0.05, a=1.0, col='#eaf0ff', haze=0.22):
    """The Pleiades - the little dipper of seven stars that recurs in every sky of the saga of the Stars."""
    cv.add('#7f9cff', rmask(x + 0.06 * s, y - 0.14 * s, s * 1.35) ** 2 * haze * a)
    k = min(1.5, max(0.85, s / 0.05))
    es = [(x + u * s, y + v * s, (0.0016 + 0.0024 * b) * k, (0.0016 + 0.0024 * b) * k) for (u, v, b) in PLEI]
    m = ells(es, soft=0.8)
    cv.add('#b4c8ff', np.clip(blur(m, 0.005) * 2.4, 0, 1) * a)
    cv.add(col, m * a)
    return [(x + u * s, y + v * s) for (u, v, b) in PLEI]


def bright_star(cv, x, y, r=0.005, col='#fff4d8', a=1.0, spikes=0.05, halo=8.0):
    cv.add(col, rmask(x, y, r * halo) ** 3 * 0.7 * a)
    if spikes:
        sp = union(line([(x - spikes, y), (x + spikes, y)], r * 0.42, soft=1.0), line([(x, y - spikes), (x, y + spikes)], r * 0.42, soft=1.0))
        cv.add(col, sp * rmask(x, y, spikes) ** 1.6 * a)
    cv.add('#ffffff', ell(x, y, r, soft=1.0) * a)


def crescent(cv, x, y, r, ang=-40.0, col='#f6eed4', a=1.0, glow=0.35, earthshine=0.1):
    """Thin crescent Moon; ang = direction (deg clockwise from +x) the lit side faces."""
    t = math.radians(ang)
    dark = ell(x - math.cos(t) * r * 0.42, y - math.sin(t) * r * 0.42, r * 0.97)
    m = sub(ell(x, y, r), dark)
    cv.add(col, rmask(x, y, r * 6) ** 2.5 * glow * a)
    cv.add('#5a6a9a', ell(x, y, r) * earthshine * a)
    cv.add(col, m * a)


def milky_way(cv, pts, w, a=0.5, col='#d8e0ff', lane=True, dense=60):
    """Band of the Milky Way along the smooth curve through pts, with grain and a dark dust lane."""
    path = cr(pts, 10)
    core = blur(line(path, w * 0.55, soft=1.0), w * 0.35)
    wide = blur(line(path, w, soft=1.0), w * 0.5)
    n = noise(cv.rng, 18, 4)
    n2 = noise(cv.rng, 60, 2)
    tex = np.clip(0.35 + 0.9 * (n - 0.35) + 0.3 * (n2 - 0.5), 0, 1.3)
    cv.add(col, np.clip(wide * 0.55 + core * 0.6, 0, 1) * tex * a)
    if lane:
        off = [(x + w * 0.12, y + w * 0.1) for (x, y) in path]
        ln = blur(line(off, w * 0.18, soft=1.0), w * 0.12)
        cv.mul(ln * np.clip(noise(cv.rng, 10, 3) * 1.6 - 0.2, 0, 1) * core, 0.55 * min(1.0, a * 2))
    # many faint stars inside the band
    es = []
    for _ in range(dense):
        i = int(cv.rng.random() * len(path))
        px, py = path[i]
        px += (cv.rng.random() - 0.5) * w * 1.3
        py += (cv.rng.random() - 0.5) * w * 1.3
        r = 0.0012 + 0.0014 * cv.rng.random()
        es.append((px, py, r, r))
    cv.add('#ffffff', ells(es, soft=0.6) * 0.75 * a)


# ============================================================== people (small, plain, respectful: no faces drawn)
def _hat(cv, hx, hy, r, d, hat, hatc, sil, masks, ol):
    sg = d if d else 1
    m = None
    if hat == 'turban':
        m = union(ell(hx - sg * r * 0.05, hy - r * 0.5, r * 1.16, r * 0.72), ell(hx - sg * r * 0.1, hy - r * 0.95, r * 0.78, r * 0.5))
    elif hat == 'tiara':          # tall Assyrian royal cap with a small point
        m = union(poly([(hx - r * 0.92, hy - r * 0.3), (hx - r * 0.78, hy - r * 2.0), (hx + r * 0.78, hy - r * 2.0), (hx + r * 0.92, hy - r * 0.3)]),
                  poly([(hx - r * 0.3, hy - r * 1.98), (hx, hy - r * 2.55), (hx + r * 0.3, hy - r * 1.98)]))
    elif hat == 'cap':            # soft cap / beret
        m = union(ell(hx - sg * r * 0.12, hy - r * 0.55, r * 1.1, r * 0.6) * band(-1, hy - r * 0.25), ell(hx - sg * r * 0.25, hy - r * 0.8, r * 0.9, r * 0.45))
    elif hat == 'flatcap':        # 1920s cap with a peak
        m = union(ell(hx - sg * r * 0.08, hy - r * 0.5, r * 1.08, r * 0.6) * band(-1, hy - r * 0.3), ell(hx + sg * r * 0.7, hy - r * 0.38, r * 0.62, r * 0.17))
    elif hat == 'topknot':
        m = union(ell(hx - sg * r * 0.1, hy - r * 0.35, r * 1.02, r * 0.75) * band(-1, hy - r * 0.15), ell(hx - sg * r * 0.15, hy - r * 1.05, r * 0.38, r * 0.34))
    elif hat == 'chullo':         # Andean knitted cap: pointed crown, ear flaps, a small tassel
        m = union(ell(hx, hy - r * 0.3, r * 1.04, r * 0.82) * band(-1, hy - r * 0.05),
                  poly([(hx - r * 0.78, hy - r * 0.6), (hx + sg * r * 0.12, hy - r * 1.75), (hx + r * 0.78, hy - r * 0.6)]),
                  poly([(hx - r * 1.04, hy - r * 0.25), (hx - r * 0.6, hy - r * 0.25), (hx - r * 0.68, hy + r * 0.85), (hx - r * 0.96, hy + r * 0.72)]),
                  poly([(hx + r * 1.04, hy - r * 0.25), (hx + r * 0.6, hy - r * 0.25), (hx + r * 0.68, hy + r * 0.85), (hx + r * 0.96, hy + r * 0.72)]),
                  ell(hx + sg * r * 0.14, hy - r * 1.82, r * 0.24))
    elif hat == 'montera':        # flat, wide-brimmed Andean hat
        m = union(ell(hx, hy - r * 0.55, r * 1.85, r * 0.3), rect(hx - r * 0.85, hy - r * 1.08, hx + r * 0.85, hy - r * 0.52),
                  ell(hx, hy - r * 1.08, r * 0.85, r * 0.2))
    elif hat == 'hood':
        m = None                  # drawn behind the head
    if m is not None:
        if sil is None:
            cv.shape(m, hatc, bevel=r * 0.35, gloss=0.25, shadow=0, outline=ol, ow=0.005)
            if hat == 'tiara':
                cv.over('#e8c060', band(hy - r * 0.62, hy - r * 0.42) * m * 0.9)
                cv.over('#e8c060', band(hy - r * 1.55, hy - r * 1.4) * m * 0.8)
            if hat == 'turban':
                cv.mul(lines([((hx - r, hy - r * (0.35 + 0.28 * k)), (hx + r, hy - r * (0.55 + 0.28 * k))) for k in range(3)], r * 0.12) * m, 0.25)
            if hat == 'chullo':
                cv.over('#f0c040', m * band(hy - r * 1.0, hy - r * 0.8) * 0.9)
                cv.over('#2a6ad0', m * band(hy - r * 0.55, hy - r * 0.38) * 0.85)
                cv.over('#f4f0e6', m * band(hy - r * 1.4, hy - r * 1.28) * 0.8)
            if hat == 'montera':
                cv.over('#e0b040', m * band(hy - r * 0.72, hy - r * 0.6) * 0.85)
        masks.append(m)


def head_draw(cv, hx, hy, r, skin, d=1, hair='short', hairc='#2a1a10', hat=None, hatc='#3a2a20', beard=None,
              beardc='#d8d0c4', back=False, sil=None, ol=0.5, nose=True, masks=None):
    """Plain head (no features): skin oval, a small nose bump on profiles, hair / headwear / beard."""
    masks = [] if masks is None else masks
    sg = d if d else 1
    if hat == 'hood':
        hm_ = ell(hx - sg * r * 0.18, hy - r * 0.05, r * 1.34, r * 1.28)
        if sil is None:
            cv.shape(hm_, hatc, bevel=r * 0.5, gloss=0.15, shadow=0, outline=ol, ow=0.005)
        masks.append(hm_)
    if hair == 'long' and not back:
        lm = poly([(hx - sg * r * 0.2, hy - r * 0.8), (hx - sg * r * 1.0, hy - r * 0.2), (hx - sg * r * 1.05, hy + r * 1.9), (hx - sg * r * 0.3, hy + r * 1.7)])
        if sil is None:
            cv.shape(lm, hairc, bevel=r * 0.3, gloss=0.2, shadow=0, outline=ol, ow=0.005)
        masks.append(lm)
    hm = KP.head_m(hx, hy, r / 0.082, d) if d and not back else ell(hx, hy, r * 0.92, r)
    if False:                                        # the head has its nose already
        hm = union(hm, ell(hx + d * r * 0.9, hy + r * 0.1, r * 0.2, r * 0.17))
    if sil is None:
        cv.shape(hm, skin if not back else hairc, bevel=r * 0.5, gloss=0.18, shadow=0, outline=ol, ow=0.005)
        if d and not back:
            KP.face(cv, hx, hy, r / 0.082, d, skin, hair=hairc)
    masks.append(hm)
    if beard:
        if beard == 'square':
            bm = poly([(hx - sg * r * 0.25, hy + r * 0.25), (hx + sg * r * 0.95, hy + r * 0.25), (hx + sg * r * 0.98, hy + r * 1.95), (hx - sg * r * 0.05, hy + r * 1.95)]) if d else \
                poly([(hx - r * 0.8, hy + r * 0.3), (hx + r * 0.8, hy + r * 0.3), (hx + r * 0.75, hy + r * 1.9), (hx - r * 0.75, hy + r * 1.9)])
        elif beard == 'long':
            bm = spoly([(hx - sg * r * 0.2, hy + r * 0.5), (hx + sg * r * 0.82, hy + r * 0.52), (hx + sg * r * 0.8, hy + r * 1.3),
                        (hx + sg * r * 0.5, hy + r * 2.6), (hx + sg * r * 0.15, hy + r * 2.3), (hx - sg * r * 0.08, hy + r * 1.3)], 5) if d else \
                spoly([(hx - r * 0.85, hy + r * 0.1), (hx + r * 0.85, hy + r * 0.1), (hx + r * 0.6, hy + r * 1.3), (hx, hy + r * 2.4), (hx - r * 0.6, hy + r * 1.3)], 5)
        elif beard == 'flow':
            bm = spoly([(hx - sg * r * 0.25, hy + r * 0.48), (hx + sg * r * 0.8, hy + r * 0.52), (hx + sg * r * 0.72, hy + r * 1.4),
                        (hx + sg * r * 0.5, hy + r * 3.3), (hx + sg * r * 0.22, hy + r * 3.1), (hx - sg * r * 0.15, hy + r * 1.5)], 5)
        else:
            bm = ell(hx + sg * r * 0.35 * (1 if d else 0), hy + r * 0.62, r * (0.7 if d else 0.85), r * 0.55)
        if sil is None:
            cv.shape(bm, beardc, bevel=r * 0.3, gloss=0.2, shadow=0, outline=ol * 0.9, ow=0.004)
            if beard == 'square':
                cv.mul(lines([((hx - r, hy + r * (0.7 + 0.35 * k)), (hx + r * 1.2, hy + r * (0.7 + 0.35 * k))) for k in range(4)], r * 0.1) * bm, 0.35)
            if beard == 'flow':
                cv.mul(lines([((hx + sg * r * (0.0 + 0.2 * k), hy + r * 0.7), (hx + sg * r * (0.15 + 0.12 * k), hy + r * 3.0)) for k in range(4)], r * 0.08) * bm, 0.3)
        masks.append(bm)
    if hair and hat not in ('hood', 'tiara', 'turban', 'helmet') and not back:
        if hair in ('short', 'bun', 'long', 'grey'):
            m = KP.hair_m(hx, hy, r / 0.082, sg) if d else ell(hx, hy - r * 0.35, r * 0.98, r * 0.72) * band(-1, hy - r * 0.15)
            if hair == 'bun':
                m = union(m, ell(hx - sg * r * 0.75, hy - r * 0.55, r * 0.42) if d else ell(hx, hy - r * 1.0, r * 0.4))
            if sil is None:
                cv.shape(m, hairc, bevel=r * 0.3, gloss=0.3, shadow=0, outline=ol, ow=0.004)
            masks.append(m)
    if hat:
        _hat(cv, hx, hy, r, d, hat, hatc, sil, masks, ol)
    if hat == 'helmet':
        gm = ell(hx, hy - r * 0.1, r * 1.55, r * 1.6)
        if sil is None:
            cv.over('#cfe8ff', gm * 0.18)
            cv.add('#ffffff', sub(gm, shift(ell(hx, hy - r * 0.1, r * 1.4, r * 1.45), 0.002, 0.003)) * 0.6)
            cv.add('#ffffff', ellp(hx - r * 0.6, hy - r * 0.8, r * 0.4, r * 0.18, -35) * 0.5)
        masks.append(gm)
    return masks


def figure(cv, neck, hip, s, arms=(None, None), legs=(None, None), cloth='#7a5a3a', skin='#b07a50', legc=None,
           robe=None, robec=None, cloak=None, cloakc=None, hat=None, hatc='#3a2a20', hair='short', hairc='#2a1a10',
           beard=None, beardc='#d8d0c4', d=1, spread=0.35, sw=0.28, hw=0.22, aw=0.074, lw=0.092, hr=0.068,
           back=False, sil=None, rimc=None, rl=(1.0, -0.5), ra=0.65, rw=0.006, lit=None, sh=0.25, ol=0.5,
           gloss=0.15, back_dark=0.18, nose=True, sleeve=1.0, head=True, hand_col=None, shoe=None):
    """A small plain figure built from joints.  neck, hip: points; s: height of a standing figure (feet to crown);
    arms / legs: (back, front) lists of joint points after the shoulder / hip ([elbow, hand], [knee, foot]);
    robe: polygon (absolute points) of a robe or skirt drawn over the legs; cloak: polygon drawn behind everything.
    sil: draw the whole figure as one silhouette in this colour.  rimc / rl: rim light colour and direction.
    lit = (colour, lx, ly, strength): coloured light from one side.  back: seen from behind (no nose, hair covers
    the head).  Returns dict(mask, hands, head)."""
    dx, dy = hip[0] - neck[0], hip[1] - neck[1]
    L = math.hypot(dx, dy) or 1e-6
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    sg = d if d else 1
    SW, HW, AW, LW = sw * s, hw * s, aw * s, lw * s
    bv = max(0.003, s * 0.03)
    hx, hy = neck[0] - ux * s * 0.085, neck[1] - uy * s * 0.085
    hrr = hr * s
    a = (neck[0] + ux * s * 0.03, neck[1] + uy * s * 0.03)
    lat = SW * 0.42 * spread
    shoulders = [(a[0] + nx * lat * sg, a[1] + ny * lat * sg), (a[0] - nx * lat * sg, a[1] - ny * lat * sg)]
    hips = [(hip[0] + nx * HW * 0.22 * sg, hip[1] + ny * HW * 0.22 * sg), (hip[0] - nx * HW * 0.22 * sg, hip[1] - ny * HW * 0.22 * sg)]
    legc = skin if legc is None else legc
    cloakc = darken(cloth, 0.25) if cloakc is None else cloakc
    masks = []
    out = dict(hands=[None, None], head=(hx, hy, hrr))

    def S(m, col, dark=0.0, shadow=None, bvl=None):
        if sil is None:
            cv.shape(m, darken(col, dark) if dark else col, bevel=bvl or bv, gloss=gloss, shadow=sh if shadow is None else shadow, outline=ol, ow=0.006)
        masks.append(m)

    if cloak:
        S(poly(cr(cloak, 4, True)), cloakc, shadow=sh * 0.6, bvl=bv * 1.4)

    def limb_leg(i, dark):
        if legs[i]:
            pts = [hips[i]] + list(legs[i])
            m = KP.limb_m(pts, LW)
            fx, fy = pts[-1]
            m = union(m, KP.shoe_m(fx, fy, LW, sg))
            S(m, legc if shoe is None else legc, dark)
            if shoe is not None and sil is None:
                cv.shape(KP.shoe_m(fx, fy, LW, sg), darken(shoe, dark), bevel=LW * 0.3, gloss=0.3, shadow=0, outline=ol, ow=0.005)

    def limb_arm(i, dark):
        if arms[i]:
            pts = [shoulders[i]] + list(arms[i])
            m = KP.limb_m(pts, AW)
            hxx, hyy = pts[-1]
            hm = KP.palm_m(pts, AW, sg)
            if sil is None:
                cv.shape(m, darken(cloth, dark) if sleeve >= 1.0 else darken(skin, dark), bevel=bv, gloss=gloss, shadow=sh * 0.6, outline=ol, ow=0.006)
                cv.shape(hm, darken(hand_col or skin, dark), bevel=AW * 0.3, gloss=gloss, shadow=0, outline=ol, ow=0.005)
            masks.append(m)
            masks.append(hm)
            out['hands'][i] = (hxx, hyy)

    limb_leg(0, back_dark)
    limb_arm(0, back_dark)
    if robe is None:
        limb_leg(1, 0)
    ang = math.degrees(math.atan2(uy, ux)) - 90.0
    tor = poly([(a[0] + nx * SW / 2, a[1] + ny * SW / 2), (hip[0] + nx * HW / 2, hip[1] + ny * HW / 2),
                (hip[0] - nx * HW / 2, hip[1] - ny * HW / 2), (a[0] - nx * SW / 2, a[1] - ny * SW / 2)])
    tor = KP.trunk_m(a, hip, SW, HW)
    if sil is None and head:
        cv.shape(line([a, (hx, hy)], s * 0.075), skin, bevel=bv, gloss=gloss, shadow=0, outline=ol, ow=0.006)
    masks.append(line([a, (hx, hy)], s * 0.075))
    S(tor, cloth, shadow=sh)
    if robe is not None:
        if robec is None:
            S(KP.robe_m(robe), cloth, shadow=sh * 0.5)
        else:
            S(KP.robe_m(robe), robec, shadow=sh * 0.5)
        if sil is None:
            KP.drape(cv, masks[-1], robe)
    if head:
        head_draw(cv, hx, hy, hrr, skin, d, hair, hairc, hat, hatc, beard, beardc, back, sil, ol, nose, masks)
    limb_arm(1, 0)
    M = union(*masks) if masks else Z()
    if sil is not None:
        cv.shape(M, sil, bevel=bv, gloss=gloss * 0.5, shadow=sh, outline=ol, ow=0.006)
    if lit is not None:
        lc, lx, ly, la = lit
        cx_, cy_ = hip[0], (hip[1] + neck[1]) / 2
        cv.add(lc, M * np.clip(((XN - cx_) * lx + (YN - cy_) * ly) / (s * 0.3) + 0.35, 0, 1) * la)
    if rimc is not None:
        rim(cv, M, rimc, rl[0], rl[1], ra, rw)
    out['mask'] = M
    return out


def stand(x, base, s, lean=0.0):
    """neck and hip points of a standing figure whose feet are at (x, base); lean > 0 tilts the top to the right."""
    return (x + lean * s * 0.25, base - s * 0.8), (x + lean * s * 0.1, base - s * 0.46)


# ============================================================== creatures and small objects
BIRD = {
    # right wing (u >= 0, local units of the wingspan, v down = toward the tail), body (rv), head (v, r), tail polygon
    'hawk': dict(wing=[(0.03, -0.06), (0.17, -0.085), (0.32, -0.075), (0.43, -0.055), (0.505, -0.06), (0.455, -0.035), (0.51, -0.025),
                       (0.46, -0.008), (0.5, 0.005), (0.45, 0.015), (0.475, 0.035), (0.42, 0.035), (0.33, 0.065), (0.2, 0.085), (0.04, 0.075)],
                 body=(0.045, 0.12), head=(-0.13, 0.04), tail=[(-0.035, 0.09), (-0.08, 0.27), (0.0, 0.29), (0.08, 0.27), (0.035, 0.09)]),
    'swallow': dict(wing=[(0.02, -0.04), (0.18, -0.07), (0.36, -0.04), (0.5, 0.06), (0.35, 0.02), (0.17, 0.02), (0.03, 0.03)],
                    body=(0.035, 0.085), head=(-0.09, 0.032), tail=[(-0.022, 0.05), (-0.075, 0.24), (-0.02, 0.11), (0.0, 0.12), (0.02, 0.11), (0.075, 0.24), (0.022, 0.05)]),
    'gull': dict(wing=[(0.02, -0.02), (0.15, -0.1), (0.24, -0.065), (0.5, 0.03), (0.25, 0.0), (0.14, -0.03), (0.03, 0.035)],
                 body=(0.035, 0.08), head=(-0.08, 0.032), tail=[(-0.025, 0.05), (-0.03, 0.13), (0.03, 0.13), (0.025, 0.05)]),
}


def bird_mask(x, y, span, ang=0.0, kind='hawk', soft=0.6):
    """Bird seen from below with its wings spread; head toward -v rotated ang degrees clockwise (0 = head up)."""
    B = BIRD[kind]
    wr = B['wing']
    wl = [(-u, v) for (u, v) in wr]
    rb, vb = B['body']
    hv, hrad = B['head']
    hpx, hpy = rp((x, y + hv * span), (x, y), ang)
    m = union(poly(tfm(wr, x, y, span, ang), soft), poly(tfm(wl, x, y, span, ang), soft), poly(tfm(B['tail'], x, y, span, ang), soft),
              ellp(x, y, rb * span, vb * span, ang, 24, soft), ell(hpx, hpy, hrad * span, soft=soft))
    return m


def hand_mask(x, y, s, ang=0.0):
    """An open hand (hand print): palm and five spread fingers, fingers toward -y before rotating ang (clockwise)."""
    parts = [ell(x, y + s * 0.12, s * 0.3, s * 0.32)]
    segs = []
    for k, (fa, fl) in enumerate(((-26, 0.42), (-9, 0.52), (6, 0.55), (20, 0.48))):
        t = math.radians(fa - 90)
        bx, by = x + s * 0.17 * (k - 1.5) * 0.9, y - s * 0.08
        segs.append(((bx, by), (bx + math.cos(t) * s * fl, by + math.sin(t) * s * fl)))
    segs.append(((x - s * 0.22, y + s * 0.18), (x - s * 0.55, y - s * 0.08)))
    parts.append(lines(segs, s * 0.15))
    m = union(*parts)
    return rot(m, -ang, x, y) if ang else m


def lamp(cv, x, y, s=0.04, body='#a86a3a', flame_s=None, glow=0.5, light=0.5, lr=0.35):
    """Clay oil lamp (shallow boat shape with a nozzle) with a small flame; adds a pool of warm light round it."""
    if light:
        cv.add('#ff9a40', rmask(x, y - s * 0.6, lr) ** 2 * light)
    m = union(ell(x, y, s * 0.55, s * 0.22) * band(y - s * 0.05, 2), poly([(x + s * 0.3, y - s * 0.08), (x + s * 0.8, y - s * 0.18), (x + s * 0.75, y), (x + s * 0.3, y + s * 0.12)]),
              ell(x, y - s * 0.02, s * 0.5, s * 0.12))
    cv.shape(m, body, bevel=s * 0.12, gloss=0.3, shadow=0.25, outline=0.5, ow=0.005)
    fx, fy = x + s * 0.74, y - s * 0.2
    fs = flame_s or s * 0.5
    cv.add('#ffb050', rmask(fx, fy - fs * 0.4, fs * 3.5) ** 2 * glow)
    fl = poly([(fx - fs * 0.22, fy), (fx - fs * 0.14, fy - fs * 0.55), (fx, fy - fs), (fx + fs * 0.16, fy - fs * 0.5), (fx + fs * 0.22, fy)], soft=1.5)
    cv.add('#ffcf6a', fl)
    cv.add('#fff6d8', ell(fx, fy - fs * 0.22, fs * 0.1, fs * 0.2, soft=1.2))
    return (fx, fy - fs * 0.4)


def fire(cv, x, base, s=0.1, light=0.6, lr=0.6, embers=12):
    """Small campfire: stone ring, logs, flame, embers and a pool of light."""
    if light:
        cv.add('#ff8a30', rmask(x, base - s * 0.5, lr) ** 2 * light)
    st = [(x + s * 0.85 * math.cos(t), base + s * 0.2 * math.sin(t), s * 0.17, s * 0.11) for t in np.linspace(0, 6.283, 10)[:-1]]
    cv.shape(ells(st), '#4a3a32', bevel=s * 0.08, gloss=0.2, shadow=0.2, outline=0.45)
    cv.add('#ff9a40', ells(st) * 0.35)
    cv.shape(lines([((x - s * 0.6, base + s * 0.05), (x + s * 0.5, base - s * 0.2)), ((x + s * 0.6, base + s * 0.05), (x - s * 0.45, base - s * 0.2))], s * 0.14),
             '#3a2414', bevel=s * 0.05, shadow=0, outline=0.4)
    K.flame(cv, x, base, s * 1.1, glow=True)
    if embers:
        es = [(x + (cv.rng.random() - 0.5) * s * 1.4, base - s * (1.0 + cv.rng.random() * 2.2), 0.0025, 0.0025) for _ in range(embers)]
        m = ells(es, soft=0.8)
        cv.add('#ffc060', np.clip(blur(m, 0.004) * 2, 0, 1) * 0.8)
        cv.add('#fff0c0', m)


# ============================================================== shared: firelit rock, stones, wind clouds
def firelit_rock(cv, rock, rng, fx, fy, reach=0.78, dark='#1c100a', warm='#e09454', relief=0.55, scale=5, top_dark=0.5):
    """Fill mask `rock` with stone lit by a fire at (fx, fy): falloff, relief from a noise height field facing the fire,
    strata, darker toward the top.  Returns the light falloff (0..1)."""
    dist = np.sqrt((XN - fx) ** 2 + (YN - fy) ** 2)
    Lf = np.clip(1 - dist / reach, 0, 1) ** 1.6
    lx, ly = (fx - XN) / (dist + 1e-3), (fy - YN) / (dist + 1e-3)
    hgt = noise(rng, scale, 5)
    gy, gx = np.gradient(hgt)
    rel = 1 + relief * np.clip((gx * lx + gy * ly) * (U / float(scale)) * 1.6, -1.5, 1.5)
    strata = anoise(rng, 1.2, 16, 2)
    col = lmix(dark, warm, np.clip(Lf * 1.25, 0, 1))
    col = col * (rel * (0.86 + 0.14 * strata))[..., None]
    if top_dark:
        col = col * (1 - top_dark + top_dark * vmask(0.0, 0.32))[..., None]
    cv.over(np.clip(col, 0, 1), rock)
    return Lf


def megalith(x, base, w, h, rng, lean=0.0, top=0.25):
    """Rough standing stone mask."""
    j = lambda k: (rng.random() - 0.5) * k
    pts = [(x - w * 0.5 + j(w * 0.08), base + 0.004), (x - w * 0.52 + j(w * 0.1), base - h * 0.45), (x - w * 0.46 + j(w * 0.1), base - h * (1 - top * 0.4)),
           (x - w * 0.2 + j(w * 0.1), base - h), (x + w * 0.22 + j(w * 0.1), base - h * (1 - top * 0.15)), (x + w * 0.5 + j(w * 0.08), base - h * 0.8),
           (x + w * 0.52 + j(w * 0.1), base - h * 0.35), (x + w * 0.5 + j(w * 0.08), base + 0.004)]
    pts = [(px + lean * (base - py), py) for (px, py) in pts]
    return poly(pts, soft=0.8)


def stone_fill(cv, m, rng, y0, y1, col='#5a5662', dark='#1e1c24', relief=0.35):
    """Backlit weathered stone: dark gradient, relief and lichen."""
    g = vgrad(col, dark, y0, y1) * bump(rng, 9, 4, -0.2, -1.0, relief)[..., None]
    cv.shape(m, np.clip(g, 0, 1), bevel=0.008, gloss=0.05, shadow=0.15, outline=0.35, grad=0)
    lich = np.clip((noise(rng, 30, 2) - 0.62) * 4, 0, 1)
    cv.over('#7a7a5a', m * lich * 0.35)


def wind_clouds(cv, rng, y0, y1, top, bot, th=0.5, sx_=1.3, sy_=10, a=0.85, lit=None, under=0.016):
    """Long wind-swept cloud streaks in the band y0..y1, darker on top, bright on their lower edge."""
    n = anoise(rng, sx_, sy_, 3)
    m = np.clip((n - th) * 5, 0, 1) * vmask(y0 - 0.02, y0 + 0.05) * vmask(y1 + 0.02, y1 - 0.05)
    edge = np.clip(m - shift(m, 0, -under), 0, 1)
    cv.over(top, m * a)
    cv.over(bot, edge * a)
    if lit is not None:
        lx, ly, lr, lc, la = lit
        cv.add(lc, m * rmask(lx, ly, lr) * la)
    return m



# ============================================================== helpers (from icons_r5_sab_ic.py)
def bez(p0, p1, p2, n=24):
    out = []
    for i in range(n + 1):
        t = i / float(n)
        out.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                    (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]))
    return out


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


# ============================================================== small tools of this module
def stick(cv, p0, p1, w, col, gloss=0.3, sh=0.3, ol=0.5):
    """A lit rod (wood, iron, brass) from p0 to p1."""
    cv.shape(line([p0, p1], w), col, bevel=w * 0.45, gloss=gloss, shadow=sh, outline=ol, ow=0.007)


def path_shape(cv, pts, w, col, gloss=0.3, sh=0.3, ol=0.5, n=6):
    cv.shape(sline(pts, w, n), col, bevel=w * 0.45, gloss=gloss, shadow=sh, outline=ol, ow=0.007)


def polar(cx, cy):
    dx, dy = XN - cx, YN - cy
    return np.sqrt(dx * dx + dy * dy), np.arctan2(dy, dx)


def hexgrid(a, ox=0.0, oy=0.0):
    """Distance of every pixel to the edges of a pointy-top hexagon grid (cells of circumradius a): 0 on an edge,
    a*sqrt(3)/2 at a cell centre."""
    x, y = (XN - ox) / a, (YN - oy) / a
    q = (math.sqrt(3) / 3 * x - y / 3.0)
    r = 2.0 / 3 * y
    s = -q - r
    rq, rr, rs = np.round(q), np.round(r), np.round(s)
    dq, dr, ds = np.abs(rq - q), np.abs(rr - r), np.abs(rs - s)
    m1 = (dq > dr) & (dq > ds)
    m2 = (~m1) & (dr > ds)
    rq = np.where(m1, -rr - rs, rq)
    rr = np.where(m2, -rq - rs, rr)
    cxh = math.sqrt(3) * (rq + rr / 2.0)
    cyh = 1.5 * rr
    dx, dy = x - cxh, y - cyh
    h = math.sqrt(3) / 2
    d = np.maximum(np.abs(dx), np.maximum(np.abs(dx * 0.5 + dy * h), np.abs(dx * 0.5 - dy * h)))
    return (h - d) * a


def coin_stack(cv, x, base, rx, n, col='#f0c040', ry=None, step=None, rng=None):
    ry = rx * 0.34 if ry is None else ry
    step = rx * 0.26 if step is None else step
    for k in range(n):
        y = base - k * step
        side = union(rect(x - rx, y - step, x + rx, y), ell(x, y, rx, ry))
        cv.shape(side, darken(col, 0.25), bevel=0.006, gloss=0.3, shadow=0.3 if k == 0 else 0.1, outline=0.5, ow=0.006)
        ms = lines([((x + rx * u, y - step * 0.9), (x + rx * u, y + ry * math.sqrt(max(0, 1 - u * u)) * 0.9)) for u in np.linspace(-0.85, 0.85, 9)], 0.004)
        cv.mul(ms * side, 0.3)
    top = base - (n - 1) * step - step
    cv.shape(ell(x, top, rx, ry), col, bevel=ry * 0.5, gloss=0.6, shadow=0, outline=0.5, ow=0.006)
    cv.shape(ell(x, top, rx * 0.68, ry * 0.62), lighten(col, 0.12), bevel=ry * 0.3, depth=-0.6, gloss=0.4, shadow=0, outline=0.25, ow=0.004)
    return top


# ============================================================== the era surrounds of the spirit emblems
ERAS = ['ancient', 'classical', 'medieval', 'renaissance', 'industrial', 'atomic', 'information', 'nanotech',
        'transhuman', 'stellar']
WA, WB = 0.118, 0.882          # default window inset


def win_mask(era):
    a, b = WA, WB
    if era == 'ancient':
        return rrect(a, a, b, b, 0.085)
    if era == 'classical':
        return union(rect(a, 0.34, b, b), ell(0.5, 0.34, 0.5 - a, 0.222))
    if era == 'medieval':
        arch = inter(ell(0.58, 0.56, 0.45), ell(0.42, 0.56, 0.45)) * band(-1, 0.57)
        return union(rect(0.13, 0.56, 0.87, b), arch)
    if era == 'renaissance':
        return ell(0.5, 0.5, 0.378, 0.388)
    if era == 'industrial':
        c = 0.075
        return poly([(a + c, a), (b - c, a), (b, a + c), (b, b - c), (b - c, b), (a + c, b), (a, b - c), (a, a + c)])
    if era == 'atomic':
        s = 0.042
        return union(rect(a + 2 * s, a, b - 2 * s, b), rect(a + s, a + s, b - s, b - s), rect(a, a + 2 * s, b, b - 2 * s))
    if era == 'information':
        r = 0.386
        f = (np.abs(XN - 0.5) / r) ** 4 + (np.abs(YN - 0.5) / r) ** 4
        return np.clip((1 - f ** 0.25) * r * U / 1.4 + 0.5, 0, 1).astype(np.float32)
    if era == 'nanotech':
        return regpoly(0.5, 0.5, 0.418, 6, 0.0)
    if era == 'transhuman':
        return ell(0.5, 0.5, 0.39)
    return rrect(0.098, 0.098, 0.902, 0.902, 0.03)


def bead(w, r):
    return np.clip(grow(w, r) - w, 0, 1)


def era_surround(cv, era):
    """Paint the era's surround over everything outside the window (call after the field, before the emblem)."""
    rng = np.random.default_rng(4400 + ERAS.index(era))
    w = win_mask(era)
    s = np.clip(1 - w, 0, 1)
    cv.mul(blur(shift(s, 0.012, 0.016), 0.012) * w, 0.6)
    if era == 'ancient':
        n = noise(rng, 7, 4)
        tex = lmix('#a85a30', '#d8945a', np.clip(n * 1.6 - 0.3, 0, 1))
        tex = tex * (0.9 + 0.2 * noise(rng, 40, 2))[..., None]
        cv.shape(s, np.clip(tex, 0, 1), bevel=0.022, gloss=0.12, shadow=0, outline=0.5, grad=0)
        # finger-pressed dots round the band
        es = []
        for t in np.linspace(0.16, 0.84, 7):
            es += [(t, 0.084, 0.008, 0.008), (t, 0.916, 0.008, 0.008), (0.084, t, 0.008, 0.008), (0.916, t, 0.008, 0.008)]
        dm = ells(es)
        cv.mul(dm * s, 0.45)
        cv.add('#ffd8a0', shift(dm, 0.003, 0.004) * (1 - dm) * s * 0.25)
        cv.shape(bead(w, 0.011), '#c88a3a', bevel=0.006, gloss=0.6, shadow=0, outline=0.5, ow=0.005)
        for (x, y) in ((0.093, 0.093), (0.907, 0.093), (0.093, 0.907), (0.907, 0.907)):
            knob(cv, x, y, 0.024, '#d09a48', gloss=0.8, sh=0.35)
    elif era == 'classical':
        n = noise(rng, 5, 5)
        vein = np.clip(1 - np.abs(n - 0.5) / 0.018, 0, 1) * 0.55 + np.clip(1 - np.abs(noise(rng, 9, 3) - 0.45) / 0.012, 0, 1) * 0.3
        tex = lmix('#f2ede2', '#9a968e', vein) * (0.95 + 0.08 * noise(rng, 20, 2))[..., None]
        cv.shape(s, np.clip(tex, 0, 1), bevel=0.02, gloss=0.35, shadow=0, outline=0.5, grad=0)
        cv.shape(bead(w, 0.010), '#d6cebe', bevel=0.006, gloss=0.4, shadow=0, outline=0.55, ow=0.005)
        ks = poly([(0.452, 0.07), (0.548, 0.07), (0.532, 0.142), (0.468, 0.142)])
        cv.shape(ks, '#fbf8f0', bevel=0.012, gloss=0.5, shadow=0.35, outline=0.6, ow=0.006)
    elif era == 'medieval':
        r, th = polar(0.5, 0.5)
        N = 26
        k = np.floor((th + math.pi) / (2 * math.pi) * N).astype(int) % N
        pal = np.array([C(c) for c in ('#c81e2a', '#1f3fb8', '#e8a818', '#1f3fb8', '#c81e2a', '#2a8a4a', '#1f3fb8', '#e8a818')])
        col = pal[k % len(pal)] * (0.5 + 0.28 * noise(rng, 14, 2))[..., None]
        frac = ((th + math.pi) / (2 * math.pi) * N) % 1.0
        lead = np.clip(1 - np.minimum(frac, 1 - frac) * r * 2 * math.pi / N / 0.006, 0, 1)
        dw = ndi.distance_transform_edt(w < 0.5) / float(U)
        lead = np.maximum(lead, np.clip(1 - np.abs(dw - 0.036) / 0.005, 0, 1))
        cv.over('#141418', s)
        cv.over(np.clip(col, 0, 1), s * (1 - lead) * 0.95)
        cv.add('#ffffff', s * (1 - lead) * np.clip(noise(rng, 30, 2) - 0.55, 0, 1) * 0.5)
        cv.shape(bead(w, 0.011), '#8a8478', bevel=0.006, gloss=0.3, shadow=0, outline=0.6, ow=0.005)
    elif era == 'renaissance':
        tex = agrad('#e09a62', '#6a3418', 52) * (0.92 + 0.12 * noise(rng, 12, 3))[..., None]
        cv.shape(s, np.clip(tex, 0, 1), bevel=0.016, gloss=0.4, shadow=0, outline=0.5, grad=0)
        hat = (np.sin((XN + YN) * 260) > 0.55).astype(np.float32)
        hat2 = (np.sin((XN - YN) * 260) > 0.55).astype(np.float32) * np.clip((XN + YN - 0.9) * 3, 0, 1)
        cv.mul(blur(np.maximum(hat, hat2), 0.0015) * s, 0.32)
        sc = []
        for (cx, cy, sx, sy) in ((0.115, 0.115, 1, 1), (0.885, 0.115, -1, 1), (0.115, 0.885, 1, -1), (0.885, 0.885, -1, -1)):
            pts = [(cx + sx * 0.05 * (1 - t / 7.0) * math.cos(t) * 0.9, cy + sy * 0.05 * (1 - t / 7.0) * math.sin(t) * 0.9) for t in np.linspace(0, 6.5, 30)]
            sc.append(pts)
        cm = lines(sc, 0.007)
        cv.mul(cm * s, 0.55)
        cv.add('#ffd8a8', shift(cm, -0.003, -0.003) * (1 - cm) * s * 0.35)
        cv.shape(bead(w, 0.012), '#f0c860', bevel=0.007, gloss=0.8, shadow=0, outline=0.55, ow=0.005)
    elif era == 'industrial':
        tex = vgrad('#5a5e66', '#2c2e34', 0, 1) * (0.88 + 0.22 * noise(rng, 18, 3))[..., None]
        cv.shape(s, np.clip(tex, 0, 1), bevel=0.014, gloss=0.3, shadow=0, outline=0.5, grad=0)
        cv.shape(bead(w, 0.012), '#d2a850', bevel=0.007, gloss=0.8, shadow=0, outline=0.55, ow=0.005)
        for t in np.linspace(0.2, 0.8, 5):
            for (x, y) in ((t, 0.084), (t, 0.916), (0.084, t), (0.916, t)):
                knob(cv, x, y, 0.0125, '#7a7e86', gloss=0.9, sh=0.4)
        for (x, y) in ((0.1, 0.1), (0.9, 0.1), (0.1, 0.9), (0.9, 0.9)):
            knob(cv, x, y, 0.0125, '#7a7e86', gloss=0.9, sh=0.4)
    elif era == 'atomic':
        tex = vstops([(0.0, '#ffffff'), (0.09, '#c4ccd6'), (0.2, '#59616e'), (0.5, '#e8edf2'), (0.56, '#3c4450'), (0.8, '#c0c8d2'), (0.93, '#4a525e'), (1.0, '#e0e6ec')])
        tex = tex * 0.55 + hstops([(0.0, '#ffffff'), (0.08, '#5a626e'), (0.5, '#c8d0da'), (0.92, '#4a525e'), (1.0, '#f0f4f8')]) * 0.45
        cv.shape(s, np.clip(tex, 0, 1), bevel=0.012, gloss=0.7, shadow=0, outline=0.5, grad=0)
        # three enamel speed lines in each top corner
        sl = lines([((0.13 + 0.0, 0.074 + 0.012 * i), (0.30, 0.074 + 0.012 * i)) for i in range(3)] +
                   [((0.70, 0.074 + 0.012 * i), (0.87, 0.074 + 0.012 * i)) for i in range(3)] +
                   [((0.13, 0.926 - 0.012 * i), (0.30, 0.926 - 0.012 * i)) for i in range(3)] +
                   [((0.70, 0.926 - 0.012 * i), (0.87, 0.926 - 0.012 * i)) for i in range(3)], 0.005)
        cv.over('#c42a2a', sl * s * 0.9)
        cv.shape(bead(w, 0.013), '#d0302c', bevel=0.007, gloss=0.9, shadow=0, outline=0.55, ow=0.005)
    elif era == 'information':
        tex = vgrad('#14202e', '#05080e', 0, 1)
        cv.shape(s, tex, bevel=0.012, gloss=0.5, shadow=0, outline=0.5, grad=0)
        cv.add('#ffffff', s * np.clip(1 - np.abs((XN - YN) * 0.7 + 0.18) / 0.06, 0, 1) * 0.12)
        b = bead(w, 0.007)
        cv.glow(b, '#30d8ff', 0.012, 0.9)
        cv.over('#c8f8ff', b)
        cv.over('#30d8ff', bead(grow(w, 0.02), 0.003) * 0.35)
    elif era == 'nanotech':
        d = hexgrid(0.032, 0.5, 0.5)
        lat = np.clip(1 - d / 0.0045, 0, 1)
        tex = lmix('#15191c', '#d8e2ea', lat * 0.9)
        cv.shape(s, np.clip(tex, 0, 1), bevel=0.012, gloss=0.5, shadow=0, outline=0.5, grad=0)
        cv.glow(bead(w, 0.01), '#30e0b0', 0.016, 0.7)
        cv.shape(bead(w, 0.009), '#e8eef4', bevel=0.005, gloss=0.9, shadow=0, outline=0.55, ow=0.005)
    elif era == 'transhuman':
        n1, n2 = noise(rng, 4, 3), noise(rng, 6, 3)
        tex = lmix(lmix('#f6e8f2', '#d8ecf8', n1), '#e2d4f6', n2)
        rip = 0.5 + 0.5 * np.sin(noise(rng, 3, 3) * 40)
        tex = tex * (0.9 + 0.14 * rip[..., None])
        cv.shape(s, np.clip(tex, 0, 1), bevel=0.02, gloss=0.6, shadow=0, outline=0.5, grad=0)
        cv.add('#ffb8e8', s * np.clip(1 - np.abs(rip - 0.5) / 0.1, 0, 1) * 0.12)
        cv.shape(bead(w, 0.009), '#7c5ac8', bevel=0.005, gloss=0.8, shadow=0, outline=0.55, ow=0.005)
    else:   # stellar: open space with gold dust and a gold rule
        cv.over('#04050c', s)
        es = [(0.05 + 0.9 * rng.random(), 0.05 + 0.9 * rng.random(), 0.0025, 0.0025) for _ in range(160)]
        cv.add('#ffd070', ells(es) * s * 0.9)
        cv.shape(bead(w, 0.006), '#ffd860', bevel=0.003, gloss=0.9, shadow=0, outline=0.4, ow=0.004)
        for (x, y) in ((0.098, 0.098), (0.902, 0.098), (0.098, 0.902), (0.902, 0.902)):
            sp = union(star(x, y, 0.04, 4, 0.18), star(x, y, 0.024, 4, 0.3, rot=-math.pi / 4))
            cv.glow(sp, '#ffc040', 0.01, 0.6)
            cv.shape(sp, '#ffe8a0', bevel=0.004, gloss=0.8, shadow=0, outline=0.3, ow=0.004)
    return w


# ============================================================== ANCIENT: clay and bronze
@reg
def hz_spirit_plough():
    cv = Canvas(6101)
    rng = cv.rng
    hz = 0.45
    cv.fill(vstops([(0.1, '#e88a48'), (0.3, '#f6c070'), (hz, '#fde8b8')]))
    cv.add('#fff8e0', rmask(0.62, hz, 0.3) ** 2 * 0.7)
    cv.over('#5a6a2a', below(ridge(rng, hz + 0.005, 0.012, cells=6)))
    vx, vy = 0.5, hz - 0.03
    ang = np.arctan2(YN - vy, XN - vx)
    t = np.clip((YN - hz) / (1 - hz), 0, 1)
    fur = 0.5 + 0.5 * np.sin(ang * 30)
    fade = np.clip(t * 4, 0, 1)
    base = lmix('#7a5030', '#3a200e', t)
    col = base * (1 + (fur[..., None] - 0.5) * 0.8 * fade[..., None]) * (0.9 + 0.2 * noise(rng, 30, 2))[..., None]
    cv.over(np.clip(col, 0, 1), band(hz + 0.012, 1.1))
    # green shoot
    sx, sb = 0.82, 0.86
    path_shape(cv, [(sx, sb), (sx - 0.005, sb - 0.06), (sx + 0.004, sb - 0.11)], 0.016, '#5aa83a', sh=0.2)
    cv.shape(X.leaf(sx - 0.045, sb - 0.10, 0.13, ang=200), '#6cc040', bevel=0.012, gloss=0.4, shadow=0.3)
    cv.shape(X.leaf(sx + 0.05, sb - 0.13, 0.14, ang=-25), '#7ad048', bevel=0.012, gloss=0.4, shadow=0.3)
    era_surround(cv, 'ancient')
    # the yoke against the sky, two U bows hanging from it
    for bx in (0.2, 0.44):
        cv.shape(sline([(bx - 0.06, 0.29), (bx - 0.065, 0.37), (bx, 0.43), (bx + 0.065, 0.37), (bx + 0.06, 0.29)], 0.034, 8),
                 '#4a2a12', bevel=0.013, gloss=0.35, shadow=0.45, outline=0.7, ow=0.008)
    yb = [(0.12, 0.31), (0.22, 0.27), (0.32, 0.26), (0.42, 0.27), (0.52, 0.31)]
    cv.shape(sline(yb, 0.075, 8), lmix('#a86a34', '#5a3014', vmask(0.24, 0.33)), bevel=0.03, gloss=0.4, shadow=0.5, outline=0.7, ow=0.008, grad=0)
    for bx in (0.15, 0.25, 0.39, 0.49):
        knob(cv, bx, 0.285 + 0.012 * abs(bx - 0.32) / 0.17, 0.013, '#2a160a', gloss=0.4, sh=0.1)
    # the ard: beam from the yoke down to the body, share pointing forward into the soil, handle rising behind
    path_shape(cv, [(0.32, 0.29), (0.45, 0.42), (0.6, 0.6), (0.68, 0.72)], 0.058, '#d8a058', gloss=0.45, sh=0.5)
    cv.shape(ribbon([(0.76, 0.73), (0.64, 0.765), (0.52, 0.80), (0.38, 0.85)], 0.095, 0.014), '#a86a34', bevel=0.03, gloss=0.35, shadow=0.5, outline=0.7)
    cv.shape(ribbon([(0.52, 0.805), (0.45, 0.83), (0.38, 0.85)], 0.04, 0.008), '#e0d8c8', bevel=0.01, gloss=0.8, shadow=0, outline=0.6)
    path_shape(cv, [(0.72, 0.74), (0.76, 0.56), (0.8, 0.4)], 0.05, '#c08848', gloss=0.4, sh=0.5)
    stick(cv, (0.74, 0.405), (0.87, 0.385), 0.04, '#c08848')
    cv.shape(ell(0.33, 0.295, 0.03, 0.026), '#e8d8b0', bevel=0.01, gloss=0.4, shadow=0.2, outline=0.6)
    cv.mul(lines([[(0.36, 0.33), (0.66, 0.70)]], 0.005), 0.22)
    cv.mul(blur(ell(0.4, 0.87, 0.08, 0.02), 0.01), 0.4)
    return fin(cv, 'gold')


@reg
def hz_spirit_bronze():
    cv = Canvas(6102)
    rng = cv.rng
    cv.fill(vstops([(0.0, '#0c3a78'), (0.45, '#0e3068'), (1.0, '#061a40')]))
    wv = np.sin(YN * 70 + noise(rng, 4, 3) * 7 + XN * 6)
    cv.add('#4a90d8', np.clip((wv - 0.75) * 4, 0, 1) * 0.5)
    cv.add('#a8d8ff', np.clip((wv - 0.93) * 12, 0, 1) * 0.45 * noise(rng, 8, 2))
    cv.add('#ffe8b0', rmask(0.3, 0.2, 0.5) ** 2 * 0.25)
    era_surround(cv, 'ancient')
    cx, cy = 0.5, 0.52
    a, b, dip = 0.37, 0.25, 0.13

    def ingot(dy=0.0):
        TL, TR, BR, BL = (-a, -b), (a, -b), (a, b), (-a, b)
        pts = (bez(TL, (0, -b + dip * 1.7), TR, 16) + bez(TR, (a - dip * 1.9, 0), BR, 12)[1:] +
               bez(BR, (0, b - dip * 1.7), BL, 16)[1:] + bez(BL, (-a + dip * 1.9, 0), TL, 12)[1:])
        return [(cx + (x * math.cos(0.14) - y * 0.8 * math.sin(0.14)), cy + dy + (x * math.sin(0.14) * 0.6 + y * 0.8)) for (x, y) in pts]
    top = poly(ingot())
    side = union(*[poly(ingot(0.012 * k)) for k in range(1, 6)])
    cv.shape(side, '#7a3218', bevel=0.01, gloss=0.3, shadow=0.55, outline=0.6)
    tex = lmix('#f09868', '#b04e28', np.clip((XN - 0.2) + (YN - 0.4), 0, 1)) * (0.85 + 0.3 * noise(rng, 22, 3))[..., None]
    cv.shape(top, np.clip(tex, 0, 1), bevel=0.03, gloss=0.55, shadow=0, outline=0.6)
    cv.mul(ell(0.5, 0.55, 0.12, 0.05) * top, 0.12)
    # a tin bun ingot resting on it
    tx, ty = 0.6, 0.5
    cv.shape(ell(tx, ty + 0.016, 0.12, 0.062), '#6a7078', bevel=0.012, gloss=0.3, shadow=0.45, outline=0.6)
    cv.shape(ell(tx, ty, 0.118, 0.058), lmix('#e4e8ec', '#8a9098', np.clip((XN - tx + 0.1) * 4, 0, 1)), bevel=0.04, gloss=0.7, shadow=0, outline=0.55)
    return fin(cv, 'gold')


@reg
def hz_spirit_tablet():
    cv = Canvas(6103)
    rng = cv.rng
    cv.fill(rgrad(0.36, 0.3, 0.85, '#6a4424', '#140a06'))
    cv.add('#ff9a40', rmask(0.2, 0.2, 0.6) ** 2 * 0.25)
    era_surround(cv, 'ancient')
    cx, cy, ang = 0.47, 0.5, 9

    def R(m):
        return rot(m, ang, cx, cy)
    tb = R(rrect(0.25, 0.16, 0.69, 0.84, 0.08))
    cv.shape(tb, '#7a5434', bevel=0.02, gloss=0.1, shadow=0.55, outline=0.6, sh_off=(0.02, 0.025))
    tex = lmix('#e2b47c', '#b07a48', np.clip((YN - 0.2) * 1.2 + (XN - 0.3) * 0.6, 0, 1)) * (0.9 + 0.18 * noise(rng, 26, 3))[..., None]
    cv.shape(R(rrect(0.255, 0.165, 0.685, 0.835, 0.08)), np.clip(tex, 0, 1), bevel=0.07, depth=0.8, gloss=0.18, shadow=0, outline=0.55)
    wedges_ = []
    rules = []
    for i in range(7):
        y = 0.24 + i * 0.083
        rules.append([(0.29, y + 0.036), (0.65, y + 0.036)])
        x = 0.30 + 0.02 * rng.random()
        while x < 0.62:
            kind = rng.random()
            if kind < 0.6:
                wedges_.append([(x, y - 0.018), (x + 0.03, y), (x, y + 0.018)])
                wedges_.append([(x + 0.02, y - 0.004), (x + 0.055, y - 0.004), (x + 0.055, y + 0.004), (x + 0.02, y + 0.004)])
                x += 0.07
            else:
                wedges_.append([(x - 0.012, y - 0.022), (x + 0.012, y - 0.022), (x, y + 0.004)])
                wedges_.append([(x - 0.003, y - 0.01), (x + 0.003, y - 0.01), (x + 0.003, y + 0.024), (x - 0.003, y + 0.024)])
                x += 0.04
            if rng.random() < 0.25:
                x += 0.03
    wm = R(polys(wedges_, soft=0.5))
    rm = R(lines(rules, 0.004))
    cv.mul(rm, 0.3)
    cv.add('#fff0d0', shift(rm, 0.0, 0.003) * (1 - rm) * 0.3)
    cv.mul(wm, 0.6)
    cv.add('#fff0d0', np.clip(shift(wm, 0.003, 0.004) - wm, 0, 1) * 0.5)
    # the reed stylus
    p0, p1 = (0.87, 0.3), (0.38, 0.9)
    cv.shape(line([p0, (0.44, 0.83)], 0.04), '#c8b46a', bevel=0.016, gloss=0.4, shadow=0.5, outline=0.6)
    cv.shape(ribbon([(0.45, 0.82), (0.41, 0.865), (0.38, 0.9)], 0.04, 0.012), '#e8d8a0', bevel=0.01, gloss=0.4, shadow=0.3, outline=0.6)
    for t in (0.25, 0.55, 0.82):
        x, y = p0[0] + (0.44 - p0[0]) * t, p0[1] + (0.83 - p0[1]) * t
        cv.mul(line([(x - 0.017, y - 0.014), (x + 0.017, y + 0.014)], 0.006) * line([p0, (0.44, 0.83)], 0.04), 0.5)
    return fin(cv, 'gold')


# ============================================================== CLASSICAL: marble
@reg
def hz_spirit_empire():
    cv = Canvas(6201)
    rng = cv.rng
    hz = 0.46
    cv.fill(vstops([(0.1, '#2a68c0'), (hz, '#cfe6f6')]))
    cv.over('#ffffff', np.clip((noise(rng, 5, 3) - 0.6) * 3, 0, 1) * vmask(0.4, 0.15) * 0.5)
    layer(cv, below(ridge(rng, hz - 0.02, 0.03, cells=4)), '#8aa8b8', '#9ab0a0', hz - 0.06, hz + 0.02)
    layer(cv, below(ridge(rng, hz + 0.005, 0.012, cells=7)), '#7a8a48', '#5a6a2c', hz, 1.0, tex=noise(rng, 16, 3), tk=0.3)
    fld = band(hz + 0.02, 1.1)
    cv.mul(fld * (0.5 + 0.5 * np.sin(XN * 90 + YN * 30)) * vmask(0.5, 0.95) * 0.12, 1.0)
    # stream and a little arched bridge on the right
    sp = [(1.0, 0.585), (0.86, 0.6), (0.74, 0.585), (0.62, 0.6), (0.52, 0.595)]
    cv.shape(sline(sp, 0.022, 8), '#6aaee0', bevel=0.004, gloss=0.6, shadow=0, outline=0.35)
    bx, by = 0.76, 0.587
    br = sub(union(rect(bx - 0.085, by - 0.04, bx + 0.085, by + 0.008), ell(bx, by - 0.04, 0.085, 0.018)), ell(bx, by + 0.008, 0.04, 0.035))
    cv.shape(br, '#d8d0bc', bevel=0.006, gloss=0.3, shadow=0.3, outline=0.55, ow=0.006)
    # the road
    vx, vy = 0.515, hz
    road = poly([(0.505, hz + 0.004), (0.525, hz + 0.004), (0.86, 1.0), (0.16, 1.0)])
    dd = np.clip(YN - vy, 0.004, 1)
    u = (XN - vx) / dd
    v = 1.0 / dd
    row = np.floor(v * 0.55)
    joint_h = np.clip(1 - np.abs(((v * 0.55) % 1.0) - 0.5) * 2 / 0.12, 0, 1) * 0 + np.clip(1 - np.minimum((v * 0.55) % 1.0, 1 - (v * 0.55) % 1.0) / (0.05 + 0.0 * v), 0, 1)
    joint_v = np.clip(1 - np.minimum((u * 3.2 + row * 0.5) % 1.0, 1 - (u * 3.2 + row * 0.5) % 1.0) / 0.06, 0, 1)
    stone = lmix('#b8b2a4', '#8a867c', noise(rng, 30, 2)) * (0.85 + 0.25 * vmask(hz, 1.0))[..., None]
    cv.shape(road, np.clip(stone, 0, 1), bevel=0.0, gloss=0, shadow=0.0, outline=0.4, grad=0)
    cv.mul(road * np.maximum(joint_h, joint_v) * vmask(hz + 0.02, hz + 0.12), 0.45)
    kerb = union(line([(0.508, hz + 0.004), (0.17, 1.0)], 0.018), line([(0.522, hz + 0.004), (0.85, 1.0)], 0.018))
    cv.shape(kerb * vmask(hz, hz + 0.05), '#d8d2c4', bevel=0.004, gloss=0.3, shadow=0.2, outline=0.4)
    era_surround(cv, 'classical')
    # the milestone
    mx, mt, mb, mw = 0.25, 0.46, 0.84, 0.05
    cv.mul(blur(poly([(mx - 0.04, mb), (mx + 0.05, mb), (mx + 0.22, mb - 0.05), (mx + 0.14, mb - 0.07)]), 0.01), 0.35)
    cv.shape(rect(mx - mw - 0.018, mb - 0.045, mx + mw + 0.018, mb + 0.01), '#cfc6b2', bevel=0.008, gloss=0.3, shadow=0.4, outline=0.6)
    col = hstops([(mx - mw, '#fbf6ea'), (mx - 0.01, '#e8e0cc'), (mx + mw, '#9a907c')])
    cv.shape(union(rect(mx - mw, mt, mx + mw, mb - 0.04), ell(mx, mt, mw, 0.018)), col, bevel=0.006, gloss=0.3, shadow=0.45, outline=0.6, grad=0)
    cv.shape(ell(mx, mt, mw, 0.018), '#f6f0e2', bevel=0.004, gloss=0.4, shadow=0, outline=0.5)
    cv.mul(rect(mx - mw, mt + 0.05, mx + mw, mt + 0.058), 0.25)
    return fin(cv, 'gold')


@reg
def hz_spirit_philosophy():
    cv = Canvas(6202)
    rng = cv.rng
    cv.fill(vstops([(0.0, '#050a22'), (0.6, '#14225a'), (1.0, '#0a1234')]))
    starfield(cv, 50, 0.1, 0.6)
    lx, ly = 0.4, 0.66
    cv.add('#ff9a40', rmask(lx, ly, 0.6) ** 2 * 0.45)
    era_surround(cv, 'classical')
    # the scroll: sheet lying across, a roll at the right end
    ang = -8
    cx, cy = 0.5, 0.42

    def R(m):
        return rot(m, ang, cx, cy)
    sheet = R(poly([(0.15, 0.30), (0.70, 0.30), (0.70, 0.55), (0.15, 0.55)]))
    tex = lmix('#f6e8c0', '#c8a868', np.clip((XN - 0.15) * 1.3, 0, 1) * 0.6 + rmask(lx, ly, 0.5) * -0.3) * (0.92 + 0.12 * noise(rng, 30, 2))[..., None]
    cv.shape(sheet, np.clip(tex, 0, 1), bevel=0.01, gloss=0.1, shadow=0.5, outline=0.6)
    curl = R(ell(0.15, 0.425, 0.024, 0.125))
    cv.shape(curl, '#d8c08a', bevel=0.012, gloss=0.3, shadow=0.2, outline=0.55)
    ls = []
    for col_x in ((0.2, 0.41), (0.46, 0.66)):
        for i in range(6):
            y = 0.34 + i * 0.033
            ls.append(scribble(rng, col_x[0], y, col_x[1] - (0.05 if i == 5 else 0.0), 0.004))
    cv.mul(R(lines(ls, 0.006)) * sheet, 0.55)
    roll = R(rrect(0.67, 0.27, 0.77, 0.58, 0.03))
    cv.shape(roll, hstops([(0.67, '#f2dfae'), (0.71, '#fff4d4'), (0.77, '#a88a52')]), bevel=0.014, gloss=0.3, shadow=0.45, outline=0.6, grad=0)
    cv.shape(R(ell(0.72, 0.27, 0.05, 0.016)), '#c8a868', bevel=0.006, gloss=0.2, shadow=0, outline=0.5)
    cv.mul(R(ring(0.72, 0.27, 0.025, 0.008, 0.006)), 0.4)
    # the lamp
    fx, fy = lamp(cv, lx - 0.07, ly + 0.12, s=0.27, body='#b8643a', flame_s=0.13, glow=0.7, light=0.0)
    cv.add('#ffcf80', rmask(fx, fy, 0.35) ** 2 * 0.35)
    cv.add('#ffb050', R(sheet) * rmask(fx, fy, 0.5) ** 2 * 0.25)
    return fin(cv, 'gold')


@reg
def hz_spirit_agora():
    cv = Canvas(6203)
    rng = cv.rng
    cv.fill(vstops([(0.1, '#2a74d0'), (0.3, '#8cc4f0')]))
    # stoa: red-tiled roof edge, entablature, columns before a Pompeian red back wall, white step, paving
    cv.over(vstops([(0.33, '#5a1a10'), (0.5, '#8a2a1a'), (0.76, '#b0402a')]), rect(-0.1, 0.3, 1.1, 0.77))
    cv.shape(rect(-0.1, 0.235, 1.1, 0.27), '#b85a32', bevel=0.006, gloss=0.3, shadow=0.3, outline=0.5)
    cv.mul(lines([[(x, 0.237), (x, 0.268)] for x in np.arange(-0.1, 1.1, 0.03)], 0.006) * rect(-0.1, 0.235, 1.1, 0.27), 0.35)
    cv.shape(rect(-0.1, 0.27, 1.1, 0.33), '#f2ece0', bevel=0.008, gloss=0.3, shadow=0.4, outline=0.5)
    cv.over('#c8bea8', rect(-0.1, 0.30, 1.1, 0.306))
    cv.mul(lines([[(x, 0.272), (x, 0.298)] for x in np.arange(0.0, 1.0, 0.045)], 0.008) * rect(-0.1, 0.27, 1.1, 0.30), 0.18)
    for x in (0.2, 0.4, 0.6, 0.8):
        w = 0.036
        col = hstops([(x - w, '#fffaf0'), (x - 0.01, '#f0e8d8'), (x + w, '#a89c88')])
        cv.shape(rect(x - w, 0.345, x + w, 0.76), col, bevel=0.004, gloss=0.2, shadow=0.4, outline=0.55, grad=0)
        cv.mul(lines([[(x + k * 0.016, 0.35), (x + k * 0.016, 0.755)] for k in (-1.5, -0.5, 0.5, 1.5)], 0.004) * rect(x - w, 0.345, x + w, 0.76), 0.18)
        cv.shape(rect(x - w - 0.014, 0.33, x + w + 0.014, 0.35), '#f6f0e4', bevel=0.004, gloss=0.3, shadow=0.2, outline=0.5)
    cv.shape(rect(-0.1, 0.755, 1.1, 0.79), '#f4eee2', bevel=0.006, gloss=0.3, shadow=0.3, outline=0.5)
    cv.over(vgrad('#e2d4b4', '#b8a684', 0.79, 0.9), band(0.79, 1.1))
    cv.mul(lines([[(x, 0.79), (0.5 + (x - 0.5) * 1.6, 0.92)] for x in np.arange(-0.2, 1.2, 0.08)], 0.003), 0.2)
    era_surround(cv, 'classical')
    # market stall: striped awning on poles, a table with wares
    stick(cv, (0.17, 0.5), (0.17, 0.79), 0.014, '#6a4424', sh=0.2)
    stick(cv, (0.49, 0.5), (0.49, 0.79), 0.014, '#6a4424', sh=0.2)
    aw = poly([(0.11, 0.53), (0.15, 0.44), (0.51, 0.44), (0.55, 0.53)] + [(0.55 - 0.044 * k - 0.022, 0.53 + 0.022 * (k % 2 == 0)) for k in range(10)])
    stripes_ = np.clip(np.sin((XN - 0.11) * 2 * math.pi / 0.088) * 4, 0, 1)
    cv.shape(aw, lmix('#f6efe2', '#d02a24', stripes_), bevel=0.006, gloss=0.25, shadow=0.45, outline=0.6)
    cv.shape(rect(0.13, 0.66, 0.53, 0.70), '#9a6a3a', bevel=0.006, gloss=0.3, shadow=0.35, outline=0.55)
    cv.shape(rect(0.15, 0.70, 0.51, 0.79), '#7a5030', bevel=0.004, gloss=0.2, shadow=0.2, outline=0.5)
    for (x, c, r) in ((0.2, '#e8a030', 0.022), (0.25, '#c83a2a', 0.022), (0.36, '#7a3a7a', 0.024), (0.42, '#e8c040', 0.022)):
        knob(cv, x, 0.645, r, c, gloss=0.6, sh=0.2)
    cv.shape(union(ell(0.47, 0.62, 0.026, 0.036), rect(0.462, 0.57, 0.478, 0.6)), '#c86a3a', bevel=0.01, gloss=0.3, shadow=0.2, outline=0.5)
    # two citizens in conversation
    n1, h1 = stand(0.64, 0.88, 0.36, lean=0.1)
    figure(cv, n1, h1, 0.36, arms=([(0.66, 0.68), (0.69, 0.75)], [(0.7, 0.64), (0.75, 0.6)]), legs=([(0.63, 0.88)], [(0.665, 0.88)]),
           cloth='#f4efe4', skin='#c08a5a', robe=[(0.6, 0.7), (0.69, 0.7), (0.71, 0.875), (0.585, 0.875)], cloak=[(0.6, 0.6), (0.64, 0.58), (0.62, 0.86), (0.585, 0.87)],
           cloakc='#2a5aa8', hair='short', hairc='#3a2a1a', d=1, sh=0.3)
    n2, h2 = stand(0.82, 0.88, 0.34, lean=-0.05)
    figure(cv, n2, h2, 0.34, arms=([(0.8, 0.68), (0.79, 0.75)], [(0.79, 0.66), (0.765, 0.68)]), legs=([(0.81, 0.88)], [(0.835, 0.88)]),
           cloth='#d8a040', skin='#a8744a', robe=[(0.78, 0.71), (0.86, 0.71), (0.87, 0.875), (0.77, 0.875)], hair='short', hairc='#d8d0c4',
           beard='full', beardc='#e0d8cc', d=-1, sh=0.3)
    return fin(cv, 'gold')


# ============================================================== MEDIEVAL: stained glass and lead
@reg
def hz_spirit_faith():
    cv = Canvas(6301)
    rng = cv.rng
    # dark ashlar wall
    cv.fill(vgrad('#2e2a26', '#16130f', 0, 1))
    jh = np.clip(1 - np.minimum((YN * 14) % 1, 1 - (YN * 14) % 1) / 0.08, 0, 1)
    jv = np.clip(1 - np.minimum((XN * 7 + np.floor(YN * 14) * 0.5) % 1, 1 - (XN * 7 + np.floor(YN * 14) * 0.5) % 1) / 0.04, 0, 1)
    cv.mul(np.maximum(jh, jv), 0.45)
    cx, cy, R = 0.5, 0.53, 0.325
    r, th = polar(cx, cy)
    disc = ell(cx, cy, R)
    cv.glow(disc, '#5a6aff', 0.06, 0.55)
    cv.glow(disc, '#ffb040', 0.03, 0.25)
    cv.shape(ell(cx, cy, R + 0.022), '#7a7266', bevel=0.012, gloss=0.3, shadow=0.5, outline=0.6)
    # glass: gold heart, 12 blue / ruby petals, 24 outer cells
    a12 = ((th + math.pi) / (2 * math.pi) * 12)
    a24 = ((th + math.pi) / (2 * math.pi) * 24 + 0.5)
    k12 = np.floor(a12).astype(int) % 12
    k24 = np.floor(a24).astype(int) % 24
    p24 = np.array([C('#f0b020'), C('#d8243a')])[k24 % 2]
    col = np.where((r < 0.085)[..., None], C('#f8c838'), np.where((r < 0.215)[..., None], C('#2a50e0'), p24))
    col = col * (0.75 + 0.5 * noise(rng, 22, 2))[..., None] * (1.15 - 0.5 * np.clip(r / R, 0, 1))[..., None]
    cv.over(np.clip(col, 0, 1), disc)
    cv.add('#ffffff', disc * np.clip(1 - r / 0.12, 0, 1) ** 2 * 0.6)
    # stone tracery: rings, petal-shaped lights in the middle ring, spokes in the outer ring
    c12 = np.abs(a12 % 1 - 0.5) * r * 2 * math.pi / 12
    pw = 0.006 + 0.03 * np.clip(np.sin(np.clip((r - 0.09) / 0.125, 0, 1) * math.pi), 0, 1) ** 0.8
    f24 = np.minimum(a24 % 1, 1 - a24 % 1) * r * 2 * math.pi / 24
    tr = np.maximum.reduce([np.clip(1 - np.abs(r - 0.088) / 0.011, 0, 1), np.clip(1 - np.abs(r - 0.218) / 0.012, 0, 1),
                            np.clip((c12 - pw) / 0.006 + 0.5, 0, 1) * (r > 0.08) * (r < 0.22), np.clip(1 - f24 / 0.008, 0, 1) * (r > 0.215)])
    # little roundels at the petal tips
    rds = Z()
    for k in range(12):
        t = (k + 0.5) / 12 * 2 * math.pi - math.pi
        rds = union(rds, ring(cx + 0.175 * math.cos(t), cy + 0.175 * math.sin(t), 0.026, 0.026, 0.008))
    tr = np.maximum(tr, rds) * disc
    cv.shape(np.clip(tr, 0, 1), '#8a8274', bevel=0.004, gloss=0.3, shadow=0.2, outline=0.4, ow=0.004)
    era_surround(cv, 'medieval')
    # light pouring from the window
    cv.add('#d8d0ff', disc * 0.0 + np.clip(1 - r / 0.45, 0, 1) ** 2 * 0.15)
    return fin(cv, 'gold')


@reg
def hz_spirit_chivalry():
    cv = Canvas(6302)
    rng = cv.rng
    cv.fill(rgrad(0.5, 0.5, 0.7, '#2e7046', '#0e2a18'))
    dia = np.minimum(np.abs(((XN + YN) * 9) % 1 - 0.5), np.abs(((XN - YN) * 9) % 1 - 0.5))
    cv.add('#f0c860', np.clip(1 - dia / 0.04, 0, 1) * 0.16)
    era_surround(cv, 'medieval')
    # the lance with a swallow-tailed pennant
    stick(cv, (0.17, 0.9), (0.47, 0.16), 0.036, '#e8dcbc', gloss=0.4, sh=0.5)
    cv.shape(poly([(0.462, 0.17), (0.5, 0.075), (0.49, 0.18)]), '#d8e0e8', bevel=0.006, gloss=0.8, shadow=0.3, outline=0.6)
    pn_top = [(0.455, 0.2), (0.56, 0.21), (0.66, 0.24), (0.76, 0.24)]
    pts = [(0.45, 0.2), (0.57, 0.205), (0.66, 0.235), (0.77, 0.23), (0.69, 0.27), (0.76, 0.31), (0.64, 0.30), (0.55, 0.30), (0.43, 0.29)]
    pen = poly(cr(pts, 5, True))
    split = np.clip((YN - (0.245 + (XN - 0.45) * 0.08)) * 200, 0, 1)
    cv.shape(pen, lmix('#2a50c8', '#f0c030', split), bevel=0.012, gloss=0.35, shadow=0.45, outline=0.6)
    # the great helm (profile, looking left) with a red plume streaming back
    hx = 0.58
    helm = spoly([(0.4, 0.45), (0.44, 0.39), (0.58, 0.37), (0.73, 0.4), (0.76, 0.48), (0.77, 0.66), (0.75, 0.84), (0.42, 0.85),
                  (0.39, 0.73), (0.37, 0.62), (0.385, 0.53)], 5)
    plume = [[(0.6, 0.38), (0.66, 0.27), (0.76, 0.2), (0.86, 0.2)], [(0.62, 0.38), (0.71, 0.3), (0.82, 0.28), (0.88, 0.32)],
             [(0.58, 0.38), (0.6, 0.27), (0.68, 0.17), (0.78, 0.13)]]
    for k, p in enumerate(plume):
        cv.shape(sline(p, 0.07 - 0.012 * k, 8), ['#c81e1e', '#a81414', '#e83a2a'][k], bevel=0.02, gloss=0.4, shadow=0.4, outline=0.6)
    steel = lmix('#f4f8fc', '#5a6470', np.clip((XN - 0.38) * 2.2 + (YN - 0.4) * 0.6, 0, 1))
    cv.shape(helm, steel, bevel=0.04, gloss=0.8, shadow=0.55, outline=0.7, grad=0)
    cv.add('#ffffff', ellp(0.47, 0.5, 0.025, 0.14, 0) * 0.35)
    # eye slits, brow band, breaths, rivets
    cv.shape(rect(0.37, 0.475, 0.62, 0.505), '#c8a040', bevel=0.004, gloss=0.6, shadow=0, outline=0.4)
    cv.over('#080a0e', poly([(0.375, 0.512), (0.6, 0.512), (0.6, 0.538), (0.38, 0.54)]))
    cv.over('#c8a040', rect(0.47, 0.5, 0.5, 0.84) * helm)
    hb = ells([(0.42 + 0.03 * i, 0.64 + 0.04 * j, 0.007, 0.007) for i in range(2) for j in range(3)])
    cv.over('#080a0e', hb)
    for x in (0.53, 0.6, 0.67, 0.74):
        knob(cv, x, 0.45, 0.009, '#e8eef4', gloss=0.9, sh=0.1)
    return fin(cv, 'gold')


@reg
def hz_spirit_guilds():
    cv = Canvas(6303)
    rng = cv.rng
    # half-timbered shop front
    cv.fill(lmix('#f0e4c8', '#c8b490', noise(rng, 10, 3) * 0.6 + vmask(0.2, 1.0) * 0.4))
    beam = '#4a2e1c'
    bm = union(rect(-0.1, 0.42, 1.1, 0.47), rect(0.13, -0.1, 0.19, 1.1), rect(0.82, -0.1, 0.88, 1.1), rect(-0.1, 0.12, 1.1, 0.16),
               line([(0.19, 0.47), (0.36, 0.86)], 0.045), line([(0.82, 0.16), (0.62, 0.42)], 0.045))
    cv.shape(bm, beam, bevel=0.008, gloss=0.2, shadow=0.35, outline=0.5)
    cv.mul(rect(-0.1, 0.42, 1.1, 0.48) * 0, 0)
    # a leaded window with red shutters (lower right)
    wx0, wy0, wx1, wy1 = 0.56, 0.58, 0.78, 0.8
    cv.shape(rect(wx0 - 0.07, wy0, wx0, wy1), '#b03a28', bevel=0.006, gloss=0.3, shadow=0.35, outline=0.55)
    cv.shape(rect(wx1, wy0, wx1 + 0.04, wy1), '#b03a28', bevel=0.006, gloss=0.3, shadow=0.35, outline=0.55)
    cv.shape(rect(wx0, wy0, wx1, wy1), vgrad('#3a5a6a', '#ffd890', wy0, wy1), bevel=0.006, depth=-1, gloss=0.2, shadow=0.2, outline=0.6)
    dia = np.minimum(np.abs(((XN + YN) * 22) % 1 - 0.5), np.abs(((XN - YN) * 22) % 1 - 0.5))
    cv.mul(rect(wx0, wy0, wx1, wy1) * np.clip(1 - dia / 0.09, 0, 1), 0.5)
    cv.shape(rect(wx0 - 0.01, wy1, wx1 + 0.01, wy1 + 0.025), beam, bevel=0.004, shadow=0.2, outline=0.5)
    era_surround(cv, 'medieval')
    # wrought-iron bracket from the left wall
    iron = '#26262a'
    cv.shape(union(rect(0.13, 0.26, 0.78, 0.29), line([(0.16, 0.42), (0.42, 0.28)], 0.022), rect(0.13, 0.22, 0.17, 0.46)), iron, bevel=0.006, gloss=0.5, shadow=0.45, outline=0.5)
    sc = [(0.28 + 0.06 * (1 - t / 9.0) * math.cos(t), 0.32 + 0.035 * (1 - t / 9.0) * math.sin(t)) for t in np.linspace(0, 8.5, 40)]
    cv.shape(line(sc, 0.012), iron, bevel=0.004, gloss=0.5, shadow=0.3, outline=0.45)
    cv.shape(line([(0.78, 0.275), (0.8, 0.24), (0.83, 0.25), (0.82, 0.28)], 0.014), iron, bevel=0.004, gloss=0.5, shadow=0.3, outline=0.45)
    ch = lines([[(0.31, 0.29), (0.31, 0.39)], [(0.67, 0.29), (0.67, 0.39)]], 0.009)
    cv.shape(ch, '#4a4a50', bevel=0.003, gloss=0.6, shadow=0.3, outline=0.5)
    # the sign: a key and a hammer crossed, cut from wood and painted
    cx, cy = 0.49, 0.63
    key = union(ring(0.31, 0.45, 0.07, 0.07, 0.04), line([(0.355, 0.5), (0.68, 0.83)], 0.05),
                poly([(0.6, 0.79), (0.66, 0.73), (0.7, 0.77), (0.66, 0.8), (0.7, 0.84), (0.66, 0.87)]))
    hammer_h = line([(0.3, 0.84), (0.63, 0.47)], 0.05)
    head = rot(rrect(0.58, 0.385, 0.76, 0.475, 0.012), 42, 0.67, 0.43)
    cv.shape(key, '#e0a43a', bevel=0.016, gloss=0.55, shadow=0.55, outline=0.7, sh_off=(0.016, 0.022))
    cv.shape(hammer_h, '#c88a48', bevel=0.016, gloss=0.4, shadow=0.5, outline=0.7)
    cv.shape(head, '#c8322a', bevel=0.02, gloss=0.5, shadow=0.45, outline=0.7)
    return fin(cv, 'gold')


# ============================================================== RENAISSANCE: engraved copperplate
@reg
def hz_spirit_discovery():
    cv = Canvas(6401)
    rng = cv.rng
    cv.fill(rgrad(0.5, 0.42, 0.6, '#3a9ac8', '#0c3a62'))
    cx, cy = 0.5, 0.41
    rhumb = lines([[(cx, cy), (cx + 0.6 * math.cos(t), cy + 0.6 * math.sin(t))] for t in np.linspace(0, 2 * math.pi, 16, endpoint=False)], 0.003)
    cv.add('#f0d890', rhumb * 0.25)
    cv.add('#c8e0ff', ring(cx, cy, 0.2, 0.2, 0.006) * 0.5)
    # the compass rose
    def point(t, rl, wi, col_l, col_d):
        tip = (cx + rl * math.cos(t), cy + rl * math.sin(t))
        a1 = (cx + wi * math.cos(t - math.pi / 4), cy + wi * math.sin(t - math.pi / 4))
        a2 = (cx + wi * math.cos(t + math.pi / 4), cy + wi * math.sin(t + math.pi / 4))
        cv.shape(poly([(cx, cy), a1, tip]), col_l, bevel=0.006, gloss=0.4, shadow=0.35, outline=0.6, ow=0.006)
        cv.shape(poly([(cx, cy), tip, a2]), col_d, bevel=0.006, gloss=0.3, shadow=0, outline=0.6, ow=0.006)
    for k in range(4):
        t = math.pi / 4 + k * math.pi / 2
        point(t, 0.17, 0.05, '#e8eef4', '#9aa8b8')
    for k in range(4):
        t = -math.pi / 2 + k * math.pi / 2
        if k == 0:
            point(t, 0.31, 0.075, '#ffe070', '#c88a18')
        else:
            point(t, 0.27, 0.07, '#ffffff', '#b8c4d0')
    knob(cv, cx, cy, 0.026, '#f0c040', gloss=0.8, sh=0.2)
    # a blue wave and a caravel riding it
    wave = np.clip((YN - (0.78 + 0.025 * np.sin(XN * 14 + 0.5) + 0.01 * np.sin(XN * 31))) * U / 1.2 + 0.5, 0, 1).astype(np.float32)
    cv.shape(wave, vgrad('#3a9ae0', '#0c3a80', 0.74, 0.92), bevel=0.012, gloss=0.4, shadow=0.3, outline=0.5)
    sx, sb = 0.52, 0.79
    hull = poly([(sx - 0.17, sb - 0.075), (sx - 0.13, sb - 0.06), (sx + 0.12, sb - 0.05), (sx + 0.18, sb - 0.075), (sx + 0.12, sb + 0.005), (sx - 0.12, sb + 0.005)])
    cv.shape(hull, '#6a3a1c', bevel=0.012, gloss=0.4, shadow=0.4, outline=0.65)
    cv.over('#f0c040', line([(sx - 0.15, sb - 0.052), (sx + 0.15, sb - 0.045)], 0.006) * hull)
    for (mx, h) in ((sx - 0.08, 0.22), (sx + 0.03, 0.27), (sx + 0.11, 0.18)):
        stick(cv, (mx, sb - 0.05), (mx, sb - 0.05 - h), 0.012, '#4a2a14', sh=0.2)
        sail = poly([(mx + 0.006, sb - 0.05 - h), (mx - 0.07, sb - 0.075), (mx + 0.008, sb - 0.075)])
        sail = union(sail, poly([(mx + 0.006, sb - 0.05 - h), (mx + 0.075 * (h / 0.27), sb - 0.07 - h * 0.25), (mx + 0.008, sb - 0.075)]))
        cv.shape(sail, lmix('#ffffff', '#d8d0c0', hmask(mx - 0.07, mx + 0.07)), bevel=0.012, gloss=0.3, shadow=0.35, outline=0.6)
        stick(cv, (mx + 0.01, sb - 0.05 - h), (mx - 0.075, sb - 0.075), 0.007, '#4a2a14', sh=0, ol=0.4)
    cv.add('#ffffff', np.clip(wave - shift(wave, 0, 0.008), 0, 1) * 0.6)
    era_surround(cv, 'renaissance')
    return fin(cv, 'gold')


@reg
def hz_spirit_humanism():
    cv = Canvas(6402)
    rng = cv.rng
    cv.fill(rgrad(0.5, 0.45, 0.62, '#f0c060', '#9a5a14'))
    cv.mul(blur(np.clip(noise(rng, 14, 3) - 0.5, 0, 1), 0.002), 0.3)
    era_surround(cv, 'renaissance')
    cx, cy, R = 0.5, 0.5, 0.29
    # laurel wreath: two branches rising from the bow
    stems = []
    leaves = [[], []]
    for side in (-1, 1):
        pts = []
        for i in range(15):
            t = math.radians(90 + side * (14 + i * 9.5))
            pts.append((cx + R * math.cos(t), cy + R * math.sin(t)))
        stems.append(pts)
        for i in range(1, 15):
            (x0, y0), (x1, y1) = pts[i - 1], pts[i]
            ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
            for k, off in enumerate((-38, 38)):
                L = 0.058 - 0.0015 * i
                a = math.radians(ang + off * (1 if side > 0 else -1) * -1)
                lx, ly = x1 + math.cos(a) * L * 0.6, y1 + math.sin(a) * L * 0.6
                leaves[k].append(ellp(lx, ly, L * 0.62, L * 0.24, math.degrees(a)))
    cv.shape(lines(stems, 0.014), '#4a6a24', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.5)
    cv.shape(union(*leaves[0]), '#2e6a2a', bevel=0.012, gloss=0.5, shadow=0.4, outline=0.65, ow=0.006)
    cv.shape(union(*leaves[1]), '#5a9a3a', bevel=0.012, gloss=0.5, shadow=0.3, outline=0.65, ow=0.006)
    # red ribbon bow and tails
    by = cy + R + 0.005
    cv.shape(union(poly([(cx - 0.02, by - 0.01), (cx - 0.11, by + 0.1), (cx - 0.08, by + 0.09), (cx - 0.07, by + 0.12)]),
                   poly([(cx + 0.02, by - 0.01), (cx + 0.11, by + 0.1), (cx + 0.08, by + 0.09), (cx + 0.07, by + 0.12)])),
             '#b81c22', bevel=0.01, gloss=0.4, shadow=0.4, outline=0.65)
    cv.shape(union(ellp(cx - 0.05, by - 0.012, 0.05, 0.027, -12), ellp(cx + 0.05, by - 0.012, 0.05, 0.027, 12)), '#d8282c', bevel=0.012, gloss=0.5, shadow=0.35, outline=0.65)
    knob(cv, cx, by - 0.01, 0.02, '#e83a34', gloss=0.6, sh=0.2)
    # the open book, blank pages
    open_book(cv, 0.5, 0.39, 0.6, 0.2, dip=0.035, bulge=0.035, slant=0.02, page='#fbf2dc', cover='#6a2a1a', block=0.022, pad=0.014, sh=0.5)
    return fin(cv, 'gold')


@reg
def hz_spirit_reason():
    cv = Canvas(6403)
    rng = cv.rng
    cv.fill(vstops([(0.0, '#040620'), (0.7, '#141c4c'), (1.0, '#0a0f2c')]))
    starfield(cv, 60)
    sx, sy = 0.6, 0.36
    om = Z()
    pl = []
    for k, (rx, ry, ph) in enumerate(((0.1, 0.045, 0.6), (0.18, 0.08, 2.4), (0.27, 0.12, 4.1))):
        ox = sx + rx * 0.25
        om = union(om, rot(ring(ox, sy, rx, ry, 0.006), 18, sx, sy))
        px, py = rp((ox + rx * math.cos(ph), sy + ry * math.sin(ph)), (sx, sy), -18)
        pl.append((px, py, 0.016 + 0.005 * k))
    cv.glow(om, '#ffc040', 0.008, 0.6)
    cv.over('#ffd870', om)
    blaze(cv, sx, sy, 0.05, spikes=8)
    for (px, py, r) in pl:
        knob(cv, px, py, r, ['#c8d8ff', '#e89a5a', '#8ac0e0'][pl.index((px, py, r))], gloss=0.7, sh=0.0)
    era_surround(cv, 'renaissance')
    # the brass refractor on a tripod, aimed at the Sun
    mx, my = 0.36, 0.66
    legs = [(0.22, 0.88), (0.36, 0.9), (0.5, 0.88)]
    for p in legs:
        stick(cv, (mx, my), p, 0.018, '#7a4a24', sh=0.35)
    cv.shape(ribbon([(0.18, 0.79), (0.36, 0.64), (0.55, 0.49)], 0.045, 0.075), lmix('#ffe090', '#a86a20', np.clip((YN - XN * 0.8) * 3 + 0.4, 0, 1)),
             bevel=0.02, gloss=0.8, shadow=0.5, outline=0.65)
    rings_ = lines([[(x - 0.03, y - 0.035), (x + 0.03, y + 0.035)] for (x, y) in ((0.27, 0.715), (0.45, 0.565), (0.53, 0.5))], 0.012)
    cv.shape(rings_ * ribbon([(0.18, 0.79), (0.36, 0.64), (0.55, 0.49)], 0.05, 0.08), '#7a4a18', bevel=0.003, gloss=0.4, shadow=0, outline=0.3)
    cv.shape(ellp(0.552, 0.488, 0.024, 0.042, 40), '#2a3a6a', bevel=0.008, gloss=0.9, shadow=0, outline=0.6)
    stick(cv, (0.16, 0.81), (0.2, 0.775), 0.03, '#5a3a18')
    knob(cv, mx, my, 0.022, '#d8a040', gloss=0.8)
    return fin(cv, 'gold')


# ============================================================== INDUSTRIAL: iron and brass
@reg
def hz_spirit_steam():
    cv = Canvas(6501)
    rng = cv.rng
    cv.fill(vstops([(0.0, '#3c3a40'), (0.5, '#7a5a50'), (0.9, '#e88a40')]))
    cv.add('#ffb060', rmask(0.3, 0.95, 0.6) ** 2 * 0.5)
    for (x, w, h) in ((0.14, 0.04, 0.3), (0.24, 0.03, 0.22), (0.62, 0.035, 0.26), (0.7, 0.03, 0.18)):
        cv.over('#2a1e1c', rect(x - w / 2, 0.9 - h, x + w / 2, 1.0))
    cv.over('#2a1e1c', band(0.84, 1.1))
    # steam plume behind, rising to the upper right
    es = [(0.78 + 0.02 * i + 0.04 * rng.random(), 0.66 - 0.09 * i, 0.07 + 0.016 * i, 0.06 + 0.013 * i) for i in range(6)]
    es += [(0.62 + 0.05 * i, 0.32 - 0.05 * i, 0.06 + 0.01 * i, 0.05 + 0.01 * i) for i in range(4)]
    pm = blur(ells(es), 0.006)
    cv.shape(np.clip(pm * 1.3, 0, 1), lmix('#ffffff', '#a8a4a8', np.clip((YN - 0.2) * 1.5 + (XN - 0.6), 0, 1)), bevel=0.04, depth=0.6, gloss=0.2, shadow=0.3, outline=0.2)
    era_surround(cv, 'industrial')
    # cylinder, piston rod, crosshead and connecting rod
    cv.shape(rrect(0.72, 0.6, 0.86, 0.86, 0.012), lmix('#4a4e56', '#16181c', hmask(0.72, 0.86)), bevel=0.014, gloss=0.6, shadow=0.5, outline=0.65)
    cv.shape(rect(0.705, 0.585, 0.875, 0.61), '#d8b050', bevel=0.006, gloss=0.8, shadow=0.2, outline=0.55)
    stick(cv, (0.79, 0.6), (0.79, 0.3), 0.022, '#c8ccd2', gloss=0.9)
    cv.shape(rrect(0.75, 0.27, 0.83, 0.33, 0.01), '#d8b050', bevel=0.01, gloss=0.8, shadow=0.35, outline=0.6)
    # the flywheel
    fx, fy, R = 0.4, 0.55, 0.3
    cv.mul(blur(shift(ell(fx, fy, R), 0.02, 0.03), 0.015), 0.5)
    spokes = lines([[(fx, fy), (fx + R * 0.88 * math.cos(t), fy + R * 0.88 * math.sin(t))] for t in np.linspace(0.3, 0.3 + 2 * math.pi, 6, endpoint=False)], 0.036)
    iron = lmix('#8a8e96', '#101214', np.clip((XN - fx) * 1.4 + (YN - fy) * 1.4 + 0.5, 0, 1))
    cv.shape(spokes, iron, bevel=0.012, gloss=0.6, shadow=0.4, outline=0.65)
    cv.shape(ring(fx, fy, R - 0.032, R - 0.032, 0.064), iron, bevel=0.022, gloss=0.8, shadow=0.45, outline=0.7)
    cv.add('#ffb070', np.clip(ring(fx, fy, R - 0.004, R - 0.004, 0.01) * hmask(fx - 0.1, fx + 0.3) * vmask(fy - 0.1, fy + 0.3), 0, 1) * 0.5)
    cv.shape(ell(fx, fy, 0.07), iron, bevel=0.03, gloss=0.8, shadow=0.3, outline=0.7)
    knob(cv, fx, fy, 0.034, '#e0b850', gloss=0.9)
    # crank pin and connecting rod to the crosshead
    cx_, cy_ = fx + 0.13, fy - 0.08
    stick(cv, (cx_, cy_), (0.79, 0.3), 0.032, '#2a2c30', gloss=0.7, sh=0.5)
    knob(cv, cx_, cy_, 0.026, '#e0b850', gloss=0.9)
    knob(cv, 0.79, 0.3, 0.02, '#e0b850', gloss=0.9)
    return fin(cv, 'gold')


@reg
def hz_spirit_reform():
    cv = Canvas(6502)
    rng = cv.rng
    cv.fill(vstops([(0.0, '#a8c8dc'), (0.3, '#e8eef0')]))
    # brick embankment with a new arched outlet
    wall = rect(-0.1, 0.3, 1.1, 0.72)
    rowf = YN / 0.034
    off = np.floor(rowf) % 2 * 0.5
    jh = np.clip(1 - np.minimum(rowf % 1, 1 - rowf % 1) / 0.12, 0, 1)
    jv = np.clip(1 - np.minimum((XN / 0.075 + off) % 1, 1 - (XN / 0.075 + off) % 1) / 0.06, 0, 1)
    bc = lmix('#b8503a', '#8a3424', noise(rng, 40, 2)) * (0.9 + 0.15 * noise(rng, 6, 2))[..., None]
    cv.over(np.clip(bc, 0, 1), wall)
    cv.over('#d8ccb8', wall * np.maximum(jh, jv) * 0.8)
    cv.shape(rect(-0.1, 0.285, 1.1, 0.31), '#c8beb0', bevel=0.006, gloss=0.3, shadow=0.4, outline=0.5)
    ox, oy, orr = 0.67, 0.56, 0.1
    vm = sub(union(ell(ox, oy, orr + 0.045), rect(ox - orr - 0.045, oy, ox + orr + 0.045, 0.72)), union(ell(ox, oy, orr), rect(ox - orr, oy, ox + orr, 0.75)))
    vm = vm * band(0, oy + 0.002)
    cv.shape(vm, '#c0583e', bevel=0.008, gloss=0.3, shadow=0.3, outline=0.55)
    cv.mul(vm * lines([[(ox, oy), (ox + 0.2 * math.cos(t), oy + 0.2 * math.sin(t))] for t in np.linspace(math.pi, 2 * math.pi, 9)], 0.006), 0.4)
    cv.over(vgrad('#0e0806', '#2a1810', oy - orr, 0.72), union(ell(ox, oy, orr), rect(ox - orr, oy, ox + orr, 0.72)))
    # clean water pouring into a channel
    cv.over(vgrad('#5ab8f0', '#1a6aa8', 0.72, 0.9), rect(0.44, 0.72, 1.1, 0.9))
    cv.shape(rect(-0.1, 0.72, 0.44, 0.9), lmix('#8a8a8a', '#5a5a5a', noise(rng, 30, 2)), bevel=0.004, gloss=0.2, shadow=0, outline=0.4)
    stream = poly([(ox - 0.07, 0.68), (ox + 0.07, 0.68), (ox + 0.09, 0.77), (ox - 0.09, 0.77)])
    cv.over('#6ac8ff', stream * 0.85)
    cv.add('#ffffff', stream * np.clip(np.sin(XN * 120) - 0.3, 0, 1) * 0.6)
    cv.add('#ffffff', ell(ox, 0.77, 0.13, 0.025, soft=2) * 0.7)
    cv.add('#ffffff', rect(0.44, 0.72, 1.1, 0.9) * np.clip(np.sin(YN * 140 + XN * 20) - 0.6, 0, 1) * 0.5)
    era_surround(cv, 'industrial')
    # the cast-iron pump without its handle
    px = 0.31
    grn = lmix('#5a9a6a', '#14301e', hmask(px - 0.06, px + 0.06))
    cv.shape(rect(px - 0.09, 0.8, px + 0.09, 0.86), '#24402c', bevel=0.008, gloss=0.4, shadow=0.5, outline=0.6)
    cv.shape(rect(px - 0.06, 0.36, px + 0.06, 0.81), grn, bevel=0.012, gloss=0.6, shadow=0.5, outline=0.65, grad=0)
    cv.mul(rect(px - 0.06, 0.4, px + 0.06, 0.78) * lines([[(px + k * 0.024, 0.4), (px + k * 0.024, 0.78)] for k in (-1.5, -0.5, 0.5, 1.5)], 0.006), 0.35)
    cv.shape(union(ell(px, 0.33, 0.085, 0.05) * band(0, 0.34), rect(px - 0.085, 0.33, px + 0.085, 0.37)), grn, bevel=0.012, gloss=0.6, shadow=0.4, outline=0.65, grad=0)
    knob(cv, px, 0.27, 0.025, '#3a6a48', gloss=0.7)
    cv.shape(sline([(px + 0.05, 0.5), (px + 0.13, 0.5), (px + 0.15, 0.56)], 0.032), '#2e5a3a', bevel=0.01, gloss=0.6, shadow=0.4, outline=0.65)
    cv.over('#0a1410', ell(px + 0.065, 0.45, 0.012))
    # the handle, taken away, lies on the cobbles
    cv.shape(sline([(0.16, 0.89), (0.32, 0.875), (0.5, 0.86)], 0.024), '#2e5a3a', bevel=0.008, gloss=0.6, shadow=0.45, outline=0.65)
    knob(cv, 0.15, 0.89, 0.02, '#3a6a48', gloss=0.6)
    return fin(cv, 'gold')


@reg
def hz_spirit_capital():
    cv = Canvas(6503)
    rng = cv.rng
    cv.fill(rgrad(0.5, 0.4, 0.75, '#2a5a3e', '#0a1e12'))
    era_surround(cv, 'industrial')
    # the engraved share certificate
    ang, cx, cy = 6, 0.5, 0.44

    def R(m):
        return rot(m, ang, cx, cy)
    paper = R(rect(0.15, 0.2, 0.85, 0.66))
    cv.shape(paper, lmix('#fbf4dc', '#e2d4ac', noise(rng, 12, 3)), bevel=0.006, gloss=0.1, shadow=0.55, outline=0.6, sh_off=(0.015, 0.025))
    bord = R(sub(rect(0.18, 0.23, 0.82, 0.63), rect(0.215, 0.265, 0.785, 0.595)))
    gu = 0.5 + 0.5 * np.sin(XN * 160 + np.sin(YN * 160) * 2)
    cv.over('#2a7a4a', bord * (0.55 + 0.45 * gu))
    cv.over('#1a5a34', R(sub(rect(0.18, 0.23, 0.82, 0.63), rect(0.186, 0.236, 0.814, 0.624))))
    for (x, y) in ((0.2, 0.25), (0.8, 0.25), (0.2, 0.61), (0.8, 0.61)):
        cv.over('#1a5a34', R(star(x, y, 0.026, 8, 0.5)))
    # vignette: a rising sun over waves, engraved
    vx, vy = 0.5, 0.36
    vg = R(ell(vx, vy, 0.1, 0.07))
    cv.over('#e8f0e0', vg)
    cv.over('#2a7a4a', vg * R(lines([[(vx, vy + 0.02), (vx + 0.15 * math.cos(t), vy + 0.02 + 0.15 * math.sin(t))] for t in np.linspace(math.pi, 2 * math.pi, 13)], 0.004)))
    cv.over('#1a5a34', vg * R(ell(vx, vy + 0.02, 0.03)))
    cv.over('#1a5a34', vg * R(band(vy + 0.025, vy + 0.08)) * 0.85)
    cv.shape(R(ring(vx, vy, 0.1, 0.07, 0.008)), '#1a5a34', bevel=0, shadow=0, outline=0)
    ls = [scribble(rng, 0.27, 0.47 + 0.035 * i, 0.73 - 0.08 * (i == 2), 0.003) for i in range(3)]
    cv.over('#4a6a54', R(lines(ls, 0.005)) * 0.6)
    # red wax seal with ribbon tails
    sx, sy = 0.71, 0.6
    cv.shape(union(poly([(sx - 0.02, sy), (sx - 0.06, sy + 0.12), (sx - 0.035, sy + 0.1), (sx - 0.02, sy + 0.13)]), poly([(sx + 0.02, sy), (sx + 0.05, sy + 0.13), (sx + 0.03, sy + 0.1), (sx + 0.0, sy + 0.12)])),
             '#2a6a8a', bevel=0.006, gloss=0.3, shadow=0.4, outline=0.6)
    cv.shape(regpoly(sx, sy, 0.068, 14, 0.2), '#c0202a', bevel=0.025, gloss=0.6, shadow=0.45, outline=0.65)
    cv.shape(star(sx, sy, 0.035, 6, 0.5), '#e04040', bevel=0.008, depth=-1, gloss=0.4, shadow=0, outline=0.3)
    # gold coins
    coin_stack(cv, 0.3, 0.87, 0.105, 6, '#f0c040')
    coin_stack(cv, 0.53, 0.88, 0.09, 3, '#e8b838')
    return fin(cv, 'gold')


# ============================================================== ATOMIC: chrome and enamel
def deco_rays(cv, cx, cy, col, n=16, a=0.12):
    _, th = polar(cx, cy)
    cv.add(col, (np.cos(th * n) > 0.2).astype(np.float32) * a)


def tank(cv, x, base, s, col='#6a7a3a'):
    """Small olive tank seen from the side, facing right; s = length."""
    trk = rrect(x - s * 0.5, base - s * 0.22, x + s * 0.5, base, s * 0.11)
    cv.shape(trk, '#2a2c26', bevel=s * 0.06, gloss=0.3, shadow=0.4, outline=0.6)
    wh = ells([(x + s * u, base - s * 0.11, s * 0.075, s * 0.075) for u in (-0.36, -0.12, 0.12, 0.36)])
    cv.shape(wh, '#5a5c54', bevel=s * 0.03, gloss=0.5, shadow=0, outline=0.5)
    hull = poly([(x - s * 0.52, base - s * 0.2), (x + s * 0.44, base - s * 0.2), (x + s * 0.54, base - s * 0.32), (x - s * 0.46, base - s * 0.36)])
    cv.shape(hull, col, bevel=s * 0.06, gloss=0.4, shadow=0.2, outline=0.6)
    stick(cv, (x + s * 0.1, base - s * 0.44), (x + s * 0.72, base - s * 0.46), s * 0.065, darken(col, 0.15), sh=0.1)
    cv.shape(rrect(x - s * 0.24, base - s * 0.56, x + s * 0.2, base - s * 0.34, s * 0.08), lighten(col, 0.08), bevel=s * 0.07, gloss=0.5, shadow=0.2, outline=0.6)


@reg
def hz_spirit_mobilization():
    cv = Canvas(6601)
    rng = cv.rng
    cv.fill(rgrad(0.5, 0.5, 0.7, '#e03a30', '#7a0e10'))
    deco_rays(cv, 0.5, 0.5, '#ff8a70', 18, 0.12)
    era_surround(cv, 'atomic')
    cx, cy, R = 0.5, 0.52, 0.37
    g = K.gear(cx, cy, R, teeth=12, hole=0.74)
    steel = lmix('#e4e8ee', '#5a6270', np.clip((XN - cx) * 1.2 + (YN - cy) * 1.2 + 0.5, 0, 1))
    hole = ell(cx, cy, R * 0.74)
    # riveted plate inside the gear
    cv.over(vgrad('#a8b0ba', '#5a626c', cy - R, cy + R), hole)
    cv.mul(hole * union(rect(0, cy - 0.003, 1, cy + 0.003), rect(cx - 0.003, 0, cx + 0.003, 1)), 0.4)
    for (x, y) in [(cx + 0.21 * math.cos(t), cy + 0.21 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 12, endpoint=False)]:
        knob(cv, x, y, 0.007, '#8a929c', gloss=0.8, sh=0.1)
    # hoist rail and hook
    cv.shape(rect(0.28, 0.33, 0.72, 0.36), '#2a2c30', bevel=0.006, gloss=0.4, shadow=0.4, outline=0.55)
    cv.shape(rect(0.56, 0.36, 0.64, 0.39), '#d0302c', bevel=0.006, gloss=0.6, shadow=0.3, outline=0.55)
    cv.shape(line([(0.6, 0.39), (0.6, 0.47)], 0.008), '#1a1a1c', bevel=0.002, shadow=0.2, outline=0.4)
    cv.shape(arc(0.6, 0.48, 0.018, 0.018, 200, 520, 0.008), '#d0302c', bevel=0.002, shadow=0.2, outline=0.4)
    # conveyor and two identical vehicles
    cv.shape(rect(0.26, 0.69, 0.74, 0.715), '#1c1e22', bevel=0.004, gloss=0.3, shadow=0.4, outline=0.5)
    for x in np.linspace(0.29, 0.71, 7):
        knob(cv, x, 0.702, 0.009, '#8a929c', gloss=0.8, sh=0)
    tank(cv, 0.385, 0.685, 0.2, '#5a6e2a')
    tank(cv, 0.615, 0.655, 0.2, '#5a6e2a')
    cv.shape(g, steel, bevel=0.028, gloss=0.85, shadow=0.55, outline=0.7, grad=0)
    cv.add('#ffffff', g * np.clip(1 - np.abs((XN - YN) * 0.9 + 0.12) / 0.05, 0, 1) * 0.35)
    return fin(cv, 'gold')


@reg
def hz_spirit_welfare_state():
    cv = Canvas(6602)
    rng = cv.rng
    cv.fill(rgrad(0.5, 0.42, 0.72, '#fffaf0', '#a8c8e4'))
    deco_rays(cv, 0.5, 0.5, '#ffffff', 16, 0.18)
    era_surround(cv, 'atomic')
    cv.add('#fff0c0', rmask(0.5, 0.5, 0.35) ** 2 * 0.35)
    # the house
    hx0, hx1, hy0, hy1 = 0.33, 0.67, 0.44, 0.7
    cv.shape(rect(0.58, 0.25, 0.63, 0.38), '#d8cfc0', bevel=0.006, gloss=0.3, shadow=0.3, outline=0.6)
    cv.shape(rect(hx0, hy0, hx1, hy1), '#fff8ec', bevel=0.01, gloss=0.3, shadow=0.45, outline=0.65)
    cv.shape(poly([(hx0 - 0.045, hy0 + 0.01), (0.5, 0.25), (hx1 + 0.045, hy0 + 0.01)]), '#2e5ea8', bevel=0.016, gloss=0.5, shadow=0.45, outline=0.65)
    door = rect(0.425, 0.49, 0.575, hy1)
    cv.over(vgrad('#ffe890', '#ffb840', 0.49, hy1), door)
    cv.glow(door, '#ffd060', 0.03, 0.5)
    fam = union(ell(0.455, 0.53, 0.013), rrect(0.44, 0.548, 0.47, hy1, 0.008),
                ell(0.545, 0.525, 0.013), rrect(0.53, 0.543, 0.56, hy1, 0.008),
                ell(0.5, 0.6, 0.011), rrect(0.488, 0.615, 0.512, hy1, 0.007))
    cv.over('#1e3a6a', fam)
    cv.shape(sub(rect(0.42, 0.485, 0.58, hy1), door), '#2e5ea8', bevel=0.003, gloss=0.3, shadow=0, outline=0.4)
    for wx in (0.36, 0.6):
        cv.shape(rect(wx, 0.52, wx + 0.045, 0.58), '#ffd878', bevel=0.003, gloss=0.3, shadow=0, outline=0.5)
    # two sheltering hands
    for sg in (-1, 1):
        def P(pts):
            return [(0.5 + sg * (x - 0.5), y) for (x, y) in pts]
        hand = spoly(P([(0.24, 0.92), (0.17, 0.78), (0.15, 0.62), (0.17, 0.46), (0.215, 0.43), (0.245, 0.5), (0.26, 0.62),
                        (0.33, 0.74), (0.45, 0.78), (0.5, 0.8), (0.5, 0.88), (0.4, 0.92)]), 6)
        cv.shape(hand, lmix('#7aaee8', '#2e5ea8', vmask(0.45, 0.95)), bevel=0.03, gloss=0.5, shadow=0.5, outline=0.65)
        fl = lines([P([(0.205, 0.5), (0.215, 0.62), (0.245, 0.7)]), P([(0.185, 0.56), (0.19, 0.68), (0.22, 0.76)]), P([(0.18, 0.65), (0.2, 0.76), (0.24, 0.82)])], 0.006)
        cv.mul(fl * hand, 0.35)
    return fin(cv, 'gold')


@reg
def hz_spirit_big_science():
    cv = Canvas(6603)
    rng = cv.rng
    cv.fill(rgrad(0.5, 0.5, 0.7, '#34445a', '#0c1218'))
    deco_rays(cv, 0.5, 0.5, '#7fb0e0', 12, 0.06)
    cv.mul(rect(0, 0, 1, 1) * np.clip(1 - np.minimum((XN * 9) % 1, 1 - (XN * 9) % 1) / 0.05, 0, 1), 0.25)
    era_surround(cv, 'atomic')
    cx, cy, R = 0.5, 0.5, 0.29
    cv.glow(ring(cx, cy, R, R, 0.02), '#40c0ff', 0.04, 0.6)
    cv.shape(ring(cx, cy, R, R, 0.075), lmix('#c8d0da', '#5a6472', np.clip((XN - cx + YN - cy) * 1.5 + 0.5, 0, 1)), bevel=0.02, gloss=0.6, shadow=0.55, outline=0.65, grad=0)
    r, th = polar(cx, cy)
    seg = np.clip(1 - np.minimum(((th + math.pi) / (2 * math.pi) * 32) % 1, 1 - ((th + math.pi) / (2 * math.pi) * 32) % 1) / 0.08, 0, 1)
    cv.mul(ring(cx, cy, R, R, 0.075) * seg, 0.45)
    # injector line and two detector halls
    cv.shape(rect(0.5, 0.79 - 0.012, 0.92, 0.79 + 0.012), '#9aa4b0', bevel=0.006, gloss=0.5, shadow=0.4, outline=0.6)
    for t in (math.radians(200), math.radians(-30)):
        x, y = cx + R * math.cos(t), cy + R * math.sin(t)
        cv.shape(rot(rrect(x - 0.05, y - 0.035, x + 0.05, y + 0.035, 0.01), -math.degrees(t) + 90, x, y), '#e8b840', bevel=0.012, gloss=0.6, shadow=0.45, outline=0.65)
    beam_ = ring(cx, cy, R, R, 0.008)
    cv.glow(beam_, '#60d8ff', 0.012, 1.0)
    cv.over('#e8fbff', beam_)
    X.atom(cv, cx, cy, 0.34, '#9ae8ff', '#ffe070')
    return fin(cv, 'gold')


# ============================================================== INFORMATION: glass and light
@reg
def hz_spirit_networks():
    cv = Canvas(6701)
    rng = cv.rng
    cv.fill(rgrad(0.5, 0.5, 0.62, '#12306e', '#030818'))
    era_surround(cv, 'information')
    cx, cy, R = 0.5, 0.5, 0.3
    cv.add('#2a8ae0', rmask(cx, cy, R * 1.25) ** 1.5 * 0.35)
    n = 46
    P = []
    ga = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        rr = math.sqrt(1 - z * z)
        t = ga * i
        x, y = rr * math.cos(t), z
        zz = rr * math.sin(t)
        x, y, zz = x + (rng.random() - 0.5) * 0.12, y + (rng.random() - 0.5) * 0.12, zz
        a = 0.45
        y2, z2 = y * math.cos(a) - zz * math.sin(a), y * math.sin(a) + zz * math.cos(a)
        P.append((x, y2, z2))
    links = set()
    for i, p in enumerate(P):
        d = sorted(range(n), key=lambda j: (p[0] - P[j][0]) ** 2 + (p[1] - P[j][1]) ** 2 + (p[2] - P[j][2]) ** 2)
        for j in d[1:4]:
            links.add((min(i, j), max(i, j)))
    back = [[(cx + P[i][0] * R, cy + P[i][1] * R), (cx + P[j][0] * R, cy + P[j][1] * R)] for (i, j) in links if P[i][2] + P[j][2] < 0]
    front = [[(cx + P[i][0] * R, cy + P[i][1] * R), (cx + P[j][0] * R, cy + P[j][1] * R)] for (i, j) in links if P[i][2] + P[j][2] >= 0]
    lb = lines(back, 0.005)
    cv.add('#2aa8d8', lb * 0.4)
    for (x, y, z) in P:
        if z < 0:
            cv.add('#4ac8f0', ell(cx + x * R, cy + y * R, 0.008) * 0.5)
    lf = lines(front, 0.008)
    cv.glow(lf, '#30e0ff', 0.012, 0.7)
    cv.over('#a8f4ff', lf)
    fm = Z()
    for (x, y, z) in P:
        if z >= 0:
            fm = union(fm, ell(cx + x * R, cy + y * R, 0.012 + 0.012 * z))
    cv.glow(fm, '#40e8ff', 0.02, 1.0)
    cv.shape(fm, '#e8fdff', bevel=0.006, gloss=0.8, shadow=0, outline=0.3, ow=0.004)
    return fin(cv, 'gold')


@reg
def hz_spirit_globalization():
    cv = Canvas(6702)
    rng = cv.rng
    cv.fill(vstops([(0.0, '#8ac4ec'), (0.6, '#dff0fa'), (1.0, '#f6f8fa')]))
    cv.over('#ffffff', np.clip((noise(rng, 5, 3) - 0.55) * 3, 0, 1) * 0.7)
    era_surround(cv, 'information')
    cx, cy, R = 0.5, 0.5, 0.22
    rx, ry, tl = 0.355, 0.12, 16
    pal = ['#d8382a', '#2a5ad8', '#f0c020']
    items = []
    for k in range(15):
        t = 2 * math.pi * k / 15 + 0.1
        x, y = rp((cx + rx * math.cos(t), cy + ry * math.sin(t)), (cx, cy), -tl)
        dx, dy = -rx * math.sin(t), ry * math.cos(t)
        ang = math.degrees(math.atan2(dy, dx)) + tl * -1
        items.append((math.sin(t), x, y, ang, pal[k % 3]))

    def box(it):
        z, x, y, ang, col = it
        sc = 1.05 + 0.3 * z
        m = rot(rect(x - 0.036 * sc, y - 0.024 * sc, x + 0.036 * sc, y + 0.024 * sc), -ang, x, y)
        cv.shape(m, col if z > -0.2 else darken(col, 0.25), bevel=0.008, gloss=0.4, shadow=0.35, outline=0.6, ow=0.006)
        rb = rot(lines([[(x + u * 0.036 * sc, y - 0.022 * sc), (x + u * 0.036 * sc, y + 0.022 * sc)] for u in (-0.5, 0, 0.5)], 0.004), -ang, x, y)
        cv.mul(rb * m, 0.35)
    for it in sorted([i for i in items if i[0] < 0]):
        box(it)
    cv.glow(ell(cx, cy, R), '#80c8ff', 0.03, 0.5)
    K.planet(cv, cx, cy, R, 'earth', land='#3aa04a', base='#1e6ad0')
    for it in sorted([i for i in items if i[0] >= 0]):
        box(it)
    return fin(cv, 'gold')


def leaf_shape(pts, wmax, n=10):
    """Polygon of a leaf along a curved midrib (pts, base first): width rises and falls to a point."""
    P = cr(pts, n)
    L, Rr = [], []
    m = len(P)
    for i, (x, y) in enumerate(P):
        a, b = P[min(i + 1, m - 1)], P[max(i - 1, 0)]
        dx, dy = a[0] - b[0], a[1] - b[1]
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        t = i / float(m - 1)
        w = wmax * (math.sin(math.pi * min(1.0, t * 1.05)) ** 0.75) * (0.35 + 0.65 * min(1.0, t * 3)) / 2
        L.append((x + nx * w, y + ny * w))
        Rr.append((x - nx * w, y - ny * w))
    return L + Rr[::-1], P


@reg
def hz_spirit_ecology():
    cv = Canvas(6703)
    rng = cv.rng
    cv.fill(rgrad(0.45, 0.22, 0.85, '#4a9a6a', '#062a1e'))
    cv.add('#ffffff', rmask(0.4, 0.15, 0.45) ** 2 * 0.3)
    era_surround(cv, 'information')
    ex, ey, er = 0.47, 0.64, 0.19
    cv.glow(ell(ex, ey, er), '#60b0ff', 0.04, 0.6)
    K.planet(cv, ex, ey, er, 'earth', land='#3aa04a', base='#1e6ad0')
    # the leaf arching over the Earth, a drop on its tip
    mid = [(0.8, 0.84), (0.82, 0.6), (0.72, 0.38), (0.5, 0.27), (0.3, 0.33), (0.2, 0.44)]
    outline_, P = leaf_shape(mid, 0.2)
    lm = poly(outline_)
    cv.shape(lm, lmix('#a8e858', '#3a9a2a', np.clip((XN - 0.3) * 1.5 + (0.5 - YN) * -0.5, 0, 1)), bevel=0.03, gloss=0.5, shadow=0.55, outline=0.65)
    cv.shape(sline(mid, 0.012, 10) * lm, '#e8ffc0', bevel=0.003, gloss=0.4, shadow=0, outline=0.0)
    vs = []
    for i in range(3, len(P) - 3, 4):
        x, y = P[i]
        a, b = P[i + 1], P[i - 1]
        dx, dy = a[0] - b[0], a[1] - b[1]
        ln = math.hypot(dx, dy) or 1
        for sg in (-1, 1):
            vs.append([(x, y), (x + (dx / ln * 0.5 - sg * dy / ln) * 0.07, y + (dy / ln * 0.5 + sg * dx / ln) * 0.07)])
    cv.over('#d8ffb0', lines(vs, 0.005) * lm * 0.6)
    stick(cv, (0.8, 0.84), (0.79, 0.9), 0.018, '#4a8a2a', sh=0.2)
    dx_, dy_ = 0.18, 0.5
    dm = X.drop(dx_, dy_, 0.13)
    cv.shape(dm, lmix('#e0f8ff', '#5ab0e0', vmask(0.45, 0.58)), bevel=0.03, gloss=0.9, shadow=0.4, outline=0.55)
    cv.add('#ffffff', ell(dx_ - 0.012, dy_ + 0.01, 0.01, 0.016) * 0.9)
    return fin(cv, 'gold')


# ============================================================== NANOTECH: graphene and silver
@reg
def hz_spirit_abundance():
    cv = Canvas(6801)
    rng = cv.rng
    cv.fill(rgrad(0.5, 0.4, 0.7, '#d8f0a0', '#4a8a36'))
    era_surround(cv, 'nanotech')
    bx, by = 0.5, 0.58
    stalks, ears = [], []
    for k in range(13):
        a = math.radians(-90 + (k - 6) * 9.5)
        L = 0.4 - abs(k - 6) * 0.012
        tip = (bx + math.cos(a) * L, by + 0.08 + math.sin(a) * L)
        bend = 0.0 if abs(k - 6) < 4 else (k - 6) * 0.012
        stalks.append([(bx + (k - 6) * 0.004, by + 0.12), (bx + (k - 6) * 0.006, by), (tip[0] + bend, tip[1] + abs(bend) * 2)])
        ears.append((tip[0] + bend, tip[1] + abs(bend) * 2, math.degrees(a) + 90 + bend * 300))
    cv.shape(lines(stalks, 0.01), '#c8962a', bevel=0.003, gloss=0.3, shadow=0.3, outline=0.45)
    em = Z()
    for (x, y, ang) in ears:
        g = union(*[ellp(x + sx * 0.012, y + 0.024 * j - 0.02, 0.011, 0.02, sx * 25) for j in range(3) for sx in (-1, 1)], ellp(x, y - 0.045, 0.01, 0.022))
        em = union(em, rot(g, -ang, x, y))
    cv.shape(em, '#f4c844', bevel=0.012, gloss=0.6, shadow=0.35, outline=0.6, ow=0.006)
    cv.shape(rect(bx - 0.06, by - 0.01, bx + 0.06, by + 0.03), '#c8282a', bevel=0.008, gloss=0.5, shadow=0.3, outline=0.6)
    # the woven basket brimming with fruit
    rim_y = 0.68
    body = poly([(0.2, rim_y), (0.8, rim_y), (0.72, 0.87), (0.28, 0.87)])
    weave = 0.5 + 0.5 * np.sin(XN * 90) * np.sign(np.sin(YN * 60))
    cv.shape(body, lmix('#d89a50', '#7a4a1e', weave * 0.6 + vmask(rim_y, 0.9) * 0.4), bevel=0.02, gloss=0.3, shadow=0.5, outline=0.65)
    cv.mul(body * lines([[(0.2, y), (0.8, y)] for y in np.arange(rim_y + 0.035, 0.87, 0.035)], 0.004), 0.4)
    fr = [(0.27, 0.65, 0.05, '#d8282a'), (0.36, 0.62, 0.055, '#f08a1a'), (0.62, 0.63, 0.055, '#e8302a'), (0.71, 0.655, 0.048, '#f0a020'),
          (0.5, 0.64, 0.05, '#88b030')]
    for (x, y, r, c) in fr:
        knob(cv, x, y, r, c, gloss=0.7, sh=0.35)
    gm = ells([(0.44 + 0.02 * (j % 3) - 0.01 * (j // 3 % 2), 0.66 + 0.022 * (j // 3), 0.016, 0.016) for j in range(9)])
    cv.shape(gm, '#7a3aa0', bevel=0.008, gloss=0.6, shadow=0.3, outline=0.6, ow=0.005)
    cv.shape(ell(0.5, rim_y, 0.31, 0.03) * band(rim_y - 0.005, 1), '#b07434', bevel=0.012, gloss=0.4, shadow=0.3, outline=0.6)
    return fin(cv, 'gold')


@reg
def hz_spirit_longevity():
    cv = Canvas(6802)
    rng = cv.rng
    cv.fill(rgrad(0.5, 0.45, 0.7, '#3ab0a8', '#06343a'))
    era_surround(cv, 'nanotech')
    cx = 0.5
    # glass bulbs
    def bulb(y0, y1, up):
        pts = []
        for i in range(21):
            t = i / 20.0
            y = y0 + (y1 - y0) * t
            u = t if up else 1 - t
            w = 0.035 + 0.17 * math.sin(math.pi * min(1, (1 - u) * 0.95 + 0.05)) ** 0.7 if True else 0
            pts.append((cx - w, y))
        return pts + [(2 * cx - x, y) for (x, y) in pts[::-1]]
    top_b = poly(bulb(0.17, 0.5, True))
    bot_b = poly(bulb(0.5, 0.83, False))
    glass = union(top_b, bot_b)
    cv.over('#c8fff8', glass * 0.12)
    # sand above, falling stream, soil and sprout below
    sand = top_b * np.clip((YN - (0.33 - 0.03 * np.clip(1 - np.abs(XN - cx) / 0.15, 0, 1))) * U / 1.2, 0, 1)
    cv.shape(sand, lmix('#ffe0a0', '#c8902e', vmask(0.3, 0.5)), bevel=0.01, gloss=0.3, shadow=0, outline=0.3)
    cv.over('#f8d088', rect(cx - 0.004, 0.48, cx + 0.004, 0.71))
    soil = bot_b * np.clip((YN - 0.7) * U / 1.2, 0, 1)
    cv.shape(soil, lmix('#6a4a2a', '#2a1a0e', vmask(0.7, 0.83)), bevel=0.01, gloss=0.2, shadow=0, outline=0.3)
    cv.over('#5aa83a', soil * band(0.695, 0.715))
    path_shape(cv, [(cx + 0.005, 0.71), (cx - 0.005, 0.64), (cx + 0.01, 0.57)], 0.014, '#5ab83a', sh=0.2)
    cv.shape(X.leaf(cx - 0.05, 0.6, 0.11, ang=195), '#7ad848', bevel=0.012, gloss=0.5, shadow=0.25)
    cv.shape(X.leaf(cx + 0.055, 0.56, 0.12, ang=-20), '#8ae858', bevel=0.012, gloss=0.5, shadow=0.25)
    gl = sub(glass, shift(glass, 0.012, 0.0))
    cv.add('#ffffff', gl * 0.55)
    cv.over('#0c2a2c', bead(glass, 0.006) * 0.8)
    # frame: plates and posts
    wood = '#d8b060'
    for x in (0.25, 0.75):
        stick(cv, (x, 0.15), (x, 0.85), 0.026, '#c8a050', gloss=0.8, sh=0.4)
    cv.shape(rrect(0.2, 0.11, 0.8, 0.17, 0.02), wood, bevel=0.014, gloss=0.7, shadow=0.45, outline=0.65)
    cv.shape(rrect(0.2, 0.83, 0.8, 0.89, 0.02), wood, bevel=0.014, gloss=0.7, shadow=0.45, outline=0.65)
    return fin(cv, 'gold')


@reg
def hz_spirit_automation():
    cv = Canvas(6803)
    rng = cv.rng
    cv.fill(vstops([(0.0, '#eef0f2'), (0.7, '#b8bec4'), (0.72, '#5a6068'), (1.0, '#3a4048')]))
    cv.mul(rect(0, 0, 1, 0.71) * np.clip(1 - np.minimum((XN * 6) % 1, 1 - (XN * 6) % 1) / 0.03, 0, 1), 0.08)
    era_surround(cv, 'nanotech')
    # circuit board on the bench
    cv.shape(poly([(0.5, 0.74), (0.86, 0.74), (0.88, 0.8), (0.48, 0.8)]), '#1e5a4a', bevel=0.006, gloss=0.4, shadow=0.4, outline=0.6)
    cv.over('#e0b040', lines([[(0.53, 0.76), (0.6, 0.76), (0.62, 0.78)], [(0.78, 0.755), (0.84, 0.755)], [(0.74, 0.785), (0.82, 0.785)]], 0.004))
    cv.shape(rect(0.64, 0.75, 0.7, 0.77), '#1a1c20', bevel=0.003, gloss=0.4, shadow=0.2, outline=0.4)
    # the arm
    white = '#f6f8fa'
    cv.shape(union(ell(0.27, 0.86, 0.12, 0.035), rect(0.15, 0.8, 0.39, 0.86)), '#3a3e44', bevel=0.012, gloss=0.5, shadow=0.5, outline=0.6)
    cv.shape(rrect(0.19, 0.69, 0.35, 0.82, 0.03), white, bevel=0.03, gloss=0.6, shadow=0.4, outline=0.6)
    sh_, el, wr, gp = (0.27, 0.68), (0.37, 0.3), (0.66, 0.38), (0.7, 0.52)
    cv.shape(line([sh_, el], 0.085), white, bevel=0.035, gloss=0.6, shadow=0.5, outline=0.6)
    cv.over('#f08020', line([(0.29, 0.6), (0.34, 0.42)], 0.012) * line([sh_, el], 0.085))
    cv.shape(line([el, wr], 0.065), white, bevel=0.028, gloss=0.6, shadow=0.5, outline=0.6)
    for (p, r) in ((sh_, 0.05), (el, 0.045), (wr, 0.038)):
        cv.shape(ell(p[0], p[1], r), '#3a3e44', bevel=0.015, gloss=0.6, shadow=0.3, outline=0.6)
        cv.shape(ring(p[0], p[1], r * 0.62, r * 0.62, 0.008), '#f08020', bevel=0.003, gloss=0.6, shadow=0, outline=0.3)
    cv.shape(line([wr, gp], 0.05), white, bevel=0.02, gloss=0.6, shadow=0.4, outline=0.6)
    cv.shape(union(line([(gp[0] - 0.035, gp[1]), (gp[0] - 0.035, gp[1] + 0.07), (gp[0] - 0.02, gp[1] + 0.09)], 0.016),
                   line([(gp[0] + 0.035, gp[1]), (gp[0] + 0.035, gp[1] + 0.07), (gp[0] + 0.02, gp[1] + 0.09)], 0.016),
                   rect(gp[0] - 0.045, gp[1] - 0.012, gp[0] + 0.045, gp[1] + 0.012)), '#5a5e66', bevel=0.006, gloss=0.6, shadow=0.35, outline=0.6)
    comp = rect(gp[0] - 0.02, gp[1] + 0.06, gp[0] + 0.02, gp[1] + 0.095)
    cv.glow(comp, '#ff9a30', 0.03, 0.9)
    cv.shape(comp, '#ffb050', bevel=0.006, gloss=0.8, shadow=0, outline=0.5)
    return fin(cv, 'gold')


# ============================================================== TRANSHUMAN: mother-of-pearl
@reg
def hz_spirit_mind():
    cv = Canvas(6901)
    rng = cv.rng
    cv.fill(rgrad(0.45, 0.45, 0.6, '#22285a', '#05061a'))
    era_surround(cv, 'transhuman')
    brain = spoly([(0.2, 0.5), (0.22, 0.36), (0.32, 0.26), (0.46, 0.22), (0.6, 0.24), (0.71, 0.31), (0.77, 0.43), (0.76, 0.55),
                   (0.68, 0.6), (0.6, 0.6), (0.52, 0.64), (0.4, 0.64), (0.3, 0.62), (0.22, 0.58)], 6)
    cereb = ellp(0.66, 0.63, 0.085, 0.055, -10)
    stem = poly([(0.54, 0.6), (0.6, 0.6), (0.6, 0.76), (0.55, 0.77)])
    cv.shape(stem, '#7a5aa8', bevel=0.012, gloss=0.3, shadow=0.4, outline=0.6)
    cv.shape(cereb, '#8a68c0', bevel=0.02, gloss=0.4, shadow=0.4, outline=0.6)
    cv.mul(cereb * lines([[(0.58, 0.6 + 0.018 * k), (0.74, 0.62 + 0.018 * k)] for k in range(4)], 0.005), 0.35)
    cv.shape(brain, lmix('#d8c0ff', '#7a58c0', np.clip((XN - 0.25) * 1.2 + (YN - 0.25) * 1.2, 0, 1)), bevel=0.04, gloss=0.5, shadow=0.5, outline=0.65, grad=0)
    # folds
    folds = []
    for k in range(9):
        x0, y0 = 0.26 + 0.5 * rng.random(), 0.28 + 0.3 * rng.random()
        pts = [(x0, y0)]
        a = rng.random() * 6.28
        for j in range(5):
            a += (rng.random() - 0.5) * 2.2
            pts.append((pts[-1][0] + 0.035 * math.cos(a), pts[-1][1] + 0.035 * math.sin(a)))
        folds.append(cr(pts, 4))
    folds.append(cr([(0.26, 0.5), (0.38, 0.46), (0.5, 0.47), (0.6, 0.44)], 6))
    fm = lines(folds, 0.008) * brain
    cv.mul(fm, 0.38)
    cv.add('#ffffff', shift(fm, -0.004, -0.004) * (1 - fm) * brain * 0.18)
    # gold circuit traces running out to a glowing node
    tr = [[(0.34, 0.36), (0.42, 0.36), (0.46, 0.4), (0.58, 0.4), (0.62, 0.44), (0.86, 0.44)],
          [(0.3, 0.5), (0.4, 0.5), (0.44, 0.54), (0.64, 0.54), (0.68, 0.5), (0.84, 0.5)],
          [(0.5, 0.29), (0.56, 0.29), (0.6, 0.33), (0.7, 0.33), (0.74, 0.37)]]
    tm = lines(tr, 0.009)
    cv.glow(tm, '#ffc040', 0.01, 0.6)
    cv.over('#ffd870', tm)
    for seg in tr:
        knob(cv, seg[0][0], seg[0][1], 0.014, '#ffe090', gloss=0.9, sh=0)
    nx_, ny_ = 0.84, 0.47
    cv.glow(ell(nx_, ny_, 0.03), '#ffd060', 0.05, 1.0)
    cv.over('#ffd870', lines([[(0.84, 0.44), (nx_, ny_)], [(0.84, 0.5), (nx_, ny_)]], 0.009))
    knob(cv, nx_, ny_, 0.034, '#fff4c8', gloss=0.9, sh=0)
    return fin(cv, 'gold')


@reg
def hz_spirit_body():
    cv = Canvas(6902)
    rng = cv.rng
    cv.fill(rgrad(0.5, 0.42, 0.62, '#ffeccc', '#b8783e'))
    era_surround(cv, 'transhuman')
    cv.add('#ffffff', rmask(0.48, 0.44, 0.3) ** 1.5 * 0.7)
    cv.shape(ring(0.48, 0.44, 0.26, 0.26, 0.012), '#f8d888', bevel=0.004, gloss=0.8, shadow=0, outline=0.0)
    skin = lmix('#f2c4a0', '#b8784e', np.clip((XN - 0.3) * 1.4 + (YN - 0.3) * 0.5, 0, 1))
    fingers = [((0.4, 0.56), (0.375, 0.27), 0.066), ((0.475, 0.55), (0.47, 0.215), 0.07), ((0.55, 0.555), (0.565, 0.245), 0.066), ((0.615, 0.58), (0.65, 0.34), 0.056)]
    fm = Z()
    for (b, t, w) in fingers:
        fm = union(fm, line([b, t], w))
    thumb = sline([(0.38, 0.74), (0.3, 0.64), (0.25, 0.53), (0.235, 0.47)], 0.07, 6)
    palm = spoly([(0.36, 0.56), (0.65, 0.56), (0.67, 0.7), (0.62, 0.84), (0.6, 0.98), (0.4, 0.98), (0.4, 0.84), (0.35, 0.72)], 6)
    hand = union(fm, thumb, palm)
    cv.shape(hand, skin, bevel=0.035, gloss=0.35, shadow=0.5, outline=0.6, grad=0)
    cv.mul(hand * lines([[(0.36, 0.62), (0.44, 0.69), (0.6, 0.66)], [(0.4, 0.74), (0.5, 0.71)]], 0.005), 0.18)
    # the silver middle joint of the index finger
    b, t, w = fingers[0]
    p0 = (b[0] + (t[0] - b[0]) * 0.36, b[1] + (t[1] - b[1]) * 0.36)
    p1 = (b[0] + (t[0] - b[0]) * 0.66, b[1] + (t[1] - b[1]) * 0.66)
    sm = line([p0, p1], w * 0.98)
    cv.shape(sm, lmix('#ffffff', '#7a8494', hmask(0.35, 0.42)), bevel=0.02, gloss=1.0, shadow=0, outline=0.5, grad=0)
    for p in (p0, p1):
        cv.mul(line([(p[0] - w * 0.5, p[1]), (p[0] + w * 0.5, p[1])], 0.004) * sm, 0.6)
    cv.glow(sm, '#c8e0ff', 0.015, 0.35)
    cv.mul(hand * lines([[(b[0] + (t[0] - b[0]) * f - 0.02, b[1] + (t[1] - b[1]) * f), (b[0] + (t[0] - b[0]) * f + 0.02, b[1] + (t[1] - b[1]) * f)] for (b, t, w) in fingers[1:] for f in (0.42, 0.7)], 0.004), 0.25)
    return fin(cv, 'gold')


@reg
def hz_spirit_frontier():
    cv = Canvas(6903)
    rng = cv.rng
    K.space(cv, '#0a0c1e', nstars=60)
    K.limb(cv, 'earth', y=0.8, r=0.95)
    cv.add('#7fc0ff', np.clip(1 - np.abs(np.sqrt((XN - 0.5) ** 2 + (YN - 1.75) ** 2) - 0.95) / 0.02, 0, 1) * 0.6)
    era_surround(cv, 'transhuman')
    cx, cy, rx, ry, tl = 0.5, 0.45, 0.335, 0.175, 12

    def T(m):
        return rot(m, tl, cx, cy)
    up = T(band(-1, cy))
    lo = T(band(cy, 2))
    hull = lmix('#ffffff', '#6a7280', np.clip((XN - 0.2) * 1.2, 0, 1))
    tor = T(ring(cx, cy, rx, ry, 0.085))
    inner = T(ring(cx, cy, rx - 0.026, ry - 0.014, 0.034))
    # far half: hull and its inner face with green land through the windows
    cv.shape(tor * up, hull, bevel=0.016, gloss=0.6, shadow=0.0, outline=0.6, grad=0)
    cv.over('#4ab04a', inner * up)
    r, th = polar(cx, cy)
    mull = np.clip(1 - np.minimum(((th + math.pi) / (2 * math.pi) * 28) % 1, 1 - ((th + math.pi) / (2 * math.pi) * 28) % 1) / 0.12, 0, 1)
    cv.mul(inner * up * mull, 0.6)
    cv.add('#c8ffa0', inner * up * 0.15)
    # spokes and hub
    for t in (0.3, 0.3 + math.pi / 2, 0.3 + math.pi, 0.3 + 3 * math.pi / 2):
        x, y = rp((cx + (rx - 0.02) * math.cos(t), cy + (ry - 0.01) * math.sin(t)), (cx, cy), -tl)
        stick(cv, (cx, cy), (x, y), 0.016, '#c8d0da', gloss=0.6, sh=0.2)
    cv.shape(ellp(cx, cy, 0.045, 0.06, -tl), hull, bevel=0.02, gloss=0.7, shadow=0.3, outline=0.6)
    stick(cv, (cx, cy - 0.11), (cx, cy + 0.1), 0.018, '#d8dee6', gloss=0.7, sh=0.2)
    # near half
    cv.shape(tor * lo, hull, bevel=0.016, gloss=0.6, shadow=0.3, outline=0.6, grad=0)
    win = T(ring(cx, cy, rx + 0.004, ry + 0.008, 0.02)) * lo
    cv.over('#7ae07a', win * (1 - mull) * 0.9)
    cv.add('#fff8d8', T(ring(cx, cy, rx + 0.022, ry + 0.022, 0.008)) * up * hmask(0.6, 0.2) * 0.6)
    return fin(cv, 'gold')


# ============================================================== STELLAR: open space and gold
@reg
def hz_spirit_swarm():
    cv = Canvas(7001)
    rng = cv.rng
    cv.fill(rgrad(0.5, 0.5, 0.7, '#3a1a06', '#020104'))
    starfield(cv, 50)
    era_surround(cv, 'stellar')
    cx, cy = 0.5, 0.5
    blaze(cv, cx, cy, 0.12, spikes=12)
    orbs = [(0.33, 0.12, 0), (0.33, 0.12, 60), (0.33, 0.12, 120)]
    om = union(*[rot(ring(cx, cy, rx, ry, 0.004), a, cx, cy) for (rx, ry, a) in orbs])
    cv.add('#ff9a30', om * 0.35)
    hx = []
    for (rx, ry, a) in orbs:
        for k in range(11):
            t = 2 * math.pi * k / 11 + a * 0.05
            x, y = rp((cx + rx * math.cos(t), cy + ry * math.sin(t)), (cx, cy), -a)
            hx.append((x, y, rng.random()))
    dark = Z()
    lit = Z()
    for (x, y, g) in hx:
        m = regpoly(x, y, 0.026, 6, 0.3)
        dark = union(dark, m)
        if g > 0.5:
            lit = union(lit, regpoly(x, y, 0.014, 6, 0.3))
    cv.shape(dark, '#2a1a10', bevel=0.006, gloss=0.6, shadow=0.0, outline=0.6, ow=0.005)
    cv.over('#ffc860', np.clip(dark - shift(dark, 0.004, 0.004), 0, 1) * 0.9)
    cv.glow(lit, '#ffd070', 0.012, 0.9)
    cv.add('#fff8e0', lit)
    return fin(cv, 'gold')


@reg
def hz_spirit_garden():
    cv = Canvas(7002)
    rng = cv.rng
    hz = 0.72
    cv.fill(vstops([(0.0, '#05040a'), (0.45, '#24100e'), (hz, '#a85430')]))
    starfield(cv, 40, 0.08, 0.4)
    sx, sy = 0.78, 0.25
    cv.add('#fff0d8', rmask(sx, sy, 0.12) ** 2 * 0.6)
    cv.over('#ffffff', ell(sx, sy, 0.016))
    layer(cv, below(ridge(rng, hz - 0.02, 0.025, cells=5)), '#7a3a20', '#5a2a16', hz - 0.05, hz + 0.05)
    layer(cv, band(hz, 1.1), '#b8582e', '#5a2410', hz, 1.0, tex=noise(rng, 18, 3), tk=0.4)
    for _ in range(8):
        x, y = rng.random(), hz + 0.04 + rng.random() * 0.18
        cv.shape(ell(x, y, 0.025 + 0.02 * rng.random(), 0.012), '#8a3a1c', bevel=0.006, gloss=0.2, shadow=0.4, outline=0.5)
    era_surround(cv, 'stellar')
    cx, cy, rx, ry = 0.5, 0.75, 0.34, 0.42
    dome = ell(cx, cy, rx, ry) * band(-1, cy)
    cv.over(vgrad('#2a4a3a', '#1a3a26', cy - ry, cy), dome)
    # terraces and trees inside
    for k, (y, w) in enumerate(((0.69, 0.32), (0.63, 0.26), (0.57, 0.19), (0.51, 0.12))):
        m = rect(cx - w, y, cx + w, cy) * dome
        cv.shape(m, ['#4aa040', '#5ab04a', '#6ac050', '#7ad060'][k], bevel=0.008, gloss=0.3, shadow=0.4, outline=0.5)
    tr = [(0.24, 0.66, 0.035), (0.31, 0.6, 0.03), (0.68, 0.6, 0.032), (0.76, 0.66, 0.035), (0.4, 0.54, 0.03), (0.6, 0.54, 0.03),
          (0.5, 0.46, 0.04), (0.36, 0.665, 0.028), (0.64, 0.665, 0.028)]
    for (x, y, r) in tr:
        cv.shape(ell(x, y - r * 0.6, r, r * 1.1) * dome, '#1e6a2a', bevel=r * 0.6, gloss=0.4, shadow=0.35, outline=0.55)
    cv.shape(ell(0.5, 0.71, 0.06, 0.012), '#5ac0e8', bevel=0.003, gloss=0.8, shadow=0, outline=0.4)
    # glass, ribs and base ring
    cv.add('#c8f0ff', dome * 0.1)
    ribs = Z()
    for f in (0.35, 0.7):
        ribs = union(ribs, ell(cx, cy, rx * f, ry, soft=0.6) - ell(cx, cy, rx * f - 0.006, ry - 0.003, soft=0.6))
    ribs = union(ribs, *[ring(cx, cy, rx * math.cos(a), ry * math.cos(a), 0.0) for a in (0.0,)])
    for yy in (0.48, 0.6):
        ribs = union(ribs, line([(cx - rx * math.sqrt(max(0, 1 - ((yy - cy) / ry) ** 2)), yy), (cx + rx * math.sqrt(max(0, 1 - ((yy - cy) / ry) ** 2)), yy)], 0.005))
    cv.add('#ffffff', np.clip(ribs, 0, 1) * dome * 0.3)
    cv.shape(np.clip(ell(cx, cy, rx + 0.008, ry + 0.008) - ell(cx, cy, rx - 0.004, ry - 0.004), 0, 1) * band(-1, cy), '#c8d0d8', bevel=0.004, gloss=0.8, shadow=0.35, outline=0.6)
    cv.add('#ffffff', arc(cx, cy, rx - 0.04, ry - 0.04, 200, 245, 0.016) * 0.6)
    cv.shape(rect(cx - rx - 0.03, cy - 0.005, cx + rx + 0.03, cy + 0.03), '#8a929c', bevel=0.008, gloss=0.6, shadow=0.45, outline=0.6)
    return fin(cv, 'gold')


@reg
def hz_spirit_long_view():
    cv = Canvas(7003)
    rng = cv.rng
    cv.fill(vstops([(0.0, '#0a1024'), (0.35, '#1a2440')]))
    starfield(cv, 70, 0.05, 0.4)
    rock = below(ridge(rng, 0.3, 0.06, cells=4))
    g = vgrad('#5a6070', '#1a1c24', 0.25, 1.0) * bump(rng, 7, 4, -0.3, -1.0, 0.6)[..., None]
    cv.over(np.clip(g, 0, 1), rock)
    cv.add('#a8c0ff', np.clip(rock - shift(rock, 0, 0.01), 0, 1) * 0.4)
    era_surround(cv, 'stellar')
    cx, cy, R = 0.5, 0.56, 0.31
    cv.mul(blur(ell(cx + 0.01, cy + 0.015, R + 0.03), 0.02), 0.6)
    cv.shape(ell(cx, cy, R + 0.02), '#4a4a50', bevel=0.02, depth=-1, gloss=0.2, shadow=0, outline=0.6)
    bronze = lmix('#f0b868', '#6a3a14', np.clip((XN - cx) * 1.3 + (YN - cy) * 1.3 + 0.5, 0, 1))
    cv.shape(ell(cx, cy, R), bronze, bevel=0.03, gloss=0.6, shadow=0.0, outline=0.7, grad=0)
    cv.shape(ring(cx, cy, R * 0.66, R * 0.66, 0.01), '#7a4a1c', bevel=0.004, depth=-1, gloss=0.3, shadow=0, outline=0.3)
    cv.over('#3a8a7a', ell(cx, cy, R) * np.clip((noise(rng, 14, 3) - 0.62) * 4, 0, 1) * 0.45)
    # ring of star and sun symbols (no numerals)
    sm = Z()
    sun_m = Z()
    for k in range(12):
        t = -math.pi / 2 + k * math.pi / 6
        x, y = cx + R * 0.82 * math.cos(t), cy + R * 0.82 * math.sin(t)
        if k % 2 == 0:
            sm = union(sm, star(x, y, 0.03, 4, 0.3))
        else:
            sun_m = union(sun_m, ell(x, y, 0.014), ring(x, y, 0.022, 0.022, 0.005))
    cv.glow(sm, '#c8e0ff', 0.012, 0.8)
    cv.over('#ffffff', sm)
    cv.shape(sun_m, '#ffe8a0', bevel=0.004, gloss=0.8, shadow=0.0, outline=0.4, ow=0.004)
    # the single hand
    a = math.radians(-58)
    tip = (cx + R * 0.62 * math.cos(a), cy + R * 0.62 * math.sin(a))
    tail = (cx - R * 0.2 * math.cos(a), cy - R * 0.2 * math.sin(a))
    cv.shape(ribbon([tail, (cx, cy), tip], 0.05, 0.008), '#2a1a0c', bevel=0.008, gloss=0.6, shadow=0.5, outline=0.6)
    knob(cv, cx, cy, 0.035, '#f0c070', gloss=0.9, sh=0.3)
    return fin(cv, 'gold')


# ============================================================== EVENT PICTURES: helpers
def person(cv, x, base, s, d=1, arms=None, legs=None, robe=False, lean=0.0, **kw):
    """A standing figure with feet at (x, base). arms / legs: (back, front) lists of joints in units of s relative to
    (x, base), u mirrored by the facing d (+1 = right). robe=True adds a skirt / robe from the hips."""
    def P(pts):
        return [(x + d * u * s, base + v * s) for (u, v) in pts]
    neck, hip = stand(x, base, s, lean * d)
    if arms is None:
        arms = ([(-0.05, -0.6), (-0.04, -0.45)], [(0.05, -0.6), (0.06, -0.46)])
    if legs is None:
        legs = ([(-0.03, -0.23), (-0.05, 0.0)], [(0.03, -0.23), (0.06, 0.0)])
    if robe is True:
        robe = P([(-0.12, -0.5), (0.12, -0.5), (0.16, -0.01), (-0.16, -0.01)])
    elif robe:
        robe = P(robe)
    else:
        robe = None
    return figure(cv, neck, hip, s, arms=(P(arms[0]) if arms[0] else None, P(arms[1]) if arms[1] else None),
                  legs=(P(legs[0]) if legs[0] else None, P(legs[1]) if legs[1] else None), robe=robe, d=d, **kw)


def seated(cv, x, seat, base, s, d=1, arms=None, **kw):
    """A figure sitting on a seat at height `seat`, feet on the floor at `base`, hip at x."""
    hip = (x, seat - s * 0.03)
    neck = (x + d * s * 0.03, seat - s * 0.37)
    kx = x + d * s * 0.22
    legs = ([(kx - d * s * 0.02, seat - s * 0.02), (kx - d * s * 0.03, base)], [(kx, seat - s * 0.01), (kx + d * s * 0.01, base)])
    if arms is None:
        arms = ([(x + d * s * 0.02, seat - s * 0.18), (x + d * s * 0.14, seat - s * 0.06)], [(x + d * s * 0.06, seat - s * 0.17), (x + d * s * 0.18, seat - s * 0.07)])
    return figure(cv, neck, hip, s, arms=arms, legs=legs, d=d, **kw)


def box3(cv, x0, x1, base, h, dx=0.035, dy=-0.022, col='#c89058', lit=1.0, door=None, win=None, parapet=True):
    """A flat-roofed block in oblique view: front face, right side in shade, roof top."""
    cv.shape(poly([(x1, base - h), (x1 + dx, base - h + dy), (x1 + dx, base + dy), (x1, base)]), darken(col, 0.42), bevel=0.0, gloss=0, shadow=0.25, outline=0.45, grad=0)
    cv.shape(poly([(x0, base - h), (x0 + dx, base - h + dy), (x1 + dx, base - h + dy), (x1, base - h)]), lighten(col, 0.12), bevel=0.0, gloss=0, shadow=0, outline=0.45, grad=0)
    cv.shape(rect(x0, base - h, x1, base), lighten(col, 0.06 * lit) if lit > 0 else col, bevel=0.004, gloss=0.05, shadow=0.0, outline=0.45, grad=0.1)
    if door:
        dxp, dw, dh = door
        cv.over('#2a1810', rect(dxp - dw / 2, base - dh, dxp + dw / 2, base))
    if win:
        for (wx, wy, ww, wh) in win:
            cv.over('#2a1810', rect(wx, wy, wx + ww, wy + wh))


def ox(cv, x, base, s, d=1, col='#7a5a3a', horn='#e8dcc0'):
    """Side view of an ox, length about s, facing d."""
    def P(pts):
        return [(x + d * u * s, base + v * s) for (u, v) in pts]
    legs = lines([P([(-0.32, -0.42), (-0.34, -0.06)]), P([(-0.2, -0.42), (-0.18, -0.06)]), P([(0.22, -0.42), (0.2, -0.06)]), P([(0.33, -0.42), (0.36, -0.06)])], s * 0.075)
    cv.shape(legs, darken(col, 0.2), bevel=0.003, gloss=0.2, shadow=0.25, outline=0.5)
    hooves = ells([(px, py, s * 0.04, s * 0.025) for (px, py) in P([(-0.34, -0.03), (-0.18, -0.03), (0.2, -0.03), (0.36, -0.03)])])
    cv.over('#1a120c', hooves)
    body = spoly(P([(-0.45, -0.66), (-0.1, -0.72), (0.2, -0.74), (0.34, -0.82), (0.42, -0.7), (0.42, -0.45), (0.2, -0.36), (-0.2, -0.36), (-0.44, -0.42)]), 5)
    cv.shape(body, col, bevel=s * 0.12, gloss=0.25, shadow=0.3, outline=0.55)
    head = spoly(P([(0.38, -0.78), (0.52, -0.74), (0.66, -0.56), (0.66, -0.47), (0.58, -0.45), (0.44, -0.58)]), 4)
    cv.shape(head, darken(col, 0.08), bevel=s * 0.06, gloss=0.25, shadow=0.15, outline=0.55)
    cv.shape(sline(P([(0.46, -0.78), (0.5, -0.92), (0.6, -0.96)]), s * 0.05), horn, bevel=0.002, gloss=0.4, shadow=0.1, outline=0.45)
    cv.shape(line(P([(-0.45, -0.62), (-0.52, -0.38), (-0.5, -0.3)]), s * 0.035), darken(col, 0.2), bevel=0.002, shadow=0.1, outline=0.4)


def lit_windows(cv, x0, x1, y0, y1, nx, ny, rng, col='#ffd070', p=0.6, w=0.5, h=0.55, glow=0.0):
    rs = []
    for i in range(nx):
        for j in range(ny):
            if rng.random() < p:
                cx = x0 + (x1 - x0) * (i + 0.5) / nx
                cy = y0 + (y1 - y0) * (j + 0.5) / ny
                ww, hh = (x1 - x0) / nx * w / 2, (y1 - y0) / ny * h / 2
                rs.append((cx - ww, cy - hh, cx + ww, cy + hh))
    if rs:
        m = rects(rs, soft=0.5)
        if glow:
            cv.glow(m, col, 0.008, glow)
        cv.over(col, m)


def smoke(cv, rng, x, y, h, w=0.02, drift=0.08, col='#c8c0d0', a=0.6):
    pts = [(x + drift * (t ** 1.5) + 0.012 * math.sin(t * 9 + rng.random()), y - h * t) for t in np.linspace(0, 1, 12)]
    m = blur(ribbon(pts, w, w * 4.5), 0.008)
    cv.over(col, np.clip(m * 1.4, 0, 1) * a)


# ============================================================== EVENT 1. ANCIENT - the first farmers at dawn
@reg
def hz_age_ancient():
    cv = Canvas(6001)
    rng = cv.rng
    hz = 0.53
    cv.fill(vstops([(0.0, '#232450'), (0.22, '#5a4a7c'), (0.4, '#d8846a'), (hz, '#ffd690')]))
    sx, sy = 0.2, hz + 0.005
    cv.add('#ffcf80', rmask(sx, sy, 0.6) ** 2 * 0.7)
    cv.add('#fff4d0', rmask(sx, sy, 0.16) ** 2 * 0.8)
    cv.over('#fffbe8', ell(sx, sy, 0.045) * band(-1, hz))
    wind_clouds(cv, rng, 0.12, 0.36, '#8a6a90', '#ffb888', th=0.55, a=0.6, lit=(sx, sy, 0.6, '#ffa070', 0.4))
    layer(cv, below(ridge(rng, hz - 0.01, 0.025, cells=4)), '#8a6a8a', '#7a6a7a', hz - 0.05, hz + 0.02)
    # land: the dark ploughed field on the left, crops and pasture on the right
    gm = below(ridge(rng, hz + 0.012, 0.006, cells=6))
    layer(cv, gm, '#9a8a4a', '#6a5a2a', hz, 0.95, tex=noise(rng, 20, 3), tk=0.25)
    field = poly([(XMIN - 0.1, hz + 0.03), (0.5, hz + 0.03), (0.42, 0.74), (XMIN - 0.1, 0.78)])
    fur = 0.5 + 0.5 * np.sin((YN - hz) * 140 + XN * 8)
    cv.over(lmix('#5a3a20', '#3a2412', fur), field * 0.95)
    cv.add('#ffb070', field * fur * hmask(0.6, -0.1) * 0.15)
    # the village of flat-roofed mud-brick houses
    houses = [(0.5, 0.62, 0.59, 0.08), (0.6, 0.7, 0.6, 0.11), (0.71, 0.8, 0.585, 0.09), (0.79, 0.9, 0.6, 0.12), (0.88, 0.98, 0.585, 0.08),
              (0.55, 0.66, 0.635, 0.09), (0.67, 0.77, 0.645, 0.1), (0.8, 0.93, 0.65, 0.09)]
    for (x0, x1, b, h) in houses:
        box3(cv, x0, x1, b, h, col='#c88a52', door=((x0 + x1) / 2 - 0.01, 0.018, 0.04) if rng.random() < 0.7 else None,
             win=[(x0 + 0.015, b - h + 0.025, 0.014, 0.012)] if rng.random() < 0.5 else None)
        cv.add('#ffb070', rect(x0, b - h, x1, b) * hmask(x1, x0) * 0.18)
    stick(cv, (0.74, 0.65), (0.765, 0.55), 0.006, '#5a3a1c', sh=0.2)
    stick(cv, (0.755, 0.65), (0.78, 0.55), 0.006, '#5a3a1c', sh=0.2)
    smoke(cv, rng, 0.65, 0.48, 0.3, drift=0.12, col='#d8c8d8', a=0.5)
    smoke(cv, rng, 0.85, 0.47, 0.26, drift=0.1, col='#d8c8d8', a=0.45)
    # the ploughman and his oxen on the field
    ox(cv, 0.1, 0.705, 0.12, d=-1, col='#6a4a30')
    ox(cv, 0.17, 0.715, 0.12, d=-1, col='#8a6a48')
    stick(cv, (0.03, 0.645), (0.12, 0.65), 0.008, '#4a2e18', sh=0.1)
    stick(cv, (0.19, 0.67), (0.3, 0.705), 0.007, '#6a4422', sh=0.1)
    stick(cv, (0.3, 0.705), (0.34, 0.66), 0.006, '#6a4422', sh=0.1)
    person(cv, 0.355, 0.72, 0.15, d=-1, arms=([(0.08, -0.6), (0.11, -0.42)], [(0.12, -0.6), (0.12, -0.4)]),
           legs=([(0.05, -0.23), (0.13, 0.0)], [(-0.04, -0.22), (-0.06, 0.0)]), lean=0.3, cloth='#d8c8a8', skin='#a8744a', hair='short', hairc='#2a1a10', sh=0.2,
           rimc='#ffd090', rl=(-1.0, -0.4), ra=0.6)
    # foreground: earth, granary, the woman pouring grain
    fg = below(ridge(rng, 0.79, 0.015, cells=3))
    layer(cv, fg, '#a88a52', '#6a5230', 0.78, 1.0, tex=noise(rng, 30, 3), tk=0.3)
    gx, gb = 0.74, 0.93
    gran = union(ell(gx, gb - 0.13, 0.12, 0.15) * band(-1, gb - 0.05), rect(gx - 0.12, gb - 0.13, gx + 0.12, gb))
    cv.shape(gran, lmix('#e8b070', '#9a6030', hmask(gx - 0.1, gx + 0.14)), bevel=0.03, gloss=0.15, shadow=0.45, outline=0.55, grad=0)
    cv.mul(gran * lines([[(gx - 0.13, gb - 0.05 - 0.05 * k), (gx + 0.13, gb - 0.05 - 0.05 * k)] for k in range(4)], 0.004), 0.25)
    cv.shape(ell(gx, gb - 0.27, 0.04, 0.014), '#3a2010', bevel=0.004, depth=-1, gloss=0.1, shadow=0, outline=0.4)
    cv.over('#2a1608', rrect(gx - 0.03, gb - 0.08, gx + 0.03, gb, 0.02))
    # grain stream and basket
    bx, by = 0.63, 0.585
    gs = poly([(bx + 0.06, by + 0.02), (bx + 0.075, by + 0.02), (gx + 0.012, gb - 0.27), (gx - 0.008, gb - 0.27)])
    cv.over('#f0c860', gs * 0.9)
    sparkles(cv, 14, bx + 0.05, by + 0.02, gx + 0.02, gb - 0.27, col='#ffe8a0', rmin=0.002, rmax=0.004, glow=0.2)
    person(cv, 0.53, 0.94, 0.36, d=1, arms=([(0.12, -0.84), (0.22, -0.95)], [(0.2, -0.76), (0.3, -0.88)]),
           legs=([(0.0, -0.24), (-0.04, 0.0)], [(0.05, -0.24), (0.09, 0.0)]), robe=[(-0.12, -0.5), (0.12, -0.5), (0.17, -0.01), (-0.15, -0.01)],
           cloth='#b8442a', robec='#e0c89a', skin='#a8744a', hair='long', hairc='#1e140c', sh=0.3, rimc='#ffd090', rl=(-1.0, -0.4), ra=0.7, lean=0.15)
    bm = rot(union(ell(bx + 0.02, by, 0.075, 0.055) * band(by, 2), ell(bx + 0.02, by, 0.075, 0.02)), -24, bx + 0.02, by)
    cv.shape(bm, lmix('#e0b060', '#8a5a24', vmask(by - 0.03, by + 0.06)), bevel=0.014, gloss=0.3, shadow=0.35, outline=0.6)
    cv.mul(bm * rot(lines([[(bx - 0.06, by + 0.012 * k), (bx + 0.1, by + 0.012 * k)] for k in range(5)], 0.003), -24, bx + 0.02, by), 0.3)
    cv.over('#f0c860', rot(ell(bx + 0.02, by, 0.065, 0.014), -24, bx + 0.02, by))
    # tufts
    tf = lines([[(x, 0.96), (x + 0.01 * (rng.random() - 0.5), 0.93 - 0.02 * rng.random())] for x in rng.random(30) * 1.2 - 0.1], 0.004)
    cv.over('#7a8a3a', tf * 0.8)
    return fin(cv)


# ============================================================== EVENT 2. CLASSICAL - the forum under a blue sky
@reg
def hz_age_classical():
    cv = Canvas(6002)
    rng = cv.rng
    cv.fill(vstops([(0.0, '#1e5ab8'), (0.45, '#9ccaf0')]))
    cv.over('#ffffff', np.clip((noise(rng, 4, 3) - 0.58) * 3, 0, 1) * vmask(0.4, 0.08) * 0.6)
    # through the gate: hills, the straight road and a milestone
    layer(cv, below(ridge(rng, 0.43, 0.03, cells=3)), '#7a9aa8', '#8aa890', 0.4, 0.5)
    layer(cv, band(0.47, 1.1), '#8a9a4a', '#5a6a2a', 0.47, 0.6)
    cv.over('#c8c0a8', poly([(0.495, 0.47), (0.505, 0.47), (0.56, 0.6), (0.44, 0.6)]))
    cv.shape(rect(0.535, 0.5, 0.545, 0.54), '#f0e8d8', bevel=0.003, gloss=0.3, shadow=0.2, outline=0.4)
    # the wall with its arched gate, and colonnades on both sides
    wall = sub(rect(0.34, 0.16, 0.66, 0.6), union(rect(0.43, 0.32, 0.57, 0.6), ell(0.5, 0.32, 0.07, 0.07)))
    cv.shape(wall, lmix('#f2e8d4', '#c8b898', hmask(0.34, 0.66)), bevel=0.01, gloss=0.2, shadow=0.4, outline=0.5)
    cv.shape(sub(ell(0.5, 0.32, 0.09, 0.09), ell(0.5, 0.32, 0.07, 0.07)) * band(-1, 0.33), '#e8dcc0', bevel=0.006, gloss=0.3, shadow=0, outline=0.5)
    cv.shape(rect(0.33, 0.14, 0.67, 0.17), '#f8f0e0', bevel=0.006, gloss=0.3, shadow=0.3, outline=0.5)
    cv.over('#c84a2a', rect(0.36, 0.2, 0.64, 0.23))
    for side in (-1, 1):
        x0, x1 = (XMIN - 0.1, 0.34) if side < 0 else (0.66, XMAX + 0.1)
        cv.over(vgrad('#6a4a3a', '#a8705a', 0.3, 0.6), rect(x0, 0.28, x1, 0.6))
        cv.shape(rect(x0, 0.24, x1, 0.3), '#f2ebdc', bevel=0.006, gloss=0.3, shadow=0.4, outline=0.5)
        cv.shape(rect(x0, 0.215, x1, 0.24), '#b85a32', bevel=0.004, gloss=0.3, shadow=0.2, outline=0.45)
        xs = np.arange(0.28, XMIN - 0.1, -0.075) if side < 0 else np.arange(0.72, XMAX + 0.1, 0.075)
        for x in xs:
            cv.shape(rect(x - 0.016, 0.3, x + 0.016, 0.6), hstops([(x - 0.016, '#fffaf0'), (x + 0.016, '#b8ac94')]), bevel=0.003, gloss=0.2, shadow=0.35, outline=0.5, grad=0)
            cv.shape(rect(x - 0.024, 0.29, x + 0.024, 0.305), '#f6f0e4', bevel=0.003, gloss=0.2, shadow=0.1, outline=0.45)
    # the paved square
    cv.over(vgrad('#e8dcc0', '#c8b48a', 0.6, 1.0), band(0.6, 1.1))
    vy = 0.36
    dd = np.clip(YN - vy, 0.01, 1)
    jl = np.clip(1 - np.minimum(((XN - 0.5) / dd * 2.2) % 1, 1 - ((XN - 0.5) / dd * 2.2) % 1) / 0.05, 0, 1)
    jr = np.clip(1 - np.minimum((1 / dd * 1.1) % 1, 1 - (1 / dd * 1.1) % 1) / 0.06, 0, 1)
    cv.mul(band(0.6, 1.1) * np.maximum(jl, jr) * 0.35, 1.0)
    cv.shape(rect(XMIN - 0.1, 0.595, XMAX + 0.1, 0.615), '#f4ecdc', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.45)
    # the speaker on a step and his listeners
    cv.shape(rect(0.14, 0.78, 0.36, 0.82), '#f0e6d0', bevel=0.006, gloss=0.3, shadow=0.45, outline=0.55)
    person(cv, 0.25, 0.785, 0.3, d=1, arms=([(-0.06, -0.6), (-0.05, -0.46)], [(0.12, -0.78), (0.2, -0.93)]),
           robe=[(-0.12, -0.5), (0.12, -0.5), (0.15, -0.01), (-0.14, -0.01)], cloak=[(0.25 - 0.04, 0.785 - 0.24), (0.25 + 0.03, 0.785 - 0.25), (0.25 + 0.05, 0.785 - 0.05), (0.25 - 0.06, 0.785 - 0.02)],
           cloth='#f6f0e2', cloakc='#a83226', skin='#b8845a', hair='short', hairc='#d8d0c4', beard='full', beardc='#e0d8cc', sh=0.35)
    for (x, s, d, c, hc, rb) in ((0.08, 0.3, 1, '#2a5aa0', '#3a2414', True), (0.42, 0.29, -1, '#d8a040', '#1e140c', True), (0.48, 0.27, -1, '#f2ece0', '#5a3a1c', True)):
        person(cv, x, 0.93, s, d=d, arms=([(-0.04, -0.6), (0.0, -0.47)], [(0.1, -0.62), (0.16, -0.55)] if x != 0.48 else [(0.05, -0.6), (0.06, -0.46)]),
               robe=rb, cloth=c, skin='#a8744a', hair='short', hairc=hc, sh=0.35)
    # the merchant weighing silver
    cv.shape(rect(0.66, 0.78, 0.92, 0.81), '#8a5a30', bevel=0.006, gloss=0.3, shadow=0.45, outline=0.55)
    cv.shape(rect(0.68, 0.81, 0.9, 0.92), '#6a4424', bevel=0.004, gloss=0.2, shadow=0.2, outline=0.5)
    person(cv, 0.84, 0.92, 0.3, d=-1, arms=([(0.08, -0.62), (0.18, -0.7)], [(0.14, -0.62), (0.25, -0.72)]), robe=True,
           cloth='#6a3a7a', skin='#a8744a', hair='short', hairc='#1e140c', beard='full', beardc='#2a1a10', sh=0.35)
    X.scales(cv, 0.74, 0.68, s=0.16, col='#e8c860')
    coin_stack(cv, 0.69, 0.785, 0.018, 3, '#d8dce0')
    coin_stack(cv, 0.73, 0.785, 0.016, 2, '#d8dce0')
    cv.add('#fff4d8', rect(0, 0, 1, 1) * vmask(1.0, 0.2) * 0.05)
    return fin(cv)


# ============================================================== EVENT 3. MEDIEVAL - bells over the walled town
@reg
def hz_age_medieval():
    cv = Canvas(6003)
    rng = cv.rng
    hz = 0.56
    cv.fill(vstops([(0.0, '#060c2c'), (0.3, '#142a6a'), (0.48, '#4a4a8a'), (hz, '#e08a5a')]))
    starfield(cv, 50, 0.04, 0.38, a=np.clip((0.42 - YN) / 0.3, 0, 1))
    crescent(cv, 0.84, 0.14, 0.03, ang=200, glow=0.5)
    # castle on the next hill (right)
    layer(cv, poly([(0.6, hz), (0.76, 0.42), (0.92, 0.4), (XMAX + 0.1, 0.46), (XMAX + 0.1, hz + 0.05)]), '#1e2448', '#141a34', 0.4, hz)
    cast = '#141830'
    cv.over(cast, union(rect(0.77, 0.3, 0.92, 0.42), rect(0.75, 0.25, 0.8, 0.42), rect(0.88, 0.27, 0.93, 0.42), rect(0.82, 0.22, 0.86, 0.3)))
    cv.over(cast, union(*[rect(x, 0.235, x + 0.012, 0.25) for x in (0.75, 0.774, 0.82, 0.844, 0.88, 0.904)]))
    lit_windows(cv, 0.77, 0.92, 0.32, 0.4, 5, 2, rng, '#ffc060', p=0.5, glow=0.5)
    # the walled town in the valley
    layer(cv, below(ridge(rng, 0.6, 0.012, cells=4)), '#26284a', '#1a1c34', 0.56, 0.7)
    wall_c = '#3a3a56'
    cv.shape(rect(0.14, 0.53, 0.7, 0.6), wall_c, bevel=0.004, gloss=0.1, shadow=0.2, outline=0.5)
    cv.over(wall_c, union(*[rect(x, 0.52, x + 0.014, 0.535) for x in np.arange(0.14, 0.7, 0.028)]))
    for x in (0.14, 0.32, 0.56, 0.7):
        cv.shape(rect(x - 0.022, 0.48, x + 0.022, 0.6), '#40405e', bevel=0.004, gloss=0.1, shadow=0.2, outline=0.5)
        cv.shape(poly([(x - 0.028, 0.48), (x, 0.43), (x + 0.028, 0.48)]), '#5a3a3a', bevel=0.003, gloss=0.1, shadow=0.1, outline=0.5)
    for k in range(12):
        x = 0.18 + k * 0.042 + 0.01 * rng.random()
        h = 0.03 + 0.03 * rng.random()
        cv.shape(poly([(x - 0.022, 0.53), (x - 0.022, 0.53 - h * 0.5), (x, 0.53 - h), (x + 0.022, 0.53 - h * 0.5), (x + 0.022, 0.53)]), '#4a3a4a', bevel=0.003, gloss=0.1, shadow=0.2, outline=0.5)
    lit_windows(cv, 0.16, 0.68, 0.545, 0.59, 14, 1, rng, '#ffc870', p=0.45, glow=0.4)
    # the church and its bell tower, the bell in the arch
    cv.shape(rect(0.38, 0.4, 0.52, 0.53), '#4a4a68', bevel=0.004, gloss=0.1, shadow=0.3, outline=0.5)
    cv.shape(poly([(0.37, 0.4), (0.45, 0.34), (0.53, 0.4)]), '#3a2e3e', bevel=0.004, gloss=0.1, shadow=0.1, outline=0.5)
    tx = 0.43
    cv.shape(rect(tx - 0.035, 0.22, tx + 0.035, 0.53), lmix('#6a6a88', '#3a3a52', hmask(tx - 0.035, tx + 0.035)), bevel=0.006, gloss=0.15, shadow=0.35, outline=0.55, grad=0)
    cv.shape(poly([(tx - 0.042, 0.22), (tx, 0.1), (tx + 0.042, 0.22)]), '#3a2e3e', bevel=0.004, gloss=0.2, shadow=0.1, outline=0.55)
    belfry = union(rect(tx - 0.022, 0.255, tx + 0.022, 0.31), ell(tx, 0.255, 0.022, 0.022))
    cv.over(vgrad('#2a2030', '#140e18', 0.23, 0.31), belfry)
    cv.add('#ffb050', belfry * 0.25)
    bell = union(poly([(tx - 0.013, 0.258), (tx + 0.013, 0.258), (tx + 0.02, 0.29), (tx - 0.02, 0.29)]), ell(tx, 0.258, 0.013, 0.008), ell(tx, 0.29, 0.021, 0.005))
    cv.shape(bell, '#f0b848', bevel=0.006, gloss=0.8, shadow=0.2, outline=0.5)
    cv.add('#ffe0a0', rmask(tx, 0.28, 0.12) ** 2 * 0.25)
    cv.over('#ffc870', rect(tx - 0.008, 0.36, tx + 0.008, 0.39))
    # the hillside in front
    hs = below(ridge(rng, 0.66, 0.02, cells=3) - np.clip((0.5 - XN[0]) * 0.2, 0, 0.2))
    layer(cv, hs, '#2a3a2a', '#141c14', 0.5, 1.0, tex=noise(rng, 24, 3), tk=0.3)
    # the monastery wall at the left with the scriptorium window
    mw = rect(XMIN - 0.1, 0.32, 0.38, 1.1)
    tex = lmix('#6a6058', '#3a342e', noise(rng, 10, 3)) * bump(rng, 9, 3, -0.3, -1, 0.3)[..., None]
    cv.shape(mw, np.clip(tex, 0, 1), bevel=0.01, gloss=0.1, shadow=0.5, outline=0.6, grad=0)
    jh = np.clip(1 - np.minimum((YN / 0.05) % 1, 1 - (YN / 0.05) % 1) / 0.08, 0, 1)
    jv = np.clip(1 - np.minimum((XN / 0.09 + np.floor(YN / 0.05) * 0.5) % 1, 1 - (XN / 0.09 + np.floor(YN / 0.05) * 0.5) % 1) / 0.05, 0, 1)
    cv.mul(mw * np.maximum(jh, jv), 0.35)
    cv.add('#ffb060', mw * rmask(0.22, 0.66, 0.35) ** 2 * 0.35)
    wx0, wx1, wy0, wy1 = 0.1, 0.32, 0.5, 0.86
    win = union(rect(wx0, wy0, wx1, wy1), ell((wx0 + wx1) / 2, wy0, (wx1 - wx0) / 2, 0.08) * band(-1, wy0))
    cv.over(vgrad('#6a3a1c', '#3a200e', wy0 - 0.08, wy1), win)
    cv.add('#ffb050', win * rmask(0.25, 0.68, 0.3) ** 1.5 * 0.7)
    # the monk at his desk, writing square notes on four red lines
    person(cv, 0.15, 0.9, 0.36, d=1, arms=([(0.1, -0.6), (0.2, -0.5)], [(0.14, -0.6), (0.24, -0.5)]), robe=True, lean=0.25,
           cloth='#5a3a24', skin='#c08a5a', hat='hood', hatc='#4a2e1c', hair=None, sh=0.3, lit=('#ffb050', 1.0, 0.2, 0.35))
    desk = poly([(0.17, 0.72), (0.31, 0.68), (0.33, 0.73), (0.19, 0.775)])
    cv.shape(desk, '#7a4a24', bevel=0.006, gloss=0.3, shadow=0.4, outline=0.55)
    page = poly([(0.2, 0.715), (0.3, 0.687), (0.312, 0.72), (0.212, 0.748)])
    cv.shape(page, '#f8ecd0', bevel=0.002, gloss=0.1, shadow=0.1, outline=0.45, ow=0.004)
    for k in range(4):
        t = 0.2 + k * 0.2
        p0 = (0.2 + 0.012 * t, 0.715 + 0.033 * t)
        p1 = (0.3 + 0.012 * t, 0.687 + 0.033 * t)
        cv.over('#c81e1e', line([p0, p1], 0.0025))
    for k in range(6):
        u = 0.15 + k * 0.13
        v = [0.3, 0.5, 0.7, 0.5, 0.3, 0.7][k]
        x, y = 0.2 + 0.1 * u + 0.012 * v, 0.715 - 0.028 * u + 0.033 * v
        cv.over('#141014', rect(x - 0.004, y - 0.004, x + 0.004, y + 0.004))
    cv.shape(rect(0.28, 0.62, 0.29, 0.68), '#f8f0d8', bevel=0.002, gloss=0.3, shadow=0.2, outline=0.4)
    K.flame(cv, 0.285, 0.625, 0.04, glow=True)
    cv.add('#ffc060', rmask(0.285, 0.6, 0.18) ** 2 * 0.5)
    cv.shape(sub(union(rect(wx0 - 0.02, wy0, wx1 + 0.02, wy1 + 0.02), ell((wx0 + wx1) / 2, wy0, (wx1 - wx0) / 2 + 0.02, 0.1) * band(-1, wy0)), win),
             '#8a8070', bevel=0.008, gloss=0.2, shadow=0.3, outline=0.55)
    cv.shape(rect(wx0 - 0.03, wy1, wx1 + 0.03, wy1 + 0.03), '#9a9080', bevel=0.006, gloss=0.2, shadow=0.4, outline=0.55)
    return fin(cv)


# ============================================================== EVENT 4. RENAISSANCE - the workshop of the new age
@reg
def hz_age_renaissance():
    cv = Canvas(6004)
    rng = cv.rng
    # the room
    cv.fill(lmix('#6a4224', '#2a180c', np.clip(vmask(0.0, 1.0) * 0.4 + hmask(0.6, 0.0) * 0.6, 0, 1)))
    cv.mul(rect(0, 0, 1, 1) * (1 - noise(rng, 8, 3)) * 0.2, 1)
    # the window and the view
    wx0, wx1, wy0, wy1 = 0.46, 0.92, 0.18, 0.6
    win = union(rect(wx0, wy0, wx1, wy1), ell((wx0 + wx1) / 2, wy0, (wx1 - wx0) / 2, 0.1) * band(-1, wy0))
    view = Canvas(6014)
    view.fill(vstops([(0.05, '#3a7ad0'), (0.35, '#a8d0f0'), (0.47, '#f8e8c0')]))
    cv.over(view.img, win)
    layer(cv, win * below(ridge(rng, 0.44, 0.02, cells=4)), '#8aa0a8', '#9aa8a0', 0.4, 0.48)
    cv.over(vgrad('#3a8ac8', '#1a5a98', 0.5, wy1), win * band(0.5, 1))
    cv.add('#ffffff', win * band(0.5, 1) * np.clip(np.sin(YN * 300 + XN * 20) - 0.7, 0, 1) * 0.6)
    # city on the far shore: roofs, a bell tower and the great dome
    city = win * band(-1, 0.505)
    for k in range(10):
        x = wx0 + 0.02 + k * 0.045
        h = 0.03 + 0.03 * rng.random()
        cv.shape(rect(x, 0.505 - h, x + 0.04, 0.505) * city, ['#e8c8a0', '#d8a878', '#f0d8b8'][k % 3], bevel=0.003, gloss=0.1, shadow=0.15, outline=0.4)
        cv.shape(poly([(x - 0.004, 0.505 - h), (x + 0.02, 0.505 - h - 0.015), (x + 0.044, 0.505 - h)]) * city, '#b8583a', bevel=0.002, gloss=0.1, shadow=0.1, outline=0.4)
    dx_, db = 0.6, 0.46
    cv.shape(rect(dx_ - 0.07, db - 0.04, dx_ + 0.07, db + 0.045) * city, '#efe0c4', bevel=0.004, gloss=0.2, shadow=0.2, outline=0.45)
    cv.shape(rect(dx_ - 0.05, db - 0.07, dx_ + 0.05, db - 0.04) * city, '#e8d4b4', bevel=0.004, gloss=0.2, shadow=0.2, outline=0.45)
    dm = ell(dx_, db - 0.07, 0.055, 0.08) * band(-1, db - 0.07)
    cv.shape(dm * city, lmix('#e0784a', '#9a3a20', hmask(dx_ - 0.05, dx_ + 0.06)), bevel=0.01, gloss=0.3, shadow=0.2, outline=0.5, grad=0)
    cv.over('#f8f0e0', lines([[(dx_ + 0.055 * f, db - 0.07), (dx_ + 0.012 * f, db - 0.145)] for f in (-0.6, 0.0, 0.6)], 0.003) * dm)
    cv.shape(rect(dx_ - 0.008, db - 0.175, dx_ + 0.008, db - 0.145) * city, '#f8f0e0', bevel=0.003, gloss=0.3, shadow=0.1, outline=0.4)
    cv.shape(rect(0.75, 0.34, 0.775, 0.505) * city, '#e8d4b4', bevel=0.003, gloss=0.2, shadow=0.2, outline=0.45)
    cv.shape(poly([(0.748, 0.34), (0.7625, 0.31), (0.777, 0.34)]) * city, '#b8583a', bevel=0.002, shadow=0, outline=0.4)
    # the caravel under sail in the harbour
    sx, sb = 0.82, 0.56
    cv.shape(poly([(sx - 0.06, sb - 0.025), (sx + 0.06, sb - 0.03), (sx + 0.045, sb), (sx - 0.045, sb)]) * win, '#5a3218', bevel=0.004, gloss=0.3, shadow=0.2, outline=0.5)
    for (mx, h, w) in ((sx - 0.025, 0.08, 0.04), (sx + 0.015, 0.1, 0.05)):
        cv.shape(poly([(mx, sb - 0.025 - h), (mx - w, sb - 0.035), (mx + 0.004, sb - 0.035)]) * win, '#fbf6ea', bevel=0.004, gloss=0.2, shadow=0.15, outline=0.45)
    # window frame and sill, light falling into the room
    cv.add('#ffe0a0', poly([(wx0, wy0), (wx1, wy0), (0.6, 1.0), (0.0, 1.0)]) * vmask(0.3, 1.0) * 0.18)
    frame = sub(union(rect(wx0 - 0.025, wy0, wx1 + 0.025, wy1 + 0.02), ell((wx0 + wx1) / 2, wy0, (wx1 - wx0) / 2 + 0.025, 0.125) * band(-1, wy0)), win)
    cv.shape(frame, '#c8a878', bevel=0.008, gloss=0.2, shadow=0.4, outline=0.55)
    cv.shape(rect((wx0 + wx1) / 2 - 0.006, wy0 - 0.09, (wx0 + wx1) / 2 + 0.006, wy1), '#5a3a1c', bevel=0.003, gloss=0.3, shadow=0.3, outline=0.5)
    # easel with a canvas at the left
    stick(cv, (0.1, 0.7), (0.2, 0.12), 0.016, '#6a4020', sh=0.3)
    stick(cv, (0.36, 0.7), (0.24, 0.12), 0.016, '#6a4020', sh=0.3)
    cnv = rect(0.08, 0.2, 0.38, 0.52)
    cv.shape(cnv, '#e8d8b0', bevel=0.006, gloss=0.1, shadow=0.5, outline=0.6)
    cv.over(vgrad('#6a8ab0', '#d8c098', 0.22, 0.4), rect(0.1, 0.22, 0.36, 0.4))
    cv.over('#6a7a4a', poly([(0.1, 0.4), (0.2, 0.33), (0.3, 0.37), (0.36, 0.34), (0.36, 0.5), (0.1, 0.5)]))
    cv.over('#4a6a3a', poly([(0.1, 0.44), (0.18, 0.4), (0.26, 0.43), (0.36, 0.41), (0.36, 0.5), (0.1, 0.5)]))
    cv.over('#5a4028', rect(0.285, 0.32, 0.293, 0.42))
    cv.over('#3a5a2a', ell(0.289, 0.31, 0.03, 0.035))
    cv.over('#c8a060', poly([(0.17, 0.5), (0.21, 0.4), (0.23, 0.4), (0.25, 0.5)]))
    cv.over('#f8f0d8', ell(0.16, 0.27, 0.02, 0.01) * 0.7)
    stick(cv, (0.06, 0.53), (0.4, 0.53), 0.016, '#6a4020', sh=0.3)
    # the table
    tbl = poly([(XMIN - 0.1, 0.66), (XMAX + 0.1, 0.62), (XMAX + 0.1, 1.1), (XMIN - 0.1, 1.1)])
    cv.shape(tbl, lmix('#a8703a', '#5a3418', vmask(0.62, 1.0)), bevel=0.008, gloss=0.2, shadow=0.5, outline=0.55, grad=0)
    cv.mul(tbl * lines([[(XMIN, 0.7 + 0.06 * k), (XMAX, 0.66 + 0.06 * k)] for k in range(6)], 0.003), 0.25)
    cv.add('#ffd890', tbl * rmask(0.5, 0.72, 0.5) ** 2 * 0.3)
    # anatomical study of a hand
    sh_ = rot(rect(0.08, 0.67, 0.44, 0.92), 6, 0.26, 0.8)
    cv.shape(sh_, '#f2e2bc', bevel=0.004, gloss=0.05, shadow=0.4, outline=0.5)
    hm = hand_mask(0.24, 0.8, 0.13, ang=-30)
    edge = np.clip(hm - shift(blur(hm, 0.002), 0.0, 0.0) * 0 - sub(hm, grow(sub(hm, hm), 0)) * 0, 0, 1)
    ol_ = np.clip(grow(hm, 0.004) - hm, 0, 1)
    cv.over('#8a5a30', ol_ * sh_ * 0.9)
    cv.over('#a8784a', hm * np.clip(np.sin((XN - YN) * 260) - 0.4, 0, 1) * sh_ * 0.5)
    hm2 = hand_mask(0.38, 0.77, 0.07, ang=20)
    cv.over('#8a5a30', np.clip(grow(hm2, 0.003) - hm2, 0, 1) * sh_ * 0.8)
    cv.over('#8a5a30', lines([scribble(rng, 0.33, 0.86 + 0.016 * k, 0.42, 0.002) for k in range(2)], 0.002) * sh_ * 0.6)
    # brass compass lying across it
    hx, hy = 0.42, 0.7
    stick(cv, (hx, hy), (0.3, 0.9), 0.012, '#e0b040', gloss=0.8, sh=0.4)
    stick(cv, (hx, hy), (0.36, 0.93), 0.012, '#d0a038', gloss=0.8, sh=0.4)
    knob(cv, hx, hy, 0.018, '#f0c860', gloss=0.9)
    # the open ledger of figures
    ML, MR, pl, pr = open_book(cv, 0.72, 0.7, 0.92, 0.17, dip=0.02, bulge=0.02, slant=0.03, page='#f6ecd0', cover='#5a2a1a', block=0.016, pad=0.012, sh=0.45)
    for M in (ML, MR):
        for col_u in ((0.12, 0.42), (0.55, 0.85)):
            ls = []
            for i in range(7):
                v = 0.12 + i * 0.11
                pts = []
                u = col_u[0]
                while u < col_u[1]:
                    pts.append([M(u, v - 0.03), M(u + 0.02, v + 0.03)])
                    u += 0.06
                ls += pts
            cv.over('#4a3424', lines(ls, 0.0025) * 0.75)
    # inkwell and quill
    cv.shape(union(ell(0.56, 0.72, 0.03, 0.012), rect(0.53, 0.68, 0.59, 0.72)), '#1a1a22', bevel=0.008, gloss=0.6, shadow=0.4, outline=0.55)
    cv.shape(ribbon([(0.565, 0.69), (0.6, 0.6), (0.64, 0.52)], 0.004, 0.024), '#f4f0e8', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.5)
    return fin(cv)


# ============================================================== EVENT 5. INDUSTRIAL - smoke and steam
@reg
def hz_age_industrial():
    cv = Canvas(6005)
    rng = cv.rng
    cv.fill(vstops([(0.0, '#2a1e22'), (0.25, '#5a3428'), (0.45, '#b85a2a'), (0.58, '#f09040')]))
    cv.add('#ffb050', rmask(0.62, 0.6, 0.5) ** 2 * 0.5)
    wind_clouds(cv, rng, 0.05, 0.34, '#3a2a28', '#a8603a', th=0.48, a=0.7)
    # mills and a forest of chimneys
    for k in range(14):
        x = XMIN + 0.02 + k * 0.11 + 0.03 * rng.random()
        h = 0.2 + 0.18 * rng.random()
        w = 0.02 + 0.01 * rng.random()
        cv.shape(rect(x - w / 2, 0.6 - h, x + w / 2, 0.62), lmix('#6a2a1a', '#3a1810', hmask(x - w / 2, x + w / 2)), bevel=0.003, gloss=0.1, shadow=0.2, outline=0.5, grad=0)
        cv.shape(rect(x - w / 2 - 0.005, 0.6 - h, x + w / 2 + 0.005, 0.6 - h + 0.012), '#2a1410', bevel=0.002, shadow=0, outline=0.4)
        smoke(cv, rng, x, 0.6 - h - 0.005, 0.16 + 0.1 * rng.random(), w=0.012, drift=0.14, col='#3a2a2a', a=0.65)
    for (x0, x1, h) in ((XMIN - 0.1, 0.2, 0.12), (0.18, 0.5, 0.16), (0.5, 0.78, 0.13), (0.78, XMAX + 0.1, 0.15)):
        cv.shape(rect(x0, 0.62 - h, x1, 0.64), '#5a2a1c', bevel=0.004, gloss=0.1, shadow=0.3, outline=0.5)
        cv.shape(poly([(x0, 0.62 - h), ((x0 + x1) / 2, 0.62 - h - 0.04), (x1, 0.62 - h)]), '#3a2018', bevel=0.003, shadow=0.1, outline=0.5)
        lit_windows(cv, x0 + 0.01, x1 - 0.01, 0.62 - h + 0.02, 0.62, int((x1 - x0) / 0.025), 3, rng, '#ffc060', p=0.7, glow=0.6)
    # the stone viaduct with a train crossing
    vy = 0.38
    vi = sub(rect(XMIN - 0.1, vy, XMAX + 0.1, 0.64), union(*[ell(x, 0.5, 0.045, 0.06) * band(-1, 0.5) for x in np.arange(XMIN, XMAX + 0.1, 0.12)],
                                                         *[rect(x - 0.045, 0.5, x + 0.045, 0.65) for x in np.arange(XMIN, XMAX + 0.1, 0.12)]))
    cv.shape(vi, lmix('#7a6a62', '#4a3e3a', vmask(vy, 0.64)), bevel=0.006, gloss=0.1, shadow=0.4, outline=0.55, grad=0)
    cv.add('#ffa050', vi * vmask(vy, 0.64) * 0.2)
    cv.shape(rect(XMIN - 0.1, vy - 0.015, XMAX + 0.1, vy + 0.008), '#5a4a44', bevel=0.003, shadow=0.2, outline=0.5)
    tx = 0.42
    for k in range(4):
        x = tx - 0.14 - k * 0.13
        cv.shape(rrect(x - 0.06, vy - 0.07, x + 0.06, vy - 0.01, 0.01), '#3a1e1a', bevel=0.006, gloss=0.3, shadow=0.2, outline=0.55)
        lit_windows(cv, x - 0.05, x + 0.05, vy - 0.06, vy - 0.035, 4, 1, rng, '#ffd080', p=0.9, glow=0.4)
    loco = union(rect(tx - 0.08, vy - 0.075, tx + 0.04, vy - 0.02), rect(tx - 0.08, vy - 0.1, tx - 0.03, vy - 0.07),
                 rrect(tx - 0.03, vy - 0.07, tx + 0.07, vy - 0.025, 0.02), rect(tx + 0.04, vy - 0.11, tx + 0.058, vy - 0.06))
    cv.shape(loco, '#14100e', bevel=0.006, gloss=0.5, shadow=0.3, outline=0.6)
    cv.over('#c8302a', rect(tx - 0.08, vy - 0.03, tx + 0.07, vy - 0.022))
    cv.over('#ffe0a0', ell(tx + 0.07, vy - 0.045, 0.008))
    cv.glow(ell(tx + 0.07, vy - 0.045, 0.01), '#ffd080', 0.03, 0.8)
    for x in (tx - 0.06, tx - 0.02, tx + 0.02, tx + 0.055):
        knob(cv, x, vy - 0.018, 0.014, '#2a2420', gloss=0.4, sh=0)
    es = [(tx + 0.05 - 0.04 * i - 0.02 * rng.random(), vy - 0.13 - 0.035 * i + 0.01 * rng.random(), 0.03 + 0.012 * i, 0.025 + 0.008 * i) for i in range(8)]
    st = blur(ells(es), 0.006)
    cv.shape(np.clip(st * 1.4, 0, 1), lmix('#ffffff', '#c8b0a8', vmask(0.15, 0.35)), bevel=0.02, depth=0.6, gloss=0.2, shadow=0.2, outline=0.15)
    # the street and the mill gate
    cv.over(vgrad('#4a3830', '#1e1612', 0.64, 1.0), band(0.64, 1.1))
    cob = np.clip(1 - np.minimum((XN * 40 + np.floor(YN * 40) * 0.5) % 1, 1 - (XN * 40 + np.floor(YN * 40) * 0.5) % 1) / 0.12, 0, 1)
    cv.mul(band(0.66, 1.1) * np.maximum(cob, np.clip(1 - np.minimum((YN * 40) % 1, 1 - (YN * 40) % 1) / 0.15, 0, 1)) * 0.35, 1)
    for gx in (0.06, 0.6):
        cv.shape(rect(gx - 0.035, 0.44, gx + 0.035, 0.84), lmix('#8a3a24', '#4a1c12', hmask(gx - 0.035, gx + 0.035)), bevel=0.006, gloss=0.2, shadow=0.45, outline=0.6, grad=0)
        cv.shape(rect(gx - 0.045, 0.42, gx + 0.045, 0.45), '#7a6a62', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.55)
    gate = union(arc(0.33, 0.52, 0.24, 0.07, 180, 360, 0.012), rect(0.09, 0.52, 0.57, 0.53),
                 *[rect(x - 0.003, 0.48 - 0.06 * math.sin(math.pi * (x - 0.09) / 0.48) * 0, x + 0.003, 0.84) for x in np.arange(0.12, 0.57, 0.04)])
    gate = gate * band(0.44, 0.84)
    cv.add('#ffa040', rect(0.09, 0.53, 0.57, 0.84) * 0.25)
    cv.shape(gate, '#1a1614', bevel=0.003, gloss=0.4, shadow=0.3, outline=0.5)
    # the crowd of workers and children at the gate
    crowd = [(0.12, 0.3, 1, '#4a4a5a', 'flatcap', '#2a2a30'), (0.2, 0.22, 1, '#8a5a3a', None, '#3a2414'), (0.27, 0.31, 1, '#5a4a3a', 'flatcap', '#3a3028'),
             (0.35, 0.21, -1, '#6a3a3a', None, '#1e140c'), (0.42, 0.3, -1, '#3a4a5a', 'flatcap', '#2a2a30'), (0.5, 0.29, 1, '#6a5a4a', None, '#2a1a10'),
             (0.33, 0.19, 1, '#8a6a4a', None, '#5a3a1c')]
    for (x, s, d, c, hat, hc) in sorted(crowd, key=lambda t: t[1]):
        b = 0.92 if s > 0.25 else 0.94
        person(cv, x, b, s, d=d, cloth=c, skin='#c09070', hat=hat, hatc='#2a2420', hair='short' if hat is None else None, hairc=hc,
               robe=True if (s < 0.25 and x < 0.3) else False, legc='#2a2420', sh=0.3, rimc='#ffa050', rl=(0.6, -0.6), ra=0.5)
    # the reformer in a top hat taking notes
    rx_, rb = 0.8, 0.94
    res = person(cv, rx_, rb, 0.4, d=-1, arms=([(0.06, -0.6), (0.14, -0.52)], [(0.08, -0.58), (0.15, -0.55)]), cloth='#1a1a22', skin='#d8a888',
                 hat=None, hair='short', hairc='#3a2a1a', beard='full', beardc='#4a3424', legc='#1a1a22', sh=0.35, rimc='#ffb060', rl=(-0.8, -0.4), ra=0.6)
    hxh, hyh, hr = res['head']
    cv.shape(union(rect(hxh - hr * 0.85, hyh - hr * 2.6, hxh + hr * 0.85, hyh - hr * 0.55), ell(hxh, hyh - hr * 0.55, hr * 1.5, hr * 0.28)), '#0e0e12', bevel=0.004, gloss=0.5, shadow=0.1, outline=0.5)
    cv.shape(rect(rx_ - 0.075, 0.69, rx_ - 0.035, 0.73), '#f2ead8', bevel=0.003, gloss=0.1, shadow=0.2, outline=0.5)
    return fin(cv)


# ============================================================== EVENT 6. ATOMIC - the voice in every home
@reg
def hz_age_atomic():
    cv = Canvas(6006)
    rng = cv.rng
    # wallpaper and floor
    cv.fill(lmix('#5a4a32', '#2a2014', vmask(0.0, 0.75)))
    pat = (np.sin(XN * 60) * np.sin(YN * 60) > 0.5).astype(np.float32)
    cv.over('#7a6440', blur(pat, 0.002) * band(-1, 0.72) * 0.3)
    cv.over(vgrad('#4a2a18', '#2a160c', 0.72, 1.0), band(0.72, 1.1))
    cv.shape(rect(XMIN - 0.1, 0.71, XMAX + 0.1, 0.735), '#3a2214', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.5)
    # the window on the night street
    wx0, wx1, wy0, wy1 = 0.52, 0.92, 0.12, 0.56
    win = rect(wx0, wy0, wx1, wy1)
    cv.over(vstops([(wy0, '#060c28'), (0.4, '#1a2a5a'), (wy1, '#2a3a6a')]), win)
    starfield(cv, 40, wy0, 0.3, region=lambda x, y: wx0 < x < wx1)
    # the laboratory on the horizon, its windows glowing
    cv.over('#0a0e1e', win * below(ridge(rng, 0.36, 0.01, cells=3)))
    cv.shape(rect(0.6, 0.29, 0.8, 0.36) * win, '#141a30', bevel=0.003, gloss=0.1, shadow=0, outline=0.4)
    cv.shape(ell(0.7, 0.29, 0.045, 0.04) * band(-1, 0.29) * win, '#1a2038', bevel=0.004, gloss=0.2, shadow=0, outline=0.4)
    lit_windows(cv, 0.61, 0.79, 0.3, 0.355, 10, 2, rng, '#a8e8ff', p=0.8, glow=0.7)
    cv.add('#60c0ff', rmask(0.7, 0.3, 0.14) ** 2 * 0.35 * win)
    # the street with a passing tram
    cv.over('#1a1e2e', rect(wx0, 0.4, wx1, wy1) * win)
    cv.over('#2a2a3a', rect(wx0, 0.5, wx1, wy1) * win)
    for x in (0.58, 0.86):
        cv.shape(rect(x - 0.004, 0.36, x + 0.004, 0.5) * win, '#0e1018', bevel=0, shadow=0, outline=0.3)
        cv.glow(ell(x, 0.36, 0.008) * win, '#ffe090', 0.03, 0.9)
    tram = rrect(0.62, 0.42, 0.84, 0.5, 0.012) * win
    cv.shape(tram, '#b83a2a', bevel=0.006, gloss=0.4, shadow=0.2, outline=0.5)
    cv.over('#e8d8b0', rect(0.62, 0.46, 0.84, 0.47) * win)
    lit_windows(cv, 0.63, 0.83, 0.425, 0.455, 8, 1, rng, '#ffe090', p=1.0, w=0.7, h=0.8, glow=0.6)
    cv.shape(line([(0.7, 0.42), (0.76, 0.33)], 0.003) * win, '#0e0e12', bevel=0, shadow=0, outline=0.2)
    cv.over('#0e0e12', rect(wx0, 0.33, wx1, 0.333) * win)
    # window frame and curtains
    cv.shape(sub(rect(wx0 - 0.02, wy0 - 0.02, wx1 + 0.02, wy1 + 0.02), win), '#e8dcc0', bevel=0.006, gloss=0.3, shadow=0.4, outline=0.55)
    cv.shape(union(rect((wx0 + wx1) / 2 - 0.006, wy0, (wx0 + wx1) / 2 + 0.006, wy1), rect(wx0, 0.3, wx1, 0.31)), '#e8dcc0', bevel=0.003, gloss=0.3, shadow=0.3, outline=0.5)
    for (x0, x1) in ((wx0 - 0.07, wx0 + 0.02), (wx1 - 0.02, wx1 + 0.06)):
        cur = rect(x0, wy0 - 0.04, x1, 0.62)
        cv.shape(cur, lmix('#8a2a2a', '#4a1414', np.clip(0.5 + 0.5 * np.sin(XN * 120), 0, 1)), bevel=0.006, gloss=0.2, shadow=0.45, outline=0.55, grad=0)
    # the lamp light
    lx, ly = 0.1, 0.3
    stick(cv, (lx, 0.33), (lx, 0.86), 0.012, '#3a2a1a', sh=0.3)
    cv.shape(rect(lx - 0.05, 0.85, lx + 0.05, 0.87), '#3a2a1a', bevel=0.003, shadow=0.3, outline=0.5)
    cv.add('#ffd080', rmask(lx, 0.36, 0.55) ** 2 * 0.55)
    cv.shape(poly([(lx - 0.05, 0.34), (lx - 0.03, 0.24), (lx + 0.03, 0.24), (lx + 0.05, 0.34)]), '#f8d890', bevel=0.008, gloss=0.3, shadow=0.3, outline=0.5)
    cv.add('#fff0c0', poly([(lx - 0.05, 0.34), (lx - 0.03, 0.24), (lx + 0.03, 0.24), (lx + 0.05, 0.34)]) * 0.5)
    # the walnut console radio: fretted grille above, glowing dial below
    rx0, rx1, ry0, ry1 = 0.2, 0.46, 0.44, 0.8
    rad = union(rect(rx0, ry0 + 0.05, rx1, ry1), ell((rx0 + rx1) / 2, ry0 + 0.05, (rx1 - rx0) / 2, 0.05) * band(-1, ry0 + 0.05))
    cv.shape(rad, lmix('#a8642e', '#4a2410', hmask(rx0, rx1)), bevel=0.014, gloss=0.5, shadow=0.55, outline=0.6, grad=0)
    cv.mul(rad * lines([[(x, ry0), (x + 0.01, ry1)] for x in np.arange(rx0, rx1, 0.02)], 0.003), 0.15)
    gx0, gx1, gy0, gy1 = rx0 + 0.035, rx1 - 0.035, ry0 + 0.045, 0.64
    grille = union(rect(gx0, gy0 + 0.02, gx1, gy1), ell((gx0 + gx1) / 2, gy0 + 0.02, (gx1 - gx0) / 2, 0.03) * band(-1, gy0 + 0.02))
    cv.over('#d8b070', grille)
    cv.add('#ffd080', grille * 0.15)
    fret = lines([[((gx0 + gx1) / 2, gy1), ((gx0 + gx1) / 2 + 0.11 * math.cos(t), gy1 + 0.11 * math.sin(t))] for t in np.linspace(math.pi * 1.1, math.pi * 1.9, 7)], 0.012)
    cv.shape(fret * grille, '#7a3e1a', bevel=0.004, gloss=0.4, shadow=0.2, outline=0.4)
    dial = rrect(rx0 + 0.04, 0.665, rx1 - 0.04, 0.705, 0.012)
    cv.glow(dial, '#ffb040', 0.035, 0.9)
    cv.shape(dial, '#ffd890', bevel=0.006, gloss=0.6, shadow=0, outline=0.55)
    cv.over('#c0301e', rect((rx0 + rx1) / 2 + 0.02, 0.668, (rx0 + rx1) / 2 + 0.025, 0.702))
    cv.mul(dial * lines([[(x, 0.68), (x, 0.69)] for x in np.arange(rx0 + 0.05, rx1 - 0.05, 0.018)], 0.002), 0.4)
    for x in (rx0 + 0.05, (rx0 + rx1) / 2, rx1 - 0.05):
        knob(cv, x, 0.745, 0.014, '#2a1408', gloss=0.6)
    for x in (rx0 + 0.02, rx1 - 0.02):
        stick(cv, (x, ry1), (x, ry1 + 0.05), 0.016, '#3a1c0c', sh=0.3)
    cv.add('#ffc060', rmask((rx0 + rx1) / 2, 0.66, 0.32) ** 2 * 0.3)
    # the family: father in his armchair, mother on a chair, a child on the rug
    cv.shape(ell(0.48, 0.86, 0.3, 0.06), '#7a2a24', bevel=0.006, gloss=0.1, shadow=0.2, outline=0.4)
    cv.mul(ring(0.48, 0.86, 0.25, 0.045, 0.006), 0.4)
    ac = '#3a5a4a'
    cv.shape(rrect(0.66, 0.52, 0.86, 0.8, 0.04), ac, bevel=0.02, gloss=0.3, shadow=0.5, outline=0.55)
    seated(cv, 0.76, 0.68, 0.86, 0.36, d=-1, arms=([(0.73, 0.6), (0.68, 0.66)], [(0.72, 0.6), (0.66, 0.65)]), cloth='#3a3a4a', skin='#d8a888',
           hair='short', hairc='#3a2a1a', legc='#2a2a34', sh=0.35, lit=('#ffd080', -1.0, -0.2, 0.25))
    cv.shape(rrect(0.64, 0.66, 0.7, 0.82, 0.02), ac, bevel=0.015, gloss=0.3, shadow=0.3, outline=0.55)
    cv.shape(rrect(0.84, 0.6, 0.9, 0.82, 0.02), darken(ac, 0.2), bevel=0.015, gloss=0.3, shadow=0.2, outline=0.55)
    cv.shape(rect(0.5, 0.7, 0.6, 0.73), '#6a3a1c', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.5)
    stick(cv, (0.51, 0.73), (0.51, 0.86), 0.01, '#5a3018', sh=0.2)
    stick(cv, (0.59, 0.73), (0.59, 0.86), 0.01, '#5a3018', sh=0.2)
    seated(cv, 0.555, 0.7, 0.86, 0.34, d=-1, arms=([(0.53, 0.6), (0.49, 0.67)], [(0.52, 0.61), (0.48, 0.68)]), cloth='#3a6a9a', skin='#e0b090',
           hair='bun', hairc='#5a3a1c', legc='#e0b090', sh=0.35, lit=('#ffd080', -1.0, -0.2, 0.25))
    cv.shape(poly([(0.49, 0.7), (0.6, 0.7), (0.62, 0.79), (0.47, 0.79)]), '#3a6a9a', bevel=0.008, gloss=0.2, shadow=0.2, outline=0.5)
    # the child sitting cross-legged facing the radio
    cx_, cb = 0.42, 0.9
    figure(cv, (cx_ + 0.005, cb - 0.15), (cx_, cb - 0.04), 0.2, arms=([(cx_ - 0.03, cb - 0.09), (cx_ - 0.05, cb - 0.06)], [(cx_ - 0.035, cb - 0.1), (cx_ - 0.06, cb - 0.07)]),
           legs=([(cx_ - 0.05, cb - 0.02), (cx_ + 0.03, cb - 0.005)], [(cx_ - 0.06, cb - 0.01), (cx_ + 0.04, cb)]), d=-1, cloth='#c8a040', skin='#e0b090',
           hair='short', hairc='#c89048', legc='#4a4a5a', sh=0.3, lit=('#ffd080', -1.0, -0.2, 0.3))
    return fin(cv)


# ============================================================== EVENT 7. INFORMATION - the connected city
@reg
def hz_age_information():
    cv = Canvas(6007)
    rng = cv.rng
    hz = 0.62
    cv.fill(vstops([(0.0, '#02051a'), (0.4, '#08164a'), (hz, '#1a3a7a')]))
    starfield(cv, 90, 0.03, 0.5, a=np.clip((0.56 - YN) / 0.3, 0, 1))
    milky_way(cv, [(XMIN, 0.35), (0.3, 0.2), (0.7, 0.08), (XMAX, 0.0)], 0.12, a=0.25, dense=40)
    # the space station crossing, with its trail
    sx, sy = 0.72, 0.17
    cv.add('#c8e0ff', blur(line([(0.3, 0.3), (sx - 0.03, sy + 0.005)], 0.004), 0.002) * hmask(0.3, sx) * 0.7)
    cv.glow(ell(sx, sy, 0.012), '#ffffff', 0.03, 0.8)
    cv.shape(union(rect(sx - 0.045, sy - 0.004, sx + 0.045, sy + 0.004), rect(sx - 0.006, sy - 0.014, sx + 0.006, sy + 0.014)), '#e8eef4', bevel=0.003, gloss=0.6, shadow=0, outline=0.3)
    for u in (-0.04, -0.025, 0.025, 0.04):
        cv.shape(rect(sx + u - 0.006, sy - 0.022, sx + u + 0.006, sy + 0.022), '#d8a840', bevel=0.002, gloss=0.6, shadow=0, outline=0.3)
    # the city, windows glowing, threads of light between the towers
    tops = []
    for k in range(22):
        x = XMIN + 0.05 + k * 0.072 + 0.02 * rng.random()
        d_ = abs(x - 0.55)
        h = (0.1 + 0.3 * rng.random() * max(0.2, 1 - d_ * 1.4)) if d_ < 0.6 else 0.06 + 0.05 * rng.random()
        w = 0.035 + 0.025 * rng.random()
        col = ['#0e1a3a', '#122046', '#0a1430'][k % 3]
        cv.shape(rect(x - w / 2, hz - h, x + w / 2, hz + 0.01), lmix(lighten(col, 0.08), col, hmask(x - w / 2, x + w / 2)), bevel=0.003, gloss=0.2, shadow=0.2, outline=0.45, grad=0)
        lit_windows(cv, x - w / 2 + 0.004, x + w / 2 - 0.004, hz - h + 0.01, hz, max(2, int(w / 0.01)), max(3, int(h / 0.014)), rng,
                    ['#a8f0ff', '#fff0b0', '#ffffff'][k % 3], p=0.45, w=0.55, h=0.45, glow=0.3)
        if h > 0.12:
            tops.append((x, hz - h))
            cv.glow(ell(x, hz - h - 0.004, 0.004), '#ff4040', 0.01, 0.8)
    th = []
    for i in range(len(tops)):
        for j in range(i + 1, len(tops)):
            if abs(tops[i][0] - tops[j][0]) < 0.45 and rng.random() < 0.55:
                (x0, y0), (x1, y1) = tops[i], tops[j]
                mid = ((x0 + x1) / 2, min(y0, y1) - 0.05 - 0.1 * abs(x1 - x0))
                th.append(bez((x0, y0), mid, (x1, y1), 24))
    tm = lines(th, 0.003)
    cv.glow(tm, '#30d8ff', 0.012, 0.7)
    cv.add('#c8fbff', tm * 0.9)
    pulses = ells([(p[int(len(p) * rng.random())][0], p[int(len(p) * rng.random())][1], 0.004, 0.004) for p in th[:20]])
    cv.add('#ffffff', pulses)
    # the bay: reflections
    cv.over(vgrad('#0a1838', '#040a1e', hz, 0.76), band(hz + 0.01, 1.1))
    refl = np.flipud(cv.img[:int(hz * U), :, :])
    rh = min(refl.shape[0], int((0.76 - hz) * U))
    tmp = cv.img.copy()
    y0p = int((hz + 0.01) * U)
    tmp[y0p:y0p + rh] = refl[:rh]
    rip = (0.6 + 0.4 * np.sin(YN * 400 + noise(rng, 8, 2) * 6))[..., None]
    cv.img = np.where((band(hz + 0.01, 0.76) > 0.5)[..., None], cv.img * 0.5 + tmp * 0.45 * rip, cv.img)
    # the dark hillside with two watchers
    hs = below(ridge(rng, 0.78, 0.03, cells=3) - np.clip((0.4 - XN[0]) * 0.12, 0, 0.1))
    layer(cv, hs, '#0e1626', '#04070e', 0.7, 1.0, tex=noise(rng, 22, 3), tk=0.3)
    for (x, c) in ((0.2, '#1a2234'), (0.27, '#141c2c')):
        seated(cv, x, 0.79, 0.81, 0.24, d=1, arms=([(x + 0.04, 0.73), (x + 0.07, 0.77)], [(x + 0.03, 0.73), (x + 0.07, 0.775)]), sil=c, rimc='#60b0ff', rl=(0.8, -0.6), ra=0.5)
    cv.glow(ell(0.335, 0.765, 0.006), '#80e0ff', 0.02, 0.8)
    return fin(cv)


# ============================================================== EVENT 8. NANOTECH - a molecule at a time
@reg
def hz_age_nanotech():
    cv = Canvas(6008)
    rng = cv.rng
    hz = 0.5
    cv.fill(vstops([(0.0, '#8ac8d8'), (0.28, '#d8f0f0'), (hz, '#fbfcf4')]))
    cv.over('#ffffff', np.clip((noise(rng, 4, 3) - 0.55) * 3, 0, 1) * vmask(0.45, 0.1) * 0.7)
    cv.add('#fff8e0', rmask(0.36, 0.3, 0.45) ** 2 * 0.5)
    sea = band(hz, 1.1)
    cv.over(vgrad('#7ac8bc', '#14605e', hz, 0.95), sea)
    cv.add('#ffffff', sea * np.clip(np.sin(YN * 300 + noise(rng, 10, 2) * 9) - 0.7, 0, 1) * 0.5 * vmask(0.95, hz))
    cv.add('#fff8e0', sea * rmask(0.36, hz + 0.08, 0.3) ** 2 * 0.4)
    # the shore city on the right, and its reflections
    for k in range(10):
        x = 0.6 + k * 0.065 + 0.02 * rng.random()
        h = 0.12 + 0.22 * rng.random() * (1.2 - abs(x - 0.8))
        w = 0.035 + 0.02 * rng.random()
        tw = rrect(x - w / 2, hz - h, x + w / 2, hz + 0.01, w * 0.45)
        cv.shape(tw, lmix('#ffffff', '#88a8b4', hmask(x - w / 2, x + w / 2)), bevel=0.008, gloss=0.6, shadow=0.15, outline=0.4, grad=0)
        cv.over('#8ad8d0', lines([[(x - w / 2 + 0.004, hz - h + 0.03 + 0.025 * j), (x + w / 2 - 0.004, hz - h + 0.03 + 0.025 * j)] for j in range(int(h / 0.03))], 0.003) * tw * 0.6)
        cv.add('#ffffff', rect(x - w / 2, hz + 0.01, x + w / 2, hz + 0.01 + h * 0.5) * vmask(hz + 0.01 + h * 0.5, hz) * 0.25)
    # floating districts: white platforms with greenery and slender towers
    for (fx, fy, fr) in ((0.1, 0.6, 0.14), (0.42, 0.66, 0.13)):
        cv.over('#0e4a48', ell(fx, fy + fr * 0.24, fr * 1.15, fr * 0.12) * 0.45)
        cv.shape(ell(fx, fy, fr, fr * 0.22), lmix('#ffffff', '#88a8b4', vmask(fy - 0.02, fy + 0.03)), bevel=0.012, gloss=0.6, shadow=0.3, outline=0.45)
        cv.shape(ell(fx, fy - 0.006, fr * 0.8, fr * 0.15), '#6ac890', bevel=0.008, gloss=0.3, shadow=0, outline=0.3)
        for j in range(5):
            x = fx - fr * 0.55 + j * fr * 0.28
            h = 0.06 + 0.1 * rng.random()
            cv.shape(rrect(x - 0.012, fy - h, x + 0.012, fy - 0.01, 0.011), lmix('#ffffff', '#9ab8c0', hmask(x - 0.012, x + 0.012)), bevel=0.006, gloss=0.6, shadow=0.2, outline=0.4, grad=0)
        for j in range(6):
            knob(cv, fx - fr * 0.7 + j * fr * 0.28, fy - 0.012, 0.012, '#3a9a5a', gloss=0.3, sh=0.1)
    # the slender black graphene suspension bridge from the platform to the shore
    deck = 0.53
    t1, t2 = 0.24, 0.58
    for t in (t1, t2):
        cv.shape(union(rect(t - 0.006, 0.2, t - 0.002, deck + 0.05), rect(t + 0.002, 0.2, t + 0.006, deck + 0.05)), '#08080c', bevel=0.002, gloss=0.6, shadow=0.1, outline=0.3)
    cab = [bez((XMIN - 0.05, deck - 0.03), ((XMIN + t1) / 2, deck - 0.02), (t1, 0.2)), bez((t1, 0.2), ((t1 + t2) / 2, deck + 0.12), (t2, 0.2)),
           bez((t2, 0.2), ((t2 + 0.7) / 2, deck - 0.03), (0.72, deck))]
    cv.over('#08080c', lines(cab, 0.004))
    hang = []
    for seg in cab:
        for (x, y) in seg[::2]:
            if y < deck - 0.01:
                hang.append([(x, y), (x, deck)])
    cv.over('#08080c', lines(hang, 0.0015) * 0.7)
    cv.shape(rect(XMIN - 0.1, deck, 0.72, deck + 0.008), '#121216', bevel=0.002, gloss=0.6, shadow=0.2, outline=0.3)
    cv.add('#ffffff', rect(XMIN - 0.1, deck, 0.72, deck + 0.002) * 0.5)
    # the terrace: a glass balustrade, a white lab bench on the right
    cv.add('#e8fffa', band(0.78, 0.9) * 0.18)
    cv.shape(rect(XMIN - 0.1, 0.775, XMAX + 0.1, 0.788), '#e8eef0', bevel=0.004, gloss=0.8, shadow=0.3, outline=0.45)
    for x in np.arange(XMIN, XMAX, 0.16):
        cv.shape(rect(x - 0.004, 0.788, x + 0.004, 0.9), '#d8e0e4', bevel=0.002, gloss=0.6, shadow=0.1, outline=0.35)
    cv.shape(band(0.9, 1.1), lmix('#f4f8f8', '#b8c8c8', vmask(0.9, 1.0)), bevel=0.004, gloss=0.3, shadow=0.3, outline=0.45)
    cv.shape(rect(0.46, 0.8, XMAX + 0.1, 1.1), lmix('#ffffff', '#c0cccc', vmask(0.8, 1.0)), bevel=0.008, gloss=0.5, shadow=0.55, outline=0.5)
    cv.shape(rect(0.46, 0.795, XMAX + 0.1, 0.815), '#ffffff', bevel=0.004, gloss=0.7, shadow=0, outline=0.45)
    # the vessel with the grown organ
    vx_, vb = 0.64, 0.8
    cv.mul(blur(ell(vx_ + 0.02, vb + 0.005, 0.1, 0.015), 0.01), 0.4)
    vess = rrect(vx_ - 0.075, vb - 0.25, vx_ + 0.075, vb, 0.025)
    cv.over('#e0faf6', vess * 0.3)
    cv.over(vgrad('#f8e8ee', '#f0c8d4', vb - 0.2, vb), vess * band(vb - 0.2, 1) * 0.45)
    org = spoly([(vx_ - 0.045, vb - 0.13), (vx_ - 0.01, vb - 0.15), (vx_ + 0.005, vb - 0.135), (vx_ + 0.03, vb - 0.15), (vx_ + 0.05, vb - 0.125),
                 (vx_ + 0.04, vb - 0.08), (vx_, vb - 0.045), (vx_ - 0.04, vb - 0.08)], 5)
    cv.glow(org, '#ff90b0', 0.04, 0.55)
    cv.shape(org, lmix('#ffb8c8', '#c0405e', hmask(vx_ - 0.05, vx_ + 0.05)), bevel=0.018, gloss=0.6, shadow=0.2, outline=0.45)
    cv.over('#d85a7a', lines([[(vx_ - 0.012, vb - 0.15), (vx_ - 0.02, vb - 0.18)], [(vx_ + 0.012, vb - 0.148), (vx_ + 0.02, vb - 0.175)]], 0.008))
    sparkles(cv, 10, vx_ - 0.06, vb - 0.22, vx_ + 0.06, vb - 0.02, col='#ffffff', rmin=0.002, rmax=0.004, glow=0.2)
    cv.add('#ffffff', np.clip(vess - shift(vess, 0.01, 0), 0, 1) * 0.75)
    cv.add('#ffffff', rect(vx_ - 0.058, vb - 0.23, vx_ - 0.046, vb - 0.03) * 0.45)
    cv.shape(rect(vx_ - 0.08, vb - 0.27, vx_ + 0.08, vb - 0.245), '#d8e0e4', bevel=0.005, gloss=0.7, shadow=0.2, outline=0.45)
    # the robot arm holding the vessel by its lid
    white = '#f8fafa'
    sh_, el, wr = (0.86, 0.79), (0.85, 0.6), (0.75, 0.47)
    cv.shape(rrect(0.81, 0.77, 0.91, 0.81, 0.015), '#5a6470', bevel=0.01, gloss=0.6, shadow=0.4, outline=0.5)
    cv.shape(line([sh_, el], 0.04), white, bevel=0.016, gloss=0.6, shadow=0.45, outline=0.5)
    cv.shape(line([el, wr], 0.032), white, bevel=0.013, gloss=0.6, shadow=0.45, outline=0.5)
    for (p, r) in ((sh_, 0.025), (el, 0.024), (wr, 0.02)):
        cv.shape(ell(p[0], p[1], r), '#5a6470', bevel=0.01, gloss=0.6, shadow=0.2, outline=0.5)
        cv.shape(ring(p[0], p[1], r * 0.6, r * 0.6, 0.005), '#40d0c0', bevel=0, shadow=0, outline=0)
    cv.shape(union(line([(0.73, 0.48), (0.725, 0.535)], 0.012), line([(0.75, 0.48), (0.745, 0.535)], 0.012), line([(0.725, 0.535), (0.7, 0.54)], 0.01)),
             '#9aa4b0', bevel=0.004, gloss=0.6, shadow=0.3, outline=0.5)
    return fin(cv)


# ============================================================== EVENT 9. TRANSHUMAN - where a person ends
@reg
def hz_age_transhuman():
    cv = Canvas(6009)
    rng = cv.rng
    cv.fill(vgrad('#1e1236', '#0a0618', 0, 1))
    # the tall window on space
    wx0, wx1 = 0.36, 0.96
    win = rect(wx0, 0.06, wx1, 0.95)
    cv.over(vstops([(0.0, '#030210'), (0.6, '#0c0828'), (1.0, '#1c1244')]), win)
    starfield(cv, 80, 0.05, 0.9, region=lambda x, y: wx0 < x < wx1)
    # the Moon she is looking at
    mx, my, mr = 0.62, 0.27, 0.11
    cv.add('#e8e0ff', rmask(mx, my, mr * 2.6) ** 2 * 0.3 * win)
    K.planet(cv, mx, my, mr, 'moon', light=(-0.3, 0.5))
    # the Earth with its bright orbital ring
    ex, ey, er, tl = 0.76, 0.8, 0.19, 12
    cv.glow(ell(ex, ey, er) * win, '#5ab0ff', 0.04, 0.6)
    ringm = rot(ring(ex, ey, er * 1.6, er * 0.5, 0.008), tl, ex, ey)
    upper = rot(band(-1, ey), tl, ex, ey)
    cv.glow(ringm * upper, '#d8e8ff', 0.008, 0.5)
    cv.add('#ffffff', ringm * upper * 0.85)
    K.planet(cv, ex, ey, er, 'earth', light=(-0.5, -0.7))
    cv.glow(ringm * (1 - upper), '#d8e8ff', 0.01, 0.7)
    cv.add('#ffffff', ringm * (1 - upper))
    # freighters tracing lines between the ring and the Moon
    tr = [bez((0.47, 0.8), (0.46, 0.5), (mx - mr * 0.4, my + mr * 0.95), 30), bez((0.6, 0.86), (0.66, 0.55), (mx + mr * 0.35, my + mr * 0.95), 30),
          bez((0.97, 0.7), (0.9, 0.4), (mx + mr * 0.95, my + mr * 0.3), 30)]
    tm = lines(tr, 0.0025) * win
    cv.glow(tm, '#c8a8ff', 0.008, 0.6)
    cv.add('#f0e8ff', tm * 0.65)
    for (seg, t) in zip(tr, (0.45, 0.62, 0.3)):
        x, y = seg[int(t * (len(seg) - 1))]
        cv.glow(ell(x, y, 0.005), '#ffffff', 0.015, 1.0)
        cv.add('#ffffff', ell(x, y, 0.004))
    # the frame of the window
    cv.shape(sub(rect(wx0 - 0.02, -0.1, XMAX + 0.1, 1.1), win), '#2a1e40', bevel=0.008, gloss=0.4, shadow=0.4, outline=0.5)
    cv.shape(rect(0.86 - 0.006, 0.06, 0.86 + 0.006, 0.95), '#3a2e52', bevel=0.003, gloss=0.5, shadow=0.3, outline=0.5)
    cv.add('#c8b8ff', poly([(wx0, 0.06), (wx1, 0.06), (0.7, 1.1), (-0.2, 1.1)]) * (1 - win) * 0.07)
    # the woman at the window, rim-lit by the Moon, a pattern of light under the skin of her temple
    px, pb, s = 0.22, 1.08, 0.92
    res = person(cv, px, pb, s, d=1, arms=([(0.02, -0.56), (0.05, -0.43)], [(0.1, -0.62), (0.165, -0.71)]),
                 robe=[(-0.07, -0.5), (0.08, -0.5), (0.17, 0.0), (-0.15, 0.0)], sw=0.19, hw=0.13, aw=0.042, hr=0.06,
                 cloth='#3e2c62', skin='#dcb4a4', hair='long', hairc='#160e1e', sh=0.4, rimc='#ece4ff', rl=(1.0, -0.3), ra=0.85, rw=0.007,
                 lit=('#a890e0', 1.0, -0.3, 0.35))
    hx, hy, hr = res['head']
    tx, ty = hx - hr * 0.05, hy - hr * 0.3
    tp = []
    for k in range(6):
        a = -2.2 + k * 0.55
        L_ = hr * (0.22 + 0.1 * (k % 2))
        tp.append([(tx, ty), (tx + L_ * math.cos(a) * 0.6, ty + L_ * math.sin(a) * 0.6), (tx + L_ * math.cos(a + 0.3), ty + L_ * math.sin(a + 0.3))])
    tl_ = lines(tp, 0.0025)
    cv.glow(tl_, '#9ae8ff', 0.008, 0.9)
    cv.add('#e8fbff', tl_ * 0.75)
    cv.glow(ell(tx, ty, 0.004), '#9ae8ff', 0.01, 1.0)
    return fin(cv)


# ============================================================== EVENT 10. STELLAR - the realm of the Sun
@reg
def hz_age_stellar():
    cv = Canvas(6010)
    rng = cv.rng
    K.space(cv, '#060818', nstars=0)
    starfield(cv, 110)
    milky_way(cv, [(XMIN, 0.1), (0.4, 0.32), (0.8, 0.5), (XMAX, 0.62)], 0.1, a=0.18, dense=30)
    # the Sun ringed by its swarm of collectors
    sx, sy = 0.8, 0.2
    blaze(cv, sx, sy, 0.05, spikes=10)
    gl = []
    for (rx, ry, a) in ((0.11, 0.035, -20), (0.12, 0.04, 25), (0.1, 0.03, 70)):
        for k in range(24):
            t = 2 * math.pi * k / 24 + rng.random() * 0.2
            x, y = rp((sx + rx * math.cos(t), sy + ry * math.sin(t)), (sx, sy), -a)
            gl.append((x, y, 0.0025, 0.0025))
    gm = ells(gl, soft=0.8)
    cv.glow(gm, '#ffd070', 0.008, 0.8)
    cv.add('#ffffff', gm)
    # distant Jupiter
    jx, jy = 0.86, 0.6
    K.planet(cv, jx, jy, 0.035, 'jupiter', light=(-0.8, -0.5))
    # the Earth from high orbit with its necklace of mirrors and farm wheels
    ex, ey, er = 0.3, 0.76, 0.27
    rx, ry, tl = 0.42, 0.1, 10
    items = []
    for k in range(36):
        t = 2 * math.pi * k / 36
        x, y = rp((ex + rx * math.cos(t), ey + ry * math.sin(t)), (ex, ey), -tl)
        items.append((math.sin(t), x, y, k % 3))

    def item(it):
        z, x, y, kind = it
        sc = 1.2 + 0.45 * z
        if kind == 2:
            cv.shape(ring(x, y, 0.016 * sc, 0.007 * sc, 0.006 * sc), '#d8e0e8', bevel=0.002, gloss=0.6, shadow=0, outline=0.3, ow=0.003)
            cv.over('#5ac84a', ring(x, y, 0.016 * sc, 0.007 * sc, 0.003 * sc))
        else:
            m = rot(rect(x - 0.012 * sc, y - 0.004 * sc, x + 0.012 * sc, y + 0.004 * sc), 30, x, y)
            cv.glow(m, '#ffe8a0', 0.008, 0.7)
            cv.over('#fff8e0', m)
    cv.glow(rot(ring(ex, ey, rx, ry, 0.003), tl, ex, ey), '#ffe8a0', 0.006, 0.4)
    cv.add('#fff0c8', rot(ring(ex, ey, rx, ry, 0.002), tl, ex, ey) * 0.45)
    for it in sorted([i for i in items if i[0] < 0]):
        item(it)
    cv.glow(ell(ex, ey, er), '#4a9aff', 0.05, 0.7)
    K.planet(cv, ex, ey, er, 'earth', light=(0.75, -0.6))
    for it in sorted([i for i in items if i[0] >= 0]):
        item(it)
    # a ship riding a pulse of light toward Jupiter
    bx0, by0 = 0.3, 0.52
    shx, shy = 0.64, 0.5
    bm = ribbon([(bx0, by0), ((bx0 + shx) / 2, (by0 + shy) / 2), (shx - 0.02, shy)], 0.003, 0.03)
    cv.glow(bm, '#80c8ff', 0.02, 0.6)
    cv.add('#e8f4ff', bm * hmask(bx0, shx) * 0.8)
    sail = ellp(shx - 0.01, shy, 0.012, 0.045, 0)
    cv.glow(sail, '#c8e8ff', 0.02, 0.8)
    cv.shape(sail, '#f0f8ff', bevel=0.004, gloss=0.8, shadow=0, outline=0.3)
    stick(cv, (shx - 0.005, shy), (shx + 0.04, shy), 0.005, '#c8d0d8', gloss=0.6, sh=0)
    cv.shape(ell(shx + 0.04, shy, 0.009, 0.006), '#e8eef4', bevel=0.003, gloss=0.6, shadow=0, outline=0.4)
    return fin(cv)


# ===== AGES CODE =====
