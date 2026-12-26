"""Horizons round 5 "Epics" - event pictures (256 px, `event` mode) for batch SA: the sagas of the Library, the Stars
and Flight, one opening picture and six chapter pictures each, from the first ages to the Sol era.

Each saga reads as one series:

  Library  warm light (fire, lamps, the Sun) falls on the written record of its age - a hand print, a clay tablet, a
           papyrus roll, a book, a printed sheet, a green screen, a burnt scroll in a glass case - and every picture has
           an opening onto deep blue beyond: dusk over the valley, the night behind the palace door, the sea, ...,
           space and the Earth through the habitat window.
  Stars    a deep indigo night with the Pleiades (the little dipper of seven stars) in every sky and warm light on
           the people and the instrument of the age, from the stone ring and the farmers' dawn watch to the ring of
           telescopes round the Sun.
  Flight   a big wind-swept sky over most of the picture with something winged against it - the hawk, the kites, the
           feathered wings, the swallows, the Flyer, the helicopter on Mars, people on wings over Titan; a bird (or
           a winged machine) recurs in every chapter.

People are drawn small and plain with `figure()` (jointed body, no face drawn): epic, never comic.

Render:  PAINT_MODE=event python build_art.py render <ids>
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


# ============================================================== LIBRARY 0 - the first signs
@reg
def hz_sa_library_start():
    cv = Canvas(52101)
    rng = cv.rng
    hz = 0.575
    # ---- outside: dusk over a wide river valley
    cv.fill(vstops([(0.0, '#04081c'), (0.14, '#0a1440'), (0.32, '#203072'), (0.44, '#52508e'), (0.52, '#b06e7c'), (hz, '#f8ac66')]))
    cv.add('#ffb070', rmask(0.95, hz, 0.55) ** 2 * 0.65)
    starfield(cv, 40, y0=0.05, y1=0.46, a=np.clip((0.48 - YN) / 0.26, 0, 1))
    crescent(cv, 0.79, 0.37, 0.022, ang=30, glow=0.5)
    m1 = below(ridge(rng, 0.552, 0.02, cells=4))
    layer(cv, m1, '#8c6c98', '#5c5488', 0.52, 0.6)
    cv.add('#ffa878', m1 * vmask(0.6, 0.535) * 0.3)
    mist(cv, 0.588, 0.018, '#e8a8a0', 0.5, rng)
    m2 = below(ridge(rng, 0.605, 0.02, cells=6))
    layer(cv, m2, '#4c4c82', '#2c2c5c', 0.585, 0.68)
    fl0 = below(ridge(rng, 0.645, 0.006, cells=4))
    layer(cv, fl0, '#30326a', '#161a3a', 0.64, 0.86)
    rvp = cr([(0.655, 0.62), (0.705, 0.634), (0.675, 0.655), (0.735, 0.684), (0.795, 0.716), (0.745, 0.758), (0.665, 0.8), (0.705, 0.86)], 8)
    rv = ribbon(rvp, 0.003, 0.042) * m2
    cv.over(vgrad('#f0a080', '#5a5490', 0.62, 0.84), rv * 0.9)
    cv.add('#ffd0a0', rv * vmask(0.7, 0.62) * 0.35)
    mist(cv, 0.665, 0.022, '#a888b8', 0.35, rng)
    xs = XN[0, :]
    prof = np.where(xs > 0.76, 0.86 - (xs - 0.76) * 1.3, 1.3) + ridge(rng, 0.0, 0.012, cells=12)
    near = below(prof)
    layer(cv, near, '#1c1a36', '#0c0c1c', 0.6, 0.9)
    trees = []
    for x in np.arange(0.79, 1.0, 0.026):
        y = 0.86 - (x - 0.76) * 1.3 + 0.004
        h = 0.03 + 0.02 * rng.random()
        trees.append([(x - h * 0.35, y + 0.004), (x, y - h), (x + h * 0.35, y + 0.004)])
    cv.over('#0e0e20', polys(trees))
    # ---- the rock shelter: everything outside the opening, lit by the fire
    fx, fb = 0.5, 0.905
    op = poly([(0.545, 0.845), (0.527, 0.7), (0.545, 0.55), (0.578, 0.42), (0.628, 0.31), (0.7, 0.225), (0.8, 0.168), (0.92, 0.14), (1.2, 0.125), (1.2, 0.845)], soft=1.0)
    rock = rough(1 - op, rng, amt=0.8, scale=20, w=0.012)
    Lf = firelit_rock(cv, rock, rng, fx, fb - 0.08)
    crk = lines([((0.04, 0.16), (0.1, 0.22), (0.09, 0.3)), ((0.5, 0.06), (0.47, 0.13), (0.5, 0.17)), ((0.24, 0.72), (0.3, 0.76), (0.28, 0.82))], 0.004)
    cv.mul(crk * rock, 0.45)
    rim(cv, rock, '#8890cc', 1, -0.3, 0.45, 0.008)
    fl = below(ridge(rng, 0.84, 0.007, cells=4))
    tex = noise(rng, 9, 3)
    cv.over(np.clip(lmix('#140c08', '#9a6038', np.clip(Lf * 1.4, 0, 1)) * (0.8 + 0.3 * tex)[..., None], 0, 1), fl)
    cv.add('#ffb070', fl * (1 - shift(fl, 0, 0.01)) * Lf * 0.6)
    # ---- the painted signs
    pn = 0.62 + 0.38 * noise(rng, 40, 2)

    def painted(m, col, a=0.85):
        cv.over(col, blur(m, 0.0016) * pn * a * rock)

    notch = []
    for (y, x0, x1) in ((0.25, 0.1, 0.37), (0.325, 0.1, 0.31), (0.4, 0.12, 0.27)):
        for x in np.arange(x0, x1, 0.024):
            notch.append(((x, y), (x + 0.005, y + 0.046)))
    painted(lines(notch, 0.009), '#8a2010', 0.9)
    wl = Z()
    for k in range(3):
        y0 = 0.49 + k * 0.034
        wl = union(wl, line([(x, y0 + 0.011 * math.sin(x * 52 + k * 0.8)) for x in np.linspace(0.09, 0.3, 28)], 0.0078))
    painted(wl, '#120c0a', 0.85)
    painted(sub(ell(0.44, 0.215, 0.03), ell(0.455, 0.207, 0.027)), '#d8a44c', 0.75)
    for (x, y, ang, sc) in ((0.12, 0.65, -14, 1.0), (0.2, 0.69, 9, 0.92), (0.47, 0.33, 4, 0.9), (0.06, 0.41, -6, 0.85), (0.24, 0.16, 12, 0.8)):
        painted(hand_mask(x, y, 0.055 * sc, ang), '#a8301a', 0.72)
    # ---- the fire, the old woman pressing her hand to the stone, the children watching
    fire(cv, fx, fb, 0.072, light=0.45, lr=0.55, embers=7)
    painted(hand_mask(0.326, 0.405, 0.058, -8), '#d0441c', 1.0)
    cv.add('#ff9050', rmask(0.33, 0.41, 0.09) ** 2 * 0.4)
    x, base, s = 0.372, 0.878, 0.43
    nk, hp = (0.36, base - s * 0.79), (0.372, base - s * 0.45)
    robe = [(0.336, nk[1] + 0.05), (0.398, nk[1] + 0.05), (0.442, base - 0.12), (0.466, base + 0.003), (0.288, base + 0.005), (0.305, base - 0.13)]
    figure(cv, nk, hp, s, arms=([(0.408, nk[1] + 0.1), (0.425, nk[1] + 0.155)], [(0.334, nk[1] - 0.045), (0.327, nk[1] - 0.112)]),
           cloth='#6a3e24', skin='#8a5434', robe=robe, robec='#5a321e', hair='bun', hairc='#7a726c', d=-1, spread=0.5,
           lit=('#ffa050', 1.0, 0.35, 0.5), rimc='#ffb060', rl=(1, 0.2), ra=0.55, hand_col='#c0441c')
    # fur shawl over the shoulders, fringed at the hem
    shawl = [(0.338, nk[1] + 0.012), (0.398, nk[1] + 0.014), (0.418, nk[1] + 0.05), (0.41, nk[1] + 0.078), (0.35, nk[1] + 0.074), (0.334, nk[1] + 0.045)]
    sm = poly(shawl, soft=0.8)
    cv.shape(sm, '#8a6a48', bevel=0.008, gloss=0.15, shadow=0.2, outline=0.5)
    fr = lines([((0.345 + k * 0.009, nk[1] + 0.07), (0.343 + k * 0.009, nk[1] + 0.088)) for k in range(8)], 0.004)
    cv.shape(fr, '#7a5a3c', bevel=0, shadow=0, outline=0.35, ow=0.004)
    cv.add('#ffa050', union(sm, fr) * hmask(0.33, 0.43) * 0.35)
    cv.shape(ell(0.428, 0.692, 0.017, 0.009), '#e8d8c0', bevel=0.005, gloss=0.4, shadow=0.15, outline=0.45, ow=0.004)
    cv.over('#b8401c', ell(0.428, 0.688, 0.012, 0.005))
    for (x, base, s, pose) in ((0.62, 0.918, 0.21, 0), (0.712, 0.932, 0.175, 1)):
        hp_ = (x + 0.012, base - s * 0.13)
        nk_ = (x + 0.004, base - s * 0.5)
        kn = (x - s * 0.24, base - s * 0.3)
        ft = (x - s * 0.34, base - s * 0.01)
        ar = [(x - s * 0.16, base - s * 0.33), (x - s * 0.24, base - s * 0.33)] if pose == 0 else [(x - s * 0.14, base - s * 0.3), (x - s * 0.06, base - s * 0.47)]
        figure(cv, nk_, hp_, s, arms=([(x - s * 0.1, base - s * 0.28), (x - s * 0.22, base - s * 0.29)], ar),
               legs=([kn, ft], [(kn[0] + 0.006, kn[1] + 0.004), (ft[0] + 0.012, ft[1])]), cloth='#3a2214', skin='#6a3e24', d=-1, spread=0.3,
               hair='short', hairc='#140c08', lit=('#ffa050', -1.0, 0.25, 0.6), rimc='#ffb070', rl=(-1, -0.3), ra=0.8, sh=0.2)
    cv.mul(vmask(0.2, 0.0) * rock, 0.4)
    return fin(cv, vig=0.35)


# ============================================================== STARS 0 - the watchers of the stones
@reg
def hz_sa_stars_start():
    cv = Canvas(52201)
    rng = cv.rng
    hz = 0.6
    sx, sy = 0.5, 0.592
    cv.fill(vstops([(0.0, '#060c32'), (0.18, '#162466'), (0.34, '#4a5094'), (0.46, '#b07888'), (0.54, '#f6a662'), (hz, '#ffe4a4')]))
    starfield(cv, 46, y0=0.02, y1=0.42, a=np.clip((0.44 - YN) / 0.3, 0, 1) * 0.95)
    pleiades(cv, 0.22, 0.12, 0.042, a=0.9)
    cl = anoise(rng, 1.3, 14, 3)
    cm = np.clip((cl - 0.5) * 4.0, 0, 1) * vmask(0.32, 0.4) * vmask(0.56, 0.48)
    cv.over('#c88894', cm * 0.5)
    cv.add('#ffd8a0', cm * rmask(sx, sy, 0.5) * 0.6)
    cv.add('#ffc468', rmask(sx, sy, 0.8) ** 2.2 * 0.85)
    cv.add('#fff2c4', rmask(sx, sy, 0.24) ** 2 * 0.85)
    K.rays(cv, sx, sy, '#fff4c8', n=14, strength=0.15, length=0.75)
    # the plain: dark olive under the dawn, a sheen of light near the horizon
    land = band(hz, 1.1, 0.8)
    cv.over(vstops([(hz, '#b08c4c'), (0.635, '#6a5a30'), (0.78, '#3c3420'), (1.0, '#1e1a12')]), land)
    gn = anoise(rng, 3, 34, 2)
    cv.mul(land * np.clip((gn - 0.4) * 1.3, 0, 1), 0.35)
    mist(cv, hz + 0.012, 0.016, '#ffdca8', 0.6, rng)
    cv.over('#fffbe8', ell(sx, sy + 0.008, 0.046, soft=1.5) * band(-1, hz + 0.001))
    cv.add('#ffffff', ell(sx, sy + 0.008, 0.03, soft=3.0) * band(-1, hz + 0.001) * 0.6)

    def shadow_of(xl, xr, base):
        ext = 1.25
        dl = (xl - sx) / max(1e-3, base - hz)
        dr = (xr - sx) / max(1e-3, base - hz)
        return poly([(xl, base), (xr, base), (xr + dr * (ext - base), ext), (xl + dl * (ext - base), ext)], soft=2.0)

    shadows = Z()
    stones = []
    cxr, cyr, rxr, ryr = 0.5, 0.655, 0.62, 0.06
    back = [200, 216, 232, 248, 292, 308, 324, 340]
    pos = []
    for th in back:
        t = math.radians(th)
        x, y = cxr + rxr * math.cos(t), cyr + ryr * math.sin(t)
        f = 0.75 + (y - 0.59) * 3.0
        pos.append((x, y, 0.05 * f, 0.105 * f))
        stones.append(('b', x, y, 0.05 * f, 0.105 * f))
    for th in (16, 34, 146, 164):
        t = math.radians(th)
        x, y = cxr + rxr * 1.05 * math.cos(t), cyr + ryr * 1.6 * math.sin(t) + 0.03
        stones.append(('f', x, y, 0.085, 0.22))
    for (k, x, y, w, h) in stones:
        shadows = union(shadows, shadow_of(x - w * 0.45, x + w * 0.45, y))
    tl, tr_, tb = 0.415, 0.585, 0.715
    shadows = union(shadows, shadow_of(tl - 0.045, tl + 0.04, tb), shadow_of(tr_ - 0.04, tr_ + 0.045, tb))
    shadows = union(shadows, shadow_of(-0.02, 0.17, 1.02), shadow_of(0.9, 1.03, 1.0))
    sh_m = shadows * land * vmask(hz, hz + 0.02)
    cv.mul(sh_m, 0.55)
    path = sub(poly([(tl + 0.04, tb), (tr_ - 0.04, tb), (sx + (tr_ - 0.04 - sx) / (tb - hz) * (1.2 - hz), 1.2),
                     (sx + (tl + 0.04 - sx) / (tb - hz) * (1.2 - hz), 1.2)], soft=3.0), sh_m)
    cv.add('#ffc060', path * land * 0.42)
    dew = []
    for _ in range(70):
        y = tb + (1.0 - tb) * rng.random() ** 0.8
        hw_ = (0.04 + (y - tb) / (tb - hz) * 0.045)
        x = sx + (rng.random() - 0.5) * 2 * hw_
        dew.append((x, y, 0.0018, 0.0018))
    cv.add('#fff4c0', ells(dew, soft=0.8) * 0.7)
    for (k, x, y, w, h) in sorted(stones, key=lambda s_: s_[2]):
        m = megalith(x, y, w, h, rng, lean=(rng.random() - 0.5) * 0.08)
        stone_fill(cv, m, rng, y - h, y, '#6a6672' if k == 'b' else '#4a4652')
        rim(cv, m, '#ffd890', 0, -1, 0.7 if k == 'b' else 0.5, 0.005)
        rim(cv, m, '#ffc070', -(x - sx) * 2, 0, 0.35, 0.004)
    for i in range(len(pos) - 1):
        if back[i + 1] - back[i] > 20:
            continue
        (x0, y0, w0, h0), (x1, y1, w1, h1) = pos[i], pos[i + 1]
        lm = poly([(x0 - w0 * 0.45, y0 - h0 - 0.006), (x1 + w1 * 0.45, y1 - h1 - 0.006), (x1 + w1 * 0.45, y1 - h1 + 0.018), (x0 - w0 * 0.45, y0 - h0 + 0.018)])
        stone_fill(cv, lm, rng, y0 - h0 - 0.01, y0 - h0 + 0.02, '#6a6672')
        rim(cv, lm, '#ffe0a0', 0, -1, 0.8, 0.005)
    for (x, ww) in ((tl, 0.088), (tr_, 0.088)):
        m = megalith(x, tb, ww, 0.33, rng, lean=0.0, top=0.05)
        stone_fill(cv, m, rng, tb - 0.33, tb, '#5e5a66', '#1a1820', 0.45)
        rim(cv, m, '#ffe2a0', (sx - x) * 5, -0.3, 0.9, 0.007)
    lint = poly([(tl - 0.06, 0.36), (tr_ + 0.06, 0.355), (tr_ + 0.058, 0.405), (tl - 0.058, 0.41)], soft=0.8)
    stone_fill(cv, lint, rng, 0.355, 0.41, '#6a6672', '#2a2832', 0.4)
    rim(cv, lint, '#ffe8b0', 0, -1, 0.85, 0.006)
    cv.add('#fff0c0', rmask(sx, 0.62, 0.12) ** 2 * 0.5)
    for (x, base, w, h, ln) in ((0.045, 1.04, 0.16, 0.56, 0.03), (0.965, 1.03, 0.12, 0.42, -0.04)):
        m = megalith(x, base, w, h, rng, lean=ln)
        stone_fill(cv, m, rng, base - h, base, '#4a4652', '#121016', 0.45)
        rim(cv, m, '#ffd890', 1 if x < 0.5 else -1, -0.6, 0.55, 0.006)
    # the watchers, seen from behind, arms raised to the sun; their long shadows run back toward us
    people = [(0.385, 0.958, 0.185, -0.05, '#6a4a30'), (0.452, 0.942, 0.212, 0.0, '#7a5434'), (0.523, 0.95, 0.198, 0.02, '#5c4028'),
              (0.588, 0.962, 0.178, 0.04, '#7a5030'), (0.642, 0.976, 0.14, 0.0, '#6a4a30')]
    for (x, base, s, ln, col) in people:
        cv.mul(poly([(x - s * 0.08, base), (x + s * 0.08, base), (x + (x - sx) * 0.4 + s * 0.12, 1.2), (x + (x - sx) * 0.4 - s * 0.12, 1.2)], soft=2.0), 0.45)
    for i, (x, base, s, ln, col) in enumerate(people):
        nk, hp = stand(x, base, s, ln)
        up = i != 4
        arms = ([(x - s * 0.17, nk[1] - s * 0.1), (x - s * 0.27, nk[1] - s * 0.27)], [(x + s * 0.17, nk[1] - s * 0.1), (x + s * 0.27, nk[1] - s * 0.27)]) if up else \
            ([(x - s * 0.12, nk[1] + s * 0.12), (x - s * 0.1, nk[1] + s * 0.3)], [(x + s * 0.12, nk[1] + s * 0.12), (x + s * 0.13, nk[1] + s * 0.3)])
        cl_ = [(x - s * 0.1, nk[1] + s * 0.01), (x + s * 0.1, nk[1] + s * 0.01), (x + s * 0.17, nk[1] + s * 0.2), (x + s * 0.2, base - s * 0.16),
               (x, base - s * 0.12), (x - s * 0.2, base - s * 0.15), (x - s * 0.17, nk[1] + s * 0.2)]
        f = figure(cv, nk, hp, s, arms=arms, legs=([(x - s * 0.05, base - s * 0.22), (x - s * 0.06, base)], [(x + s * 0.05, base - s * 0.22), (x + s * 0.06, base)]),
                   cloth=col, skin='#5a3a28', legc='#3a2618', robe=cl_, robec=darken(col, 0.1), hair='long' if i % 2 else 'short', hairc='#1a120c', d=0,
                   spread=1.0, back=True, sh=0.2, ol=0.55, hr=0.08)
        cv.mul(f['mask'], 0.55)
        hem = f['mask'] * vmask(base - s * 0.2, base - s * 0.16) * vmask(base - s * 0.1, base - s * 0.14)
        cv.add('#a8784a', hem * 0.35)
        rim(cv, f['mask'], '#ffd890', 0, -1, 0.95, 0.006)
        rim(cv, f['mask'], '#ffc070', (sx - x) * 3, -0.2, 0.55, 0.005)
    return fin(cv, vig=0.32)


# ============================================================== FLIGHT 0 - the envy of birds
@reg
def hz_sa_flight_start():
    cv = Canvas(52301)
    rng = cv.rng
    sx, sy = 0.82, 0.615
    cv.fill(vstops([(0.0, '#161a48'), (0.18, '#382f6a'), (0.36, '#8a4a72'), (0.5, '#d8786a'), (0.6, '#ffb070'), (0.7, '#ffdc9a')]))
    cv.add('#ffb060', rmask(sx, sy, 0.75) ** 2 * 0.75)
    wind_clouds(cv, rng, 0.05, 0.24, '#3e2a5a', '#e88a7a', th=0.44, sx_=1.0, sy_=11, lit=(sx, sy, 0.7, '#ffb090', 0.35))
    wind_clouds(cv, rng, 0.24, 0.44, '#6e3c62', '#ffb48a', th=0.45, sx_=1.4, sy_=12, lit=(sx, sy, 0.6, '#ffc8a0', 0.4))
    wind_clouds(cv, rng, 0.44, 0.56, '#b05c78', '#ffe0a8', th=0.47, sx_=2.0, sy_=14, lit=(sx, sy, 0.5, '#ffe0b0', 0.45))
    st = []
    for k in range(10):
        y = 0.1 + rng.random() * 0.48
        x0 = -0.05 + rng.random() * 0.8
        st.append(cr([(x0, y), (x0 + 0.12, y - 0.007), (x0 + 0.26, y + 0.004)], 6))
    cv.add('#fff0e0', blur(lines(st, 0.0028), 0.0015) * 0.3)
    cv.add('#fff4d0', ell(sx, sy, 0.036, soft=2.0))
    cv.add('#ffe0a0', rmask(sx, sy, 0.16) ** 2 * 0.65)
    # the deep valley: ridges fading into haze, mist in the bottoms, a river catching the light
    layers = [(0.632, 0.022, '#b06882', 4), (0.69, 0.035, '#784470', 5), (0.765, 0.045, '#4c3260', 4), (0.86, 0.04, '#2c2042', 6)]
    for i, (y, amp, col, cells) in enumerate(layers):
        m = below(ridge(rng, y, amp, cells=cells, sharp=i > 0), 0.8)
        layer(cv, m, lighten(col, 0.06), darken(col, 0.35), y - amp, y + 0.18, noise(rng, 14, 3), rng, 0.2)
        rim(cv, m, '#ffb088', 0.4, -1, 0.4, 0.006)
        if i < 3:
            mist(cv, y + 0.035, 0.022, mix('#ffb090', col, 0.4), 0.45, rng)
        if i == 2:
            rvp = cr([(0.62, 0.845), (0.72, 0.858), (0.84, 0.852), (0.98, 0.866), (1.25, 0.86)], 8)
            cv.add('#ffc880', ribbon(rvp, 0.005, 0.012) * 0.55)
    # the cliff
    cl_pts = [(-0.3, 1.1), (-0.3, 0.68), (0.06, 0.655), (0.2, 0.662), (0.36, 0.668), (0.5, 0.672), (0.565, 0.69), (0.585, 0.73), (0.57, 0.8), (0.6, 0.88), (0.62, 1.1)]
    cliff = rough(poly(cl_pts, soft=1.0), rng, amt=0.5, scale=30, w=0.006)
    cc = vstops([(0.65, '#5e3c4a'), (0.8, '#2e2030'), (1.0, '#160f1a')])
    cv.over(np.clip(cc * bump(rng, 7, 4, 0.7, -0.6, 0.5)[..., None], 0, 1), cliff)
    cv.mul(cliff * lines([((0.0, 0.72 + k * 0.05), (0.6, 0.73 + k * 0.05)) for k in range(5)], 0.004), 0.3)
    cv.add('#ffa070', cliff * hmask(0.3, 0.6) * vmask(0.95, 0.68) * 0.25)
    rim(cv, cliff, '#ffb878', 0.8, -0.6, 0.6, 0.007)
    gt = []
    for x in np.arange(0.03, 0.56, 0.014):
        y = 0.664 + (x - 0.3) * 0.02
        gt.append(((x, y + 0.004), (x - 0.014 - rng.random() * 0.01, y - 0.016 - rng.random() * 0.014)))
    cv.shape(lines(gt, 0.004), '#2a1e2c', bevel=0, shadow=0, outline=0.3, ow=0.004)
    cv.add('#ffb070', lines(gt, 0.002) * 0.25)
    # the falconer, his gloved fist still raised where the hawk has just left it
    x, base, s = 0.27, 0.665, 0.34
    nk, hp = stand(x, base, s, 0.05)
    clk = cloak_poly((nk[0] - 0.006, nk[1] + s * 0.03), s, d=-1, length=0.55, drop=0.36, wave=0.04, n=5)
    f = figure(cv, nk, hp, s, arms=([(x - s * 0.05, nk[1] + s * 0.17), (x - s * 0.01, nk[1] + s * 0.32)], [(x + s * 0.14, nk[1] - s * 0.02), (x + s * 0.2, nk[1] - s * 0.16)]),
               legs=([(x - s * 0.06, base - s * 0.24), (x - s * 0.09, base)], [(x + s * 0.05, base - s * 0.24), (x + s * 0.07, base)]),
               cloak=clk, cloth='#2a1e26', skin='#2a1e26', hair='short', hairc='#1a1218', d=1, spread=0.3, sil='#221822',
               rimc='#ffc080', rl=(1, -0.4), ra=0.9, rw=0.006, robe=[(x - s * 0.13, nk[1] + s * 0.2), (x + s * 0.14, nk[1] + s * 0.2), (x + s * 0.17, base - s * 0.3), (x - s * 0.15, base - s * 0.3)])
    gx, gy = f['hands'][1]
    gl = union(ell(gx, gy, 0.017, 0.02), rot(rect(gx - 0.014, gy + 0.008, gx + 0.014, gy + 0.05), 25, gx, gy))
    cv.shape(gl, '#8a5a34', bevel=0.006, gloss=0.3, shadow=0.1, outline=0.5, ow=0.004)
    rim(cv, gl, '#ffc080', 1, -0.4, 0.8, 0.005)
    # the child with arms spread like wings, cloak streaming in the wind
    x, base, s = 0.47, 0.673, 0.22
    nk, hp = stand(x, base, s, 0.06)
    clk = cloak_poly((nk[0] - 0.004, nk[1] + s * 0.03), s, d=-1, length=0.8, drop=0.3, wave=0.06, n=5)
    figure(cv, nk, hp, s, arms=([(x - s * 0.24, nk[1] - s * 0.02), (x - s * 0.47, nk[1] - s * 0.09)], [(x + s * 0.26, nk[1] - s * 0.03), (x + s * 0.5, nk[1] - s * 0.11)]),
           legs=([(x - s * 0.06, base - s * 0.22), (x - s * 0.1, base)], [(x + s * 0.06, base - s * 0.22), (x + s * 0.09, base)]),
           cloak=clk, cloth='#2a1e26', skin='#2a1e26', hair='short', hairc='#1a1218', d=1, spread=0.6, sil='#281c26',
           rimc='#ffc080', rl=(1, -0.4), ra=0.95, rw=0.006)
    # the hawk riding the wind
    hxb, hyb = 0.665, 0.275
    hm = bird_mask(hxb, hyb, 0.34, ang=-12, kind='hawk')
    cv.shape(hm, '#1e120c', bevel=0.008, gloss=0.05, shadow=0.0, outline=0.4, ow=0.005, grad=0)
    # light shining through the trailing edge of the wings and the fanned tail
    trail = np.clip(hm - shift(hm, 0.0, -0.02), 0, 1) * (1 - rmask(hxb, hyb, 0.05))
    cv.add('#c87838', blur(trail, 0.004) * hm * 0.8)
    fe = lines([((hxb + u, hyb - 0.035), (hxb + u * 1.06, hyb + 0.035)) for u in (-0.15, -0.115, -0.08, -0.045, 0.045, 0.08, 0.115, 0.15)], 0.0035)
    cv.add('#7a4a2a', rot(fe, 12, hxb, hyb) * hm * 0.5)
    rim(cv, hm, '#ffd8a0', 0.6, 0.8, 0.85, 0.005)
    return fin(cv, vig=0.3)


# ============================================================== shared: halls in one-point perspective, records
def hallP(vx, vy, fo):
    """Projection of a hall seen along its axis: world X right, Y up, Z depth -> picture point."""
    return lambda X, Y, Zz: (vx + fo * X / Zz, vy - fo * Y / Zz)


def quad(P, a, b, c, d):
    return [P(*a), P(*b), P(*c), P(*d)]


def wedges(x0, y0, x1, y1, rows=4, rng=None, w=0.0035):
    """Rows of little wedge marks (cuneiform as decoration only) inside the box."""
    segs = []
    for r_ in range(rows):
        y = y0 + (y1 - y0) * (r_ + 0.5) / rows
        x = x0
        while x < x1 - 0.004:
            L = 0.004 + 0.004 * (rng.random() if rng is not None else 0.5)
            segs.append(((x, y - 0.002), (x + L * 0.4, y + 0.002)))
            x += L + 0.003
    return lines(segs, w)


def tablet(cv, x, y, w, h, ang=0.0, col='#b88458', rng=None, marks=True, glow=0.0, sh=0.25):
    """Clay tablet (rounded slab) with rows of wedge marks."""
    m = rot(rrect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, min(w, h) * 0.18), ang, x, y) if ang else rrect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, min(w, h) * 0.18)
    cv.shape(m, col, bevel=min(w, h) * 0.18, gloss=0.2, shadow=sh, outline=0.5, ow=0.005)
    if marks:
        mk = wedges(x - w * 0.38, y - h * 0.38, x + w * 0.38, y + h * 0.38, rows=max(3, int(h / 0.012)), rng=rng, w=max(0.0025, w * 0.045))
        if ang:
            mk = rot(mk, ang, x, y)
        cv.mul(mk * m, 0.45)
    if glow:
        cv.add('#ffb060', m * glow)
    return m


def roll(cv, x0, y0, x1, y1, r, col='#e8d8b0', end='#c8b088', sh=0.2, ol=0.5):
    """A rolled papyrus / parchment seen from the side: a stroke with a lighter end disc."""
    m = line([(x0, y0), (x1, y1)], r * 2)
    cv.shape(m, col, bevel=r * 0.8, gloss=0.25, shadow=sh, outline=ol, ow=0.005)
    cv.shape(ell(x1, y1, r * 0.75, r), end, bevel=r * 0.4, gloss=0.2, shadow=0, outline=ol, ow=0.004)
    cv.mul(ell(x1, y1, r * 0.25, r * 0.35), 0.4)
    return m


def books_flat(cv, x0, x1, y_bot, rng, n_rows=3, th=0.012, cols=('#7a2a1e', '#2a4a6a', '#8a6a2a', '#3a5a3a', '#5a2a4a', '#9a7a4a'), lit=None):
    """Stacks of books lying flat (as they were kept in early libraries) seen spine-on."""
    rs_by = {}
    x = x0
    while x < x1 - 0.01:
        w = 0.03 + 0.03 * rng.random()
        n = int(2 + rng.random() * n_rows)
        for k in range(n):
            c = cols[int(rng.random() * len(cols))]
            rs_by.setdefault(c, []).append((x + rng.random() * 0.004, y_bot - th * (k + 1), x + w - rng.random() * 0.004, y_bot - th * k - 0.001))
        x += w + 0.006
    allm = Z()
    for c, rs in rs_by.items():
        m = rects(rs)
        cv.shape(m, c, bevel=0.003, gloss=0.2, shadow=0.15, outline=0.45, ow=0.004)
        allm = union(allm, m)
    return allm


def lattice_star(cx, cy, r, w=0.004):
    """Mask of a carved star lattice (eight-point stars on a grid) inside a radius-r disc - the bars."""
    segs = []
    for k in range(-6, 7):
        o = k * r / 3.0
        segs += [((cx - r, cy + o - r), (cx + r, cy + o + r)), ((cx - r, cy + o + r), (cx + r, cy + o - r)),
                 ((cx - r * 1.2, cy + o), (cx + r * 1.2, cy + o)), ((cx + o, cy - r * 1.2), (cx + o, cy + r * 1.2))]
    return lines(segs, w)


# ============================================================== LIBRARY 1 - the king's tablets
@reg
def hz_sa_library_c1():
    cv = Canvas(52102)
    rng = cv.rng
    vx, vy, fo = 0.5, 0.47, 0.5
    P = hallP(vx, vy, fo)
    XW, YF, YC, ZN, ZF = 1.0, -1.06, 1.0, 0.8, 3.8
    hall_lamps = [(-0.8, -0.45, 1.5), (0.8, -0.45, 1.95), (-0.8, -0.45, 2.7), (0.8, -0.45, 3.25)]
    lfx, lfy = 0.535, 0.515
    Lm = Z()
    for (X, Y, Zz) in hall_lamps:
        px, py = P(X, Y + 0.2, Zz)
        Lm = Lm + rmask(px, py, 0.8 / Zz) ** 1.5 * 0.85
    Lm = np.clip(Lm + rmask(lfx, lfy, 0.62) ** 1.4 * 1.15, 0, 1.25)

    def lit(dark, warm, k=1.0):
        return lmix(dark, warm, np.clip(Lm * k, 0, 1))

    tex = noise(rng, 16, 3)
    cv.fill('#120a06')
    ceil = poly(quad(P, (-XW, YC, ZN), (XW, YC, ZN), (XW, YC, ZF), (-XW, YC, ZF)))
    walls = union(poly(quad(P, (-XW, YC, ZN), (-XW, YC, ZF), (-XW, YF, ZF), (-XW, YF, ZN))), poly(quad(P, (XW, YC, ZN), (XW, YC, ZF), (XW, YF, ZF), (XW, YF, ZN))))
    flo = poly(quad(P, (-XW, YF, ZN), (XW, YF, ZN), (XW, YF, ZF), (-XW, YF, ZF)))
    far = poly(quad(P, (-XW, YC, ZF), (XW, YC, ZF), (XW, YF, ZF), (-XW, YF, ZF)))
    cv.over(lit('#140c06', '#5a3a1e', 0.6), ceil)
    cv.over(np.clip(lit('#2a1a0e', '#c8925a') * (0.85 + 0.25 * tex)[..., None], 0, 1), walls)
    cv.over(lit('#22140a', '#9a6c40', 0.9), far)
    cv.over(np.clip(lit('#1a1008', '#8a6038', 0.9) * (0.85 + 0.25 * tex)[..., None], 0, 1), flo)
    seams = [(P(X, YF, ZN), P(X, YF, ZF)) for X in np.arange(-0.75, 0.8, 0.25)] + [(P(-XW, YF, Zz), P(XW, YF, Zz)) for Zz in np.arange(1.0, 3.8, 0.3)]
    cv.mul(lines(seams, 0.003) * flo, 0.35)
    # cedar beams across the ceiling
    bm = polys([quad(P, (-XW, YC, Zz), (XW, YC, Zz), (XW, YC, Zz + 0.13), (-XW, YC, Zz + 0.13)) for Zz in np.arange(0.95, 3.7, 0.36)])
    cv.over(lit('#2a1608', '#7a4a24', 0.7), bm)
    cv.mul(bm * (1 - shift(bm, 0, 0.006)), 0.5)
    # the glazed lapis frieze with white rosettes running round the hall
    for sgn in (-1, 1):
        fr = poly(quad(P, (sgn * XW, 0.62, ZN), (sgn * XW, 0.62, ZF), (sgn * XW, 0.44, ZF), (sgn * XW, 0.44, ZN)))
        cv.over(lit('#0e1c4a', '#3a5ab8', 0.9), fr)
        ros = []
        for Zz in np.arange(0.95, 3.7, 0.3):
            px, py = P(sgn * XW, 0.53, Zz)
            ros.append((px, py, 0.026 / Zz, 0.045 / Zz))
        cv.over('#f0e8d0', ells(ros) * 0.85)
        cv.over('#e0b040', ells([(a, b, c * 0.4, d * 0.4) for (a, b, c, d) in ros]))
    ffr = poly(quad(P, (-XW, 0.62, ZF), (XW, 0.62, ZF), (XW, 0.44, ZF), (-XW, 0.44, ZF)))
    cv.over(lit('#0e1c4a', '#3a5ab8', 0.9), ffr)
    # the far door onto the night
    dx0, dx1, dtop = -0.28, 0.28, 0.12
    (ax, ay), (bx, by) = P(dx0, YF, ZF), P(dx1, dtop, ZF)
    door = union(rect(ax, by, bx, ay), ell((ax + bx) / 2, by, (bx - ax) / 2, (bx - ax) / 2))
    rimm = sub(union(rect(ax - 0.012, by, bx + 0.012, ay), ell((ax + bx) / 2, by, (bx - ax) / 2 + 0.012, (bx - ax) / 2 + 0.012)), door)
    cv.over('#2a4aa8', rimm)
    cv.over('#e0b040', sub(rimm, union(rect(ax - 0.006, by, bx + 0.006, ay), ell((ax + bx) / 2, by, (bx - ax) / 2 + 0.006, (bx - ax) / 2 + 0.006))) * 0.8)
    cv.over(vgrad('#050a2a', '#1e2e66', by - 0.04, ay), door)
    cv.add('#e8eeff', ells([((ax + bx) / 2 + 0.012, by + 0.015, 0.0035, 0.0035), (ax + 0.012, by + 0.06, 0.002, 0.002), (bx - 0.01, by + 0.1, 0.002, 0.002)], soft=0.8))
    cv.add('#3a5ab0', poly([(ax, ay), (bx, ay), (0.7, 1.1), (0.3, 1.1)], soft=4.0) * flo * 0.18)
    # shelves of tablets and baskets along both walls
    for sgn in (-1, 1):
        for Y in (-0.86, -0.56, -0.26, 0.04):
            z0, z1 = 0.86, ZF - 0.12
            board = union(poly(quad(P, (sgn * XW, Y, z0), (sgn * (XW - 0.15), Y, z0), (sgn * (XW - 0.15), Y, z1), (sgn * XW, Y, z1))),
                          poly(quad(P, (sgn * (XW - 0.15), Y, z0), (sgn * (XW - 0.15), Y - 0.035, z0), (sgn * (XW - 0.15), Y - 0.035, z1), (sgn * (XW - 0.15), Y, z1))))
            cv.over(lit('#1e1008', '#6a4220'), board)
            groups = [[], [], []]
            Zz = z0 + 0.02
            while Zz < z1 - 0.05:
                h = 0.17 + 0.07 * rng.random()
                dz = 0.04 + 0.025 * rng.random()
                groups[int(rng.random() * 3)].append(quad(P, (sgn * (XW - 0.08), Y, Zz), (sgn * (XW - 0.08), Y + h, Zz), (sgn * (XW - 0.08), Y + h, Zz + dz), (sgn * (XW - 0.08), Y, Zz + dz)))
                Zz += dz + 0.012 + 0.02 * rng.random()
            for gi, g in enumerate(groups):
                m = polys(g, soft=0.7)
                cv.over(lit(('#2a1a0e', '#24160c', '#30200e')[gi], ('#d09a62', '#c08a58', '#dcaa6e')[gi]), m)
                cv.mul(m * (1 - shift(m, sgn * 0.004, 0)), 0.35)
    for (X, Zz) in ((-0.72, 1.2), (-0.72, 2.05), (-0.72, 3.0), (0.72, 2.45), (0.72, 3.4)):
        px, py = P(X, YF, Zz)
        s_ = 0.42 / Zz
        bk = union(rect(px - s_ * 0.16, py - s_ * 0.2, px + s_ * 0.16, py), ell(px, py, s_ * 0.16, s_ * 0.05))
        cv.shape(bk, lit('#2a1a0c', '#b08048'), bevel=0.006, gloss=0.1, shadow=0.2, outline=0.45)
        cv.mul(bk * lines([((px - s_ * 0.16, py - s_ * k * 0.04), (px + s_ * 0.16, py - s_ * k * 0.04)) for k in range(1, 5)], 0.002), 0.4)
        cv.shape(ells([(px - s_ * 0.08, py - s_ * 0.21, s_ * 0.05, s_ * 0.025), (px + s_ * 0.04, py - s_ * 0.22, s_ * 0.05, s_ * 0.025), (px - s_ * 0.02, py - s_ * 0.24, s_ * 0.05, s_ * 0.025)]),
                 lit('#3a2414', '#d09a62'), bevel=0.003, shadow=0, outline=0.4, ow=0.004)
    for (X, Y, Zz) in hall_lamps:
        px, py = P(X, Y, Zz)
        bx_, by_ = P(X, YF, Zz)
        cv.shape(line([(px, py), (bx_, by_)], 0.012 / Zz), '#6a4a26', bevel=0.002, shadow=0, outline=0.4, ow=0.004)
        cv.shape(ell(px, py, 0.03 / Zz, 0.012 / Zz), '#8a5a2a', bevel=0.003, shadow=0, outline=0.4, ow=0.004)
        cv.add('#ffb050', rmask(px, py - 0.01 / Zz, 0.06 / Zz) ** 2 * 0.9)
        cv.add('#fff0c0', ell(px, py - 0.012 / Zz, 0.006 / Zz, 0.012 / Zz, soft=1.0))
    # the king's lamp on its bronze stand
    cv.shape(union(line([(0.52, 0.545), (0.52, 0.985)], 0.012), line([(0.52, 0.95), (0.47, 1.0)], 0.01), line([(0.52, 0.95), (0.57, 1.0)], 0.01)),
             '#8a6a30', bevel=0.004, gloss=0.5, shadow=0.25, outline=0.5)
    cv.shape(ell(0.52, 0.548, 0.042, 0.012), '#a07a38', bevel=0.005, gloss=0.5, shadow=0.15, outline=0.5)
    lamp(cv, 0.5, 0.54, 0.045, body='#9a6634', light=0.0, flame_s=0.042, glow=0.8)
    cv.add('#ffb050', rmask(lfx, lfy - 0.02, 0.2) ** 2 * 0.75)
    # the scribe on his stool pressing the stylus into a fresh tablet
    x, sb, s = 0.25, 0.83, 0.52
    hp, nk = (x - 0.005, sb), (x + 0.012, sb - s * 0.36)
    cv.shape(union(rect(x - 0.06, sb - 0.005, x + 0.07, sb + 0.018), line([(x - 0.05, sb + 0.01), (x - 0.06, 0.985)], 0.012), line([(x + 0.06, sb + 0.01), (x + 0.07, 0.985)], 0.012)),
             '#5a3a1e', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.5)
    robe = [(x - 0.04, nk[1] + 0.03), (x + 0.04, nk[1] + 0.03), (x + 0.13, sb - 0.01), (x + 0.135, sb + 0.07), (x - 0.04, sb + 0.06)]
    tablet(cv, x + 0.13, nk[1] + 0.07, 0.05, 0.062, ang=-10, col='#c08a5a', rng=rng, glow=0.12)
    f = figure(cv, nk, hp, s, arms=([(x + 0.05, nk[1] + 0.09), (x + 0.115, nk[1] + 0.085)], [(x + 0.06, nk[1] + 0.07), (x + 0.12, nk[1] + 0.035)]),
               legs=([(x + 0.12, sb + 0.005), (x + 0.12, 0.975)], [(x + 0.13, sb + 0.01), (x + 0.135, 0.98)]), cloth='#d8ccb0', skin='#a06a44',
               robe=robe, robec='#d0c2a2', hair='short', hairc='#1a120c', hat='topknot', hatc='#1a120c', beard='short', beardc='#2a1a10', d=1, spread=0.35,
               lit=('#ffb060', 1.0, -0.3, 0.45), sh=0.3)
    fr_ = lines([((x - 0.03 + k * 0.012, sb + 0.058), (x - 0.03 + k * 0.012, sb + 0.074)) for k in range(14)], 0.003)
    cv.shape(fr_, '#c8a050', bevel=0, shadow=0, outline=0.3, ow=0.003)
    hx_, hy_ = f['hands'][1]
    cv.shape(line([(hx_ - 0.004, hy_ - 0.03), (hx_ + 0.012, hy_ + 0.02)], 0.005), '#c8b070', bevel=0.002, shadow=0, outline=0.4, ow=0.003)
    # the king reading a tablet held up to the lamplight
    x, base, s = 0.745, 1.035, 0.64
    nk, hp = (0.736, base - s * 0.8), (0.742, base - s * 0.46)
    tablet(cv, 0.628, nk[1] - 0.04, 0.058, 0.075, ang=12, col='#c8925e', rng=rng, glow=0.2, sh=0.2)
    robe = [(0.69, nk[1] + 0.05), (0.79, nk[1] + 0.05), (0.835, 1.06), (0.655, 1.06)]
    f = figure(cv, nk, hp, s, arms=([(0.7, nk[1] + 0.1), (0.64, nk[1] + 0.012)], [(0.68, nk[1] + 0.075), (0.615, nk[1] - 0.012)]),
               cloth='#7a1c24', skin='#a86e48', robe=robe, robec='#6a1820', hat='tiara', hatc='#ece4d2', beard='square', beardc='#1c120c',
               hair='short', hairc='#1c120c', d=-1, spread=0.45, lit=('#ffb060', -1.0, -0.2, 0.55), sh=0.3)
    hem = lines([((0.66 + k * 0.011, 0.985), (0.658 + k * 0.011, 1.02)) for k in range(17)], 0.004)
    cv.shape(hem, '#e0b040', bevel=0, shadow=0, outline=0.35, ow=0.003)
    sash = poly([(0.69, nk[1] + 0.13), (0.8, nk[1] + 0.21), (0.8, nk[1] + 0.25), (0.685, nk[1] + 0.17)])
    cv.shape(sash, '#8a2a30', bevel=0.006, gloss=0.2, shadow=0.15, outline=0.45)
    cv.shape(lines([((0.685, nk[1] + 0.17), (0.8, nk[1] + 0.25))], 0.006), '#e0b040', bevel=0, shadow=0, outline=0.3, ow=0.003)
    return fin(cv, vig=0.4)


# ============================================================== LIBRARY 2 - the books from the ships
def merchant_ship(cv, x, wl, s, rng, hull='#5a3a22', sail='#e8dcc0'):
    """Ancient merchant ship (round hull, swan-neck stern post, furled square sail) moored with its bow to the left."""
    hm = poly(cr([(x - s * 0.5, wl - s * 0.16), (x - s * 0.3, wl - s * 0.12), (x + s * 0.2, wl - s * 0.12), (x + s * 0.42, wl - s * 0.16),
                  (x + s * 0.5, wl - s * 0.05), (x + s * 0.36, wl + s * 0.05), (x - s * 0.36, wl + s * 0.05), (x - s * 0.47, wl - s * 0.04)], 4, True))
    neck = sline([(x + s * 0.4, wl - s * 0.14), (x + s * 0.52, wl - s * 0.3), (x + s * 0.47, wl - s * 0.42), (x + s * 0.4, wl - s * 0.4)], s * 0.035)
    mast = rect(x - s * 0.012, wl - s * 0.85, x + s * 0.012, wl - s * 0.12)
    yard = poly([(x - s * 0.32, wl - s * 0.8), (x + s * 0.32, wl - s * 0.8), (x + s * 0.3, wl - s * 0.77), (x - s * 0.3, wl - s * 0.77)])
    furl = spoly([(x - s * 0.29, wl - s * 0.79), (x + s * 0.29, wl - s * 0.79), (x + s * 0.27, wl - s * 0.762), (x, wl - s * 0.75), (x - s * 0.27, wl - s * 0.762)], 4)
    rig = lines([((x, wl - s * 0.85), (x - s * 0.5, wl - s * 0.16)), ((x, wl - s * 0.85), (x + s * 0.44, wl - s * 0.17))], 0.0028)
    cv.shape(rig, '#3a2a1c', bevel=0, shadow=0, outline=0.25, ow=0.003)
    cv.shape(mast, darken(hull, 0.1), bevel=0.004, gloss=0.2, shadow=0.2, outline=0.5)
    cv.shape(yard, darken(hull, 0.15), bevel=0.003, shadow=0.1, outline=0.45)
    cv.shape(furl, sail, bevel=0.01, gloss=0.2, shadow=0.15, outline=0.45)
    cv.mul(furl * lines([((x + s * k, wl - s * 0.8), (x + s * (k + 0.02), wl - s * 0.72)) for k in np.arange(-0.25, 0.3, 0.07)], 0.003), 0.3)
    cv.shape(neck, hull, bevel=0.006, gloss=0.3, shadow=0.2, outline=0.5)
    cv.shape(hm, vgrad(lighten(hull, 0.1), darken(hull, 0.3), wl - s * 0.16, wl + s * 0.05), bevel=0.016, gloss=0.3, shadow=0.3, outline=0.55)
    cv.over('#c8a060', hm * band(wl - s * 0.105, wl - s * 0.085) * 0.8)
    oar = line([(x + s * 0.36, wl - s * 0.2), (x + s * 0.28, wl + s * 0.06)], s * 0.025)
    cv.shape(oar, darken(hull, 0.2), bevel=0.003, gloss=0.2, shadow=0.15, outline=0.45)
    cargo = ells([(x - s * 0.25 + k * s * 0.07, wl - s * 0.15, s * 0.028, s * 0.04) for k in range(5)])
    cv.shape(cargo * band(-1, wl - s * 0.12), '#b86a3a', bevel=0.004, gloss=0.3, shadow=0.15, outline=0.45)
    cv.mul(hm * lines([((x - s * 0.45, wl - s * 0.04 + k * s * 0.03), (x + s * 0.45, wl - s * 0.04 + k * s * 0.03)) for k in range(3)], 0.002), 0.3)
    return hm


@reg
def hz_sa_library_c2():
    cv = Canvas(52103)
    rng = cv.rng
    hz = 0.5
    sx, sy = 0.36, 0.44
    cv.fill(vstops([(0.0, '#3a5c9c'), (0.18, '#7a8cbc'), (0.33, '#e4b08c'), (0.44, '#ffd49c'), (hz, '#fff0c8')]))
    cv.add('#ffd080', rmask(sx, sy, 0.75) ** 2 * 0.75)
    n = anoise(rng, 2.0, 9, 3)
    clm = np.clip((n - 0.52) * 4, 0, 1) * vmask(0.06, 0.14) * vmask(0.34, 0.24)
    cv.over('#f6c8a8', clm * 0.7)
    cv.add('#fff0c8', clm * rmask(sx, sy, 0.5) * 0.6)
    cv.add('#fff4d0', rmask(sx, sy, 0.14) ** 2 * 0.85)
    cv.over('#fffcf0', ell(sx, sy, 0.036, soft=1.5) * band(-1, hz))
    # the sea with the sun's road of light
    sea = band(hz, 1.1, 0.6)
    cv.over(vstops([(hz, '#e8c098'), (0.56, '#6a7aa0'), (0.72, '#2a4870')]), sea)
    wv = anoise(rng, 3, 60, 2)
    road = np.clip(1 - np.abs(XN - sx) / (0.025 + (YN - hz) * 0.6), 0, 1)
    cv.add('#ffe8b0', sea * road * 0.35)
    cv.add('#fff4d0', sea * np.clip((wv - 0.5) * 4, 0, 1) * road * 0.9)
    cv.add('#ffe0b0', sea * np.clip((wv - 0.6) * 3, 0, 1) * 0.15)
    # Pharos island and the lighthouse
    isl = poly([(0.4, hz + 0.004), (0.46, hz - 0.012), (0.72, hz - 0.014), (0.78, hz + 0.004)], soft=1.0)
    cv.over('#b8907a', isl)
    cv.over('#c09a80', rects([(0.47 + k * 0.03, hz - 0.03 - 0.01 * (k % 3), 0.49 + k * 0.03, hz - 0.01) for k in range(8)]) * hmask(0.46, 0.47))
    lx, lb = 0.585, hz - 0.012
    ph = union(poly([(lx - 0.035, lb), (lx - 0.03, lb - 0.17), (lx + 0.03, lb - 0.17), (lx + 0.035, lb)]),
               poly([(lx - 0.022, lb - 0.17), (lx - 0.019, lb - 0.25), (lx + 0.019, lb - 0.25), (lx + 0.022, lb - 0.17)]),
               rect(lx - 0.012, lb - 0.3, lx + 0.012, lb - 0.25))
    cv.shape(ph, hgrad('#fae0bc', '#b89888', lx - 0.035, lx + 0.035), bevel=0.006, gloss=0.2, shadow=0, outline=0.35)
    cv.mul(ph * lines([((lx - 0.04, lb - 0.17), (lx + 0.04, lb - 0.17)), ((lx - 0.03, lb - 0.25), (lx + 0.03, lb - 0.25))], 0.004), 0.4)
    cv.add('#ffcf70', rmask(lx, lb - 0.315, 0.06) ** 2 * 0.9)
    cv.add('#fff4c0', ell(lx, lb - 0.315, 0.008, 0.012, soft=1.0))
    city = []
    for k in range(14):
        x0 = -0.2 + k * 0.045
        if x0 > 0.36:
            break
        city.append((x0, hz - 0.012 - 0.018 * rng.random(), x0 + 0.04, hz + 0.002))
    cv.over('#c49a84', rects(city) * 0.9)
    # the merchant ship moored at the quay
    wl = 0.655
    merchant_ship(cv, 0.86, wl, 0.5, rng)
    # the stone quay
    qd = band(0.66, 1.1, 0.6)
    qc = vstops([(0.66, '#d8b080'), (0.72, '#b08458'), (1.0, '#6a4a30')])
    cv.over(np.clip(qc * bump(rng, 10, 3, 0.8, -0.6, 0.3)[..., None], 0, 1), qd)
    blocks = [((XMIN, 0.70), (XMAX, 0.70)), ((XMIN, 0.665), (XMAX, 0.665))] + [((x, 0.665), (x, 0.70)) for x in np.arange(-0.2, 1.3, 0.11)]
    cv.mul(lines(blocks, 0.004), 0.4)
    cv.add('#fff0c0', band(0.662, 0.67, 1.0) * 0.35)
    jt = lines([((x, 0.72), (x - 0.25, 1.05)) for x in np.arange(-0.1, 1.4, 0.16)] + [((XMIN, y), (XMAX, y)) for y in (0.78, 0.88)], 0.003)
    cv.mul(jt * qd, 0.25)

    def scribe(x, base, s, col, pen=True, look=1):
        hp_, nk_ = (x, base - s * 0.1), (x + 0.004 * look, base - s * 0.46)
        robe = [(x - s * 0.13, nk_[1] + s * 0.06), (x + s * 0.13, nk_[1] + s * 0.06), (x + s * 0.32, base - s * 0.02), (x - s * 0.24, base)]
        f_ = figure(cv, nk_, hp_, s, arms=([(x + s * 0.12, nk_[1] + s * 0.2), (x + s * 0.27, nk_[1] + s * 0.27)], [(x + s * 0.16, nk_[1] + s * 0.16), (x + s * 0.3, nk_[1] + s * 0.24)]),
                    cloth=col, skin='#8a5434', robe=robe, robec=darken(col, 0.04), hair=None, d=1, spread=0.35, lit=('#ffd090', -1.0, -0.4, 0.35), sh=0.3)
        rim(cv, f_['mask'], '#fff0c0', -1, -0.4, 0.6, 0.005)
        dx0, dy0 = x + s * 0.22, base - s * 0.2
        desk = poly([(dx0, dy0), (dx0 + s * 0.36, dy0 - s * 0.06), (dx0 + s * 0.38, dy0 - s * 0.01), (dx0 + s * 0.02, dy0 + s * 0.05)])
        cv.shape(union(desk, line([(dx0 + s * 0.04, dy0 + s * 0.04), (dx0 + s * 0.05, base)], 0.008), line([(dx0 + s * 0.34, dy0), (dx0 + s * 0.35, base)], 0.008)),
                 '#7a5030', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.5)
        pap = poly([(dx0 + s * 0.03, dy0 - s * 0.005), (dx0 + s * 0.33, dy0 - s * 0.055), (dx0 + s * 0.345, dy0 - s * 0.025), (dx0 + s * 0.045, dy0 + s * 0.025)])
        cv.shape(pap, '#f0e2b8', bevel=0.003, gloss=0.2, shadow=0.1, outline=0.4, ow=0.004)
        cv.mul(pap * lines([((dx0 + s * 0.06, dy0 + s * (0.005 - 0.01 * k)), (dx0 + s * 0.3, dy0 - s * (0.035 + 0.01 * k))) for k in range(3)], 0.0025), 0.3)
        roll(cv, dx0 + s * 0.3, dy0 - s * 0.07, dx0 + s * 0.4, dy0 - s * 0.085, 0.009)
        return f_

    scribe(0.1, 0.9, 0.3, '#ece6d6')
    scribe(0.3, 0.935, 0.32, '#f2ecdc')
    # the official stacking the original rolls in a handcart, the anxious sailor
    cx_, cb = 0.55, 0.9
    cart = union(rect(cx_ - 0.08, cb - 0.1, cx_ + 0.08, cb - 0.035), line([(cx_ + 0.08, cb - 0.08), (cx_ + 0.16, cb - 0.13)], 0.01))
    cv.shape(cart, '#7a5030', bevel=0.006, gloss=0.2, shadow=0.3, outline=0.5)
    for i in range(3):
        for j in range(4 - i):
            roll(cv, cx_ - 0.065 + j * 0.035 + i * 0.017, cb - 0.112 - i * 0.02, cx_ - 0.065 + j * 0.035 + i * 0.017 + 0.001, cb - 0.112 - i * 0.02, 0.0105, sh=0.15)
    wh = ring(cx_ - 0.03, cb - 0.025, 0.035, 0.035, 0.008)
    cv.shape(union(wh, lines([((cx_ - 0.03 + 0.035 * math.cos(t), cb - 0.025 + 0.035 * math.sin(t)), (cx_ - 0.03 - 0.035 * math.cos(t), cb - 0.025 - 0.035 * math.sin(t))) for t in (0.3, 1.35, 2.4)], 0.004)),
             '#5a3a20', bevel=0.004, gloss=0.2, shadow=0.25, outline=0.5)
    x, base, s = 0.67, 0.93, 0.36
    nk, hp = stand(x, base, s, -0.05)
    robe = [(x - s * 0.13, nk[1] + s * 0.08), (x + s * 0.13, nk[1] + s * 0.08), (x + s * 0.18, base - s * 0.02), (x - s * 0.17, base - s * 0.02)]
    f = figure(cv, nk, hp, s, arms=([(x - s * 0.12, nk[1] + s * 0.2), (x - s * 0.24, nk[1] + s * 0.22)], [(x - s * 0.14, nk[1] + s * 0.15), (x - s * 0.28, nk[1] + s * 0.17)]),
               cloth='#2e5a8a', skin='#9a6040', robe=robe, robec='#2a4e78', hair='short', hairc='#1a120c', d=-1, spread=0.4, lit=('#ffd090', -1.0, -0.4, 0.4), sh=0.3)
    rim(cv, f['mask'], '#fff0c0', -1, -0.4, 0.6, 0.005)
    hx_, hy_ = f['hands'][1]
    roll(cv, hx_ - 0.03, hy_ + 0.006, hx_ + 0.012, hy_ - 0.002, 0.011)
    x, base, s = 0.91, 0.86, 0.3
    nk, hp = stand(x, base, s, 0.0)
    f = figure(cv, nk, hp, s, arms=([(x - s * 0.1, nk[1] + s * 0.16), (x - s * 0.06, nk[1] + s * 0.08)], [(x - s * 0.14, nk[1] + s * 0.14), (x - s * 0.05, nk[1] + s * 0.06)]),
               legs=([(x - s * 0.03, base - s * 0.22), (x - s * 0.05, base)], [(x + s * 0.04, base - s * 0.22), (x + s * 0.06, base)]),
               cloth='#9a5a3a', skin='#8a5434', legc='#8a5434', hat='cap', hatc='#5a4a3a', d=-1, spread=0.4, lit=('#ffd090', -1.0, -0.4, 0.4), sh=0.3)
    rim(cv, f['mask'], '#fff0c0', -1, -0.4, 0.6, 0.005)
    return fin(cv, vig=0.3)


# ============================================================== LIBRARY 3 - the House of Wisdom
@reg
def hz_sa_library_c3():
    cv = Canvas(52104)
    rng = cv.rng
    cv.fill(vstops([(0.0, '#0c1230'), (0.5, '#1c2448'), (1.0, '#141830')]))
    tex = noise(rng, 14, 3)
    # the dome: its inner surface (deep blue, gold stars, ribs) above a curved drum pierced by small windows
    xs = XN[0, :]
    crv = 0.075 + 0.2 * ((xs - 0.5) / 0.55) ** 2
    domem = 1 - below(crv, 1.0)
    cv.over(vstops([(0.0, '#0a1234'), (0.25, '#1a2a5e')]), domem)
    ribs = Z()
    for k in range(-7, 8):
        ribs = union(ribs, line([(0.5 + k * 0.012, -0.3), (0.5 + k * 0.1, 0.32)], 0.005))
    cv.add('#c8a040', ribs * domem * 0.3)
    st8 = []
    for k in range(-8, 9):
        for j in range(3):
            x = 0.5 + k * 0.07 + 0.035 * (j % 2)
            y = 0.0 + j * 0.05
            if y < 0.075 + 0.2 * ((x - 0.5) / 0.55) ** 2 - 0.02:
                st8.append(star(x, y, 0.009, 8, 0.45))
    cv.add('#f0c860', union(*st8) * domem * 0.8)
    drum = below(crv, 1.0) * (1 - below(crv + 0.055, 1.0))
    cv.over(np.clip(vstops([(0.0, '#8a6a40'), (0.4, '#c8a068')]) * (0.9 + 0.15 * tex)[..., None], 0, 1), drum)
    dw = []
    for k in range(-6, 7):
        x = 0.5 + k * 0.085
        y = 0.075 + 0.2 * ((x - 0.5) / 0.55) ** 2 + 0.015
        dw.append(union(rect(x - 0.011, y + 0.008, x + 0.011, y + 0.034), ell(x, y + 0.008, 0.011)))
    dwm = union(*dw)
    cv.over('#fff4d8', dwm)
    cv.add('#fff0c0', blur(dwm, 0.012) * 0.8)
    cv.mul(np.clip(drum - shift(drum, 0, -0.006), 0, 1), 0.4)
    # back wall in warm sunlit plaster, the great arched niche with its lattice window
    wallc = vstops([(0.2, '#8a6a3c'), (0.5, '#c89a5c'), (0.75, '#a87844')])
    cv.over(np.clip(wallc * (0.85 + 0.25 * tex)[..., None], 0, 1), below(crv + 0.055, 1.0) * band(-1, 0.8, 0.6))
    ax0, ax1, atop, abase = 0.26, 0.74, 0.28, 0.74
    arch = union(rect(ax0, atop + 0.08, ax1, abase), spoly([(ax0, atop + 0.1), (ax0 + 0.04, atop + 0.03), (0.5, atop - 0.04), (ax1 - 0.04, atop + 0.03), (ax1, atop + 0.1)], 4))
    frame = sub(union(rect(ax0 - 0.035, atop + 0.08, ax1 + 0.035, abase), spoly([(ax0 - 0.035, atop + 0.1), (ax0 + 0.01, atop - 0.0), (0.5, atop - 0.085), (ax1 - 0.01, atop - 0.0), (ax1 + 0.035, atop + 0.1)], 4)), arch)
    cv.shape(frame, '#2a9a9a', bevel=0.012, gloss=0.4, shadow=0.3, outline=0.5)
    tile = lines([((x, 0.0), (x, 1.0)) for x in np.arange(0.2, 0.8, 0.012)] + [((0.0, y), (1.0, y)) for y in np.arange(0.0, 0.8, 0.012)], 0.002)
    cv.mul(frame * tile, 0.3)
    cv.over(vstops([(atop, '#2a2a50'), (0.55, '#3a3458'), (abase, '#2a2440')]), arch)
    # lattice window high in the niche, blazing with sun
    wx, wy, wr = 0.5, 0.33, 0.062
    win = union(rect(wx - wr, wy, wx + wr, wy + 0.09), ell(wx, wy, wr))
    cv.over('#fff6d8', win)
    cv.mul(lattice_star(wx, wy + 0.03, 0.1, 0.006) * win, 0.75)
    cv.add('#fff0c0', rmask(wx, wy + 0.04, 0.2) ** 2 * 0.6)
    # bookshelves in the niche (books lying flat, as they were kept)
    for yb in (0.51, 0.6, 0.69):
        cv.shape(rect(ax0 + 0.02, yb, ax1 - 0.02, yb + 0.012), '#5a3a1e', bevel=0.003, shadow=0.2, outline=0.4)
        books_flat(cv, ax0 + 0.025, ax1 - 0.025, yb, rng, n_rows=3, th=0.011)
    # side niches with more shelves
    for (x0, x1) in ((XMIN, 0.16), (0.84, XMAX)):
        nm = union(rect(x0 + 0.02, 0.4, x1 - 0.02, 0.76), ell((x0 + x1) / 2, 0.4, (x1 - x0) / 2 - 0.02, 0.07) * band(-1, 0.4))
        cv.over('#24203c', nm)
        for yb in (0.5, 0.6, 0.7):
            cv.shape(rect(x0 + 0.03, yb, x1 - 0.03, yb + 0.01), '#4a3018', bevel=0.003, shadow=0.15, outline=0.4)
            books_flat(cv, x0 + 0.035, x1 - 0.035, yb, rng, n_rows=2, th=0.011)
        cv.mul(nm, 0.25)
    # turquoise tile dado and the floor with its carpet
    dado = band(0.76, 0.84, 0.6)
    cv.over('#2a8a8a', dado)
    cv.mul(dado * tile, 0.35)
    cv.add('#7ae0d8', dado * vmask(0.84, 0.76) * 0.2)
    flo = band(0.835, 1.1, 0.6)
    cv.over(vstops([(0.835, '#5a3a2a'), (1.0, '#2a1a18')]), flo)
    carpet = poly([(0.12, 0.86), (0.88, 0.86), (1.0, 1.05), (0.0, 1.05)])
    cv.over('#7a1c22', carpet)
    cv.over('#c89a3a', sub(carpet, poly([(0.15, 0.875), (0.85, 0.875), (0.96, 1.05), (0.04, 1.05)])) * 0.85)
    cv.mul(carpet * lines([((0.3 + k * 0.08, 0.875), (0.25 + k * 0.1, 1.05)) for k in range(6)], 0.003), 0.3)
    # shafts of sunlight from the lattice falling on the table, star-shaped spots on the floor
    beam = poly([(wx - wr * 0.9, wy + 0.05), (wx + wr * 0.9, wy + 0.05), (0.63, 0.86), (0.37, 0.86)], soft=6.0)
    cv.add('#ffe8b0', beam * vmask(0.3, 0.8) * 0.38)
    cv.add('#fff0c8', beam * np.clip((noise(rng, 70, 1) - 0.82) * 6, 0, 1) * 0.5)
    spots = lattice_star(0.5, 0.9, 0.14, 0.008)
    cv.add('#ffe0a0', (1 - spots) * ell(0.5, 0.9, 0.14, 0.045) * 0.35)
    # the low table with an astrolabe and a geometric figure
    tt = poly([(0.36, 0.77), (0.64, 0.77), (0.67, 0.8), (0.33, 0.8)])
    cv.shape(union(tt, rect(0.34, 0.8, 0.355, 0.86), rect(0.645, 0.8, 0.66, 0.86), rect(0.33, 0.8, 0.67, 0.815)), '#5a3418', bevel=0.005, gloss=0.25, shadow=0.35, outline=0.5)
    cv.add('#ffd890', tt * 0.35)
    sh_ = poly([(0.42, 0.772), (0.5, 0.772), (0.51, 0.795), (0.41, 0.795)])
    cv.shape(sh_, '#f2e6c4', bevel=0.003, gloss=0.2, shadow=0.15, outline=0.4, ow=0.004)
    cv.mul(union(ring(0.46, 0.784, 0.014, 0.008, 0.0025), lines([((0.445, 0.776), (0.476, 0.776), (0.476, 0.792), (0.445, 0.792), (0.445, 0.776)), ((0.445, 0.792), (0.476, 0.776))], 0.0022)), 0.6)
    ast = ell(0.585, 0.784, 0.034, 0.013)
    cv.shape(ast, '#d4a040', bevel=0.004, gloss=0.6, shadow=0.25, outline=0.5)
    cv.mul(ring(0.585, 0.784, 0.024, 0.009, 0.002) * ast, 0.5)
    cv.mul(lines([((0.56, 0.784), (0.61, 0.784)), ((0.585, 0.774), (0.585, 0.794))], 0.002) * ast, 0.4)
    cv.shape(ring(0.585, 0.766, 0.006, 0.006, 0.003), '#d4a040', bevel=0.002, shadow=0, outline=0.4, ow=0.003)
    # three scholars reading and copying together
    sk = '#a06a44'

    def sitter(x, base, s, d, col, hat_c, arms, beard=None):
        hp_, nk_ = (x, base - s * 0.1), (x + d * 0.005, base - s * 0.47)
        robe = [(x - s * 0.15, nk_[1] + s * 0.05), (x + s * 0.15, nk_[1] + s * 0.05), (x + s * 0.3, base), (x - s * 0.3, base)]
        f_ = figure(cv, nk_, hp_, s, arms=arms(nk_), cloth=col, skin=sk, robe=robe, robec=darken(col, 0.06), hat='turban', hatc=hat_c, beard=beard, beardc='#2a2018',
                    hair=None, d=d, spread=0.45, lit=('#ffd090', 0.0, -1.0, 0.35), sh=0.3)
        rim(cv, f_['mask'], '#ffe0a0', 0, -1, 0.6, 0.005)
        return f_

    f = sitter(0.5, 0.775, 0.26, 1, '#e8e0cc', '#f4f0e6', lambda nk_: ([(0.47, nk_[1] + 0.08), (0.475, nk_[1] + 0.12)], [(0.53, nk_[1] + 0.08), (0.525, nk_[1] + 0.12)]), 'short')
    bkm = poly([(0.475, 0.715), (0.5, 0.708), (0.525, 0.715), (0.525, 0.735), (0.5, 0.728), (0.475, 0.735)])
    cv.shape(bkm, '#f0e4c0', bevel=0.003, shadow=0.1, outline=0.45, ow=0.004)
    f = sitter(0.22, 0.95, 0.42, 1, '#2a4a8a', '#f2ece0', lambda nk_: ([(0.26, nk_[1] - 0.03), (0.3, nk_[1] - 0.1)], [(0.29, nk_[1] + 0.01), (0.33, nk_[1] - 0.06)]), 'long')
    scx = 0.32
    scm = poly([(scx - 0.035, 0.68), (scx + 0.025, 0.68), (scx + 0.03, 0.83), (scx - 0.03, 0.83)])
    cv.shape(scm, '#d8c08a', bevel=0.004, gloss=0.15, shadow=0.3, outline=0.5)
    cv.mul(scm * lines([((scx - 0.025, y), (scx + 0.02, y)) for y in np.arange(0.7, 0.82, 0.012)], 0.0025), 0.35)
    cv.mul(scm * np.clip((noise(rng, 40, 2) - 0.5) * 2, 0, 1), 0.3)
    roll(cv, scx - 0.04, 0.678, scx + 0.032, 0.678, 0.008, col='#c8ae78')
    roll(cv, scx - 0.035, 0.832, scx + 0.035, 0.832, 0.008, col='#c8ae78')
    f = sitter(0.78, 0.96, 0.4, -1, '#b07a2a', '#3a4a8a', lambda nk_: ([(0.74, nk_[1] + 0.1), (0.69, nk_[1] + 0.13)], [(0.73, nk_[1] + 0.09), (0.67, nk_[1] + 0.11)]), 'full')
    pp = poly([(0.62, 0.84), (0.7, 0.835), (0.705, 0.86), (0.625, 0.866)])
    cv.shape(pp, '#f6ecd0', bevel=0.003, gloss=0.2, shadow=0.2, outline=0.45, ow=0.004)
    cv.mul(pp * lines([((0.63, 0.846 + k * 0.006), (0.69, 0.842 + k * 0.006)) for k in range(3)], 0.002), 0.4)
    hx_, hy_ = f['hands'][1]
    cv.shape(line([(hx_, hy_), (hx_ - 0.012, hy_ + 0.03)], 0.004), '#3a2a1a', bevel=0, shadow=0, outline=0.3, ow=0.003)
    cv.mul(rmask(0.0, 1.0, 0.5) + rmask(1.0, 1.0, 0.5), 0.35)
    return fin(cv, vig=0.4)


# ============================================================== LIBRARY 4 - the printed page
@reg
def hz_sa_library_c4():
    cv = Canvas(52105)
    rng = cv.rng
    tex = noise(rng, 12, 3)
    lx, ly = 0.42, 0.3
    Lw = np.clip(rmask(lx, ly + 0.15, 0.9) * 1.3, 0, 1)
    wallc = lmix('#3a2a1c', '#d8bc8a', Lw)
    cv.fill(np.clip(wallc * (0.88 + 0.2 * tex)[..., None], 0, 1))
    # timber framing
    tim = rects([(0.0, 0.2, 1.0, 0.235), (0.47, 0.0, 0.5, 0.7), (0.96, 0.0, 1.0, 0.7), (-0.1, 0.0, -0.06, 0.7)])
    tim = union(tim, line([(0.5, 0.235), (0.62, 0.0)], 0.03), line([(0.96, 0.235), (0.86, 0.0)], 0.03))
    cv.shape(tim, lmix('#1e120a', '#5a3a1e', Lw), bevel=0.006, gloss=0.1, shadow=0.3, outline=0.5)
    flo = band(0.7, 1.1, 0.6)
    cv.over(np.clip(lmix('#1c120a', '#7a5432', Lw) * (0.85 + 0.25 * anoise(rng, 2, 30, 2))[..., None], 0, 1), flo)
    cv.mul(lines([((x, 0.7), (x * 1.3 - 0.15, 1.1)) for x in np.arange(-0.1, 1.2, 0.09)], 0.003) * flo, 0.35)
    # the window onto the blue evening street, faces peering in, a stack of new books on the sill
    wx0, wx1, wy0, wy1 = 0.56, 0.9, 0.27, 0.5
    cv.shape(rect(wx0 - 0.02, wy0 - 0.02, wx1 + 0.02, wy1 + 0.03), '#4a3018', bevel=0.006, gloss=0.2, shadow=0.3, outline=0.5)
    win = rect(wx0, wy0, wx1, wy1)
    cv.over(vstops([(wy0, '#2a3a7a'), (wy1, '#5a6aa8')]), win)
    cv.over('#3a3a5a', polys([[(wx0, wy1), (wx0, 0.34), (0.62, 0.3), (0.66, 0.34), (0.66, wy1)], [(0.78, wy1), (0.78, 0.31), (0.83, 0.28), (0.88, 0.31), (0.88, wy1)]]) * win)
    cv.add('#ffcc70', rects([(0.6, 0.38, 0.615, 0.4), (0.8, 0.36, 0.815, 0.385)]) * 0.8)
    for (px, py, s, hat, col) in ((0.635, 0.44, 0.17, 'cap', '#5a3a6a'), (0.72, 0.43, 0.19, 'hood', '#3a5a3a'), (0.81, 0.445, 0.16, 'flatcap', '#6a2a2a')):
        hr_ = s * 0.075
        cv.shape(union(ell(px, py + hr_ * 2.4, hr_ * 2.2, hr_ * 1.4), ell(px, py, hr_ * 1.0)), col, bevel=0.006, gloss=0.2, shadow=0.1, outline=0.5)
        head_draw(cv, px, py, hr_, '#c89070', d=0, hair='short', hairc='#2a1a10', hat=hat, hatc=darken(col, 0.2))
        cv.add('#ffc070', ell(px, py, hr_ * 1.2) * 0.25)
    leads = lines([((x, wy0), (x + 0.1, wy1)) for x in np.arange(wx0 - 0.2, wx1, 0.05)] + [((x, wy0), (x - 0.1, wy1)) for x in np.arange(wx0, wx1 + 0.2, 0.05)], 0.0025)
    cv.mul(leads * win, 0.5)
    cv.add('#c8d8ff', win * 0.08)
    cv.shape(rect(wx0 - 0.03, wy1, wx1 + 0.03, wy1 + 0.025), '#6a4424', bevel=0.005, gloss=0.2, shadow=0.3, outline=0.5)
    bcols = ['#7a2a1e', '#5a3a1e', '#2a3a5a', '#6a2a1a', '#3a2a1a', '#7a4a2a']
    for k in range(6):
        y = wy1 - 0.012 * k
        cv.shape(rect(0.6 + 0.004 * (k % 2), y - 0.012, 0.69 - 0.003 * (k % 3), y), bcols[k], bevel=0.003, gloss=0.3, shadow=0.15, outline=0.45, ow=0.004)
        cv.over('#f0e6cc', rect(0.6 + 0.004 * (k % 2) + 0.004, y - 0.009, 0.69 - 0.003 * (k % 3) - 0.002, y - 0.003) * 0.7)
    # sheets hanging on lines to dry
    for (y0, y1, x0, x1, sz) in ((0.06, 0.08, -0.05, 1.05, 0.085), (0.15, 0.165, 0.02, 0.98, 0.075)):
        cv.shape(line([(x0, y0), ((x0 + x1) / 2, y0 + 0.02), (x1, y1)], 0.003), '#3a2a1a', bevel=0, shadow=0.1, outline=0.3, ow=0.003)
        x = x0 + 0.04
        while x < x1 - 0.06:
            t = (x - x0) / (x1 - x0)
            yy = y0 + (y1 - y0) * t + 0.02 * (1 - (2 * t - 1) ** 2)
            sm = poly([(x, yy), (x + sz * 0.8, yy + 0.003), (x + sz * 0.82, yy + sz * 1.05), (x + 0.004, yy + sz * 1.03)])
            cv.shape(sm, lmix('#8a8070', '#fbf6e8', Lw), bevel=0.004, gloss=0.2, shadow=0.25, outline=0.45, ow=0.004)
            cv.over('#4a4440', rects([(x + sz * 0.1, yy + sz * (0.12 + 0.11 * r_), x + sz * 0.72, yy + sz * (0.19 + 0.11 * r_)) for r_ in range(7)]) * sm * 0.35)
            cv.shape(rect(x + sz * 0.3, yy - 0.008, x + sz * 0.42, yy + 0.008), '#8a6a3a', bevel=0.002, shadow=0, outline=0.4, ow=0.003)
            x += sz * 0.95 + 0.012
    # the press
    wood = '#6a4426'
    pressm = rects([(0.06, 0.22, 0.1, 0.98), (0.3, 0.22, 0.34, 0.98), (0.03, 0.22, 0.37, 0.29), (0.03, 0.58, 0.37, 0.62)])
    cv.shape(pressm, vgrad(lighten(wood, 0.15), darken(wood, 0.3), 0.22, 0.98), bevel=0.01, gloss=0.25, shadow=0.35, outline=0.55)
    cv.add('#ffc070', pressm * hmask(0.06, 0.36) * 0.12)
    scr = rect(0.188, 0.29, 0.212, 0.46)
    cv.shape(scr, '#8a6a3c', bevel=0.008, gloss=0.4, shadow=0.2, outline=0.5)
    cv.mul(lines([((0.188, y), (0.212, y + 0.012)) for y in np.arange(0.29, 0.46, 0.014)], 0.0035) * scr, 0.5)
    cv.shape(rect(0.13, 0.46, 0.27, 0.5), '#5a3a1e', bevel=0.006, gloss=0.25, shadow=0.3, outline=0.5)
    cv.shape(rect(-0.02, 0.52, 0.42, 0.55), '#7a5030', bevel=0.005, gloss=0.25, shadow=0.3, outline=0.5)
    cv.shape(rect(0.14, 0.5, 0.26, 0.52), '#2a2624', bevel=0.003, gloss=0.4, shadow=0.1, outline=0.45)
    cv.add('#c0c0c0', lines([((x, 0.503), (x, 0.517)) for x in np.arange(0.145, 0.26, 0.008)], 0.002) * 0.3)
    tym = poly([(-0.02, 0.52), (0.1, 0.52), (0.03, 0.36), (-0.07, 0.36)])
    cv.shape(sub(tym, poly([(0.0, 0.51), (0.085, 0.51), (0.03, 0.375), (-0.05, 0.375)])), '#5a3a1e', bevel=0.004, shadow=0.2, outline=0.5)
    cv.over('#f2ead6', poly([(0.0, 0.51), (0.085, 0.51), (0.03, 0.375), (-0.05, 0.375)]) * 0.92)
    bar = line([(0.2, 0.4), (0.33, 0.43), (0.47, 0.455)], 0.016)
    cv.shape(bar, '#4a3018', bevel=0.005, gloss=0.3, shadow=0.3, outline=0.5)
    cv.shape(ell(0.475, 0.457, 0.012), '#3a2412', bevel=0.004, gloss=0.3, shadow=0, outline=0.5)
    # the printer hauling on the bar
    x, base, s = 0.6, 0.97, 0.5
    nk, hp = (0.565, base - s * 0.79), (0.61, base - s * 0.45)
    f = figure(cv, nk, hp, s, arms=([(0.52, nk[1] + 0.03), (0.48, 0.452)], [(0.53, nk[1] + 0.06), (0.482, 0.462)]),
               legs=([(0.6, base - s * 0.24), (0.53, base)], [(0.66, base - s * 0.24), (0.67, base)]),
               cloth='#efe6d2', skin='#c08060', legc='#4a3a2a', shoe='#2a1a10', hair='short', hairc='#5a3a1c', hat='cap', hatc='#7a2a24', d=-1, spread=0.45,
               lit=('#ffc070', -1.0, -0.3, 0.3), sh=0.35)
    ux_, uy_ = hp[0] - nk[0], hp[1] - nk[1]
    ap = poly([(nk[0] - 0.026 + ux_ * 0.25, nk[1] + uy_ * 0.25), (nk[0] + 0.026 + ux_ * 0.25, nk[1] + uy_ * 0.25), (hp[0] + 0.04 + ux_ * 0.45, hp[1] + uy_ * 0.45),
               (hp[0] - 0.035 + ux_ * 0.45, hp[1] + uy_ * 0.45)])
    cv.shape(ap, '#7a6a52', bevel=0.006, gloss=0.15, shadow=0.15, outline=0.45)
    # the compositor at his sloping type case
    cv.shape(union(poly([(0.64, 0.7), (0.98, 0.66), (1.0, 0.74), (0.66, 0.77)]), rect(0.68, 0.76, 0.7, 0.99), rect(0.95, 0.73, 0.97, 0.99)), '#5a3a1e',
             bevel=0.006, gloss=0.2, shadow=0.35, outline=0.5)
    case = poly([(0.66, 0.705), (0.97, 0.668), (0.985, 0.728), (0.675, 0.76)])
    cv.over('#3a2412', case)
    grid = lines([((0.66 + k * 0.025, 0.705 - k * 0.003), (0.675 + k * 0.025, 0.76 - k * 0.0033)) for k in range(13)] +
                 [((0.66 + 0.003 * j, 0.705 + j * 0.011), (0.97 + 0.003 * j, 0.668 + j * 0.012)) for j in range(6)], 0.003)
    cv.over('#8a6a40', grid * case)
    cv.add('#c0c0c0', case * np.clip((noise(rng, 120, 1) - 0.6) * 3, 0, 1) * 0.3)
    x, base, s = 0.86, 1.02, 0.52
    nk, hp = stand(x, base, s, -0.12)
    f = figure(cv, nk, hp, s, arms=([(0.85, nk[1] + 0.12), (0.8, 0.7)], [(0.82, nk[1] + 0.13), (0.75, 0.705)]),
               legs=([(x - 0.01, base - s * 0.24), (x - 0.02, base)], [(x + 0.03, base - s * 0.24), (x + 0.04, base)]),
               cloth='#3a5a3a', skin='#c08060', legc='#3a2a2a', shoe='#1a120a', hair='short', hairc='#2a1a10', d=-1, spread=0.4,
               lit=('#ffc070', -1.0, -0.3, 0.3), sh=0.35)
    hx_, hy_ = f['hands'][0]
    cv.shape(rect(hx_ - 0.03, hy_ - 0.006, hx_ + 0.005, hy_ + 0.006), '#a0a0a8', bevel=0.003, gloss=0.6, shadow=0.15, outline=0.45, ow=0.004)
    cv.add('#ffb060', rmask(lx, ly + 0.2, 0.5) ** 2 * 0.25)
    cv.mul(rmask(0.0, 1.0, 0.45) + rmask(1.0, 0.0, 0.3), 0.35)
    return fin(cv, vig=0.4)


# ============================================================== LIBRARY 5 - every book for everyone
@reg
def hz_sa_library_c5():
    cv = Canvas(52106)
    rng = cv.rng
    vx, vy, fo = 0.5, 0.42, 0.5
    P = hallP(vx, vy, fo)
    XW, YF, ZN, ZF = 1.0, -1.16, 0.8, 3.0
    YS = 0.6
    cv.fill('#06081a')
    # barrel vault with coffers
    vault = Z()
    for Zz in np.arange(0.9, ZF, 0.3):
        cx_, cy_ = P(0, YS, Zz)
        r_ = fo * XW / Zz
        vault = union(vault, arc(cx_, cy_, r_, r_ * 0.95, 180, 360, 0.004 / max(0.6, Zz * 0.4)))
    cv.over(vstops([(0.0, '#141c3a'), (0.4, '#1c2448')]), band(-0.2, 0.5))
    rib = Z()
    for a in np.linspace(195, 345, 9):
        p0 = (P(0, YS, ZN)[0] + fo * XW / ZN * math.cos(math.radians(a)), P(0, YS, ZN)[1] + fo * XW / ZN * 0.95 * math.sin(math.radians(a)))
        p1 = (P(0, YS, ZF)[0] + fo * XW / ZF * math.cos(math.radians(a)), P(0, YS, ZF)[1] + fo * XW / ZF * 0.95 * math.sin(math.radians(a)))
        rib = union(rib, line([p0, p1], 0.004))
    cv.add('#5a6aa8', union(vault, rib) * 0.35)
    # far wall with tall arched windows onto the city at night
    fx0, fy0 = P(-XW, YS, ZF)
    fx1, fy1 = P(XW, YF, ZF)
    cv.over('#1a1a30', rect(fx0, fy0 - 0.06, fx1, fy1))
    for k in (-0.62, 0.0, 0.62):
        a_, b_ = P(k - 0.25, -0.55, ZF), P(k + 0.25, 0.4, ZF)
        wm = union(rect(a_[0], b_[1], b_[0], a_[1]), ell((a_[0] + b_[0]) / 2, b_[1], (b_[0] - a_[0]) / 2, (b_[0] - a_[0]) / 2))
        cv.over(vgrad('#14205a', '#3a4890', b_[1] - 0.03, a_[1]), wm)
        cv.add('#7a8ad0', wm * vmask(b_[1], a_[1]) * 0.25)
        bl = []
        for j in range(7):
            bx = a_[0] + (b_[0] - a_[0]) * (j + 0.5) / 7
            bh = 0.015 + 0.05 * rng.random()
            bl.append((bx - 0.005, a_[1] - bh, bx + 0.005, a_[1]))
        cv.over('#0c1028', rects(bl) * wm)
        dots = [(a_[0] + (b_[0] - a_[0]) * rng.random(), a_[1] - 0.06 * rng.random(), 0.0018, 0.0018) for _ in range(22)]
        cv.add('#ffcc70', ells(dots, soft=0.7) * wm)
        cv.add('#e8eeff', ells([(a_[0] + (b_[0] - a_[0]) * rng.random(), b_[1] + 0.04 * rng.random(), 0.0015, 0.0015) for _ in range(5)], soft=0.7) * wm)
        cv.mul(lines([(((a_[0] + b_[0]) / 2, b_[1] - 0.03), ((a_[0] + b_[0]) / 2, a_[1])), ((a_[0], (a_[1] + b_[1]) / 2), (b_[0], (a_[1] + b_[1]) / 2))], 0.003) * wm, 0.6)
        cv.add('#3a4890', blur(wm, 0.02) * 0.4)
    # left: tall wooden bookshelves; right: glowing glass server racks
    lw = poly(quad(P, (-XW, YS, ZN), (-XW, YS, ZF), (-XW, YF, ZF), (-XW, YF, ZN)))
    rw = poly(quad(P, (XW, YS, ZN), (XW, YS, ZF), (XW, YF, ZF), (XW, YF, ZN)))
    cv.over(vgrad('#4a2a14', '#2a180c', 0.0, 1.0), lw)
    bk = [[], [], [], []]
    for Y0 in np.arange(YF + 0.05, YS - 0.1, 0.22):
        Zz = ZN + 0.02
        while Zz < ZF - 0.05:
            dz = 0.025 + 0.02 * rng.random()
            h = 0.14 + 0.05 * rng.random()
            bk[int(rng.random() * 4)].append(quad(P, (-XW + 0.02, Y0, Zz), (-XW + 0.02, Y0 + h, Zz), (-XW + 0.02, Y0 + h, Zz + dz), (-XW + 0.02, Y0, Zz + dz)))
            Zz += dz + 0.004
    for g, c in zip(bk, ('#8a2a1e', '#2a4a6a', '#a07a3a', '#3a5a3a')):
        cv.over(c, polys(g, soft=0.6) * 0.9)
    cv.mul(lw * lines([(P(-XW, Y0, ZN), P(-XW, Y0, ZF)) for Y0 in np.arange(YF + 0.05, YS, 0.22)], 0.006), 0.6)
    cv.add('#ffb060', lw * hmask(0.5, 0.0) * 0.18)
    cv.over(vgrad('#0a1630', '#060c1c', 0.0, 1.0), rw)
    racks = Z()
    for Zz in np.arange(ZN + 0.1, ZF, 0.38):
        racks = union(racks, line([P(XW, YS - 0.05, Zz), P(XW, YF, Zz)], 0.006 / Zz * 1.5))
    cv.add('#3a8acc', racks * 0.5)
    leds = []
    for _ in range(420):
        Zz = ZN + (ZF - ZN) * rng.random() ** 1.3
        Y0 = YF + (YS - 0.1 - YF) * rng.random()
        px, py = P(XW - 0.01, Y0, Zz)
        leds.append((px, py, 0.003 / Zz * 1.6, 0.0016 / Zz * 1.6))
    L1 = ells(leds[:280], soft=0.7)
    L2 = ells(leds[280:], soft=0.7)
    cv.add('#5affb0', L1 * rw * 0.9)
    cv.add('#5ab8ff', L2 * rw * 0.9)
    cv.add('#3a8acc', blur(rw * (L1 + L2), 0.01) * 1.5 * rw)
    cv.add('#1a5a8a', rw * hmask(0.5, 1.0) * 0.18)
    # floor
    flo = poly(quad(P, (-XW, YF, ZN), (XW, YF, ZN), (XW, YF, ZF), (-XW, YF, ZF)))
    cv.over(vgrad('#1a1420', '#0c0a12', 0.6, 1.0), flo)
    cv.add('#3a6aa0', flo * hmask(0.5, 1.0) * 0.15)
    cv.add('#a06a30', flo * hmask(0.5, 0.0) * 0.12)
    # streams of light joining the books to the machines
    for k in range(5):
        Zz = 1.15 + k * 0.36
        p0 = P(-XW + 0.05, -0.2 + 0.25 * (k % 3), Zz)
        p2 = P(XW - 0.05, -0.3 + 0.2 * ((k + 1) % 3), Zz + 0.3)
        p1 = ((p0[0] + p2[0]) / 2, min(p0[1], p2[1]) - 0.18 / Zz)
        pts = []
        for i in range(31):
            t = i / 30.0
            pts.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]))
        st = line(pts, 0.006 / Zz * 1.4, soft=1.5)
        col = lmix('#ffc060', '#60e0ff', hmask(p0[0], p2[0]))
        cv.add(col, blur(st, 0.008) * 1.6)
        cv.add(col, st * 0.8)
        dots = [(pts[i][0], pts[i][1], 0.004 / Zz * 1.4, 0.004 / Zz * 1.4) for i in range(2, 30, 3)]
        cv.add('#ffffff', ells(dots, soft=0.8) * 0.7)
    # the student at the green terminal
    dk = poly([(0.3, 0.8), (0.72, 0.8), (0.78, 0.86), (0.24, 0.86)])
    cv.shape(union(dk, rect(0.25, 0.86, 0.77, 0.885), rect(0.27, 0.885, 0.3, 1.05), rect(0.72, 0.885, 0.75, 1.05)), '#5a3418', bevel=0.006, gloss=0.3, shadow=0.35, outline=0.5)
    tx, ty = 0.55, 0.74
    term = rrect(tx - 0.07, ty - 0.07, tx + 0.07, ty + 0.06, 0.012)
    cv.shape(union(term, poly([(tx - 0.05, ty + 0.06), (tx + 0.05, ty + 0.06), (tx + 0.06, 0.81), (tx - 0.06, 0.81)])), '#d8ccb0', bevel=0.01, gloss=0.3, shadow=0.35, outline=0.5)
    scrn = rrect(tx - 0.05, ty - 0.05, tx + 0.05, ty + 0.035, 0.012)
    cv.over('#0a2a12', scrn)
    cv.add('#40ff80', scrn * (lines([((tx - 0.04, y), (tx - 0.04 + 0.07 * (0.4 + 0.6 * ((y * 97) % 1)), y)) for y in np.arange(ty - 0.04, ty + 0.03, 0.008)], 0.003) * 0.7 + 0.15))
    cv.add('#40ff80', blur(scrn, 0.03) * 0.6)
    cv.add('#30d070', rmask(tx, ty, 0.35) ** 2 * 0.3)
    cv.shape(poly([(tx - 0.08, 0.815), (tx + 0.07, 0.815), (tx + 0.08, 0.835), (tx - 0.09, 0.835)]), '#c8bca0', bevel=0.004, gloss=0.3, shadow=0.2, outline=0.45)
    cv.mul(lines([((tx - 0.075 + k * 0.011, 0.82), (tx - 0.077 + k * 0.011, 0.832)) for k in range(14)], 0.0025), 0.3)
    x, base, s = 0.4, 1.05, 0.42
    hp, nk = (0.39, 0.92), (0.405, 0.92 - s * 0.36)
    cv.shape(union(rect(0.33, 0.9, 0.45, 0.93), rect(0.34, 0.78, 0.36, 0.9)), '#3a2414', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.5)
    f = figure(cv, nk, hp, s, arms=([(0.44, nk[1] + 0.1), (0.48, 0.825)], [(0.45, nk[1] + 0.11), (0.5, 0.83)]), cloth='#3a3a5a', skin='#c08a60',
               hair='short', hairc='#2a1a10', d=1, spread=0.5, back=True, lit=('#40ff80', 1.0, -0.2, 0.25), sh=0.35)
    rim(cv, f['mask'], '#60ffa0', 1, -0.2, 0.5, 0.005)
    cv.mul(rmask(0.0, 1.0, 0.4) + rmask(1.0, 1.0, 0.3), 0.3)
    return fin(cv, vig=0.4)


# ============================================================== LIBRARY 6 - the Library of Sol
@reg
def hz_sa_library_c6():
    cv = Canvas(52107)
    rng = cv.rng
    wx, wy, wr = 0.5, 0.2, 0.25
    cv.fill(vstops([(0.0, '#0a0e24'), (0.6, '#1a1838'), (1.0, '#120e1c')]))
    # the great window: space, the blazing Sun and the blue Earth
    win = ell(wx, wy, wr)
    cv.over('#01020a', win)
    starfield(cv, 60, 0.0, 0.46, a=win)
    sunx, suny = 0.43, 0.15
    cv.add('#ffd070', rmask(sunx, suny, 0.4) ** 2 * win * 0.9)
    cv.add('#fffbe8', ell(sunx, suny, 0.045, soft=2.0))
    bright_star(cv, sunx, suny, 0.02, '#fff0c0', 0.8, spikes=0.18, halo=5)
    K.planet(cv, 0.6, 0.27, 0.055, 'earth', light=(-0.9, -0.4))
    cv.add('#9fd0ff', ring(0.6, 0.27, 0.057, 0.057, 0.004) * 0.4)
    fr = sub(ell(wx, wy, wr + 0.025), win)
    for a in range(0, 360, 30):
        fr = union(fr, line([(wx + wr * math.cos(math.radians(a)), wy + wr * math.sin(math.radians(a))), (wx + (wr + 0.025) * math.cos(math.radians(a)), wy + (wr + 0.025) * math.sin(math.radians(a)))], 0.008))
    cv.shape(fr, '#c8a050', bevel=0.01, gloss=0.6, shadow=0.3, outline=0.5)
    cv.shape(union(line([(wx - wr, wy), (wx + wr, wy)], 0.004), line([(wx, wy - wr), (wx, wy + wr)], 0.004)) * win, '#8a7040', bevel=0, shadow=0.1, outline=0.4, ow=0.003)
    # sunbeam down to the case
    beam = poly([(sunx - 0.03, suny + 0.05), (sunx + 0.05, suny + 0.04), (0.56, 0.62), (0.44, 0.62)], soft=6.0)
    cv.add('#ffe8b0', beam * vmask(wy + wr - 0.05, 0.62) * 0.3)
    # curving terraces of glowing shelves rising round the hall toward the window
    cy_ = wy + 0.02
    ang_ = np.degrees(np.arctan2(YN - cy_, XN - 0.5))
    for i, rx in enumerate((0.36, 0.48, 0.62, 0.78, 0.96)):
        ry = rx * 0.82
        outer = ell(0.5, cy_, rx + 0.055, ry + 0.05)
        inner = ell(0.5, cy_, rx, ry)
        tm = sub(outer, inner) * band(cy_ - 0.02, 1.2) * (1 - win)
        cv.over(lmix('#241e3a', '#3e3254', vmask(1.0, 0.3)), tm)
        shelf = sub(ell(0.5, cy_, rx + 0.04, ry + 0.036), ell(0.5, cy_, rx + 0.012, ry + 0.01)) * tm
        k_sp = 60 + 22 * i
        spines = (np.sin(np.radians(ang_) * k_sp + noise(rng, 30, 1) * 3) > -0.2).astype(np.float32)
        cv.over('#2a1a12', shelf)
        bookc = lmix('#ffb050', '#ffd890', noise(rng, 50, 1))
        cv.add(bookc, shelf * spines * 0.8)
        cv.add('#ff9a40', blur(shelf, 0.008) * 0.6)
        cr_ = []
        for a in np.linspace(12, 168, 5 + i):
            t_ = math.radians(a)
            px, py = 0.5 + (rx + 0.046) * math.cos(t_), cy_ + (ry + 0.043) * math.sin(t_)
            w_ = 0.005 + 0.002 * i
            cr_.append([(px, py - w_ * 2.2), (px + w_ * 0.6, py - w_ * 0.4), (px, py + w_ * 0.4), (px - w_ * 0.6, py - w_ * 0.4)])
        m = polys(cr_, soft=0.7) * (1 - win)
        cv.add('#a0f4ff', m)
        cv.add('#40c8ff', blur(m, 0.008) * 1.4)
        cv.add('#ffe0a0', np.clip(inner - ell(0.5, cy_, rx - 0.004, ry - 0.004), 0, 1) * band(cy_ + 0.02, 1.2) * 0.5)
    cv.add('#ffb860', rmask(0.5, 1.1, 0.7) ** 2 * 0.25)
    # the glass case at the very centre with the blackened scroll
    cx_, cb = 0.5, 0.86
    cv.shape(union(rect(cx_ - 0.07, cb - 0.04, cx_ + 0.07, cb + 0.02), poly([(cx_ - 0.05, cb - 0.04), (cx_ + 0.05, cb - 0.04), (cx_ + 0.04, cb - 0.12), (cx_ - 0.04, cb - 0.12)])),
             vgrad('#3a3048', '#1a1426', cb - 0.12, cb + 0.02), bevel=0.01, gloss=0.4, shadow=0.35, outline=0.5)
    cv.shape(rect(cx_ - 0.075, cb - 0.045, cx_ + 0.075, cb - 0.035), '#d0a850', bevel=0.003, gloss=0.6, shadow=0.1, outline=0.45)
    gl = union(rect(cx_ - 0.055, cb - 0.32, cx_ + 0.055, cb - 0.12), ell(cx_, cb - 0.32, 0.055, 0.016))
    cv.add('#ffe8b0', blur(gl, 0.03) * 0.6)
    cv.over('#c8e8ff', gl * 0.12)
    cv.add('#fff4d8', rect(cx_ - 0.045, cb - 0.31, cx_ - 0.035, cb - 0.13, soft=1.5) * 0.35)
    cv.add('#ffffff', sub(gl, shift(gl, 0.003, 0.003)) * 0.5)
    roll(cv, cx_ - 0.035, cb - 0.205, cx_ + 0.03, cb - 0.21, 0.014, col='#2a2018', end='#3a2a20', sh=0.1)
    cv.mul(ell(cx_, cb - 0.207, 0.035, 0.012) * np.clip((noise(rng, 80, 1) - 0.4) * 2, 0, 1), 0.4)
    cv.add('#ffcf80', rmask(cx_, cb - 0.21, 0.08) ** 2 * 0.45)
    cv.shape(ell(cx_, cb - 0.32, 0.058, 0.018) * band(-1, cb - 0.315), '#d0a850', bevel=0.003, gloss=0.6, shadow=0, outline=0.45)
    # a reader floating beside it
    nk, hp = (0.69, 0.56), (0.79, 0.62)
    f = figure(cv, nk, hp, 0.36, arms=([(0.65, 0.6), (0.6, 0.63)], [(0.65, 0.58), (0.59, 0.6)]), legs=([(0.85, 0.6), (0.92, 0.64)], [(0.86, 0.645), (0.93, 0.68)]),
               cloth='#e8eef6', skin='#c89070', legc='#d0d8e4', hair='long', hairc='#3a2418', d=-1, spread=0.4, lit=('#ffd890', -1.0, -0.6, 0.35), sh=0.25)
    rim(cv, f['mask'], '#ffe8b0', -0.6, -1, 0.6, 0.005)
    cv.mul(rmask(0.0, 1.0, 0.4) + rmask(1.0, 1.0, 0.4), 0.3)
    return fin(cv, vig=0.4)


# ============================================================== shared: instruments of the Stars saga
def armillary_sphere(cv, cx, cy, r, col='#c8963a'):
    """Bronze armillary sphere: meridian ring, tilted equator and ecliptic bands, a colure and the polar axis."""
    m1 = ring(cx, cy, r, r, r * 0.08)
    m2 = rot(ring(cx, cy, r * 0.99, r * 0.3, r * 0.07), -23, cx, cy)
    m3 = rot(ring(cx, cy, r * 0.98, r * 0.44, r * 0.11), 14, cx, cy)
    m4 = rot(ring(cx, cy, r * 0.34, r * 0.99, r * 0.06), -23, cx, cy)
    axis = rot(line([(cx, cy - r * 1.22), (cx, cy + r * 1.22)], r * 0.06), -23, cx, cy)
    M = union(m1, m2, m3, m4, axis)
    cv.shape(M, col, bevel=r * 0.05, gloss=0.6, shadow=0.35, outline=0.5, ow=0.005)
    cv.shape(ell(cx, cy, r * 0.1), '#e8c060', bevel=r * 0.05, gloss=0.8, shadow=0, outline=0.4, ow=0.004)
    return M


def andes_peaks(rng, peaks, base=0.62, jag=0.01):
    """Ridge profile of steep, uneven peaks (x, top y, left half-width, right half-width): steep near the summits, easing
    toward the base, with a jagged crest."""
    xs = XN[0, :]
    prof = np.full(W, base, np.float32)
    for (px, py, wl, wr) in peaks:
        dd = np.where(xs < px, (px - xs) / wl, (xs - px) / wr)
        prof = np.minimum(prof, py + (base - py) * np.clip(dd, 0, 1) ** 0.75 + (dd > 1) * 1.0)
    return prof + ridge(rng, 0.0, jag, cells=14, sharp=True) + ridge(rng, 0.0, jag * 0.5, cells=40, sharp=True)


def stripes(cv, m, rows, a=0.9):
    """Woven bands across a cloak mask: rows = [(y0, y1, colour), ...]."""
    for (y0, y1, c) in rows:
        cv.over(c, m * band(y0, y1, 0.4) * a)


# ============================================================== STARS 1 - when the Pleiades rise
def poncho(x, top, s, w=0.22, drop=0.38):
    """Poncho draped from the shoulders: rounded shoulders, hem hanging to a soft point."""
    return poly(cr([(x - s * 0.1, top - s * 0.012), (x + s * 0.1, top - s * 0.012), (x + s * w, top + s * 0.1), (x + s * (w + 0.02), top + s * drop * 0.9),
                    (x, top + s * drop), (x - s * (w + 0.02), top + s * drop * 0.9), (x - s * w, top + s * 0.1)], 4, True))


@reg
def hz_sa_stars_c1():
    cv = Canvas(52202)
    rng = cv.rng
    xs = XN[0, :]
    # deep night paling toward the dawn behind the eastern peaks
    cv.fill(vstops([(0.0, '#040826'), (0.2, '#0a1442'), (0.36, '#222e6a'), (0.47, '#525488'), (0.54, '#9a90b0'), (0.6, '#dcbea8')]))
    cv.add('#ffd0a8', rmask(0.6, 0.6, 0.42) ** 2 * 0.35)
    starfield(cv, 85, 0.0, 0.52, a=np.clip((0.52 - YN) / 0.3, 0, 1))
    milky_way(cv, [(-0.2, 0.34), (0.05, 0.17), (0.3, 0.03), (0.5, -0.08)], 0.12, a=0.2)
    # the Pleiades rising over the notch between two peaks, large and bright: a sign of good rains
    plx, ply = 0.615, 0.29
    cv.add('#9ab4ff', rmask(plx, ply, 0.22) ** 2 * 0.3)
    pleiades(cv, plx, ply, 0.075, a=1.0, haze=0.45)
    bright_star(cv, plx, ply, 0.0045, '#eef4ff', 0.6, spikes=0.035, halo=6)
    # far snowy massif, backlit by the first light; a nearer dark range in front of it
    prof = andes_peaks(rng, [(-0.18, 0.47, 0.14, 0.12), (0.05, 0.43, 0.12, 0.17), (0.25, 0.455, 0.09, 0.12), (0.41, 0.445, 0.09, 0.13),
                             (0.8, 0.37, 0.18, 0.13), (0.98, 0.42, 0.08, 0.16), (1.2, 0.46, 0.14, 0.14)], base=0.6, jag=0.024)
    mt = below(prof, 0.6)
    cv.over(vgrad('#2e3058', '#181a34', 0.4, 0.62), mt)
    snowline = 0.53 + 0.06 * (noise(rng, 12, 2) - 0.5)
    snow = mt * np.clip((snowline - YN) / 0.014, 0, 1)
    cv.over(lmix('#a2a8cc', '#5e6494', vmask(0.4, 0.54)), snow * 0.92)
    cv.mul(snow * np.clip((anoise(rng, 26, 5, 2) - 0.5) * 3, 0, 1), 0.45)
    rim(cv, mt, '#ffe2cc', 0, -1, 0.45, 0.004)
    cv.add('#ffd8b8', mt * np.clip(1 - (YN - prof[None, :]) / 0.025, 0, 1) * 0.25)
    prof2 = andes_peaks(rng, [(-0.1, 0.55, 0.12, 0.1), (0.14, 0.535, 0.1, 0.12), (0.33, 0.55, 0.08, 0.1), (0.95, 0.53, 0.1, 0.12), (1.15, 0.55, 0.1, 0.1)],
                        base=0.63, jag=0.008)
    mt2 = below(prof2, 0.6)
    cv.over(vgrad('#1e2040', '#121428', 0.52, 0.64), mt2)
    snow2 = mt2 * np.clip((0.565 + 0.02 * (noise(rng, 16, 2) - 0.5) - YN) / 0.01, 0, 1)
    cv.over('#6a709c', snow2 * 0.8)
    cv.mul(snow2 * np.clip((anoise(rng, 30, 6, 2) - 0.5) * 3, 0, 1), 0.4)
    rim(cv, mt2, '#c8b8c8', 0, -1, 0.35, 0.004)
    mist(cv, 0.618, 0.022, '#8a86aa', 0.5, rng)
    # terraces stepping down the hillside (seen from above: worn stone edges, dark fields)
    edges = [0.65, 0.672, 0.698, 0.729, 0.766, 0.81]
    for k, y0 in enumerate(edges):
        prof_k = y0 + (0.5 - xs) * 0.075 + 0.025 * ((xs - 0.45) / 0.6) ** 2 + 0.006 * np.sin(xs * 7.0 + k * 1.3)
        m_k = below(prof_k, 0.6)
        fld = lmix('#1c1c2a', '#2a2830', np.full((H, W), k / 6.0, np.float32))
        cv.over(np.clip(fld * (0.85 + 0.25 * anoise(rng, 3, 40, 2))[..., None], 0, 1), m_k)
        lip = m_k * (1 - below(prof_k + 0.005 + 0.002 * k, 0.6))
        cv.over(lmix('#3e3e54', '#5a5a70', noise(rng, 60, 1)), lip)
        cv.add('#9aa2d0', np.clip(lip - shift(lip, 0, 0.003), 0, 1) * 0.25)
    # the family's own terrace in front, freshly dug, with the fire
    fx, fb = 0.79, 0.955
    Lf = np.clip(1 - np.sqrt((XN - fx) ** 2 + (YN - (fb - 0.04)) ** 2) / 0.6, 0, 1) ** 1.5
    tprof = 0.858 + (0.5 - xs) * 0.05
    tm = below(tprof, 0.6)
    soil = lmix('#22180f', '#7a4a28', np.clip(Lf * 1.3, 0, 1))
    cv.over(np.clip(soil * (0.85 + 0.3 * anoise(rng, 2, 26, 2))[..., None], 0, 1), tm)
    cv.mul(lines([((x0, 0.87), (x0 - 0.12, 1.05)) for x0 in np.arange(-0.1, 1.2, 0.07)], 0.004) * tm, 0.3)
    wl_ = tm * (1 - below(tprof + 0.012, 0.6))
    cv.over(lmix('#5a5868', '#8a8494', noise(rng, 50, 1)), wl_)
    cv.mul(wl_ * lines([((x0, 0.84), (x0, 0.89)) for x0 in np.arange(-0.2, 1.2, 0.035)], 0.003), 0.5)
    cv.add('#c0c8f0', np.clip(wl_ - shift(wl_, 0, 0.004), 0, 1) * 0.3)
    fire(cv, fx, fb, 0.045, light=0.35, lr=0.45, embers=8)
    cv.shape(union(line([(0.64, 0.988), (0.9, 0.905)], 0.009), line([(0.86, 0.915), (0.875, 0.945)], 0.006)), lmix('#3a2414', '#9a6a3a', Lf), bevel=0.003,
             gloss=0.3, shadow=0.3, outline=0.5)

    def warm_cool(mask, x):
        cv.add('#ffa050', mask * np.clip((XN - x) / 0.08 + 0.3, 0, 1) * Lf * 0.9)
        rim(cv, mask, '#ffb070', 1, 0.2, 0.6, 0.005)
        rim(cv, mask, '#b8c0f0', 0, -1, 0.55, 0.005)

    # the father with his foot plough (chakitaqlla)
    x, base, s = 0.3, 0.955, 0.34
    nk, hp = stand(x, base, s, 0.0)
    pm = poncho(x, nk[1], s, 0.21, 0.4)
    f = figure(cv, nk, hp, s, arms=([(x - s * 0.15, nk[1] + s * 0.17), (x - s * 0.14, nk[1] + s * 0.33)], [(x + s * 0.2, nk[1] + s * 0.2), (x + s * 0.2, nk[1] + s * 0.3)]),
               legs=([(x - s * 0.05, base - s * 0.22), (x - s * 0.05, base)], [(x + s * 0.05, base - s * 0.22), (x + s * 0.05, base)]), cloth='#8a2620', skin='#6a4028',
               legc='#2a2220', hat='chullo', hatc='#b83028', hair='short', hairc='#140c08', d=0, spread=1.0, back=True, sh=0.3)
    cv.shape(pm, '#962a22', bevel=0.008, gloss=0.2, shadow=0.25, outline=0.5)
    stripes(cv, pm, [(nk[1] + s * 0.24, nk[1] + s * 0.26, '#e8b040'), (nk[1] + s * 0.29, nk[1] + s * 0.31, '#1a1a1a'), (nk[1] + s * 0.33, nk[1] + s * 0.35, '#e8b040')])
    hx_, hy_ = f['hands'][1]
    stick = union(line([(hx_ + 0.003, base + 0.004), (hx_ - 0.002, nk[1] - s * 0.14)], 0.008), line([(hx_ - 0.002, nk[1] - s * 0.14), (hx_ - 0.028, nk[1] - s * 0.17)], 0.007),
                  line([(hx_ + 0.003, base - 0.06), (hx_ + 0.024, base - 0.065)], 0.006))
    cv.shape(stick, '#6a4428', bevel=0.003, gloss=0.3, shadow=0.25, outline=0.5)
    cv.shape(ell(hx_, hy_, s * 0.045), '#6a4028', bevel=0.004, gloss=0.2, shadow=0, outline=0.5)
    head_draw(cv, *f['head'], '#6a4028', d=0, hat='chullo', hatc='#b83028', back=True, hairc='#140c08')
    warm_cool(union(f['mask'], pm, stick), x)
    # the mother with her braids, striped shawl and flat hat
    x, base, s = 0.425, 0.952, 0.31
    nk, hp = stand(x, base, s, 0.0)
    skirt = [(x - s * 0.13, hp[1] - s * 0.06), (x + s * 0.13, hp[1] - s * 0.06), (x + s * 0.24, base - s * 0.03), (x - s * 0.24, base - s * 0.03)]
    f = figure(cv, nk, hp, s, arms=([(x - s * 0.16, nk[1] + s * 0.15), (x - s * 0.12, nk[1] + s * 0.3)], [(x + s * 0.16, nk[1] + s * 0.15), (x + s * 0.12, nk[1] + s * 0.3)]),
               legs=([(x - s * 0.05, base - s * 0.2), (x - s * 0.05, base)], [(x + s * 0.05, base - s * 0.2), (x + s * 0.05, base)]), cloth='#3a2a4a', skin='#6a4028',
               legc='#6a4028', robe=skirt, robec='#24203a', hat='montera', hatc='#2a1a14', hair='short', hairc='#140c08', d=0, spread=1.0, back=True, sh=0.3)
    stripes(cv, poly(skirt), [(base - s * 0.1, base - s * 0.07, '#d84060'), (base - s * 0.06, base - s * 0.045, '#e8b040')])
    shawl = poncho(x, nk[1], s, 0.2, 0.3)
    cv.shape(shawl, '#b02a5a', bevel=0.008, gloss=0.2, shadow=0.2, outline=0.5)
    stripes(cv, shawl, [(nk[1] + s * 0.09, nk[1] + s * 0.11, '#f0c040'), (nk[1] + s * 0.15, nk[1] + s * 0.165, '#2a8a6a'), (nk[1] + s * 0.2, nk[1] + s * 0.215, '#f0c040')])
    hdx, hdy, hdr = f['head']
    braids = union(sline([(hdx - hdr * 0.5, hdy + hdr * 0.4), (hdx - hdr * 0.6, hdy + hdr * 2.5), (hdx - hdr * 0.5, hdy + hdr * 4.4)], hdr * 0.32),
                   sline([(hdx + hdr * 0.5, hdy + hdr * 0.4), (hdx + hdr * 0.6, hdy + hdr * 2.5), (hdx + hdr * 0.5, hdy + hdr * 4.4)], hdr * 0.32))
    cv.shape(braids, '#140c08', bevel=0.003, gloss=0.3, shadow=0.15, outline=0.45, ow=0.004)
    head_draw(cv, hdx, hdy, hdr, '#6a4028', d=0, hat='montera', hatc='#2a1a14', back=True, hairc='#140c08')
    warm_cool(union(f['mask'], shawl, braids), x)
    # the basket of seed potatoes
    bx, bb = 0.505, 0.962
    bk = poly([(bx - 0.036, bb - 0.045), (bx + 0.036, bb - 0.045), (bx + 0.029, bb), (bx - 0.029, bb)])
    cv.shape(bk, lmix('#5a4024', '#b08048', Lf), bevel=0.006, gloss=0.2, shadow=0.3, outline=0.5)
    cv.mul(bk * union(lines([((bx - 0.036, bb - 0.045 + k * 0.011), (bx + 0.036, bb - 0.045 + k * 0.011)) for k in range(1, 5)], 0.002),
                      lines([((bx - 0.027 + k * 0.011, bb - 0.045), (bx - 0.024 + k * 0.01, bb)) for k in range(6)], 0.0018)), 0.4)
    pot = [(bx - 0.022, bb - 0.049, 0.012, 0.009, '#8a5a3a'), (bx + 0.0, bb - 0.053, 0.013, 0.01, '#6a3a4a'), (bx + 0.022, bb - 0.048, 0.011, 0.009, '#b08a4a'),
           (bx - 0.011, bb - 0.062, 0.011, 0.009, '#9a6a3a'), (bx + 0.013, bb - 0.063, 0.01, 0.008, '#7a4a5a')]
    for (px, py, rx_, ry_, c) in pot:
        cv.shape(ell(px, py, rx_, ry_), lmix(darken(c, 0.3), lighten(c, 0.15), Lf), bevel=0.005, gloss=0.3, shadow=0.2, outline=0.5, ow=0.004)
    cv.shape(ell(bx, bb - 0.045, 0.037, 0.007) * band(bb - 0.045, 2), lmix('#4a3420', '#a07040', Lf), bevel=0.003, shadow=0, outline=0.45, ow=0.004)
    # the child pointing up at the seven stars
    x, base, s = 0.56, 0.962, 0.21
    nk, hp = stand(x, base, s, 0.0)
    shx, shy = x + s * 0.12, nk[1] + s * 0.03
    dx_, dy_ = plx - shx, ply - shy
    L_ = math.hypot(dx_, dy_)
    ux_, uy_ = dx_ / L_, dy_ / L_
    f = figure(cv, nk, hp, s, arms=([(x - s * 0.15, nk[1] + s * 0.17), (x - s * 0.13, nk[1] + s * 0.32)],
                                    [(shx + ux_ * s * 0.2 + 0.006, shy + uy_ * s * 0.2), (shx + ux_ * s * 0.42 + 0.004, shy + uy_ * s * 0.42)]),
               legs=([(x - s * 0.05, base - s * 0.22), (x - s * 0.05, base)], [(x + s * 0.05, base - s * 0.22), (x + s * 0.05, base)]), cloth='#c8862a', skin='#6a4028',
               legc='#2a2220', hat='chullo', hatc='#2a6ac8', hair='short', hairc='#140c08', d=0, spread=1.0, back=True, sh=0.3)
    pm = poncho(x, nk[1], s, 0.2, 0.42)
    cv.shape(pm, '#d0902e', bevel=0.007, gloss=0.2, shadow=0.2, outline=0.5)
    stripes(cv, pm, [(nk[1] + s * 0.26, nk[1] + s * 0.29, '#c02a2a'), (nk[1] + s * 0.33, nk[1] + s * 0.36, '#1a1a1a')])
    head_draw(cv, *f['head'], '#6a4028', d=0, hat='chullo', hatc='#2a6ac8', back=True, hairc='#140c08')
    warm_cool(union(f['mask'], pm), x)
    return fin(cv, vig=0.36)


# ============================================================== STARS 2 - the catalogue of Hipparchus
@reg
def hz_sa_stars_c2():
    cv = Canvas(52203)
    rng = cv.rng
    hz = 0.6
    cv.fill(vstops([(0.0, '#02051a'), (0.3, '#081234'), (hz, '#1c2c5e')]))
    milky_way(cv, [(-0.2, 0.66), (0.08, 0.32), (0.42, 0.1), (0.82, 0.03), (1.25, 0.14)], 0.15, a=0.5)
    starfield(cv, 100, 0.0, hz, a=np.clip((hz + 0.02 - YN) / 0.15, 0, 1))
    pleiades(cv, 0.88, 0.4, 0.042, a=0.95)
    stx, sty = 0.69, 0.22
    bright_star(cv, stx, sty, 0.006, '#fff4e0', 1.0, spikes=0.06)
    # the dark sea, far islands, the harbour town below the terrace
    sea = band(hz, 1.1, 0.6)
    cv.over(vstops([(hz, '#16244e'), (0.75, '#060a1c')]), sea)
    cv.add('#c0d0ff', sea * np.clip((anoise(rng, 4, 70, 2) - 0.62) * 4, 0, 1) * 0.25)
    isl = union(below(np.where(XN[0, :] < 0.32, hz - 0.03 * np.exp(-((XN[0, :] - 0.12) / 0.12) ** 2), 2.0)),
                below(np.where(XN[0, :] > 0.82, hz - 0.022 * np.exp(-((XN[0, :] - 1.0) / 0.14) ** 2), 2.0)))
    cv.over('#0a1230', isl * band(-1, hz + 0.003))
    town = []
    lit_w = []
    for k in range(26):
        x0 = -0.15 + k * 0.05 + (rng.random() - 0.5) * 0.02
        top = 0.665 + 0.02 * rng.random() - (0.03 if x0 > 0.55 else 0.0)
        town.append((x0, top, x0 + 0.045, 0.78))
        if rng.random() < 0.35:
            lit_w.append((x0 + 0.015, top + 0.015, x0 + 0.025, top + 0.027))
    tm = rects(town)
    cv.shape(tm, vgrad('#5a6a98', '#2a3460', 0.64, 0.75), bevel=0.004, gloss=0.2, shadow=0.3, outline=0.4)
    cv.add('#ffc060', rects(lit_w) * 0.9)
    cv.add('#ffa040', blur(rects(lit_w), 0.006) * 1.5)
    masts = lines([((x, 0.62), (x + 0.003, 0.665)) for x in (0.47, 0.52, 0.58)], 0.003)
    cv.over('#0a1028', masts)
    # the rooftop terrace, its parapet, lamplight
    lmpx, lmpy = 0.875, 0.8
    Ll = np.clip(1 - np.sqrt((XN - lmpx) ** 2 + (YN - lmpy) ** 2) / 0.55, 0, 1) ** 1.6
    par = rect(XMIN, 0.735, XMAX, 0.8)
    cv.shape(par, lmix(vgrad('#3a3e5a', '#2a2c44', 0.735, 0.8), '#c8905a', Ll), bevel=0.008, gloss=0.15, shadow=0.3, outline=0.5)
    cv.shape(rect(XMIN, 0.725, XMAX, 0.742), lmix('#4a4e6a', '#d8a06a', Ll), bevel=0.004, gloss=0.2, shadow=0.2, outline=0.45)
    flo = band(0.8, 1.1, 0.6)
    cv.over(np.clip(lmix(vgrad('#2a2c42', '#141626', 0.8, 1.0), '#a87448', Ll) * (0.88 + 0.2 * noise(rng, 14, 3))[..., None], 0, 1), flo)
    cv.mul(lines([((x, 0.8), (x * 1.4 - 0.2, 1.1)) for x in np.arange(-0.1, 1.2, 0.12)] + [((XMIN, y), (XMAX, y)) for y in (0.86, 0.94)], 0.003) * flo, 0.3)
    # the armillary sphere on its pillar
    acx, acy, ar = 0.41, 0.4, 0.092
    cv.shape(union(rect(acx - 0.018, acy + ar * 1.1, acx + 0.018, 0.885), rect(acx - 0.04, 0.87, acx + 0.04, 0.9)), vgrad('#7a7a8e', '#3a3a4e', 0.5, 0.9),
             bevel=0.008, gloss=0.2, shadow=0.35, outline=0.5)
    armillary_sphere(cv, acx, acy, ar)
    cv.add('#8aa0e0', ring(acx, acy, ar, ar, ar * 0.08) * hmask(acx, acx + ar) * 0.3)
    sl = line([(0.29, 0.47), (stx, sty)], 0.003, soft=1.0)
    cv.add('#ffe8b0', sl * np.clip(hmask(0.3, stx) * 1.2, 0, 1) * 0.25)
    # the old astronomer sighting through the rings
    x, base, s = 0.21, 0.94, 0.58
    nk, hp = (0.245, base - s * 0.77), (0.215, base - s * 0.45)
    robe = [(0.19, nk[1] + 0.04), (0.27, nk[1] + 0.03), (0.3, base - 0.15), (0.31, base + 0.005), (0.12, base + 0.005), (0.15, base - 0.2)]
    f = figure(cv, nk, hp, s, arms=([(0.24, nk[1] + 0.12), (0.2, nk[1] + 0.16)], [(0.3, nk[1] + 0.07), (0.335, nk[1] + 0.005)]),
               cloth='#c8b48a', skin='#b07a54', robe=robe, robec='#b8a47a', hair='short', hairc='#d8d4cc', beard='long', beardc='#e4e0d8', d=1, spread=0.4,
               lit=('#ffc070', 1.0, 0.0, 0.15), rimc='#9ab0f0', rl=(-0.6, -1), ra=0.5, sh=0.3)
    drape = poly([(nk[0] - 0.042, nk[1] + 0.0), (nk[0] - 0.004, nk[1] - 0.004), (hp[0] + 0.06, hp[1] + 0.04), (hp[0] + 0.035, hp[1] + 0.1),
                  (hp[0] - 0.045, hp[1] + 0.22), (hp[0] - 0.07, hp[1] + 0.13)])
    cv.shape(drape, '#a8946a', bevel=0.01, gloss=0.15, shadow=0.15, outline=0.45)
    cv.mul(drape * lines([((nk[0] - 0.03 + k * 0.012, nk[1] + 0.02 + k * 0.02), (hp[0] - 0.04 + k * 0.02, hp[1] + 0.14 - k * 0.01)) for k in range(4)], 0.0025), 0.3)
    cv.mul(f['mask'], 0.25)
    # the young assistant writing on a wax tablet by the lamp
    cv.shape(union(rect(0.7, 0.86, 0.8, 0.88), rect(0.71, 0.88, 0.72, 0.97), rect(0.78, 0.88, 0.79, 0.97)), lmix('#2a1a10', '#8a5a30', Ll), bevel=0.004, shadow=0.3, outline=0.5)
    x, sb, s = 0.75, 0.86, 0.46
    hp, nk = (0.75, sb), (0.745, sb - s * 0.36)
    robe = [(0.72, nk[1] + 0.03), (0.785, nk[1] + 0.03), (0.79, sb + 0.01), (0.66, sb + 0.04), (0.65, sb + 0.01)]
    f = figure(cv, nk, hp, s, arms=([(0.72, nk[1] + 0.09), (0.67, nk[1] + 0.12)], [(0.71, nk[1] + 0.1), (0.665, nk[1] + 0.105)]),
               legs=([(0.665, sb + 0.01), (0.66, 0.965)], [(0.67, sb + 0.02), (0.672, 0.97)]), cloth='#7a8aa8', skin='#b07a54', robe=robe, robec='#6a7a98',
               hair='short', hairc='#2a1a10', d=-1, spread=0.4, lit=('#ffb060', 1.0, 0.0, 0.5), sh=0.3)
    wt = rrect(0.635, nk[1] + 0.095, 0.69, nk[1] + 0.125, 0.004)
    cv.shape(wt, '#8a5a30', bevel=0.004, gloss=0.2, shadow=0.2, outline=0.5, ow=0.004)
    cv.over('#1e2a1c', rect(0.64, nk[1] + 0.1, 0.685, nk[1] + 0.12) * 0.9)
    cv.add('#a0b080', lines([((0.645, nk[1] + 0.105 + k * 0.005), (0.678, nk[1] + 0.105 + k * 0.005)) for k in range(3)], 0.0015) * 0.4)
    cv.shape(rect(0.85, 0.82, 0.9, 0.83), '#5a3a1e', bevel=0.003, shadow=0.2, outline=0.45)
    lamp(cv, 0.858, 0.812, 0.035, body='#a86a3a', light=0.35, lr=0.4)
    return fin(cv, vig=0.38)


# ============================================================== STARS 3 - the sextant of Samarkand
@reg
def hz_sa_stars_c3():
    cv = Canvas(52204)
    rng = cv.rng
    hz = 0.6
    cv.fill(vstops([(0.0, '#040922'), (0.35, '#0c1844'), (hz, '#2c4074')]))
    mx, my = 0.84, 0.15
    cv.add('#a8c0ff', rmask(mx, my, 0.5) ** 2 * 0.4)
    starfield(cv, 55, 0.0, hz, a=np.clip((hz - YN) / 0.2, 0, 1) * np.clip(np.sqrt((XN - mx) ** 2 + (YN - my) ** 2) / 0.25, 0, 1))
    K.planet(cv, mx, my, 0.045, 'moon', light=(-0.4, 0.2))
    cv.add('#e8f0ff', ring(mx, my, 0.06, 0.06, 0.01) * 0.12)
    pleiades(cv, 0.14, 0.17, 0.034, a=0.8)
    stx, sty = 0.4, 0.09
    bright_star(cv, stx, sty, 0.0065, '#fff8e8', 1.0, spikes=0.055)
    # Samarkand on the horizon: turquoise domes and minarets in the moonlight
    cv.add('#3a5a9a', vmask(0.45, hz) * 0.2)
    cty = []
    for (x, w, h) in ((0.02, 0.05, 0.03), (0.09, 0.07, 0.025), (0.17, 0.05, 0.035), (0.24, 0.08, 0.028), (0.33, 0.05, 0.022)):
        cty.append((x, hz - h, x + w, hz + 0.01))
    cv.over('#141e44', rects(cty))
    for (x, r_) in ((0.06, 0.022), (0.2, 0.03), (0.3, 0.018)):
        dmm = union(ell(x, hz - 0.04 - r_ * 0.6, r_, r_ * 1.1) * band(-1, hz - 0.035), rect(x - r_ * 0.8, hz - 0.04, x + r_ * 0.8, hz - 0.03))
        cv.shape(dmm, '#2a9aa8', bevel=0.005, gloss=0.5, shadow=0.1, outline=0.45)
        cv.mul(dmm * lines([((x + r_ * k * 0.4, hz - 0.04 - r_ * 1.7), (x + r_ * k * 0.6, hz - 0.035)) for k in (-2, -1, 0, 1, 2)], 0.0025), 0.35)
        cv.add('#c0f0ff', dmm * hmask(x, x + r_) * 0.25)
    for x in (0.13, 0.27, 0.36):
        cv.shape(union(rect(x - 0.006, hz - 0.1, x + 0.006, hz), ell(x, hz - 0.1, 0.008)), '#1a2850', bevel=0.003, gloss=0.2, shadow=0.1, outline=0.45)
    # the hill and the trench cut into it
    xs = XN[0, :]
    prof = 0.6 - 0.24 * smooth(0.35, 1.05, xs) + ridge(rng, 0.0, 0.008, cells=6)
    hill = below(prof)
    cv.over(np.clip(vgrad('#1e2440', '#0a0c18', 0.4, 1.0) * bump(rng, 9, 3, 0.7, -0.6, 0.3)[..., None], 0, 1), hill)
    cv.add('#7a90d0', np.clip(hill - shift(hill, 0, 0.008), 0, 1) * 0.5)
    ccx, ccy, R = 0.04, -0.04, 0.98
    ths = np.linspace(80.0, 27.0, 40)
    near = [(ccx + R * math.cos(math.radians(t)), ccy + R * math.sin(math.radians(t))) for t in ths]
    off = (0.05, -0.085)
    farr = [(x + off[0], y + off[1]) for (x, y) in near]
    trench = poly([(x - 0.02, y + 0.07) for (x, y) in near] + [(x + 0.03, y - 0.16) for (x, y) in reversed(farr)], soft=1.5)
    cv.over(np.clip(vgrad('#141a30', '#080a14', 0.3, 1.0) * bump(rng, 18, 3, 0.7, -0.6, 0.25)[..., None], 0, 1), trench)
    fwall = poly(farr + [(x + 0.03, y - 0.16) for (x, y) in reversed(farr)], soft=1.0)
    cv.over(np.clip(vgrad('#3a4670', '#1a2240', 0.3, 0.9) * bump(rng, 14, 3, 0.7, -0.6, 0.3)[..., None], 0, 1), fwall)
    cv.mul(fwall * lines([((x + 0.03 * (k / 4.0), y - 0.16 * (k / 4.0)), (x2 + 0.03 * (k / 4.0), y2 - 0.16 * (k / 4.0))) for k in range(1, 4)
                          for (x, y), (x2, y2) in zip(farr[:-1], farr[1:])], 0.0025), 0.4)
    cv.add('#a8c0ff', np.clip(fwall - shift(fwall, -0.004, 0.006), 0, 1) * 0.5)
    track = poly(near + list(reversed(farr)), soft=0.8)
    wallm = poly(near + [(x - 0.01, y + 0.06) for (x, y) in reversed(near)], soft=0.8)
    cv.shape(wallm, vgrad('#3a3040', '#14101a', 0.3, 1.0), bevel=0.006, gloss=0.1, shadow=0.3, outline=0.5)
    cv.mul(wallm * lines([((x, y + 0.02), (x - 0.004, y + 0.05)) for (x, y) in near[::2]], 0.003), 0.4)
    cv.shape(track, lmix('#8a94b0', '#e8eef8', hmask(0.2, 0.95)), bevel=0.01, gloss=0.6, shadow=0.25, outline=0.5)
    steps = lines([(a, b) for a, b in zip(near[::2], farr[::2])], 0.0025)
    cv.mul(steps * track, 0.4)
    rails = union(line(near, 0.006), line(farr, 0.006))
    cv.shape(rails, '#f4f8ff', bevel=0.003, gloss=0.8, shadow=0.1, outline=0.4, ow=0.004)
    cv.add('#ffffff', rails * hmask(0.35, 0.95) * 0.35)
    cv.add('#c8d8ff', blur(rails, 0.01) * 0.25)
    # two astronomers at the foot of the arc, one pointing to the star overhead
    for (x, base, s, pose, col, tc) in ((0.33, 0.915, 0.17, 1, '#3a6a7a', '#e8e4d8'), (0.405, 0.885, 0.16, 0, '#7a4a3a', '#2a8a9a')):
        nk, hp = stand(x, base, s, 0.0)
        if pose:
            arms = ([(x - s * 0.1, nk[1] + s * 0.18), (x - s * 0.08, nk[1] + s * 0.33)], [(x + s * 0.06, nk[1] - s * 0.12), (x + s * 0.12, nk[1] - s * 0.32)])
        else:
            arms = ([(x - s * 0.12, nk[1] + s * 0.16), (x - s * 0.1, nk[1] + s * 0.3)], [(x - s * 0.1, nk[1] + s * 0.17), (x - s * 0.04, nk[1] + s * 0.3)])
        robe = [(x - s * 0.13, nk[1] + s * 0.05), (x + s * 0.13, nk[1] + s * 0.05), (x + s * 0.18, base), (x - s * 0.18, base)]
        f = figure(cv, nk, hp, s, arms=arms, cloth=col, skin='#9a6a48', robe=robe, robec=darken(col, 0.1), hat='turban', hatc=tc, beard='full', beardc='#1a120c',
                   d=1 if pose else -1, spread=0.5, rimc='#c8d8ff', rl=(1, -0.6), ra=0.7, sh=0.3)
        cv.mul(f['mask'], 0.3)
    return fin(cv, vig=0.38)


# ============================================================== STARS 4 - the starry messenger
@reg
def hz_sa_stars_c4():
    cv = Canvas(52205)
    rng = cv.rng
    cx_, cy_ = 0.33, 0.6
    Lc = np.clip(1 - np.sqrt((XN - cx_) ** 2 + (YN - cy_) ** 2) / 0.75, 0, 1) ** 1.5
    tex = noise(rng, 12, 3)
    cv.fill(np.clip(lmix('#0e0806', '#8a5a34', Lc) * (0.85 + 0.25 * tex)[..., None], 0, 1))
    # the window onto the night
    wx0, wx1, wy0, wy1 = 0.52, 0.94, 0.12, 0.66
    win = union(rect(wx0, wy0 + 0.12, wx1, wy1), ell((wx0 + wx1) / 2, wy0 + 0.12, (wx1 - wx0) / 2, 0.14) * band(-1, wy0 + 0.12))
    winf = sub(union(rect(wx0 - 0.03, wy0 + 0.12, wx1 + 0.03, wy1 + 0.03), ell((wx0 + wx1) / 2, wy0 + 0.12, (wx1 - wx0) / 2 + 0.03, 0.17) * band(-1, wy0 + 0.12)), win)
    cv.over(vstops([(0.0, '#04071c'), (0.4, '#0a1436'), (wy1, '#1e2c5c')]), win)
    starfield(cv, 70, 0.0, wy1, a=win)
    pleiades(cv, 0.86, 0.47, 0.035, a=0.9 * 1.0)
    mx, my, mr = 0.84, 0.24, 0.07
    cv.add('#c8d8ff', rmask(mx, my, 0.3) ** 2 * win * 0.35)
    K.planet(cv, mx, my, mr, 'moon', light=(-0.9, -0.2))
    cv.mul(ell(mx + mr * 0.55, my, mr * 0.6, mr) * ell(mx, my, mr), 0.55)
    jx, jy = 0.645, 0.3
    cv.add('#fff0d0', rmask(jx, jy, 0.03) ** 2 * 0.6)
    cv.shape(ell(jx, jy, 0.0085), '#f0dcb4', bevel=0.004, gloss=0.4, shadow=0, outline=0.3, ow=0.003)
    cv.add('#ffffff', ells([(jx - 0.04, jy + 0.002, 0.0028, 0.0028), (jx - 0.022, jy - 0.001, 0.0024, 0.0024), (jx + 0.026, jy + 0.001, 0.0026, 0.0026),
                            (jx + 0.05, jy - 0.002, 0.0024, 0.0024)], soft=0.8))
    roofs = []
    for k in range(12):
        x0 = wx0 - 0.02 + k * 0.04
        top = wy1 - 0.05 - 0.03 * rng.random()
        roofs.append([(x0, wy1 + 0.01), (x0, top), (x0 + 0.02, top - 0.015), (x0 + 0.04, top), (x0 + 0.04, wy1 + 0.01)])
    cv.over('#0a0c18', polys(roofs) * win)
    cv.over('#0a0c18', union(rect(0.73, wy1 - 0.2, 0.755, wy1), poly([(0.728, wy1 - 0.2), (0.7425, wy1 - 0.25), (0.757, wy1 - 0.2)])) * win)
    cv.add('#ffb050', rects([(0.6, wy1 - 0.035, 0.606, wy1 - 0.026), (0.82, wy1 - 0.03, 0.826, wy1 - 0.021)]) * win * 0.9)
    cv.shape(winf, lmix('#2a1a10', '#9a7048', Lc), bevel=0.012, gloss=0.2, shadow=0.35, outline=0.5)
    cv.shape(union(rect(wx0 - 0.055, wy0 + 0.1, wx0 - 0.03, wy1 + 0.03), rect(wx1 + 0.03, wy0 + 0.1, wx1 + 0.06, wy1 + 0.03)), lmix('#2a1a0e', '#7a4a24', Lc),
             bevel=0.006, gloss=0.2, shadow=0.3, outline=0.5)
    # the desk, the candle, the moon drawings
    desk = band(0.7, 1.1, 0.6)
    cv.over(np.clip(lmix('#1a0e06', '#9a6236', Lc * 1.2) * (0.85 + 0.2 * anoise(rng, 2, 30, 2))[..., None], 0, 1), desk)
    cv.add('#ffe0a0', band(0.696, 0.708, 1.0) * Lc * 0.4)
    for (px, py, ang, ph) in ((0.39, 0.83, -8, 0.55), (0.56, 0.85, 7, -0.75)):
        pm = rot(rect(px - 0.06, py - 0.05, px + 0.06, py + 0.05), ang, px, py)
        cv.shape(pm, '#efe2c0', bevel=0.004, gloss=0.2, shadow=0.25, outline=0.45, ow=0.004)
        rr = 0.034
        mx_, my_ = px - 0.008, py
        mc = ell(mx_, my_, rr)
        cv.mul(mc * ell(mx_ + ph * rr * 1.35, my_, rr * 1.12), 0.45)
        cv.mul(ring(mx_, my_, rr, rr, 0.0028), 0.6)
        cv.mul(mc * union(ring(mx_ - ph * rr * 0.1, my_ - rr * 0.35, rr * 0.16, rr * 0.16, 0.002), ring(mx_ + ph * rr * 0.15, my_ + rr * 0.3, rr * 0.2, rr * 0.2, 0.002),
                          ring(mx_ - ph * rr * 0.45, my_ + rr * 0.05, rr * 0.12, rr * 0.12, 0.002)), 0.5)
        cv.mul(rot(lines([((px + 0.034, py - 0.03 + k * 0.012), (px + 0.054, py - 0.03 + k * 0.012)) for k in range(6)], 0.0018), ang, px, py), 0.3)
    cv.shape(union(rect(0.235, 0.77, 0.3, 0.78), rect(0.24, 0.74, 0.295, 0.77)), '#5a1e1a', bevel=0.004, gloss=0.3, shadow=0.25, outline=0.45)
    cv.shape(ell(0.47, 0.73, 0.022, 0.008), '#8a6a3a', bevel=0.003, gloss=0.5, shadow=0.2, outline=0.45)
    cv.shape(rect(0.462, 0.66, 0.478, 0.728), '#f0e6cc', bevel=0.004, gloss=0.3, shadow=0.15, outline=0.45)
    cv.add('#ffb050', rmask(0.47, 0.64, 0.12) ** 2 * 0.8)
    cv.add('#ffe8b0', ell(0.47, 0.64, 0.006, 0.014, soft=1.0))
    cv.add('#ffd080', ell(0.47, 0.645, 0.01, 0.02, soft=2.0) * 0.6)
    # the long telescope propped at the window toward Jupiter
    ex, ey = 0.33, 0.56
    ang = math.degrees(math.atan2(ey - jy, jx - ex))
    L_ = 0.27
    ox, oy = ex + L_ * math.cos(math.radians(ang)), ey - L_ * math.sin(math.radians(ang))
    tube = line([(ex, ey), (ox, oy)], 0.024)
    cv.shape(union(line([(0.5, 0.48), (0.5, 0.705)], 0.01), line([(0.48, 0.705), (0.52, 0.705)], 0.01)), '#4a2a14', bevel=0.003, gloss=0.2, shadow=0.3, outline=0.5)
    cv.shape(tube, lmix('#3a1e0e', '#a0643a', Lc * 1.3), bevel=0.01, gloss=0.4, shadow=0.35, outline=0.5)
    bands = Z()
    for t in (0.08, 0.35, 0.65, 0.93):
        bx, by = ex + (ox - ex) * t, ey + (oy - ey) * t
        bands = union(bands, rot(rect(bx - 0.004, by - 0.015, bx + 0.004, by + 0.015), ang, bx, by))
    cv.shape(bands * tube, '#d8a848', bevel=0.002, gloss=0.6, shadow=0, outline=0.3, ow=0.003)
    cv.shape(ell(ox, oy, 0.006, 0.014), '#c8d8ff', bevel=0.003, gloss=0.8, shadow=0, outline=0.4, ow=0.003)
    # the astronomer at the eyepiece
    x, sb, s = 0.2, 0.86, 0.56
    hp, nk = (0.2, sb), (0.245, sb - s * 0.37)
    robe = [(0.17, nk[1] + 0.04), (0.29, nk[1] + 0.04), (0.33, sb + 0.02), (0.31, 1.05), (0.12, 1.05), (0.13, sb - 0.05)]
    f = figure(cv, nk, hp, s, arms=([(0.29, nk[1] + 0.08), (0.33, nk[1] + 0.02)], [(0.3, nk[1] + 0.07), (0.345, ey + 0.005)]),
               cloth='#1e1a24', skin='#c08a62', robe=robe, robec='#1a161e', hat='cap', hatc='#14101a', beard='full', beardc='#6a3a20', hair='short', hairc='#5a3a20',
               d=1, spread=0.4, lit=('#ffb060', 1.0, 0.3, 0.5), rimc='#9ab0f0', rl=(1, -0.5), ra=0.4, sh=0.3)
    cv.add('#ffc070', rmask(0.47, 0.64, 0.4) ** 2 * 0.2)
    return fin(cv, vig=0.4)


# ============================================================== STARS 5 - the expanding universe
def galaxy(cv, cx, cy, r, tilt=25.0, squash=0.38, a=1.0, col='#c8d4ff', core='#fff0d0'):
    """Faint spiral galaxy seen at a slant (Andromeda)."""
    t = math.radians(tilt)
    dx, dy = XN - cx, YN - cy
    u = (dx * math.cos(t) + dy * math.sin(t)) / r
    v = (-dx * math.sin(t) + dy * math.cos(t)) / (r * squash)
    rr = np.sqrt(u * u + v * v)
    th = np.arctan2(v, u)
    arm = np.cos(2 * th - 5.5 * np.log(rr + 0.08)) * 0.5 + 0.5
    disc = np.exp(-(rr * 1.6) ** 2)
    cv.add(col, np.clip(arm ** 1.5 * disc * 0.9 + disc * 0.25, 0, 1) * a)
    lane = np.exp(-((v * r * squash - 0.012 * r / 0.08) / (r * 0.06)) ** 2) * np.exp(-(rr * 1.2) ** 2)
    cv.mul(lane * (np.abs(u) < 0.9), 0.25 * a)
    cv.add(core, np.clip(np.exp(-(rr * 5.0) ** 2) * 1.3, 0, 1) * a)


@reg
def hz_sa_stars_c5():
    cv = Canvas(52206)
    rng = cv.rng
    cv.fill(vstops([(0.0, '#0a0e1c'), (0.5, '#141a2c'), (1.0, '#0a0c14')]))
    # the dome: ribs converging, the open slit onto the night
    sx0, sx1, sy1 = 0.43, 0.63, 0.5
    slit = union(rect(sx0, -0.1, sx1, sy1), ell((sx0 + sx1) / 2, sy1, (sx1 - sx0) / 2, 0.03))
    dome = sub(band(-0.2, 1.2), slit)
    cv.over(np.clip(vstops([(0.0, '#1a2234'), (0.6, '#232c42'), (1.0, '#141a28')]) * (0.9 + 0.15 * noise(rng, 10, 3))[..., None], 0, 1), dome)
    ribs = Z()
    for k in range(-6, 8):
        if k in (0, 1):
            continue
        bx = 0.53 + k * 0.16
        ribs = union(ribs, sline([(0.53 + k * 0.012, -0.1), (0.53 + k * 0.06, 0.25), (bx, 0.8)], 0.007))
    for y in (0.18, 0.4, 0.62):
        ribs = union(ribs, arc(0.53, y - 0.55, 0.9, 0.62, 25, 155, 0.005))
    cv.shape(ribs * dome, '#3a4660', bevel=0.003, gloss=0.3, shadow=0.15, outline=0.35, ow=0.004)
    cv.over(vstops([(0.0, '#02040e'), (sy1, '#0a1230')]), slit)
    starfield(cv, 90, 0.0, sy1, a=slit)
    galaxy(cv, 0.515, 0.13, 0.075, tilt=-38, squash=0.34, a=1.0)
    pleiades(cv, 0.585, 0.045, 0.024, a=0.75, haze=0.12)
    edge = sub(union(rect(sx0 - 0.012, -0.1, sx1 + 0.012, sy1 + 0.012)), slit)
    cv.shape(edge, '#4a5670', bevel=0.004, gloss=0.4, shadow=0.2, outline=0.45)
    # the mount and the great open-frame telescope
    ax0, ay0, ax1, ay1 = 0.32, 0.76, 0.57, 0.27
    cv.shape(union(poly([(0.12, 1.1), (0.2, 0.84), (0.48, 0.84), (0.6, 1.1)]), rect(0.25, 0.78, 0.43, 0.86)), vgrad('#2a3248', '#10141e', 0.78, 1.0),
             bevel=0.012, gloss=0.25, shadow=0.35, outline=0.55)
    yoke = union(line([(0.2, 0.86), (0.22, 0.6), (0.3, 0.5)], 0.03), line([(0.46, 0.86), (0.5, 0.68), (0.55, 0.62)], 0.03))
    cv.shape(yoke, '#3a4258', bevel=0.012, gloss=0.35, shadow=0.35, outline=0.55)
    ang = math.degrees(math.atan2(ay0 - ay1, ax1 - ax0))
    L_ = math.hypot(ax1 - ax0, ay1 - ay0)
    ux, uy = (ax1 - ax0) / L_, (ay1 - ay0) / L_
    nx, ny = -uy, ux
    tr = 0.085
    def ringat(t, w=0.012):
        px, py = ax0 + ux * L_ * t, ay0 + uy * L_ * t
        return rot(ring(px, py, tr * 0.35, tr, w), ang, px, py), (px, py)
    struts = []
    for k in (-1.0, -0.5, 0.5, 1.0):
        for (t0, t1) in ((0.0, 0.5), (0.5, 1.0)):
            p0 = (ax0 + ux * L_ * t0 + nx * tr * k, ay0 + uy * L_ * t0 + ny * tr * k)
            p1 = (ax0 + ux * L_ * t1 + nx * tr * k, ay0 + uy * L_ * t1 + ny * tr * k)
            struts.append((p0, p1))
    for (t0, t1) in ((0.0, 0.5), (0.5, 1.0)):
        struts.append(((ax0 + ux * L_ * t0 + nx * tr, ay0 + uy * L_ * t0 + ny * tr), (ax0 + ux * L_ * t1 - nx * tr, ay0 + uy * L_ * t1 - ny * tr)))
        struts.append(((ax0 + ux * L_ * t0 - nx * tr, ay0 + uy * L_ * t0 - ny * tr), (ax0 + ux * L_ * t1 + nx * tr, ay0 + uy * L_ * t1 + ny * tr)))
    sm = lines(struts, 0.007)
    cv.shape(sm, '#7a8aa8', bevel=0.003, gloss=0.5, shadow=0.3, outline=0.5, ow=0.004)
    for t, w in ((0.0, 0.02), (0.5, 0.016), (1.0, 0.018)):
        rm, (px, py) = ringat(t, w)
        cv.shape(rm, '#8a9ab8', bevel=0.006, gloss=0.6, shadow=0.3, outline=0.5)
    pm, (px, py) = ringat(0.0, 0.02)
    cv.shape(rot(ell(px, py, tr * 0.33, tr * 0.95), ang, px, py), '#2a3040', bevel=0.01, gloss=0.4, shadow=0.1, outline=0.45)
    cv.add('#c8d8ff', rot(ell(px - 0.004, py, tr * 0.2, tr * 0.7), ang, px, py) * 0.25)
    cv.add('#c8d8ff', sm * hmask(0.4, 0.6) * 0.15)
    # the observing ladder and the astronomer at the eyepiece high up
    lad = lines([((0.68, 1.05), (0.64, 0.33)), ((0.76, 1.05), (0.72, 0.33))] + [((0.68 - 0.04 * t, 1.05 - 0.72 * t), (0.76 - 0.04 * t, 1.05 - 0.72 * t)) for t in np.arange(0.05, 1.0, 0.08)], 0.007)
    cv.shape(lad, '#5a4a3a', bevel=0.003, gloss=0.3, shadow=0.3, outline=0.5, ow=0.004)
    cv.shape(rect(0.6, 0.325, 0.75, 0.34), '#5a4a3a', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.5)
    ep = (ax1 + nx * tr * 0.9 + 0.012, ay1 + ny * tr * 0.9 + 0.012)
    cv.shape(rot(rect(ep[0] - 0.005, ep[1] - 0.015, ep[0] + 0.005, ep[1] + 0.015), ang, ep[0], ep[1]), '#c8a050', bevel=0.003, gloss=0.6, shadow=0.1, outline=0.4, ow=0.003)
    x, sb, s = 0.68, 0.325, 0.17
    hp, nk = (0.68, sb - 0.004), (0.665, sb - s * 0.38)
    f = figure(cv, nk, hp, s, arms=([(0.65, nk[1] + 0.03), (0.632, nk[1] + 0.005)], [(0.648, nk[1] + 0.035), (0.628, nk[1] + 0.012)]),
               legs=([(0.65, sb + 0.01), (0.66, sb + 0.06)], [(0.655, sb + 0.012), (0.668, sb + 0.065)]), cloth='#3a3228', skin='#c89070', legc='#2a2420', hat='flatcap',
               hatc='#2a2420', d=-1, spread=0.4, rimc='#8aa0d0', rl=(-0.3, -1), ra=0.6, sh=0.25)
    coat = poly([(nk[0] - 0.02, nk[1] + 0.005), (nk[0] + 0.02, nk[1] + 0.005), (0.7, sb + 0.035), (0.655, sb + 0.04)])
    cv.shape(coat, '#3a3228', bevel=0.004, gloss=0.15, shadow=0.2, outline=0.5)
    # the lamp-lit table with the glass plate
    tx, ty = 0.2, 0.86
    cv.add('#ffb860', rmask(tx, ty, 0.3) ** 2 * 0.5)
    cv.shape(union(rect(0.04, ty, 0.36, ty + 0.025), rect(0.06, ty + 0.025, 0.08, 1.05), rect(0.32, ty + 0.025, 0.34, 1.05)), '#5a3a22', bevel=0.005, gloss=0.3, shadow=0.35, outline=0.5)
    cv.add('#ffd090', poly([(0.12, ty - 0.12), (0.17, ty - 0.12), (0.3, ty), (0.06, ty)], soft=4.0) * 0.35)
    pl = poly([(0.14, ty - 0.012), (0.27, ty - 0.012), (0.285, ty + 0.004), (0.13, ty + 0.004)])
    cv.shape(pl, '#e8eef4', bevel=0.003, gloss=0.6, shadow=0.2, outline=0.45, ow=0.004)
    cv.mul(ells([(0.15 + 0.12 * rng.random(), ty - 0.008 + 0.01 * rng.random(), 0.0018, 0.0012) for _ in range(18)] + [(0.21, ty - 0.004, 0.012, 0.004)], soft=0.7), 0.7)
    cv.shape(union(line([(0.1, ty), (0.1, ty - 0.1), (0.15, ty - 0.13)], 0.007), ell(0.1, ty - 0.004, 0.025, 0.006)), '#2a3a2a', bevel=0.003, gloss=0.4, shadow=0.2, outline=0.5)
    cv.shape(poly([(0.12, ty - 0.15), (0.18, ty - 0.14), (0.175, ty - 0.11), (0.125, ty - 0.115)]), '#2a6a3a', bevel=0.005, gloss=0.5, shadow=0.15, outline=0.5)
    cv.add('#fff0c0', ell(0.15, ty - 0.112, 0.022, 0.006, soft=1.5) * 0.9)
    return fin(cv, vig=0.42)


# ============================================================== STARS 6 - the Eye of Sol
@reg
def hz_sa_stars_c6():
    cv = Canvas(52207)
    rng = cv.rng
    sunx, suny = 0.5, 0.33
    cv.fill(vstops([(0.0, '#010208'), (1.0, '#04060e')]))
    starfield(cv, 80, 0.0, 0.75)
    pleiades(cv, 0.86, 0.1, 0.035, a=0.85)
    cv.add('#ffb040', rmask(sunx, suny, 0.7) ** 2.5 * 0.6)
    # orbits and the tiny planets on them, linked by thin beams of light
    orbits = [(0.26, 0.075, 0.6), (0.4, 0.115, 0.4), (0.58, 0.165, 0.85), (0.8, 0.23, 0.15)]
    for (rx, ry, t) in orbits:
        cv.add('#c8b890', ring(sunx, suny, rx, ry, 0.0025) * 0.25)
    # the ring of telescope mirrors and dishes
    Rx, Ry = 0.33, 0.1
    pts = []
    n = 22
    for i in range(n):
        a = 2 * math.pi * i / n + 0.15
        pts.append((sunx + Rx * math.cos(a), suny + Ry * math.sin(a), math.sin(a)))
    planets = []
    for (rx, ry, t), body, pr in zip(orbits, ('mercury', 'earth', 'mars', 'jupiter'), (0.008, 0.012, 0.01, 0.022)):
        a = t * 2 * math.pi
        planets.append((sunx + rx * math.cos(a), suny + ry * math.sin(a), body, pr))
    beams = []
    for k, (px, py, body, pr) in enumerate(planets):
        i = int((k * 5 + 3) % n)
        beams.append(((pts[i][0], pts[i][1]), (px, py)))
    for i in range(0, n, 3):
        j = (i + 7) % n
        beams.append(((pts[i][0], pts[i][1]), (pts[j][0], pts[j][1])))
    bm = lines(beams, 0.002, soft=1.0)
    cv.add('#ffd890', blur(bm, 0.004) * 1.5)
    cv.add('#fff0c8', bm * 0.7)

    def mirror(i, x, y, depth):
        s = 0.017 + 0.011 * (depth + 1) / 2
        if i % 2 == 0:
            m = poly([(x + s * math.cos(math.radians(a)), y + s * 0.62 * math.sin(math.radians(a))) for a in range(0, 360, 60)])
            cv.shape(m, '#e8c464', bevel=s * 0.25, gloss=0.8, shadow=0.0, outline=0.55, ow=0.004)
            cv.mul(m * lines([((x - s, y), (x + s, y)), ((x - s * 0.5, y - s * 0.55), (x + s * 0.5, y + s * 0.55)), ((x - s * 0.5, y + s * 0.55), (x + s * 0.5, y - s * 0.55))], 0.0018), 0.35)
        else:
            m = ellp(x, y, s * 0.95, s * 0.6, -8)
            cv.shape(m, '#d8e0ea', bevel=s * 0.3, gloss=0.8, shadow=0.0, outline=0.55, ow=0.004)
            cv.mul(ellp(x + s * 0.08, y + s * 0.05, s * 0.6, s * 0.35, -8), 0.3)
            fx_, fy_ = x + (sunx - x) * 0.07, y + (suny - y) * 0.07
            cv.shape(union(line([(x - s * 0.6, y), (fx_, fy_)], 0.002), line([(x + s * 0.6, y), (fx_, fy_)], 0.002)), '#8a94a8', bevel=0, shadow=0, outline=0.3, ow=0.002)
            cv.shape(ell(fx_, fy_, 0.003), '#ffd890', bevel=0, shadow=0, outline=0.3, ow=0.002)
        cv.add('#fff4d0', m * np.clip(((XN - x) * (sunx - x) + (YN - y) * (suny - y)) / (s * 0.05) + 0.3, 0, 1) * 0.35)

    for i, (x, y, dpt) in enumerate(pts):
        if dpt < 0:
            mirror(i, x, y, dpt)
    cv.add('#ffcc60', rmask(sunx, suny, 0.25) ** 2 * 0.8)
    cv.add('#fffbe8', ell(sunx, suny, 0.06, soft=2.0))
    bright_star(cv, sunx, suny, 0.03, '#fff0c0', 0.7, spikes=0.3, halo=4)
    for (px, py, body, pr) in planets:
        if body == 'jupiter':
            K.planet(cv, px, py, pr, body, light=((sunx - px) * 3, (suny - py) * 3))
        else:
            K.planet(cv, px, py, pr, body, light=((sunx - px) * 3, (suny - py) * 3))
    for i, (x, y, dpt) in enumerate(pts):
        if dpt >= 0:
            mirror(i, x, y, dpt)
    # the habitat window frame and the observer before the image of a far world
    fm = sub(band(-0.2, 1.2), rrect(0.06, 0.03, 0.94, 0.7, 0.06))
    cv.shape(fm, vgrad('#2a3040', '#141822', 0.0, 1.0), bevel=0.02, gloss=0.4, shadow=0.4, outline=0.55)
    flo = band(0.78, 1.2, 0.6)
    cv.over(vgrad('#1a2030', '#0a0c14', 0.78, 1.0), flo)
    cv.add('#ffd890', fm * vmask(1.0, 0.0) * 0.08)
    hx, hy, hr = 0.68, 0.6, 0.085
    cv.add('#5ac8ff', rmask(hx, hy, hr * 2.6) ** 2 * 0.35)
    holo = ell(hx, hy, hr)
    world = full3('#1e5a9a')
    ln = noise(rng, 14, 3)
    landm = np.clip((ln - 0.52) * 6, 0, 1)
    world = world * (1 - landm[..., None]) + C('#6aa85a') * landm[..., None]
    cl = np.clip((noise(rng, 20, 2) - 0.6) * 4, 0, 1)
    world = world * (1 - 0.6 * cl[..., None]) + 0.6 * cl[..., None]
    formed = holo * np.clip((hx + 0.025 - XN) / 0.05, 0, 1)
    lit_ = np.clip(1.15 - np.sqrt((XN - (hx - hr * 0.35)) ** 2 + (YN - (hy - hr * 0.35)) ** 2) / hr, 0.35, 1.1)
    cv.over(np.clip(world * lit_[..., None], 0, 1), formed * 0.75)
    wire = [ring(hx, hy, hr * abs(math.cos(math.radians(a))), hr, 0.0022) for a in (0, 30, 60, 75)]
    for v in (-0.66, -0.33, 0.0, 0.33, 0.66):
        hw_ = hr * math.sqrt(1 - v * v)
        wire.append(line([(hx - hw_, hy + v * hr), (hx + hw_, hy + v * hr)], 0.0022))
    wm = union(*wire) * holo
    cv.add('#9fe8ff', wm * (1 - formed) * 0.85)
    cv.add('#9fe8ff', wm * formed * 0.2)
    cv.add('#c0f0ff', ring(hx, hy, hr, hr, 0.004) * 0.7)
    sp = [(hx + 0.012 + (rng.random() - 0.3) * hr, hy + (rng.random() - 0.5) * hr * 1.6, 0.0022, 0.0022) for _ in range(18)]
    cv.add('#e0faff', ells(sp, soft=0.8) * holo * 0.8)
    cv.add('#7fd8ff', poly([(hx - 0.03, 0.82), (hx + 0.03, 0.82), (hx + hr, hy + 0.02), (hx - hr, hy + 0.02)], soft=4.0) * 0.18)
    cv.shape(ell(hx, 0.83, 0.06, 0.014), '#3a4256', bevel=0.004, gloss=0.5, shadow=0.3, outline=0.5)
    cv.add('#7fd8ff', ell(hx, 0.826, 0.045, 0.008) * 0.6)
    x, base, s = 0.36, 1.02, 0.4
    nk, hp = stand(x, base, s, 0.04)
    f = figure(cv, nk, hp, s, arms=([(x - 0.02, nk[1] + 0.1), (x + 0.0, nk[1] + 0.17)], [(x + 0.07, nk[1] + 0.07), (x + 0.13, nk[1] + 0.04)]),
               legs=([(x - 0.02, base - s * 0.24), (x - 0.03, base)], [(x + 0.02, base - s * 0.24), (x + 0.03, base)]),
               cloth='#2a3448', skin='#b07a54', legc='#1e2636', hair='short', hairc='#1a120c', d=1, spread=0.35, back=False,
               lit=('#7fd8ff', 1.0, -0.3, 0.45), rimc='#ffd890', rl=(0, -1), ra=0.55, sh=0.3)
    return fin(cv, vig=0.4)


# ============================================================== shared: soft clouds, flying things
def cumulus(cv, x, y, s, rng, col='#ffffff', shade='#a8bcd8', a=0.95, n=7):
    """A fair-weather cloud: a heap of soft puffs, lit from above-left with a flat shaded base."""
    m = Z()
    for i in range(n):
        u = (i / float(n - 1) - 0.5) * 2
        px = x + u * s * 0.55 + (rng.random() - 0.5) * s * 0.15
        py = y - s * 0.18 * (1 - u * u) - rng.random() * s * 0.08
        m = union(m, ell(px, py, s * (0.18 + 0.12 * (1 - abs(u))), s * (0.16 + 0.1 * (1 - abs(u))), soft=2.5))
    m = m * band(-1, y + s * 0.08)
    cv.over(shade, m * a)
    cv.over(col, m * vmask(y + s * 0.08, y - s * 0.25) * a)
    return m


def kite_fish(x, y, s, ang=0.0):
    """Mask of a carp kite (body, tail fins) seen from the side, head toward -x before rotation."""
    body = ellp(x, y, s * 0.5, s * 0.22, ang)
    tail = poly([rp(p, (x, y), ang) for p in [(x + s * 0.4, y), (x + s * 0.8, y - s * 0.3), (x + s * 0.68, y), (x + s * 0.8, y + s * 0.3)]])
    fins = poly([rp(p, (x, y), ang) for p in [(x - s * 0.05, y - s * 0.18), (x + s * 0.12, y - s * 0.38), (x + s * 0.2, y - s * 0.16)]])
    return union(body, tail, fins)


def wright_flyer(cv, cx, cy, k, wing='#f2ead4', frame='#4a3624', lift=0.0):
    """1903-style canard biplane flying toward the lower right, seen in three-quarter view.  k = picture units per
    metre.  Returns the projection function P(f, s, u)."""
    SX, SY = (-0.62, 0.2), (0.44, 0.12)

    def P(f, s, u):
        return (cx + k * (s * SX[0] + f * SY[0]), cy + k * (s * SX[1] + f * SY[1] - u))

    def surf(f0, f1, s0, s1, u):
        return poly([P(f0, s0, u), P(f0, s1, u), P(f1, s1, u), P(f1, s0, u)])

    def segs(pairs, w):
        return lines([(P(*a), P(*b)) for a, b in pairs], w)

    # the far rudders and the far propeller first
    rud = union(*[poly([P(-3.6, s, 0.1), P(-3.6, s, 1.75), P(-4.2, s, 1.75), P(-4.2, s, 0.1)]) for s in (-0.35, 0.35)])
    cv.shape(segs([((-1.0, s, 0.9), (-3.6, s, 0.9)) for s in (-0.6, 0.6)] + [((-1.0, s, 0.0), (-3.6, s, 0.2)) for s in (-0.6, 0.6)], 0.004), frame, bevel=0, shadow=0.1, outline=0.3, ow=0.003)
    cv.shape(rud, darken(wing, 0.1), bevel=0.004, gloss=0.2, shadow=0.15, outline=0.45, ow=0.004)
    # lower wing, struts, pilot, engine, upper wing
    lw = surf(1.0, -1.0, -6.15, 6.15, 0.0)
    cv.shape(lw, darken(wing, 0.12), bevel=0.006, gloss=0.2, shadow=0.25, outline=0.5, ow=0.005)
    cv.mul(segs([((1.0, s, 0.0), (-1.0, s, 0.0)) for s in np.arange(-6.0, 6.2, 0.75)], 0.0022) * lw, 0.3)
    for s in (-2.5, 2.5):
        px, py = P(-1.25, s, 0.95)
        cv.add('#ffffff', ell(px, py, k * 0.5, k * 1.3, soft=2.0) * 0.18)
        cv.shape(rot(line([(px, py - k * 1.25), (px, py + k * 1.25)], 0.006), -12, px, py), frame, bevel=0, shadow=0, outline=0.3, ow=0.004)
    px, py = P(-0.1, 0.6, 0.35)
    cv.shape(ell(px, py, k * 0.45, k * 0.3), '#3a3634', bevel=0.004, gloss=0.4, shadow=0.1, outline=0.45, ow=0.004)
    bx0, by0 = P(-0.9, -0.5, 0.18)
    bx1, by1 = P(0.9, -0.5, 0.22)
    cv.shape(line([(bx0, by0), (bx1, by1)], k * 0.5), '#2a2420', bevel=0.004, gloss=0.2, shadow=0.1, outline=0.5, ow=0.004)
    cv.shape(ell(bx1 + k * 0.1, by1 - k * 0.1, k * 0.3), '#2a2420', bevel=0.003, gloss=0.2, shadow=0, outline=0.5, ow=0.004)
    st = [((f, s, 0.0), (f, s, 1.85)) for f in (0.85, -0.85) for s in (-6.0, -3.6, -1.2, 1.2, 3.6, 6.0)]
    cv.shape(segs(st, 0.0035), frame, bevel=0, shadow=0.1, outline=0.35, ow=0.003)
    uw = surf(1.0, -1.0, -6.15, 6.15, 1.85)
    cv.shape(uw, wing, bevel=0.006, gloss=0.3, shadow=0.25, outline=0.5, ow=0.005)
    cv.mul(segs([((1.0, s, 1.85), (-1.0, s, 1.85)) for s in np.arange(-6.0, 6.2, 0.75)], 0.0022) * uw, 0.25)
    # the canard elevator out front on its outriggers
    cv.shape(segs([((1.0, s, 0.0), (3.2, s, 0.3)) for s in (-0.5, 0.5)] + [((1.0, s, 1.85), (3.2, s, 1.0)) for s in (-0.5, 0.5)], 0.0035), frame, bevel=0, shadow=0.1, outline=0.35, ow=0.003)
    for u in (0.3, 1.0):
        cv.shape(surf(3.6, 2.8, -2.2, 2.2, u), wing, bevel=0.004, gloss=0.3, shadow=0.15, outline=0.5, ow=0.004)
    # skids
    cv.shape(segs([((3.4, s, -0.5), (-1.2, s, -0.5)) for s in (-0.6, 0.6)], 0.004), frame, bevel=0, shadow=0.1, outline=0.35, ow=0.003)
    return P


# ============================================================== FLIGHT 1 - kites over the city walls
@reg
def hz_sa_flight_c1():
    cv = Canvas(52302)
    rng = cv.rng
    cv.fill(vstops([(0.0, '#2a68c0'), (0.35, '#5c9ad8'), (0.62, '#cfe4f4')]))
    for (x, y, s) in ((0.16, 0.22, 0.3), (0.82, 0.12, 0.26), (0.52, 0.4, 0.22), (-0.05, 0.46, 0.3), (1.05, 0.42, 0.28)):
        cumulus(cv, x, y, s, rng, shade='#b8cce4', a=0.9)
    far = below(ridge(rng, 0.585, 0.025, cells=4))
    layer(cv, far, '#8aa8c8', '#7a98b8', 0.55, 0.62)
    # the city wall and the gate tower
    wt = 0.58
    wallm = rect(XMIN - 0.1, wt, XMAX + 0.1, 0.8)
    cren = rects([(x, wt - 0.025, x + 0.03, wt + 0.002) for x in np.arange(-0.3, 1.3, 0.05)])
    cv.shape(union(wallm, cren), np.clip(vgrad('#a89880', '#6a5a48', wt - 0.03, 0.8) * bump(rng, 14, 3, -0.6, -0.7, 0.2)[..., None], 0, 1), bevel=0.008, gloss=0.1, shadow=0.3, outline=0.5)
    cv.mul(wallm * lines([((XMIN, y), (XMAX, y)) for y in np.arange(wt + 0.03, 0.8, 0.028)], 0.002), 0.25)
    gx = 0.5
    cv.shape(union(rect(gx - 0.17, 0.45, gx + 0.17, 0.6), rect(gx - 0.2, 0.44, gx + 0.2, 0.465)), '#8a7a66', bevel=0.008, gloss=0.15, shadow=0.3, outline=0.5)
    cv.shape(union(rect(gx - 0.05, 0.66, gx + 0.05, 0.8), ell(gx, 0.66, 0.05)), '#2a1e18', bevel=0.006, gloss=0.1, shadow=0.0, outline=0.5)
    pil = rects([(gx - 0.15 + k * 0.06, 0.34, gx - 0.138 + k * 0.06, 0.445) for k in range(6)])
    cv.shape(union(pil, rect(gx - 0.155, 0.335, gx + 0.155, 0.35)), '#b8362c', bevel=0.004, gloss=0.3, shadow=0.25, outline=0.5)
    cv.over('#4a2a24', rect(gx - 0.14, 0.355, gx + 0.14, 0.44) * 0.5)
    for (y, w, h) in ((0.34, 0.25, 0.07), (0.24, 0.17, 0.06)):
        roof = poly(cr([(gx - w - 0.03, y + 0.005), (gx - w, y - 0.012), (gx - w * 0.6, y - h * 0.7), (gx, y - h), (gx + w * 0.6, y - h * 0.7), (gx + w, y - 0.012), (gx + w + 0.03, y + 0.005),
                        (gx, y - 0.005)], 4, True))
        cv.shape(roof, vgrad('#4a5468', '#22283a', y - h, y), bevel=0.01, gloss=0.35, shadow=0.3, outline=0.55)
        cv.mul(roof * lines([((gx + k * 0.02, y - h), (gx + k * 0.03, y)) for k in range(-12, 13)], 0.002), 0.3)
    cv.shape(rect(gx - 0.1, 0.25, gx + 0.1, 0.285), '#b8362c', bevel=0.004, gloss=0.3, shadow=0.2, outline=0.5)
    # people on the wall flying kites
    kites = [((0.13, 0.12), 'bird', '#e03a2a', 0.085, -10), ((0.37, 0.08), 'fish', '#f0a020', 0.07, 15), ((0.78, 0.26), 'bird', '#2a9a5a', 0.075, 8),
             ((0.9, 0.4), 'fish', '#d02a6a', 0.06, -12), ((0.62, 0.07), 'diamond', '#f0d040', 0.04, 0), ((0.93, 0.11), 'bird', '#2a5ac8', 0.06, -5)]
    holders = [(0.08, 0.12), (0.26, 0.3), (0.74, 0.7), (0.86, 0.88), (0.68, 0.42), (0.93, 0.6)]
    strings = []
    for ((kx, ky), kind, col, s, ang), (hx_, kx_ref) in zip(kites, holders):
        strings.append([(hx_, wt - 0.06), ((hx_ + kx) / 2, (wt - 0.06 + ky) / 2 + 0.05), (kx, ky + 0.01)])
    dp = cr([(0.02, 0.5), (0.06, 0.44), (0.12, 0.45), (0.16, 0.39), (0.18, 0.33), (0.23, 0.29), (0.27, 0.275)], 8)
    strings.append([(0.15, wt - 0.06), (0.1, 0.53), (dp[0][0], dp[0][1])])
    cv.over('#f4f4f0', union(*[sline(st_, 0.0025) for st_ in strings]) * 0.7)
    # the long dragon kite: a tapering scaled body and a horned head
    body = ribbon(dp, 0.006, 0.032)
    cv.shape(body, '#d8302a', bevel=0.008, gloss=0.4, shadow=0.25, outline=0.5)
    bl_ = []
    for i in range(4, len(dp) - 3, 4):
        (x0, y0), (x1, y1) = dp[i - 1], dp[i + 1]
        nx_, ny_ = -(y1 - y0), (x1 - x0)
        L_ = math.hypot(nx_, ny_) or 1.0
        bl_.append(((dp[i][0] - nx_ / L_ * 0.03, dp[i][1] - ny_ / L_ * 0.03), (dp[i][0] + nx_ / L_ * 0.03, dp[i][1] + ny_ / L_ * 0.03)))
    cv.over('#f0c040', lines(bl_, 0.006) * body)
    sp_ = []
    for i in range(6, len(dp) - 4, 5):
        (x0, y0), (x1, y1) = dp[i - 1], dp[i + 1]
        nx_, ny_ = (y1 - y0), -(x1 - x0)
        L_ = math.hypot(nx_, ny_) or 1.0
        w_ = 0.004 + 0.012 * i / len(dp)
        sp_.append([(x0 + nx_ / L_ * w_, y0 + ny_ / L_ * w_), (dp[i][0] + nx_ / L_ * (w_ + 0.014), dp[i][1] + ny_ / L_ * (w_ + 0.014)), (x1 + nx_ / L_ * w_, y1 + ny_ / L_ * w_)])
    cv.shape(polys(sp_), '#2a8a4a', bevel=0.003, gloss=0.3, shadow=0.15, outline=0.45, ow=0.004)
    hx_, hy_ = dp[-1]
    head_m = union(ellp(hx_ + 0.012, hy_ - 0.004, 0.03, 0.022, -15), ellp(hx_ + 0.04, hy_ + 0.002, 0.016, 0.011, -15))
    cv.shape(union(line([(hx_ + 0.0, hy_ - 0.02), (hx_ - 0.02, hy_ - 0.05)], 0.005), line([(hx_ + 0.012, hy_ - 0.022), (hx_ - 0.002, hy_ - 0.055)], 0.005)), '#f0c040',
             bevel=0.002, gloss=0.4, shadow=0.1, outline=0.45, ow=0.003)
    cv.shape(head_m, '#2a8a4a', bevel=0.008, gloss=0.4, shadow=0.2, outline=0.5)
    cv.shape(ell(hx_ + 0.022, hy_ - 0.01, 0.006), '#f8f0c0', bevel=0.002, gloss=0.6, shadow=0, outline=0.4, ow=0.003)
    cv.over('#f0c040', union(sline([(hx_ + 0.05, hy_ + 0.008), (hx_ + 0.07, hy_ + 0.02), (hx_ + 0.075, hy_ + 0.04)], 0.0025),
                             sline([(hx_ + 0.048, hy_ - 0.002), (hx_ + 0.072, hy_ - 0.004), (hx_ + 0.085, hy_ + 0.008)], 0.0025)))
    for (kx, ky), kind, col, s, ang in kites:
        if kind == 'bird':
            m = bird_mask(kx, ky, s * 2.0, ang, 'swallow')
        elif kind == 'fish':
            m = kite_fish(kx, ky, s, ang)
        else:
            m = rot(poly([(kx, ky - s), (kx + s * 0.7, ky), (kx, ky + s * 1.1), (kx - s * 0.7, ky)]), ang, kx, ky)
            tail = sline([(kx, ky + s * 1.1), (kx + 0.02, ky + s * 2.0), (kx - 0.01, ky + s * 3.0), (kx + 0.015, ky + s * 3.8)], 0.004)
            cv.shape(tail, '#e03a2a', bevel=0, shadow=0, outline=0.3, ow=0.003)
        cv.shape(m, col, bevel=0.008, gloss=0.4, shadow=0.25, outline=0.5)
        cv.add('#ffffff', m * vmask(ky + s * 0.3, ky - s * 0.4) * 0.2)
        if kind == 'fish':
            cv.shape(ell(kx - s * 0.32, ky - s * 0.04, s * 0.06), '#f8f4e0', bevel=0.002, gloss=0.6, shadow=0, outline=0.4, ow=0.003)
            cv.mul(m * lines([((kx - s * 0.1 + k * s * 0.12, ky - s * 0.2), (kx - s * 0.05 + k * s * 0.12, ky + s * 0.2)) for k in range(4)], 0.003), 0.3)
        if kind == 'bird':
            cv.mul(m * lines([((kx - s, ky), (kx + s, ky))], 0.003), 0.3)
    hawk = bird_mask(0.78, 0.47, 0.06, -20, 'hawk')
    cv.shape(hawk, '#3a2a20', bevel=0.003, gloss=0.1, shadow=0, outline=0.4, ow=0.003)
    for (hx_, kx_ref) in holders + [(0.15, 0.0)]:
        if hx_ < -0.01 or hx_ > 1.01:
            continue
        s = 0.07
        base = wt - 0.004
        nk, hp = stand(hx_, base, s, 0.0)
        figure(cv, nk, hp, s, arms=([(hx_ - s * 0.12, nk[1] + s * 0.15), (hx_ - s * 0.1, nk[1] + s * 0.3)], [(hx_ + s * 0.1, nk[1] - s * 0.05), (hx_ + s * 0.06, nk[1] - s * 0.2)]),
               cloth=('#c83a2a', '#2a5a9a', '#e8c040', '#3a8a5a')[int(hx_ * 10) % 4], skin='#c89070', robe=[(hx_ - s * 0.12, nk[1] + s * 0.1), (hx_ + s * 0.12, nk[1] + s * 0.1), (hx_ + s * 0.16, base), (hx_ - s * 0.16, base)],
               hair='short', hairc='#1a120c', d=1, spread=0.5, sh=0.2, ol=0.45)
    # the courtyard and the craftsman stretching silk over a bamboo frame
    yard = band(0.8, 1.1, 0.6)
    cv.over(np.clip(vgrad('#c8b08a', '#8a7050', 0.8, 1.0) * (0.9 + 0.15 * noise(rng, 16, 3))[..., None], 0, 1), yard)
    cv.mul(np.clip(yard - shift(yard, 0, 0.01), 0, 1), 0.3)
    bx, by = 0.66, 0.88
    cv.shape(union(rect(bx - 0.12, by, bx + 0.2, by + 0.025), rect(bx - 0.1, by + 0.025, bx - 0.085, 1.05), rect(bx + 0.17, by + 0.025, bx + 0.185, 1.05)), '#7a5030',
             bevel=0.005, gloss=0.25, shadow=0.35, outline=0.5)
    fx_, fy_ = 0.7, 0.8
    frm = bird_mask(fx_, fy_, 0.3, 0, 'hawk')
    silk = frm * hmask(fx_ + 0.004, fx_ - 0.004)
    cv.shape(silk, '#d8302a', bevel=0.008, gloss=0.4, shadow=0.25, outline=0.45)
    cv.mul(silk * lines([((fx_ - 0.15 + k * 0.03, fy_ - 0.03), (fx_ - 0.14 + k * 0.03, fy_ + 0.03)) for k in range(5)], 0.002), 0.3)
    cv.add('#ffffff', silk * vmask(fy_ + 0.04, fy_ - 0.04) * 0.2)
    edge = np.clip(frm - ndi.grey_erosion(frm, size=(7, 7)), 0, 1)
    spars = union(edge * hmask(fx_ - 0.004, fx_ + 0.004), line([(fx_ - 0.15, fy_ - 0.024), (fx_ + 0.15, fy_ - 0.024)], 0.005), line([(fx_, fy_ - 0.05), (fx_, fy_ + 0.085)], 0.005),
                  line([(fx_ + 0.02, fy_ - 0.02), (fx_ + 0.13, fy_ + 0.005)], 0.004), line([(fx_ + 0.02, fy_ - 0.02), (fx_ + 0.08, fy_ + 0.024)], 0.004),
                  line([(fx_ + 0.02, fy_ - 0.02), (fx_ + 0.035, fy_ + 0.026)], 0.004))
    cv.shape(spars, '#c8a860', bevel=0, shadow=0.1, outline=0.35, ow=0.003)
    x, sb, s = 0.4, 0.93, 0.36
    hp, nk = (0.4, sb), (0.42, sb - s * 0.38)
    robe = [(x - 0.03, nk[1] + 0.02), (x + 0.06, nk[1] + 0.02), (x + 0.11, sb + 0.02), (x - 0.05, sb + 0.04)]
    roll(cv, 0.59, 0.873, 0.66, 0.873, 0.009, col='#d03028', end='#e86058', sh=0.2)
    f = figure(cv, nk, hp, s, arms=([(x + 0.07, nk[1] + 0.05), (fx_ - 0.155, fy_ + 0.01)], [(x + 0.08, nk[1] + 0.005), (fx_ - 0.15, fy_ - 0.03)]),
               legs=([(x + 0.1, sb - 0.02), (x + 0.11, 1.0)], [(x + 0.11, sb - 0.01), (x + 0.13, 1.01)]), cloth='#3a5a8a', skin='#c89070', robe=robe, robec='#34507c',
               hat='topknot', hatc='#1a120c', hair='short', hairc='#1a120c', d=1, spread=0.4, sh=0.3)
    cv.shape(union(rect(0.86, 0.86, 0.92, 0.88), *[line([(0.86 + k * 0.012, 0.86), (0.875 + k * 0.012, 0.79)], 0.004) for k in range(5)]), '#c8a860', bevel=0.002, shadow=0.2, outline=0.4, ow=0.003)
    # a blossoming branch across the top corner
    br = sline([(XMIN - 0.05, 0.04), (0.06, 0.06), (0.14, 0.035), (0.22, 0.07)], 0.01)
    br = union(br, sline([(0.06, 0.06), (0.1, 0.12), (0.09, 0.17)], 0.006))
    cv.shape(br, '#4a2e22', bevel=0.003, gloss=0.2, shadow=0.25, outline=0.5)
    fl = [(px + (rng.random() - 0.5) * 0.03, py + (rng.random() - 0.5) * 0.03, 0.009, 0.009) for (px, py) in
          [(0.0, 0.05), (0.04, 0.07), (0.08, 0.05), (0.12, 0.04), (0.16, 0.05), (0.2, 0.07), (0.09, 0.11), (0.1, 0.15), (0.02, 0.03), (0.18, 0.03)]]
    cv.shape(ells(fl), '#f8b8c8', bevel=0.004, gloss=0.4, shadow=0.15, outline=0.4, ow=0.003)
    cv.add('#ffffff', ells([(a - 0.002, b - 0.002, c * 0.4, d * 0.4) for (a, b, c, d) in fl]) * 0.6)
    return fin(cv, vig=0.3)


# ============================================================== FLIGHT 2 - the leap at Cordoba
def feather_wing(cv, sx, sy, tx, ty, chord, n=9, col='#7a4a2a', col2='#efe4cc', frame='#c8a060'):
    """Feathered wing on a light wooden frame from the shoulder (sx, sy) to the tip (tx, ty): long flight feathers fanning
    out toward the tip, a band of coverts along the spar, and the spar itself.  Returns the wing mask."""
    dx, dy = tx - sx, ty - sy
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    if ny < 0:
        nx, ny = -nx, -ny
    allm = []
    for i in reversed(range(n)):
        t = (i + 0.6) / n
        bx, by = sx + dx * t, sy + dy * t
        ln = chord * (0.8 + 0.85 * t)
        a = t ** 2.2 * 0.8
        fx, fy = nx * (1 - a) + ux * a, ny * (1 - a) + uy * a
        fl = math.hypot(fx, fy)
        fx, fy = fx / fl, fy / fl
        px, py = -fy, fx
        w = chord * 0.15
        pts = [(bx + px * w * 0.5, by + py * w * 0.5), (bx + fx * ln * 0.5 + px * w, by + fy * ln * 0.5 + py * w), (bx + fx * ln, by + fy * ln),
               (bx + fx * ln * 0.5 - px * w, by + fy * ln * 0.5 - py * w), (bx - px * w * 0.5, by - py * w * 0.5)]
        m = poly(cr(pts, 3, True))
        cv.shape(m, col2 if i % 3 == 1 else col, bevel=w * 0.4, gloss=0.25, shadow=0.25, outline=0.5, ow=0.004)
        cv.mul(line([(bx, by), (bx + fx * ln * 0.9, by + fy * ln * 0.9)], 0.002) * m, 0.4)
        allm.append(m)
    cov = poly([(sx - ux * 0.01, sy - uy * 0.01), (tx, ty), (tx + nx * chord * 0.22, ty + ny * chord * 0.22), (sx + nx * chord * 0.6, sy + ny * chord * 0.6)])
    cv.shape(cov, col, bevel=chord * 0.1, gloss=0.25, shadow=0.2, outline=0.5)
    sc = []
    for r_ in (0.22, 0.42):
        for j in range(9):
            tt = (j + 0.5) / 9
            k_ = 1 - tt * 0.6
            sc.append(arc(sx + dx * tt + nx * chord * r_ * k_, sy + dy * tt + ny * chord * r_ * k_, chord * 0.07, chord * 0.05, 0, 180, 0.0022))
    cv.mul(union(*sc) * cov, 0.4)
    cv.add('#f2e8d4', cov * np.clip((noise(cv.rng, 30, 2) - 0.55) * 3, 0, 1) * 0.3)
    cv.shape(line([(sx, sy), (tx, ty)], 0.008), frame, bevel=0.003, gloss=0.4, shadow=0.15, outline=0.45, ow=0.004)
    for tt in (0.35, 0.7):
        bx, by = sx + dx * tt, sy + dy * tt
        cv.shape(line([(bx, by), (bx + nx * chord * 0.55, by + ny * chord * 0.55)], 0.004), frame, bevel=0, shadow=0, outline=0.35, ow=0.003)
    return union(*allm, cov)


@reg
def hz_sa_flight_c2():
    cv = Canvas(52303)
    rng = cv.rng
    hz = 0.6
    cv.fill(vstops([(0.0, '#1e5cb8'), (0.35, '#4a8ad4'), (hz, '#bcdaf0')]))
    for (x, y, s) in ((0.1, 0.18, 0.24), (0.86, 0.3, 0.2)):
        cumulus(cv, x, y, s, rng, shade='#c4d4ea', a=0.85)
    cv.add('#fff8e0', rmask(0.2, -0.05, 0.6) ** 2 * 0.5)
    m = below(ridge(rng, 0.585, 0.03, cells=3))
    layer(cv, m, '#8a98c0', '#7084b0', 0.55, 0.62)
    m = below(ridge(rng, 0.62, 0.02, cells=5))
    layer(cv, m, '#9aa878', '#7a8a5a', 0.6, 0.7)
    # the valley: river, Roman bridge, the great mosque, white houses
    vl = band(0.64, 1.1, 0.6)
    cv.over(vgrad('#b8a878', '#9a8a5a', 0.64, 0.85), vl)
    rv = poly([(XMIN, 0.7), (0.3, 0.69), (0.7, 0.705), (XMAX, 0.7), (XMAX, 0.74), (0.6, 0.745), (0.2, 0.735), (XMIN, 0.745)], soft=1.0)
    cv.over(vgrad('#6a9ac0', '#4a7aa0', 0.69, 0.75), rv)
    cv.add('#ffffff', rv * np.clip((anoise(rng, 4, 60, 2) - 0.6) * 3, 0, 1) * 0.35)
    bry, brx0, brx1 = 0.72, 0.42, 0.98
    deck = rect(brx0, bry - 0.025, brx1, bry - 0.012)
    piers = Z()
    archs = Z()
    n = 9
    for i in range(n):
        x = brx0 + (brx1 - brx0) * (i + 0.5) / n
        archs = union(archs, ell(x, bry + 0.012, (brx1 - brx0) / n * 0.36, 0.022))
    br = sub(union(deck, rect(brx0, bry - 0.015, brx1, bry + 0.02)), archs)
    cv.shape(br, '#d8c8a0', bevel=0.004, gloss=0.2, shadow=0.25, outline=0.45)
    houses = []
    for k in range(40):
        x0 = XMIN + (XMAX - XMIN) * rng.random()
        y0 = 0.66 + 0.02 * rng.random()
        if 0.55 < x0 < 0.95:
            continue
        houses.append((x0, y0 - 0.02, x0 + 0.03 + 0.02 * rng.random(), y0 + 0.012))
    cv.shape(rects(houses), '#f2ece0', bevel=0.003, gloss=0.2, shadow=0.2, outline=0.4, ow=0.004)
    roofsm = rects([(a - 0.002, b - 0.008, c + 0.002, b + 0.002) for (a, b, c, d) in houses])
    cv.over('#c0643a', roofsm * 0.85)
    mq = rect(0.58, 0.61, 0.9, 0.685)
    cv.shape(mq, '#e4d4b0', bevel=0.005, gloss=0.2, shadow=0.3, outline=0.5)
    cv.shape(rects([(0.58 + k * 0.016, 0.6, 0.588 + k * 0.016, 0.612) for k in range(20)]), '#e4d4b0', bevel=0.002, shadow=0, outline=0.35, ow=0.003)
    cv.over('#b04030', rects([(0.6 + k * 0.03, 0.645, 0.61 + k * 0.03, 0.675) for k in range(10)]) * 0.6)
    cv.over('#f0e8d8', ells([(0.605 + k * 0.03, 0.645, 0.006, 0.006) for k in range(10)]) * 0.6)
    cv.shape(union(rect(0.62, 0.5, 0.65, 0.62), poly([(0.615, 0.5), (0.635, 0.47), (0.655, 0.5)])), '#e8dcc0', bevel=0.004, gloss=0.25, shadow=0.3, outline=0.5)
    cv.shape(union(*[poly([(px - 0.015, 0.69), (px, 0.64), (px + 0.015, 0.69)]) for px in (0.38, 0.95)]), '#3a6a3a', bevel=0.004, shadow=0.2, outline=0.45)
    # the rocky ledge he leapt from, and the crowd on the slope
    led = poly([(XMIN - 0.1, 1.1), (XMIN - 0.1, 0.66), (0.0, 0.66), (0.12, 0.69), (0.22, 0.7), (0.3, 0.72), (0.34, 0.76), (0.3, 0.86), (0.4, 1.1)], soft=1.0)
    led = rough(led, rng, amt=0.5, scale=28, w=0.006)
    cv.over(np.clip(vgrad('#c8a878', '#6a5038', 0.66, 1.0) * bump(rng, 9, 4, -0.6, -0.7, 0.4)[..., None], 0, 1), led)
    rim(cv, led, '#fff4d8', -0.4, -1, 0.5, 0.006)
    slope = poly([(0.42, 1.1), (0.46, 0.86), (0.6, 0.82), (0.8, 0.8), (XMAX + 0.1, 0.79), (XMAX + 0.1, 1.1)], soft=1.0)
    cv.over(np.clip(vgrad('#9a9a5a', '#5a6a32', 0.8, 1.0) * (0.85 + 0.25 * noise(rng, 18, 3))[..., None], 0, 1), slope)
    cols = ['#d8402a', '#2a6ac8', '#f0c040', '#3a9a5a', '#c83a8a', '#f08a2a', '#e8e4d8', '#7a3a9a']
    for i in range(11):
        x = 0.5 + i * 0.045 + (rng.random() - 0.5) * 0.02
        base = 0.86 + (i % 3) * 0.045 + rng.random() * 0.01
        s = 0.12 + (i % 3) * 0.025
        nk, hp = stand(x, base, s, (rng.random() - 0.5) * 0.3)
        up = i % 3 != 1
        arms = ([(x - s * 0.15, nk[1] - s * 0.08), (x - s * 0.18, nk[1] - s * 0.26)], [(x + s * 0.15, nk[1] - s * 0.08), (x + s * 0.18, nk[1] - s * 0.27)]) if up else \
            ([(x - s * 0.1, nk[1] + s * 0.12), (x - s * 0.06, nk[1] + s * 0.04)], [(x + s * 0.1, nk[1] + s * 0.12), (x + s * 0.05, nk[1] + s * 0.03)])
        c = cols[i % len(cols)]
        figure(cv, nk, hp, s, arms=arms, cloth=c, skin='#b07a54', robe=[(x - s * 0.13, nk[1] + s * 0.1), (x + s * 0.13, nk[1] + s * 0.1), (x + s * 0.18, base), (x - s * 0.18, base)],
               hat='turban' if i % 2 else None, hatc='#f2ece0', hair='short', hairc='#1a120c', d=-1, spread=0.6, back=(i % 4 == 0), sh=0.25)
    # the flyer in mid-leap on his great feathered wings
    bx, by = 0.52, 0.34
    span = 0.33
    ang = -12
    lsx, lsy = bx - 0.02, by - 0.02
    rsx, rsy = bx + 0.02, by - 0.025
    ltx, lty = rp((bx - span, by - 0.07), (bx, by), ang)
    rtx, rty = rp((bx + span, by - 0.12), (bx, by), ang)
    for (sx_, sy_, tx_, ty_) in ((lsx, lsy, ltx, lty), (rsx, rsy, rtx, rty)):
        feather_wing(cv, sx_, sy_, tx_, ty_, 0.1, n=10)
    nk, hp = (bx, by - 0.01), (bx + 0.05, by + 0.1)
    f = figure(cv, nk, hp, 0.3, arms=([(bx - 0.08, by - 0.04), (bx - 0.16, by - 0.06)], [(bx + 0.08, by - 0.05), (bx + 0.16, by - 0.08)]),
               legs=([(bx + 0.07, by + 0.17), (bx + 0.05, by + 0.23)], [(bx + 0.1, by + 0.16), (bx + 0.11, by + 0.22)]), cloth='#7a4a2a', skin='#b07a54',
               legc='#6a4a2a', hat='turban', hatc='#f2ece0', beard='full', beardc='#2a1a10', d=-1, spread=0.7, sh=0.35)
    fc = poly(cr([(bx - 0.035, by - 0.004), (bx + 0.045, by - 0.01), (bx + 0.085, by + 0.07), (bx + 0.11, by + 0.15), (bx + 0.06, by + 0.165), (bx + 0.01, by + 0.155),
                  (bx - 0.025, by + 0.08)], 3, True))
    cv.shape(fc, '#8a5a34', bevel=0.008, gloss=0.25, shadow=0.2, outline=0.5)
    fs = []
    for r_, yy in enumerate(np.arange(by + 0.02, by + 0.16, 0.022)):
        for xx in np.arange(bx - 0.03 + (r_ % 2) * 0.008, bx + 0.12, 0.016):
            fs.append(arc(xx, yy, 0.008, 0.006, 0, 180, 0.002))
    cv.mul(union(*fs) * fc, 0.45)
    cv.add('#f2e8d4', fc * np.clip((noise(rng, 40, 2) - 0.55) * 3, 0, 1) * 0.3)
    hk = bird_mask(0.86, 0.1, 0.07, 18, 'hawk')
    cv.shape(hk, '#3a2a20', bevel=0.003, gloss=0.1, shadow=0, outline=0.4, ow=0.003)
    return fin(cv, vig=0.3)


# ============================================================== FLIGHT 3 - the codex on the flight of birds
@reg
def hz_sa_flight_c3():
    cv = Canvas(52304)
    rng = cv.rng
    wx0, wx1, wy0, wy1 = 0.5, 0.94, 0.24, 0.76
    Lw = np.clip(1 - np.sqrt((XN - 0.62) ** 2 + (YN - 0.6) ** 2) / 0.85, 0, 1) ** 1.3
    tex = noise(rng, 12, 3)
    cv.fill(np.clip(lmix('#2a1a10', '#d8b080', Lw) * (0.85 + 0.25 * tex)[..., None], 0, 1))
    # the window over Florence
    win = union(rect(wx0, wy0 + 0.1, wx1, wy1), ell((wx0 + wx1) / 2, wy0 + 0.1, (wx1 - wx0) / 2, 0.12) * band(-1, wy0 + 0.1))
    cv.over(vstops([(wy0 - 0.02, '#4a88d0'), (0.6, '#a8cce8')]), win)
    cumulus(cv, 0.84, 0.36, 0.16, rng, shade='#c8d8ec', a=0.8)
    hz = 0.6
    hl = below(ridge(rng, 0.585, 0.02, cells=5))
    cv.over(vgrad('#8aa8a0', '#7a9888', 0.57, 0.62), hl * win)
    for r_ in range(4):
        walls_, roofs = [], []
        for k in range(10):
            x0 = wx0 - 0.04 + k * 0.05 + (r_ % 2) * 0.025 + (rng.random() - 0.5) * 0.01
            w_ = 0.04 + 0.008 * r_
            y0 = 0.625 + r_ * 0.036
            walls_.append((x0, y0 + 0.012, x0 + w_, y0 + 0.05))
            roofs.append([(x0 - 0.004, y0 + 0.014), (x0 + w_ * 0.5, y0 - 0.004), (x0 + w_ + 0.004, y0 + 0.014)])
        wm_ = rects(walls_)
        cv.shape(wm_ * win, '#e8d8b8', bevel=0.003, gloss=0.15, shadow=0.2, outline=0.4, ow=0.003)
        cv.mul(rects([(a_ + 0.008, b_ + 0.012, a_ + 0.014, b_ + 0.022) for (a_, b_, c_, d_) in walls_]) * win, 0.6)
        rf = polys(roofs)
        cv.shape(rf * win, vgrad('#d8784a', '#a85434', 0.6, 0.78), bevel=0.003, gloss=0.25, shadow=0.2, outline=0.45, ow=0.003)
    dx, dy, dr = 0.74, 0.6, 0.085
    drum = rect(dx - dr * 0.95, dy - 0.03, dx + dr * 0.95, dy + 0.01)
    dome = ell(dx, dy - 0.03, dr * 0.9, dr * 1.15) * band(-1, dy - 0.03)
    cv.shape(drum * win, '#ece0c8', bevel=0.004, gloss=0.2, shadow=0.2, outline=0.45)
    cv.shape(dome * win, vgrad('#d06a3a', '#a04a28', dy - 0.13, dy - 0.03), bevel=0.012, gloss=0.4, shadow=0.25, outline=0.5)
    cv.over('#f4ece0', union(*[arc(dx, dy - 0.03, dr * 0.9 * k, dr * 1.15, 180, 360, 0.004) for k in (0.0001, 0.45, 0.85)], line([(dx, dy - 0.03 - dr * 1.15), (dx, dy - 0.03)], 0.004)) * dome * 0.9)
    cv.shape(union(rect(dx - 0.008, dy - 0.03 - dr * 1.15 - 0.03, dx + 0.008, dy - 0.03 - dr * 1.15 + 0.005), poly([(dx - 0.01, dy - 0.17), (dx, dy - 0.2), (dx + 0.01, dy - 0.17)])) * win,
             '#f2ead8', bevel=0.003, gloss=0.3, shadow=0.1, outline=0.45, ow=0.004)
    cmp = rect(0.585, 0.4, 0.615, 0.66)
    cv.shape(cmp * win, '#f0e8d8', bevel=0.004, gloss=0.25, shadow=0.2, outline=0.45)
    cv.over('#c87850', rects([(0.588, y, 0.612, y + 0.008) for y in (0.45, 0.52, 0.59)]) * win * 0.6)
    cv.shape(poly([(0.582, 0.4), (0.6, 0.385), (0.618, 0.4)]) * win, '#d07040', bevel=0.003, shadow=0.1, outline=0.45, ow=0.004)
    for (x, y, s, a) in ((0.66, 0.34, 0.05, -20), (0.78, 0.29, 0.045, 25), (0.86, 0.45, 0.04, -40), (0.7, 0.47, 0.035, 10), (0.58, 0.3, 0.04, 35), (0.9, 0.24, 0.035, -10)):
        cv.shape(bird_mask(x, y, s, a, 'swallow') * win, '#1e2230', bevel=0.002, gloss=0.2, shadow=0, outline=0.35, ow=0.003)
    frm = sub(union(rect(wx0 - 0.03, wy0 + 0.1, wx1 + 0.03, wy1 + 0.03), ell((wx0 + wx1) / 2, wy0 + 0.1, (wx1 - wx0) / 2 + 0.03, 0.15) * band(-1, wy0 + 0.1)), win)
    cv.shape(frm, lmix('#4a3020', '#c8a070', Lw), bevel=0.012, gloss=0.25, shadow=0.35, outline=0.5)
    cv.shape(line([((wx0 + wx1) / 2, wy0 - 0.02), ((wx0 + wx1) / 2, wy1)], 0.008), '#5a3a22', bevel=0.003, gloss=0.2, shadow=0.2, outline=0.45)
    cv.add('#fff0c8', poly([(wx0, wy0 + 0.2), (wx0, wy1), (0.15, 1.1), (-0.1, 1.1)], soft=8.0) * 0.18)
    # rafters and the bat-winged model hanging from them
    raf = union(band(0.0, 0.07), *[line([(x, 0.0), (x - 0.04, 0.1)], 0.03) for x in (0.1, 0.48)])
    cv.shape(raf, lmix('#1e120a', '#6a4426', Lw), bevel=0.01, gloss=0.2, shadow=0.35, outline=0.5)
    mx, my = 0.27, 0.27
    cv.shape(lines([((mx - 0.1, 0.06), (mx - 0.06, my - 0.03)), ((mx + 0.1, 0.06), (mx + 0.06, my - 0.03))], 0.0025), '#2a1a10', bevel=0, shadow=0, outline=0.25, ow=0.003)
    for sg in (-1, 1):
        ribs = [(mx + sg * 0.025, my - 0.01), (mx + sg * 0.1, my - 0.07), (mx + sg * 0.2, my - 0.06), (mx + sg * 0.25, my - 0.02)]
        mem = poly(cr([(mx + sg * 0.025, my - 0.01), (mx + sg * 0.1, my - 0.07), (mx + sg * 0.2, my - 0.06), (mx + sg * 0.25, my - 0.02), (mx + sg * 0.21, my + 0.02),
                       (mx + sg * 0.17, my + 0.0), (mx + sg * 0.13, my + 0.04), (mx + sg * 0.09, my + 0.02), (mx + sg * 0.05, my + 0.05), (mx + sg * 0.025, my + 0.02)], 3, True))
        cv.shape(mem, lmix('#6a5038', '#e0c898', Lw), bevel=0.006, gloss=0.2, shadow=0.35, outline=0.5)
        cv.shape(union(line(ribs, 0.004), line([(mx + sg * 0.1, my - 0.07), (mx + sg * 0.13, my + 0.04)], 0.003), line([(mx + sg * 0.2, my - 0.06), (mx + sg * 0.21, my + 0.02)], 0.003),
                       line([(mx + sg * 0.06, my - 0.04), (mx + sg * 0.05, my + 0.05)], 0.003)), '#5a3a1e', bevel=0, shadow=0, outline=0.35, ow=0.003)
    cv.shape(union(rrect(mx - 0.025, my - 0.02, mx + 0.025, my + 0.035, 0.01), line([(mx, my + 0.035), (mx, my + 0.08)], 0.004)), '#7a5030', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.5)
    # the table of papers
    tb = band(0.82, 1.1, 0.6) * hmask(0.6, 0.55)
    cv.shape(union(rect(XMIN, 0.8, 0.3, 0.83), rect(0.0, 0.83, 0.02, 1.1), rect(0.26, 0.83, 0.28, 1.1)), lmix('#2a1a0e', '#8a5a34', Lw), bevel=0.006, gloss=0.25, shadow=0.35, outline=0.5)
    for (px, py, a) in ((0.08, 0.79, -6), (0.17, 0.795, 8)):
        pm = rot(rect(px - 0.05, py - 0.012, px + 0.05, py + 0.004), a, px, py)
        cv.shape(pm, '#efe0c0', bevel=0.003, gloss=0.2, shadow=0.2, outline=0.45, ow=0.004)
    cv.shape(union(rect(0.22, 0.75, 0.25, 0.8), line([(0.235, 0.75), (0.26, 0.69)], 0.004)), '#3a3040', bevel=0.003, gloss=0.4, shadow=0.2, outline=0.45, ow=0.004)
    # the old master at the window, sketching a bird in flight
    x, sb, s = 0.42, 0.8, 0.56
    cv.shape(union(rect(0.34, sb, 0.52, sb + 0.025), rect(0.35, sb + 0.025, 0.365, 1.05), rect(0.5, sb + 0.025, 0.515, 1.05)), lmix('#2a1a0e', '#7a4e2c', Lw), bevel=0.005, gloss=0.2, shadow=0.35, outline=0.5)
    hp, nk = (0.42, sb), (0.44, sb - s * 0.37)
    robe = [(0.39, nk[1] + 0.04), (0.49, nk[1] + 0.04), (0.56, sb - 0.01), (0.57, 1.05), (0.37, 1.05), (0.37, sb - 0.04)]
    f = figure(cv, nk, hp, s, arms=([(0.47, nk[1] + 0.11), (0.53, nk[1] + 0.13)], [(0.5, nk[1] + 0.09), (0.545, nk[1] + 0.105)]), cloth='#8a2e2a', skin='#c88a64',
               robe=robe, robec='#7a2826', hat='cap', hatc='#3a1414', hair=None, beard='flow', beardc='#b8b0a4', d=1, spread=0.35,
               lit=('#ffd8a0', 1.0, -0.3, 0.22), sh=0.3)
    nb = rot(rect(0.515, nk[1] + 0.105, 0.575, nk[1] + 0.145), 10, 0.545, nk[1] + 0.125)
    cv.shape(nb, '#f2e6c4', bevel=0.003, gloss=0.2, shadow=0.25, outline=0.5, ow=0.004)
    cv.mul(bird_mask(0.548, nk[1] + 0.124, 0.03, 20, 'hawk'), 0.5)
    cv.mul(lines([((0.52, nk[1] + 0.14), (0.535, nk[1] + 0.138)), ((0.555, nk[1] + 0.14), (0.57, nk[1] + 0.139))], 0.0015), 0.45)
    hx_, hy_ = f['hands'][1]
    cv.shape(line([(hx_, hy_), (hx_ + 0.012, hy_ - 0.03)], 0.003), '#3a2a1a', bevel=0, shadow=0, outline=0.3, ow=0.003)
    cv.mul(rmask(0.0, 0.0, 0.5), 0.35)
    return fin(cv, vig=0.38)


# ============================================================== FLIGHT 4 - twelve seconds
@reg
def hz_sa_flight_c4():
    cv = Canvas(52305)
    rng = cv.rng
    hz = 0.58
    cv.fill(vstops([(0.0, '#4a5a6c'), (0.3, '#7a8898'), (hz, '#c4ccd2')]))
    wind_clouds(cv, rng, 0.05, 0.45, '#5a6676', '#9aa6b2', th=0.47, sx_=1.2, sy_=9, a=0.7)
    sea = band(hz, 0.6, 0.6) * hmask(0.6, 0.8)
    cv.over('#7a8a96', sea)
    # the dunes behind, the flat sand
    m = below(0.58 - 0.1 * np.exp(-((XN[0, :] - 0.25) / 0.22) ** 2) - 0.05 * np.exp(-((XN[0, :] + 0.15) / 0.15) ** 2) + ridge(rng, 0.0, 0.004, cells=8))
    cv.over(np.clip(vgrad('#d4c8a8', '#b8a888', 0.46, 0.62) * (0.9 + 0.15 * anoise(rng, 3, 24, 2))[..., None], 0, 1), m)
    cv.add('#ffffff', m * hmask(0.4, 0.05) * vmask(0.62, 0.48) * 0.1)
    sand = band(0.6, 1.1, 0.6)
    cv.over(np.clip(vgrad('#cfc2a2', '#a89878', 0.6, 1.0) * (0.9 + 0.15 * anoise(rng, 2, 40, 2))[..., None], 0, 1), sand)
    tufts = []
    for _ in range(40):
        x = XMIN + (XMAX - XMIN) * rng.random()
        y = 0.62 + 0.38 * rng.random() ** 1.5
        h = 0.008 + 0.02 * (y - 0.6)
        tufts += [((x, y), (x - h * 0.5, y - h)), ((x, y), (x + h * 0.2, y - h * 1.2)), ((x, y), (x + h * 0.7, y - h * 0.8))]
    cv.over('#6a6a4a', lines(tufts, 0.003) * 0.8)
    # the camp shed and the few watchers
    cv.shape(union(rect(0.04, 0.53, 0.22, 0.62), poly([(0.03, 0.535), (0.13, 0.49), (0.23, 0.535)])), vgrad('#8a6a4a', '#5a4430', 0.49, 0.62), bevel=0.006, gloss=0.15, shadow=0.3, outline=0.5)
    cv.mul(rect(0.04, 0.53, 0.22, 0.62) * lines([((x, 0.53), (x, 0.62)) for x in np.arange(0.05, 0.22, 0.014)], 0.002), 0.3)
    cv.shape(rect(0.15, 0.565, 0.19, 0.62), '#2a2018', bevel=0.003, shadow=0, outline=0.45)
    for (x, s, col) in ((0.25, 0.085, '#2a2a30'), (0.28, 0.08, '#4a3a2a'), (0.305, 0.088, '#2a2a34')):
        nk, hp = stand(x, 0.63, s, 0.0)
        figure(cv, nk, hp, s, arms=([(x - s * 0.1, nk[1] + s * 0.16), (x - s * 0.08, nk[1] + s * 0.32)], [(x + s * 0.1, nk[1] + s * 0.16), (x + s * 0.08, nk[1] + s * 0.32)]),
               legs=([(x - s * 0.04, 0.63 - s * 0.22), (x - s * 0.05, 0.63)], [(x + s * 0.04, 0.63 - s * 0.22), (x + s * 0.05, 0.63)]), cloth=col, skin='#d0a080',
               legc=darken(col, 0.1), hat='flatcap', hatc='#2a2a2a', d=1, spread=0.5, sh=0.2, ol=0.45)
    # the launching rail on the sand, the shadow, the Flyer lifting off a few feet above it
    rail = line([(0.24, 0.585), (0.7, 0.69)], 0.008)
    cv.shape(rail, '#6a4a2a', bevel=0.003, gloss=0.2, shadow=0.3, outline=0.5)
    cv.shape(lines([((0.24 + 0.46 * t_, 0.585 + 0.105 * t_ - 0.004), (0.24 + 0.46 * t_ - 0.004, 0.585 + 0.105 * t_ + 0.01)) for t_ in np.arange(0.0, 1.0, 0.07)], 0.004),
             '#5a3a20', bevel=0, shadow=0.1, outline=0.35, ow=0.003)
    fcx, fcy, k = 0.6, 0.47, 0.05
    shd = poly([(0.42, 0.68), (0.74, 0.62), (0.86, 0.66), (0.56, 0.74)], soft=6.0)
    cv.mul(shd, 0.2)
    wright_flyer(cv, fcx, fcy, k)
    # Wilbur running alongside the near wingtip
    x, base, s = 0.34, 0.74, 0.22
    nk, hp = (x + 0.018, base - s * 0.78), (x + 0.007, base - s * 0.45)
    figure(cv, nk, hp, s, arms=([(x - 0.025, nk[1] + 0.045), (x - 0.05, nk[1] + 0.02)], [(x + 0.04, nk[1] + 0.0), (x + 0.05, nk[1] - 0.035)]),
           legs=([(x - 0.045, base - s * 0.22), (x - 0.08, base - 0.01)], [(x + 0.045, base - s * 0.25), (x + 0.06, base)]), cloth='#24242a', skin='#d0a080',
           legc='#1e1e24', shoe='#141414', hat='flatcap', hatc='#2a2a2a', d=1, spread=0.4, sh=0.3)
    cv.add('#e8e0d0', ells([(x - 0.1 - k_ * 0.02, base - 0.005 + 0.003 * k_, 0.012 - 0.002 * k_, 0.005) for k_ in range(3)], soft=2.0) * 0.4)
    for (gx, gy, gs, ga) in ((0.84, 0.18, 0.05, -10), (0.9, 0.26, 0.035, 15)):
        cv.shape(bird_mask(gx, gy, gs, ga, 'gull'), '#eef0f2', bevel=0.002, gloss=0.2, shadow=0, outline=0.45, ow=0.003)
    return fin(cv, vig=0.32)


# ============================================================== FLIGHT 5 - wings over Mars
@reg
def hz_sa_flight_c5():
    cv = Canvas(52306)
    rng = cv.rng
    hz = 0.6
    cv.fill(vstops([(0.0, '#9a7058'), (0.3, '#c8a07c'), (hz, '#e8cca4')]))
    sx, sy = 0.2, 0.2
    cv.add('#f4ecdc', rmask(sx, sy, 0.3) ** 2 * 0.5)
    cv.add('#ffffff', ell(sx, sy, 0.018, soft=1.5) * 0.9)
    m = below(ridge(rng, 0.575, 0.012, cells=3, sharp=True))
    cv.over(vgrad('#b07a5a', '#a06a4c', 0.55, 0.6), m)
    mesa = poly([(0.62, 0.6), (0.66, 0.535), (0.82, 0.53), (0.88, 0.6)], soft=1.0)
    cv.over(vgrad('#a46a4a', '#8a5a40', 0.53, 0.6), mesa)
    cv.over('#c08868', mesa * hmask(0.7, 0.62) * 0.4)
    plain = band(0.6, 1.1, 0.6)
    cv.over(np.clip(vgrad('#c07a52', '#7a3e24', 0.6, 1.0) * (0.85 + 0.25 * noise(rng, 20, 3))[..., None], 0, 1), plain)
    cv.over('#e8cca4', np.clip(1 - np.abs(YN - 0.6) / 0.03, 0, 1) * 0.5)
    rocks = []
    for _ in range(70):
        y = 0.62 + 0.38 * rng.random() ** 1.6
        x = XMIN + (XMAX - XMIN) * rng.random()
        r_ = 0.002 + 0.012 * (y - 0.6) * (0.5 + rng.random())
        rocks.append((x, y, r_, r_ * 0.6))
    rk = ells(rocks)
    cv.mul(shift(rk, 0.006, 0.002) * (1 - rk), 0.35)
    cv.shape(rk, '#5a2e1c', bevel=0.003, gloss=0.2, shadow=0, outline=0.35, ow=0.003)
    cv.add('#e8b088', rk * (1 - shift(rk, -0.003, 0.003)) * 0.5)
    # a crater rim on the far horizon, big rocks in the foreground, the rover's wheel tracks winding up to the ridge
    crim = poly([(XMIN - 0.1, 0.61), (-0.02, 0.578), (0.1, 0.568), (0.22, 0.58), (0.32, 0.605)], soft=1.5)
    cv.over(vgrad('#a46848', '#8a5238', 0.565, 0.61), crim)
    cv.add('#f0c8a0', np.clip(crim - shift(crim, 0.004, 0.006), 0, 1) * 0.4)
    for (rx_, ry_, a_, b_) in ((0.15, 0.915, 0.06, 0.03), (0.8, 0.935, 0.05, 0.026), (0.27, 0.885, 0.026, 0.014)):
        rm_ = ellp(rx_, ry_, a_, b_, -6) * band(-1, ry_ + b_ * 0.4)
        cv.mul(shift(rm_, 0.012, 0.004) * (1 - rm_), 0.35)
        cv.shape(rm_, vgrad('#8a4a2c', '#4a2214', ry_ - b_, ry_ + b_ * 0.4), bevel=0.012, gloss=0.2, shadow=0.0, outline=0.45)
    # the low ridge with the six-wheeled rover watching
    rdg = poly([(0.66, 0.73), (0.74, 0.69), (0.86, 0.67), (0.98, 0.69), (XMAX + 0.1, 0.72), (XMAX + 0.1, 0.78), (0.66, 0.78)], soft=1.5)
    cv.over(vgrad('#b0704a', '#7a4028', 0.67, 0.78), rdg)
    rx, ry = 0.84, 0.668
    cv.shape(union(rect(rx - 0.06, ry - 0.045, rx + 0.05, ry - 0.022), rect(rx - 0.05, ry - 0.022, rx + 0.04, ry - 0.016)), '#e8e4dc', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.5)
    cv.shape(lines([((rx - 0.05, ry - 0.016), (rx - 0.05, ry - 0.005)), ((rx + 0.04, ry - 0.016), (rx + 0.04, ry - 0.005)), ((rx - 0.005, ry - 0.016), (rx - 0.005, ry - 0.005))], 0.004), '#5a5a60', bevel=0, shadow=0.1, outline=0.4, ow=0.003)
    cv.shape(ells([(rx - 0.052, ry, 0.009, 0.009), (rx - 0.006, ry, 0.009, 0.009), (rx + 0.04, ry, 0.009, 0.009)]), '#2a2624', bevel=0.003, gloss=0.3, shadow=0.2, outline=0.45, ow=0.003)
    cv.shape(union(rect(rx + 0.022, ry - 0.09, rx + 0.028, ry - 0.045), rect(rx + 0.012, ry - 0.1, rx + 0.04, ry - 0.088)), '#e0dcd4', bevel=0.003, gloss=0.4, shadow=0.2, outline=0.5, ow=0.003)
    cv.shape(ell(rx + 0.018, ry - 0.094, 0.003, 0.004), '#2a3a5a', bevel=0, shadow=0, outline=0.3, ow=0.002)
    cv.shape(line([(rx - 0.06, ry - 0.03), (rx - 0.085, ry - 0.022), (rx - 0.092, ry - 0.008)], 0.004), '#c8c4bc', bevel=0, shadow=0.1, outline=0.4, ow=0.003)
    trk = []
    for o in (-1, 1):
        pts_ = [(0.79, 0.676), (0.83, 0.72), (0.9, 0.78), (0.93, 0.86), (1.05, 1.0)]
        trk.append(cr([(x_ + o * (0.006 + (y_ - 0.67) * 0.06), y_) for (x_, y_) in pts_], 8))
    cv.mul(union(*[line(tr_, 0.006) for tr_ in trk]) * band(0.682, 1.1), 0.4)
    # the helicopter hovering, its crisp shadow on the dust
    hx, hy, q = 0.42, 0.39, 1.3
    gx, gy = 0.47, 0.82
    sh_m = union(line([(gx - 0.09 * q, gy - 0.006), (gx + 0.09 * q, gy + 0.008)], 0.006), line([(gx - 0.08 * q, gy + 0.008), (gx + 0.08 * q, gy - 0.006)], 0.006),
                 ellp(gx, gy + 0.004, 0.018 * q, 0.008 * q), *[line([(gx, gy + 0.004), (gx + dx_ * q, gy + 0.012 + dy_)], 0.003) for dx_, dy_ in ((-0.03, 0.0), (0.03, 0.0), (-0.012, 0.008), (0.014, 0.008))])
    cv.mul(sh_m, 0.6)
    cv.over('#e0b890', ell(gx, gy + 0.006, 0.14, 0.024, soft=6.0) * np.clip(noise(rng, 30, 2) * 1.4 - 0.3, 0, 1) * 0.5)
    legs = lines([((hx - 0.008 * q, hy + 0.025 * q), (hx - 0.045 * q, hy + 0.075 * q)), ((hx + 0.008 * q, hy + 0.025 * q), (hx + 0.045 * q, hy + 0.075 * q)),
                  ((hx - 0.004 * q, hy + 0.028 * q), (hx - 0.015 * q, hy + 0.08 * q)), ((hx + 0.004 * q, hy + 0.028 * q), (hx + 0.018 * q, hy + 0.082 * q))], 0.0045)
    cv.shape(legs, '#c8ccd4', bevel=0, shadow=0.1, outline=0.45, ow=0.003)
    cv.shape(ells([(hx - 0.045 * q, hy + 0.077 * q, 0.007, 0.0035), (hx + 0.045 * q, hy + 0.077 * q, 0.007, 0.0035), (hx - 0.015 * q, hy + 0.082 * q, 0.006, 0.003),
                   (hx + 0.018 * q, hy + 0.084 * q, 0.006, 0.003)]), '#d8dce4', bevel=0.002, shadow=0, outline=0.45, ow=0.003)
    body = rrect(hx - 0.022 * q, hy, hx + 0.022 * q, hy + 0.034 * q, 0.006)
    cv.shape(body, '#d8b050', bevel=0.007, gloss=0.6, shadow=0.15, outline=0.5)
    cv.mul(body * lines([((hx - 0.022 * q, hy + 0.012 * q), (hx + 0.022 * q, hy + 0.014 * q)), ((hx - 0.005, hy), (hx - 0.004, hy + 0.034 * q))], 0.002), 0.35)
    cv.shape(rect(hx - 0.003, hy - 0.06 * q, hx + 0.003, hy + 0.002), '#c0c4cc', bevel=0, shadow=0.1, outline=0.45, ow=0.003)
    cv.add('#f4f0e8', ell(hx, hy - 0.025 * q, 0.12 * q, 0.016 * q, soft=3.0) * 0.2)
    cv.add('#f4f0e8', ell(hx, hy - 0.045 * q, 0.12 * q, 0.016 * q, soft=3.0) * 0.2)
    cv.shape(union(line([(hx - 0.115 * q, hy - 0.03 * q), (hx + 0.115 * q, hy - 0.018 * q)], 0.008), line([(hx - 0.11 * q, hy - 0.04 * q), (hx + 0.11 * q, hy - 0.052 * q)], 0.008)), '#e8e8ec',
             bevel=0.002, gloss=0.5, shadow=0.15, outline=0.5, ow=0.004)
    cv.shape(rect(hx - 0.03 * q, hy - 0.072 * q, hx + 0.03 * q, hy - 0.06 * q), '#2a3048', bevel=0.003, gloss=0.6, shadow=0.15, outline=0.5, ow=0.004)
    cv.add('#7a8ac8', rect(hx - 0.028 * q, hy - 0.071 * q, hx + 0.028 * q, hy - 0.066 * q) * 0.4)
    return fin(cv, vig=0.3)


# ============================================================== FLIGHT 6 - wings over Titan
def flyer_mask(x, y, span, ang=0.0, tuck=0.0):
    """Person on strapped-on wings seen from below: wings, body, head (helmet), legs together."""
    wr = [(0.03, -0.06), (0.16, -0.1), (0.32, -0.1), (0.46, -0.06), (0.5, -0.03), (0.44, 0.0), (0.47, 0.03), (0.38, 0.03), (0.4, 0.07), (0.3, 0.06), (0.3, 0.1),
          (0.18, 0.08), (0.12, 0.13), (0.04, 0.1)]
    wl = [(-u, v) for (u, v) in wr]
    body = [(-0.035, -0.08), (0.035, -0.08), (0.04, 0.08), (0.025, 0.24), (-0.025, 0.24), (-0.04, 0.08)]
    m = union(poly(tfm(wr, x, y, span, ang)), poly(tfm(wl, x, y, span, ang)), poly(tfm(body, x, y, span, ang)))
    hx, hy = rp((x, y - span * 0.12), (x, y), ang)
    return m, (hx, hy)


@reg
def hz_sa_flight_c6():
    cv = Canvas(52307)
    rng = cv.rng
    hz = 0.6
    cv.fill(vstops([(0.0, '#6a3a10'), (0.25, '#a8621c'), (0.45, '#d8902c'), (hz, '#f4c470')]))
    # ringed Saturn huge in the haze
    sx, sy, sr = 0.62, 0.22, 0.15
    K.planet(cv, sx, sy, sr, 'saturn', light=(-0.5, -0.3), tilt=-16)
    cv.over(vstops([(0.0, '#8a4a14'), (0.45, '#d8902c')]), np.full((H, W), 0.42, np.float32))
    cv.add('#ffd080', vmask(0.15, hz) * 0.25)
    hzn = anoise(rng, 1.5, 8, 3)
    cv.over('#f0b860', np.clip((hzn - 0.45) * 2, 0, 1) * vmask(0.25, 0.55) * 0.3)
    # the dune fields: long parallel dark dunes running away to the hazy horizon, pale icy corridors between them
    rg = np.random.default_rng(52318)
    m = below(ridge(rg, 0.598, 0.022, cells=4))
    layer(cv, m, '#ecc890', '#d4a46c', 0.56, 0.63)
    land = below(np.full(W, 0.616, np.float32), 1.2)
    yy = np.maximum(YN - hz, 0.004)
    vxd = 0.72
    u = (XN - vxd) / yy
    depth = 1.0 / yy
    wav = 0.1 * np.sin(depth * 0.3 + 1.3) + 0.3 * (noise(rg, 4, 3) - 0.5)
    ph = (u * 1.45 + wav + 0.22 * np.sin(u * 0.9 + 0.7)) % 1.0
    body = smooth(0.2, 0.36, ph) * (1 - smooth(0.6, 0.77, ph))
    litf = np.clip(1 - np.abs(ph - 0.39) / 0.12, 0, 1) ** 1.3
    shf = np.clip(1 - np.abs(ph - 0.63) / 0.12, 0, 1)
    crest = np.clip(1 - np.abs(ph - 0.5) / 0.022, 0, 1)
    period_px = U * yy / 1.45
    con = np.clip((period_px - 6.0) / 14.0, 0, 1)
    inter = lmix('#cfa36c', '#ead09a', noise(rg, 14, 2))
    col = lmix(inter, '#3a1e0c', body * con)
    col = col + (C('#b86a2c') - col) * (litf * body * con * 0.8)[..., None]
    col = col * (1 - 0.45 * shf * con)[..., None]
    col = col + (C('#ffca80') - col) * (crest * con * 0.6)[..., None]
    col = col * (0.93 + 0.1 * noise(rg, 40, 2))[..., None]
    hzf = np.clip(1 - yy / 0.3, 0, 1) ** 1.6
    col = col + (C('#f2c27a') - col) * (hzf * 0.85)[..., None]
    cv.over(np.clip(col, 0, 1), land)
    # a pale icy ridge rising out of the dune sea on the left, half lost in the haze
    hp_ = [(XMIN - 0.1, 0.69), (-0.06, 0.645), (0.02, 0.605), (0.09, 0.598), (0.16, 0.615), (0.24, 0.64), (0.32, 0.672), (0.36, 0.7), (XMIN - 0.1, 0.71)]
    ih = rough(poly(hp_, soft=1.0), rg, amt=0.45, scale=34, w=0.005)
    cv.over(np.clip(lmix('#f4e8cc', '#a48c6c', hmask(0.0, 0.34)) * bump(rg, 16, 3, -0.7, -0.6, 0.35)[..., None], 0, 1), ih)
    cv.over('#f2c27a', ih * 0.35)
    cv.mul(np.clip(shift(ih, 0.0, 0.012) - ih, 0, 1) * land, 0.2)
    cv.add('#ffd890', vmask(0.7, 0.6) * land * 0.15)
    # many flyers at all distances
    for i in range(16):
        x = XMIN + 0.05 + (XMAX - XMIN - 0.1) * rng.random()
        y = 0.08 + 0.55 * rng.random()
        if math.hypot(x - sx, (y - sy) * 1.5) < sr * 1.1:
            continue
        sp = 0.025 + 0.04 * rng.random() * (y + 0.3)
        fm, _ = flyer_mask(x, y, sp, (rng.random() - 0.5) * 40)
        cv.over(mix('#3a2410', '#c08a40', max(0.0, 0.6 - y)), fm * 0.85)
    # a few skimming low over the dunes
    for (x, y, sp, a_) in ((0.84, 0.74, 0.07, 10), (0.16, 0.82, 0.085, -16), (0.58, 0.68, 0.04, 6)):
        fm, _ = flyer_mask(x, y, sp, a_)
        cv.over('#2a1808', fm * 0.9)
        cv.add('#ffc070', np.clip(fm - shift(fm, 0.0, 0.004), 0, 1) * 0.6)
    # the flyer in the foreground soaring past with arms spread wide
    fx, fy, span, ang = 0.4, 0.6, 0.62, -14
    fm, (hx, hy) = flyer_mask(fx, fy, span, ang)
    wing = sub(fm, poly(tfm([(-0.05, -0.1), (0.05, -0.1), (0.05, 0.25), (-0.05, 0.25)], fx, fy, span, ang)))
    cv.shape(wing, lmix('#c8602a', '#f0a050', vmask(fy + 0.06, fy - 0.08)), bevel=0.012, gloss=0.35, shadow=0.35, outline=0.55)
    rib = Z()
    for (u, v) in ((0.46, -0.06), (0.47, 0.03), (0.4, 0.07), (0.3, 0.1), (0.12, 0.13)):
        for sgn in (-1, 1):
            rib = union(rib, line(tfm([(0.03 * sgn, -0.06), (u * sgn, v)], fx, fy, span, ang), 0.004))
    cv.mul(rib * wing, 0.4)
    cv.add('#ffe0a0', wing * np.clip((noise(rng, 30, 2) - 0.5) * 2, 0, 1) * 0.15)
    arms = union(*[line(tfm([(0.03 * sg, -0.065), (0.26 * sg, -0.09), (0.44 * sg, -0.06)], fx, fy, span, ang), span * 0.03) for sg in (-1, 1)])
    cv.shape(arms, '#e8ecf0', bevel=0.006, gloss=0.4, shadow=0.15, outline=0.5)
    bodym = poly(tfm([(-0.04, -0.09), (0.04, -0.09), (0.045, 0.07), (0.03, 0.25), (-0.03, 0.25), (-0.045, 0.07)], fx, fy, span, ang))
    cv.shape(bodym, vgrad('#f2f4f6', '#a8b0bc', fy - 0.06, fy + 0.15), bevel=0.012, gloss=0.4, shadow=0.3, outline=0.55)
    cv.over('#d06a2a', poly(tfm([(-0.04, -0.02), (0.04, -0.02), (0.042, 0.0), (-0.042, 0.0)], fx, fy, span, ang)) * bodym * 0.9)
    cv.mul(line(tfm([(0.0, 0.1), (0.0, 0.25)], fx, fy, span, ang), 0.003) * bodym, 0.4)
    hm = ell(hx, hy, span * 0.045)
    cv.shape(hm, '#e8ecf0', bevel=0.008, gloss=0.5, shadow=0.2, outline=0.55)
    vis = ellp(hx + 0.004, hy + 0.004, span * 0.03, span * 0.022, ang)
    cv.shape(vis, '#d8a030', bevel=0.004, gloss=0.9, shadow=0, outline=0.4, ow=0.004)
    cv.add('#fff4c0', ellp(hx - 0.002, hy, span * 0.012, span * 0.006, ang - 30) * 0.7)
    rim(cv, union(wing, bodym, hm), '#ffe8b0', -0.3, -1, 0.7, 0.006)
    return fin(cv, vig=0.3)
