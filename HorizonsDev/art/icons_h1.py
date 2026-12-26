"""Horizons icons, batch H1: Prehistoric (HP) and Ancient (HA) wonders and buildings - 38 scenes.

Scene id = building type in lower case without the leading 'building_'.
World Wonders finish with fin(cv, 'gold', 'gold'), ordinary buildings with fin(cv, 'bronze').
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paint import *            # Canvas, masks, gradients, fin, WIDE, XMIN, XMAX, MODE ...
import kit as K
import kit_extra as X
import kit_people as KP
import kit_scenery as KS
import icons_r2_ev as EV

# ====================================================================== helpers
XL, XR = XMIN - 0.06, XMAX + 0.06          # "past the picture edge" on both sides


def _img():
    im = Image.new('L', (W, H), 0)
    return im, ImageDraw.Draw(im)


def _mask(im, soft=0.6):
    a = np.asarray(im, np.float32) / 255.0
    return ndi.gaussian_filter(a, soft * U / 384.0) if soft else a


def polys(pp, soft=0.6):
    """Many polygons in one mask (much faster than a union of poly() calls)."""
    im, d = _img()
    for pts in pp:
        d.polygon([(X0 + x * U, y * U) for x, y in pts], fill=255)
    return _mask(im, soft)


def dots(dd, soft=0.6):
    """Many ellipses in one mask: items are (x, y, r) or (x, y, rx, ry)."""
    im, d = _img()
    for it in dd:
        x, y, rx = it[0], it[1], it[2]
        ry = it[3] if len(it) > 3 else rx
        d.ellipse([X0 + (x - rx) * U, (y - ry) * U, X0 + (x + rx) * U, (y + ry) * U], fill=255)
    return _mask(im, soft)


def segs(ss, w, soft=0.6):
    """Many polylines of one width in one mask."""
    im, d = _img()
    ww = max(1, int(round(w * U)))
    for pts in ss:
        d.line([(X0 + x * U, y * U) for x, y in pts], fill=255, width=ww, joint='curve')
    return _mask(im, soft)


def rp(pts, deg, cx, cy):
    """Rotate points about (cx, cy); positive deg = counter-clockwise on screen (same sense as paint.rot)."""
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * ca + (y - cy) * sa, cy - (x - cx) * sa + (y - cy) * ca) for x, y in pts]


def blob(rng, cx, cy, rx, ry=None, n=12, jit=0.18, soft=1.5):
    """Irregular rounded lump (boulder, hide, cave mouth)."""
    ry = rx if ry is None else ry
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        r = 1 + (rng.random() - 0.5) * 2 * jit
        pts.append((cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)))
    return poly(pts, soft)


def taper(x0, y0, x1, y1, w0, w1, wm=None, tm=0.5, soft=0.6):
    """Tapered stick from (x0, y0) of width w0 to (x1, y1) of width w1; optional width wm at fraction tm."""
    dx, dy = x1 - x0, y1 - y0
    L = max(1e-6, math.hypot(dx, dy))
    nx, ny = -dy / L, dx / L
    st = [(0.0, w0)] + ([(tm, wm)] if wm else []) + [(1.0, w1)]
    a, b = [], []
    for t, w in st:
        px, py = x0 + dx * t, y0 + dy * t
        a.append((px + nx * w / 2, py + ny * w / 2))
        b.append((px - nx * w / 2, py - ny * w / 2))
    return poly(a + b[::-1], soft)


def layers(rng, cols, y0, y1, wob=0.02, scale=3, weights=None, vp=None):
    """Colour image of rock strata (first colour at y0, last at y1) with a gentle wobble.
    weights = relative thickness of each layer; vp = (xv, yv, k, c) fans the strata out from a vanishing
    point instead: the stack then spans yv -/+ (k * |x - xv| + c)."""
    n = noise(rng, scale, 2)
    if vp is not None:
        xv, yv, k, c = vp
        t = 0.5 + 0.5 * (YN + (n - 0.5) * wob * 2 - yv) / (k * np.abs(XN - xv) + c)
    else:
        t = (YN + (n - 0.5) * wob * 2 - y0) / (y1 - y0)
    if weights is not None:
        cum = np.cumsum(np.array(weights, np.float32))
        idx = np.searchsorted(cum / cum[-1], np.clip(t, 0, 0.9999), side='right')
    else:
        idx = (np.clip(t, 0, 0.9999) * len(cols)).astype(int)
    arr = np.array([C(c) for c in cols], np.float32)
    return arr[np.clip(idx, 0, len(cols) - 1)]


def mottle(rng, col, amt=0.25, scale=7, col2=None):
    """Colour image: `col` mottled with noise (towards col2 if given, else lighter/darker)."""
    n = noise(rng, scale, 3)[..., None]
    if col2 is not None:
        t = np.clip((n - 0.35) * 2.2, 0, 1) * amt * 2
        return C(col) * (1 - t) + C(col2) * t
    return np.clip(C(col) * (1 - amt + 2 * amt * n), 0, 1)


def masonry(cv, m, x0, x1, y0, y1, rows=6, bw=0.1, strength=0.3, jit=0.4, w=0.006):
    """Darkened joints of coursed stonework / brickwork inside mask m."""
    ss = []
    rh = (y1 - y0) / rows
    for r in range(rows + 1):
        ss.append([(x0, y0 + r * rh), (x1, y0 + r * rh)])
    for r in range(rows):
        y = y0 + r * rh
        x = x0 + (r % 2) * bw / 2 + cv.rng.random() * bw * jit
        while x < x1:
            ss.append([(x, y), (x, y + rh)])
            x += bw * (1 + (cv.rng.random() - 0.5) * jit)
    cv.mul(segs(ss, w) * m, strength)


def campfire(cv, cx, base, s=0.2, stones=True, logs=True, glow=True):
    """Fire: crossed logs, flame, optional ring stones. Large fires get the layered flame."""
    if stones:
        for k, r in ((-0.50, 0.11), (-0.16, 0.10), (0.20, 0.115), (0.52, 0.10)):
            cv.shape(ell(cx + k * s, base - 0.02 * s, s * r, s * r * 0.75), '#5f5a55', bevel=s * 0.04, shadow=0.15)
    if logs:
        for a, b in (((-0.46, 0.02), (0.30, -0.14)), ((0.46, 0.02), (-0.30, -0.14))):
            cv.shape(line([(cx + a[0] * s, base + a[1] * s), (cx + b[0] * s, base + b[1] * s)], s * 0.13), '#4a2f1c',
                     bevel=s * 0.04, shadow=0.2, outline=0.5)
    if s >= 0.26:
        bigflame(cv, cx, base - s * 0.05, s, glow=glow)
    else:
        K.flame(cv, cx, base - s * 0.05, s, glow=glow)
    if stones:
        for k in (-0.64, -0.36, 0.36, 0.64):
            cv.shape(ell(cx + k * s, base + 0.05 * s, s * 0.13, s * 0.10), '#77706a', bevel=s * 0.05, shadow=0.15)


def reeds(cv, cx, base, h=0.3, n=5, spread=0.1, col='#6f8a3a', head='#5a3a22'):
    """Clump of cattail reeds."""
    for i in range(n):
        x = cx + (i / max(1, n - 1) - 0.5) * spread * 2 + (cv.rng.random() - 0.5) * 0.02
        hh = h * (0.7 + 0.45 * cv.rng.random())
        lean = (cv.rng.random() - 0.5) * 0.10
        tip = (x + lean, base - hh)
        cv.shape(line([(x, base), (x + lean * 0.4, base - hh * 0.5), tip], 0.012), col, bevel=0.004, shadow=0.1, outline=0.4, ow=0.006)
        if i % 2 == 0:
            cv.shape(line([(tip[0] - lean * 0.12, tip[1] + hh * 0.24), (tip[0], tip[1] + hh * 0.05)], 0.028), head,
                     bevel=0.008, shadow=0, outline=0.4, ow=0.006)
        else:
            cv.shape(taper(x, base, x - lean * 1.5 - 0.05, base - hh * 0.72, 0.016, 0.003), lighten(col, 0.12),
                     bevel=0.003, shadow=0, outline=0.35, ow=0.005)


_HORSE = dict(
    body=[(0.30, 0.34), (0.50, 0.30), (0.72, 0.31), (0.82, 0.40), (0.80, 0.56), (0.66, 0.60), (0.44, 0.60), (0.30, 0.56)],
    neck=[(0.36, 0.33), (0.30, 0.56), (0.13, 0.28), (0.21, 0.13)],
    head=[(0.21, 0.11), (0.26, 0.21), (0.09, 0.36), (0.02, 0.31), (0.10, 0.17)],
    ear=[(0.19, 0.13), (0.215, 0.04), (0.245, 0.14)],
    legs=[[(0.31, 0.52), (0.37, 0.52), (0.345, 0.96), (0.31, 0.96)], [(0.40, 0.54), (0.46, 0.54), (0.44, 0.94), (0.41, 0.94)],
          [(0.66, 0.52), (0.74, 0.52), (0.72, 0.74), (0.75, 0.96), (0.71, 0.96), (0.68, 0.74)],
          [(0.74, 0.50), (0.81, 0.50), (0.80, 0.72), (0.83, 0.94), (0.79, 0.94), (0.76, 0.72)]],
    tail=[(0.80, 0.36), (0.90, 0.46), (0.91, 0.72), (0.86, 0.70), (0.84, 0.50)],
)


def horse(cx, base, s=0.3, flip=False, parts=('body', 'neck', 'head', 'ear', 'legs', 'tail')):
    """Mask of a standing horse in side view (faces left; flip=True faces right). s = length nose to tail."""
    f = -1.0 if flip else 1.0
    pp = []
    for k in parts:
        for pts in (_HORSE[k] if k == 'legs' else [_HORSE[k]]):
            pp.append([(cx + f * (x - 0.5) * s, base - (0.96 - y) * s) for x, y in pts])
    return polys(pp, soft=0.9)


def cuneiform(rng, x0, y0, x1, y1, rows=6, size=0.02, deg=0.0, gap=1.25):
    """Mask of rows of little cuneiform wedges inside the box (optionally rotated about its centre)."""
    pp = []
    rh = (y1 - y0) / rows
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for r in range(rows):
        y = y0 + (r + 0.5) * rh
        x = x0 + rng.random() * size
        while x < x1 - size * 0.6:
            k = rng.integers(0, 3)
            s = size * (0.8 + 0.4 * rng.random())
            if k == 0:      # vertical wedge: head on top, tail down
                pts = [(x - s * 0.34, y - s * 0.5), (x + s * 0.34, y - s * 0.5), (x, y + s * 0.5)]
            elif k == 1:    # horizontal wedge: head left, tail right
                pts = [(x - s * 0.5, y - s * 0.34), (x - s * 0.5, y + s * 0.34), (x + s * 0.6, y)]
            else:           # corner wedge (chevron)
                pts = [(x - s * 0.4, y), (x + s * 0.3, y - s * 0.45), (x + s * 0.05, y), (x + s * 0.3, y + s * 0.45)]
            pp.append(rp(pts, deg, cx, cy) if deg else pts)
            x += size * gap * (0.8 + 0.5 * rng.random())
    return polys(pp, soft=0.5)


def box(cv, x0, x1, top, base, d=0.05, col=K.ADOBE, roof=None, side=None, bevel=0.012, dy=None):
    """Flat-roofed block house seen from the front-left and above: roof slab, front wall, shaded right side."""
    roof = lighten(col, 0.22) if roof is None else roof
    side = darken(col, 0.34) if side is None else side
    dy = d * 0.62 if dy is None else dy
    cv.shape(poly([(x1, top), (x1 + d, top - dy), (x1 + d, base - dy), (x1, base)]), side, bevel=0.006, shadow=0.25, outline=0.5)
    cv.shape(rect(x0, top, x1, base), col, bevel=bevel, shadow=0.25)
    cv.shape(poly([(x0, top), (x1, top), (x1 + d, top - dy), (x0 + d, top - dy)]), roof, bevel=0.008, shadow=0, outline=0.5, gloss=0.1)


def ladder(cv, x0, y0, x1, y1, w=0.05, col='#6a4424', rungs=4):
    """Leaning ladder from the foot (x0, y0) to the head (x1, y1)."""
    ss = [[(x0 - w / 2, y0), (x1 - w / 2, y1)], [(x0 + w / 2, y0), (x1 + w / 2, y1)]]
    for i in range(rungs):
        t = (i + 0.7) / (rungs + 0.4)
        ss.append([(x0 - w / 2 + (x1 - x0) * t, y0 + (y1 - y0) * t), (x0 + w / 2 + (x1 - x0) * t, y0 + (y1 - y0) * t)])
    cv.shape(segs(ss, 0.011), col, bevel=0.003, shadow=0.25, outline=0.5, ow=0.006, gloss=0.1)


def ground_band(cv, y0, col, y1=1.02, rough=0.25, edge=1.0):
    """Full-width band of ground from y0 down, lit at the top, with a little noise."""
    g = vgrad(lighten(col, 0.12), darken(col, 0.32), y0, min(1.0, y1))
    g = g * (1 - rough / 2 + rough * noise(cv.rng, 12, 3)[..., None])
    cv.over(np.clip(g, 0, 1), band(y0, y1, edge))


def ridge(cv, pts, col, base=1.05, bevel=0.03, shadow=0.2, outline=0.4, soft=1.2, depth=1.1):
    """Solid landform under a crest polyline (pts run left to right); the body extends down to `base`."""
    m = poly([(pts[0][0], base)] + list(pts) + [(pts[-1][0], base)], soft)
    cv.shape(m, col, bevel=bevel, depth=depth, shadow=shadow, outline=outline, gloss=0.08)
    return m


# ====================================================================== PREHISTORIC WONDERS
def acacia(cv, cx, base, s=0.2, leaf='#55703a'):
    """An umbrella thorn tree (kit_scenery.acacia)."""
    KS.acacia(cv, cx, base, s, leaf)


def footprint(cx, cy, s, side=1, fy=0.62):
    """Bare footprint, toes pointing up the picture. side=+1 right foot, -1 left foot; fy = foreshortening."""
    d = [(cx, cy + 0.30 * s * fy, 0.19 * s, 0.25 * s * fy), (cx - side * 0.02 * s, cy - 0.17 * s * fy, 0.25 * s, 0.30 * s * fy)]
    for ox, oy, r in ((-0.20, -0.60, 0.090), (-0.055, -0.66, 0.064), (0.065, -0.64, 0.056), (0.165, -0.58, 0.050), (0.25, -0.49, 0.045)):
        d.append((cx + side * ox * s, cy + oy * s * fy, r * s, r * s * max(fy, 0.7)))
    arch = poly([(cx - 0.17 * s, cy + 0.3 * s * fy), (cx - 0.22 * s, cy - 0.1 * s * fy), (cx + 0.22 * s, cy - 0.1 * s * fy), (cx + 0.17 * s, cy + 0.3 * s * fy)])
    return union(dots(d, soft=0.8), arch)


def hz_laetoli_footprints():
    cv = Canvas(1101)
    K.sky(cv, 'dawn', horizon=0.47, sun=(0.33, 0.405, 0.05, '#ffe9b0'), clouds=0.3)
    # Sadiman volcano with its ash plume
    K.puff(cv, 0.665, 0.235, 0.085, n=6, col='#d8cdd0', drift=(0.05, -0.028), a=0.85)
    KS.volcano(cv, 0.645, 0.475, 0.212, 0.74, '#7d6c94', seed=4, crater=0.105, hollow=1.30, haze=0.55, hazec='#e6b09c')
    cv.glow(ell(0.645, 0.268, 0.026, 0.006), '#ff8a3c', 0.02, 0.8)
    if WIDE:
        K.hills(cv, 0.455, '#8a7a8a', 0.02)
    # ash plain
    K.land(cv, '#aaa397', 0.47, haze_col='#f7c9a0', haze=0.45, rough=0.22)
    cv.over('#c9b06a', band(0.47, 0.50, 2.0) * 0.55)                       # strip of dry savanna grass at the horizon
    acacia(cv, 0.14, 0.52, 0.17)
    acacia(cv, 0.90, 0.515, 0.12)
    if WIDE:
        acacia(cv, -0.12, 0.55, 0.24); acacia(cv, 1.14, 0.53, 0.16)
    # the trail: two rows of prints receding towards the volcano
    trail = [(0.42, 0.845, 0.26), (0.47, 0.712, 0.20), (0.51, 0.622, 0.15), (0.54, 0.562, 0.11), (0.56, 0.523, 0.08), (0.575, 0.498, 0.055)]
    for i, (xc, y, s) in enumerate(trail):
        side = 1 if i % 2 == 0 else -1
        k = s / 0.26
        m = footprint(xc + side * 0.44 * s, y, s, side, fy=0.62 - 0.12 * (1 - k))
        cv.add('#ffffff', np.clip(blur(m, 0.012 * k + 0.003) - m, 0, 1) * 0.25)   # raised rim of pushed-up ash
        cv.shape(m, '#4c463f', bevel=max(0.006, 0.035 * k), depth=-1.3, shadow=0, outline=0.35, gloss=0, grad=0.3)
    return fin(cv, 'gold', 'gold')


def hz_olduvai_gorge():
    cv = Canvas(1102)
    K.sky(cv, 'noon', horizon=0.40, clouds=0.3)
    COLS = ['#cdb894', '#b0603c', '#c98a5a', '#a2553a', '#dcc8a4', '#b97a50', '#8f5a44', '#6f574c']
    WTS = [1.1, 1.6, 0.7, 1.3, 0.35, 1.2, 1.0, 1.3]
    xv, yv, k, c = 0.51, 0.47, 0.50, 0.035

    def hh(x):
        return k * abs(x - xv) + c

    ground_band(cv, 0.39, '#b89e72', rough=0.15)                           # plateau beyond the gorge
    far = rect(0.34, yv - 0.085, 0.70, yv + 0.07)
    cv.shape(far, layers(cv.rng, COLS, yv - 0.085, yv + 0.07, 0.006, weights=WTS) * 0.8 + 0.16, bevel=0.01, shadow=0, outline=0.3, gloss=0)
    ground_band(cv, yv + 0.035, '#dcc69a', rough=0.2, edge=2.0)             # dry valley floor
    cv.over('#f0e4c4', poly([(0.40, 1.02), (0.45, 0.74), (0.515, 0.60), (0.50, 0.52), (0.55, 0.52), (0.59, 0.62), (0.57, 0.76), (0.62, 1.02)], soft=4.0) * 0.45)
    # the monolith ("the Castle") standing in the valley
    mono = poly([(0.452, 0.625), (0.466, 0.44), (0.488, 0.37), (0.528, 0.345), (0.566, 0.37), (0.588, 0.45), (0.608, 0.625)], soft=1.0)
    cv.shape(mono, layers(cv.rng, COLS[1:7], 0.345, 0.63, 0.008, weights=WTS[1:7]), bevel=0.028, depth=1.3, shadow=0.35, sh_off=(0.03, 0.012))
    # the two gorge walls in one-point perspective, strata fanning out from the vanishing point
    for x_out, x_in, shade in ((XL, 0.385, 0.74), (XR, 0.645, 1.0)):
        xs = np.linspace(x_out, x_in, 10)
        top = [(x, yv - hh(x) * (1 + 0.05 * math.sin(x * 29.0))) for x in xs]
        bot = [(x, yv + hh(x) * (0.96 + 0.04 * math.sin(x * 17.0))) for x in xs[::-1]]
        m = poly(top + bot, soft=1.0)
        img = layers(cv.rng, COLS, 0, 1, 0.03, scale=6, weights=WTS, vp=(xv, yv, k, c)) * (0.88 + 0.24 * noise(cv.rng, 10, 3)[..., None]) * shade
        cv.shape(m, np.clip(img, 0, 1), bevel=0.022, depth=1.0, shadow=0.4, sh_off=(0.012, 0.02), gloss=0.1, grad=0)
        gl = []
        for i in range(14):
            x = x_out + (x_in - x_out) * (i + cv.rng.random()) / 14.0
            gl.append([(x, yv - hh(x) * 0.95), (x + 0.012 * (xv - x), yv + hh(x) * 0.5), (x + 0.03 * (xv - x), yv + hh(x) * 0.95)])
        cv.mul(segs(gl, 0.008, soft=1.2) * m, 0.2)                          # erosion gullies
    # Oldowan chopper in the foreground
    cob = poly([(0.285, 0.835), (0.315, 0.755), (0.405, 0.705), (0.49, 0.72), (0.535, 0.69), (0.578, 0.735), (0.62, 0.715), (0.652, 0.775),
                (0.655, 0.845), (0.60, 0.905), (0.48, 0.925), (0.35, 0.905)], soft=1.6)
    cv.shape(cob, mottle(cv.rng, '#6f6966', 0.2, 9), bevel=0.06, depth=1.5, gloss=0.35, shadow=0.5, sh_off=(0.016, 0.026))
    scars = polys([[(0.49, 0.72), (0.535, 0.69), (0.556, 0.775), (0.50, 0.80), (0.455, 0.76)],
                   [(0.578, 0.735), (0.62, 0.715), (0.652, 0.775), (0.61, 0.83), (0.556, 0.775)],
                   [(0.405, 0.705), (0.455, 0.76), (0.42, 0.80), (0.36, 0.76)]], soft=0.8)
    cv.shape(scars, '#b8aea6', bevel=0.014, depth=-0.9, shadow=0, outline=0.3, ow=0.006, gloss=0.2)
    return fin(cv, 'gold', 'gold')


def hz_lion_man():
    cv = Canvas(1103)
    K.interior(cv, '#0e0906', '#8a4a1f', cx=0.66, cy=0.72)
    # cave wall: dark rock masses framing the figure, floor ledge
    ridge(cv, [(XL, 0.30), (0.02, 0.36), (0.14, 0.62), (0.24, 0.80), (0.30, 1.0)], '#2a1a12', bevel=0.05, soft=2.0)
    ridge(cv, [(0.74, 1.0), (0.80, 0.66), (0.90, 0.40), (0.98, 0.22), (XR, 0.18)], '#3a2416', bevel=0.05, soft=2.0)
    if WIDE:
        ridge(cv, [(XL, 0.10), (-0.14, 0.30), (-0.05, 0.60), (0.02, 1.0)], '#1c110b', bevel=0.05, soft=2.0)
        ridge(cv, [(1.02, 1.0), (1.08, 0.50), (1.18, 0.20), (XR, 0.08)], '#2a1a10', bevel=0.05, soft=2.0)
    ridge(cv, [(XL, 0.875), (0.2, 0.86), (0.5, 0.872), (0.8, 0.858), (XR, 0.87)], '#4a2e1c', bevel=0.02)
    campfire(cv, 0.845, 0.90, 0.20)
    if WIDE:
        campfire(cv, 1.06, 0.93, 0.26)
    cx = 0.47
    q = lambda x, y: (cx + x, y)
    leg = [KP.tube([q(k * 0.046, 0.625), q(k * 0.054, 0.735), q(k * 0.050, 0.80), q(k * 0.046, 0.862)], [0.092, 0.076, 0.062, 0.046]) for k in (-1, 1)]
    foot = [KP.tube([q(k * 0.046, 0.858), q(k * 0.054, 0.884)], [0.046, 0.036]) for k in (-1, 1)]
    arm = [KP.tube([q(k * 0.098, 0.368), q(k * 0.127, 0.480), q(k * 0.122, 0.560), q(k * 0.108, 0.632)], [0.062, 0.050, 0.044, 0.036]) for k in (-1, 1)]
    half = [(0.0, 0.322), (0.052, 0.324), (0.098, 0.346), (0.108, 0.390), (0.094, 0.470), (0.080, 0.540), (0.090, 0.605), (0.092, 0.648), (0.046, 0.672), (0.0, 0.654)]
    torso = KP.curve_m([q(x, y) for x, y in half] + [q(-x, y) for x, y in half[-2:0:-1]], 6)
    neck = KP.tube([q(0, 0.250), q(0, 0.345)], [0.100, 0.122])
    hd = [(0.0, 0.133), (0.030, 0.136), (0.056, 0.156), (0.066, 0.192), (0.064, 0.226), (0.052, 0.258), (0.036, 0.290), (0.0, 0.302)]
    head_ = KP.curve_m([q(x, y) for x, y in hd] + [q(-x, y) for x, y in hd[-2:0:-1]], 6)
    ears = dots([(cx - 0.056, 0.146, 0.024, 0.026), (cx + 0.056, 0.146, 0.024, 0.026)])
    m = union(torso, neck, head_, ears, *leg, *foot, *arm)
    cv.glow(m, '#ffb060', 0.05, 0.25)
    ivory = mottle(cv.rng, '#f2e2ba', 0.5, 6, col2='#c08e56')
    for p_ in leg + foot + [torso] + arm + [neck, ears, head_]:
        cv.shape(p_, ivory, bevel=0.036, depth=1.3, gloss=0.35, shadow=0.35, outline=0.45, ow=0.006)
    cv.shape(dots([(cx, 0.262, 0.036, 0.034)]), ivory, bevel=0.024, depth=1.2, gloss=0.35, shadow=0, outline=0)       # the muzzle
    cv.add('#ff9a3c', np.clip(m - shift(m, -0.014, -0.004), 0, 1) * 0.5)             # firelight on the right-hand edges
    cv.mul(segs([[(cx - 0.050, 0.38), (cx - 0.044, 0.46), (cx - 0.050, 0.57)], [(cx + 0.034, 0.36), (cx + 0.040, 0.47), (cx + 0.030, 0.62)], [(cx - 0.008, 0.42), (cx - 0.012, 0.53)],
                 [(cx - 0.050, 0.70), (cx - 0.056, 0.80)], [(cx + 0.054, 0.68), (cx + 0.050, 0.79)], [(cx + 0.018, 0.15), (cx + 0.026, 0.19)]], 0.005) * m, 0.5)      # cracks along the tusk
    cv.over('#8a5c34', dots([(cx + 0.062, 0.44, 0.016, 0.034), (cx - 0.024, 0.61, 0.020, 0.018), (cx + 0.052, 0.735, 0.012, 0.026)]) * m * 0.45)                 # flakes that are lost
    cv.mul(segs([[(cx - 0.150, 0.415 + k * 0.022), (cx - 0.096, 0.408 + k * 0.022)] for k in range(7)], 0.006) * arm[0], 0.55)    # seven scratches on the upper arm
    brow = segs([[(cx - 0.048, 0.196), (cx - 0.030, 0.186), (cx - 0.014, 0.198)], [(cx + 0.048, 0.196), (cx + 0.030, 0.186), (cx + 0.014, 0.198)]], 0.007)
    cv.mul(brow, 0.45)
    cv.mul(segs([[(cx - 0.012, 0.205), (cx - 0.016, 0.240)], [(cx + 0.012, 0.205), (cx + 0.016, 0.240)]], 0.006), 0.30)                                   # the broad bridge of the nose
    face = union(rot(dots([(cx - 0.032, 0.206, 0.013, 0.007)]), -14, cx - 0.032, 0.206), rot(dots([(cx + 0.032, 0.206, 0.013, 0.007)]), 14, cx + 0.032, 0.206),
                 KP.curve_m([q(-0.021, 0.238), q(0, 0.234), q(0.021, 0.238), q(0.009, 0.255), q(0, 0.260), q(-0.009, 0.255)], 5),
                 segs([[(cx, 0.258), (cx, 0.272)], [(cx - 0.030, 0.274), (cx - 0.014, 0.281), (cx, 0.272), (cx + 0.014, 0.281), (cx + 0.030, 0.274)]], 0.006))
    cv.over('#2e1c10', face * 0.88)
    cv.over('#2e1c10', dots([(cx + k * x, y, 0.0028) for k in (-1, 1) for x, y in ((0.020, 0.262), (0.028, 0.259), (0.026, 0.268))]) * 0.6)                 # roots of the whiskers
    return fin(cv, 'gold', 'gold')


def hz_schoningen_spears():
    cv = Canvas(1104)
    K.sky(cv, 'arctic', horizon=0.60, clouds=0.5)
    K.hills(cv, 0.545, '#56786a', 0.022, seed_scale=4)
    cv.over('#93a860', band(0.578, 0.612, 1.2))                             # far meadow shore
    hs = [(0.70, 0.607, 0.105, False), (0.82, 0.603, 0.09, True), (0.90, 0.608, 0.10, False)]
    if WIDE:
        hs += [(1.06, 0.606, 0.10, False), (1.16, 0.604, 0.085, True), (-0.10, 0.606, 0.09, True)]
    for hx, hy, s, fl in hs:
        cv.shape(horse(hx, hy, s, fl), '#5a4030', bevel=0.004, shadow=0.15, outline=0.3, ow=0.005, gloss=0)
    K.sea(cv, '#5f93b5', 0.612, waves=0.35)
    ridge(cv, [(XL, 0.80), (0.0, 0.79), (0.25, 0.765), (0.5, 0.78), (0.78, 0.76), (1.0, 0.775), (XR, 0.79)], '#7d9048', bevel=0.02)
    reeds(cv, 0.115, 0.84, 0.30, 5, 0.07)
    reeds(cv, 0.90, 0.86, 0.26, 4, 0.05)
    if WIDE:
        reeds(cv, -0.14, 0.86, 0.34, 6, 0.09); reeds(cv, 1.12, 0.85, 0.32, 6, 0.09)
    # the spears: stacked leaning together, lashed where they cross
    px, py = 0.55, 0.41
    wood = ['#c9a06a', '#b98d58', '#d2ab74', '#bf9560']
    for i in (0, 3, 1, 2):
        bx, by = (0.21, 0.41, 0.63, 0.85)[i], (0.905, 0.92, 0.915, 0.90)[i]
        t = (1.52, 1.44, 1.56, 1.48)[i]
        spear(cv, bx, by, bx + (px - bx) * t, by + (py - by) * t, 0.036, wood[i])
    cv.shape(rot(rrect(px - 0.05, py - 0.022, px + 0.05, py + 0.022, 0.012), 6, px, py), '#5c3d24', bevel=0.01, shadow=0.2)
    return fin(cv, 'gold', 'gold')


def stick(x0, y0, x1, y1, st, soft=0.6):
    """Stick with a width profile: st = [(t, width), ...] from t = 0 at (x0, y0) to t = 1 at (x1, y1)."""
    dx, dy = x1 - x0, y1 - y0
    L = max(1e-6, math.hypot(dx, dy))
    nx, ny = -dy / L, dx / L
    a, b = [], []
    for t, w in st:
        px, py = x0 + dx * t, y0 + dy * t
        a.append((px + nx * w / 2, py + ny * w / 2))
        b.append((px - nx * w / 2, py - ny * w / 2))
    return poly(a + b[::-1], soft)


def spear(cv, x0, y0, x1, y1, w=0.034, col='#c49a62', shadow=0.3):
    """Double-pointed wooden throwing spear from the butt (x0, y0) to the whittled tip (x1, y1)."""
    cv.shape(stick(x0, y0, x1, y1, [(0, w * 0.3), (0.06, w * 0.8), (0.78, w), (1.0, 0.004)]), col, bevel=w * 0.4, depth=1.4, shadow=shadow, gloss=0.25)
    xa, ya = x0 + (x1 - x0) * 0.80, y0 + (y1 - y0) * 0.80
    cv.over(lighten(col, 0.45), taper(xa, ya, x1, y1, w * 0.8, 0.002) * 0.75)


def hz_divje_babe_flute():
    cv = Canvas(1105)
    K.sky(cv, 'dusk', horizon=0.60, clouds=0.35)                           # view out of the cave mouth
    K.mountains(cv, 0.58, '#5f6688', n=4, height=0.24)
    ground_band(cv, 0.565, '#3c4a52', rough=0.2)
    mouth = blob(cv.rng, 0.57, 0.34, 0.345, 0.275, n=14, jit=0.13, soft=2.0)
    if WIDE:
        mouth = union(mouth, blob(cv.rng, 0.55, 0.36, 0.56, 0.30, n=18, jit=0.12, soft=2.0))
    cv.shape(1 - mouth, mottle(cv.rng, '#40291c', 0.3, 5), bevel=0.06, depth=1.3, shadow=0.45, outline=0.6, grad=0)
    ridge(cv, [(XL, 0.66), (0.1, 0.64), (0.4, 0.655), (0.75, 0.63), (XR, 0.65)], '#5a3a26', bevel=0.02)       # cave floor
    campfire(cv, 0.80, 0.70, 0.20)
    cv.add('#ff8a2c', np.clip(1 - np.sqrt((XN - 0.80) ** 2 + (YN - 0.64) ** 2) / 0.55, 0, 1) ** 2 * 0.35)
    # the bone flute
    cx, cy, ang = 0.50, 0.745, 14
    body = [(0.10, 0.68), (0.20, 0.686), (0.35, 0.698), (0.50, 0.702), (0.65, 0.698), (0.80, 0.686), (0.90, 0.676),
            (0.918, 0.71), (0.894, 0.742), (0.922, 0.775), (0.902, 0.815),
            (0.80, 0.806), (0.65, 0.794), (0.50, 0.790), (0.35, 0.794), (0.20, 0.804), (0.10, 0.812),
            (0.083, 0.786), (0.106, 0.748), (0.08, 0.712)]
    m = poly(rp(body, ang, cx, cy), soft=1.0)
    cv.shape(m, mottle(cv.rng, '#f1e6cc', 0.45, 7, col2='#c9a878'), bevel=0.05, depth=1.6, gloss=0.4, shadow=0.55, sh_off=(0.014, 0.03))
    holes = rp([(0.36, 0.742), (0.50, 0.744), (0.64, 0.742)], ang, cx, cy)
    cv.shape(dots([(x, y, 0.03, 0.027) for x, y in holes]), '#241610', bevel=0.012, depth=-1.2, shadow=0, outline=0.5, gloss=0)
    ends = rp([(0.105, 0.746), (0.895, 0.742)], ang, cx, cy)
    cv.over('#241610', dots([(x, y, 0.022, 0.03) for x, y in ends], soft=1.2) * m * 0.8)
    return fin(cv, 'gold', 'gold')


def hz_sibudu_cave():
    cv = Canvas(1106)
    K.sky(cv, 'day', horizon=0.5, clouds=0.4)
    crowns = [(x, 0.15 + 0.03 * math.sin(x * 37.0), 0.07 + 0.02 * math.sin(x * 23.0)) for x in np.linspace(XMIN, XMAX, int(11 * (XMAX - XMIN)))]
    cv.shape(dots(crowns, soft=1.2), '#4a7f3a', bevel=0.035, depth=1.2, shadow=0.1)       # bush on the clifftop
    cliff = poly([(XL, 0.21), (0.0, 0.19), (0.3, 0.165), (0.6, 0.185), (0.9, 0.16), (XR, 0.18), (XR, 0.70), (XL, 0.70)], soft=1.0)
    sand = layers(cv.rng, ['#dcae70', '#c98f55', '#e0b57a', '#bb8049', '#d3a062', '#b6763f'], 0.16, 0.70, 0.02, weights=[1, 0.6, 1.2, 0.5, 1, 0.8])
    cv.shape(cliff, sand * (0.9 + 0.2 * noise(cv.rng, 9, 3)[..., None]), bevel=0.03, depth=1.1, shadow=0.2, grad=0.1)
    # the rock shelter: a wide overhang
    rec = poly([(0.09, 0.615), (0.12, 0.43), (0.29, 0.335), (0.55, 0.305), (0.79, 0.34), (0.91, 0.44), (0.935, 0.615)], soft=1.6)
    cv.shape(rec, vgrad('#1c110b', '#5a3a26', 0.30, 0.62), bevel=0.04, depth=-1.3, shadow=0, outline=0.6, gloss=0, grad=0)
    cv.shape(poly([(0.10, 0.63), (0.16, 0.565), (0.45, 0.55), (0.80, 0.56), (0.925, 0.63)], soft=1.2), '#a8804f', bevel=0.012, shadow=0, outline=0.35, gloss=0.05)
    campfire(cv, 0.60, 0.585, 0.10, stones=False)
    if WIDE:
        for x0 in (-0.2, 1.08):
            cv.shape(poly([(x0, 0.60), (x0 + 0.03, 0.46), (x0 + 0.10, 0.42), (x0 + 0.16, 0.50), (x0 + 0.15, 0.60)], soft=1.5), '#2a1a12',
                     bevel=0.02, depth=-1.2, shadow=0, outline=0.5, gloss=0)
    # river below the shelter and the near bank
    cv.over(vgrad('#5fb0b8', '#2f6f8a', 0.66, 0.82), band(0.665, 1.02, 1.0))
    cv.add('#ffffff', segs([[(x, 0.70 + 0.03 * ((i * 7) % 3)), (x + 0.10, 0.70 + 0.03 * ((i * 7) % 3))] for i, x in enumerate(np.linspace(XMIN, XMAX, 14))], 0.006, soft=1.5) * 0.35)
    ridge(cv, [(XL, 0.805), (0.0, 0.80), (0.3, 0.785), (0.7, 0.80), (1.0, 0.79), (XR, 0.80)], '#6c8f48', bevel=0.02)
    if WIDE:
        K.tree(cv, -0.13, 0.84, 0.34); K.tree(cv, 1.15, 0.85, 0.38)
    # bow and stone-tipped arrow in the foreground
    bow = arc(0.5, 0.50, 0.40, 0.44, 32, 148, 0.032)
    e0 = (0.5 + 0.40 * math.cos(math.radians(32)), 0.50 + 0.44 * math.sin(math.radians(32)))
    e1 = (0.5 + 0.40 * math.cos(math.radians(148)), 0.50 + 0.44 * math.sin(math.radians(148)))
    cv.shape(line([e0, e1], 0.008), '#f0e6d0', bevel=0.003, shadow=0.2, outline=0.4, ow=0.005)
    cv.shape(bow, '#7a4a24', bevel=0.012, depth=1.3, shadow=0.35, gloss=0.3)
    ax0, ay0, ax1, ay1 = 0.17, 0.915, 0.80, 0.70
    cv.shape(line([(ax0, ay0), (ax1, ay1)], 0.018), '#e3c48c', bevel=0.007, shadow=0.3, gloss=0.2)
    ux, uy = (ax1 - ax0) / math.hypot(ax1 - ax0, ay1 - ay0), (ay1 - ay0) / math.hypot(ax1 - ax0, ay1 - ay0)
    nx, ny = -uy, ux
    head = [(ax1 + ux * 0.10, ay1 + uy * 0.10), (ax1 + nx * 0.038, ay1 + ny * 0.038), (ax1 - ux * 0.015, ay1 - uy * 0.015), (ax1 - nx * 0.038, ay1 - ny * 0.038)]
    cv.shape(poly(head), '#5d6068', bevel=0.014, depth=1.4, gloss=0.5, shadow=0.3)
    fl = [[(ax0 + ux * 0.02 + nx * s * 0.006, ay0 + uy * 0.02 + ny * s * 0.006), (ax0 - ux * 0.02 + nx * s * 0.04, ay0 - uy * 0.02 + ny * s * 0.04),
           (ax0 + ux * 0.07 + nx * s * 0.04, ay0 + uy * 0.07 + ny * s * 0.04), (ax0 + ux * 0.11 + nx * s * 0.006, ay0 + uy * 0.11 + ny * s * 0.006)] for s in (-1, 1)]
    cv.shape(polys(fl), '#b0452c', bevel=0.006, shadow=0.2, outline=0.45, ow=0.006)
    return fin(cv, 'gold', 'gold')


def hz_sahul_crossing():
    cv = Canvas(1107)
    K.sky(cv, 'dusk', horizon=0.70, sun=(0.135, 0.60, 0.06, '#ffe2a0'), clouds=0.5)
    ridge(cv, [(0.46, 0.705), (0.56, 0.682), (0.70, 0.672), (0.86, 0.676), (1.0, 0.668), (XR, 0.672)], '#31583f', base=0.72, bevel=0.008, shadow=0, outline=0.3)
    K.sea(cv, '#3a66a0', 0.70, waves=0.55)
    cv.add('#ffc98a', np.clip(1 - np.abs(XN - 0.135) / 0.10, 0, 1) * band(0.70, 1.0, 1.0) * (noise(cv.rng, 40, 2) > 0.52) * 0.35)
    # bamboo raft
    for i in range(6):
        y = 0.782 + i * 0.021
        x0, x1 = 0.155 - 0.012 * i + 0.02 * (i % 2), 0.845 + 0.012 * i - 0.015 * ((i + 1) % 2)
        cv.shape(line([(x0, y), (x1, y)], 0.026), ('#dcc67e', '#c9b068')[i % 2], bevel=0.009, depth=1.3, shadow=0.25 if i == 5 else 0.08, gloss=0.25)
        cv.mul(segs([[(x0 + (x1 - x0) * t, y - 0.012), (x0 + (x1 - x0) * t, y + 0.012)] for t in (0.17 + 0.03 * (i % 3), 0.42, 0.63 + 0.03 * (i % 2), 0.86)], 0.005), 0.4)
    for x in (0.25, 0.50, 0.75):
        cv.shape(line([(x + 0.012, 0.772), (x - 0.012, 0.898)], 0.02), '#8a6a3a', bevel=0.007, shadow=0.15)
    cv.mul(blur(band(0.90, 0.93, 1.0) * rect(0.12, 0.88, 0.90, 0.95, 4.0), 0.01), 0.3)
    # mast, stays and woven mat sail
    mx = 0.485
    cv.shape(segs([[(mx, 0.185), (0.17, 0.785)], [(mx, 0.185), (0.84, 0.785)]], 0.006), '#3a2a20', bevel=0, shadow=0, outline=0, gloss=0)
    cv.shape(line([(mx, 0.80), (mx, 0.165)], 0.02), '#6f4e2c', bevel=0.007, shadow=0.2)
    sail = poly([(0.305, 0.245), (0.50, 0.225), (0.685, 0.215), (0.70, 0.40), (0.705, 0.60), (0.50, 0.618), (0.32, 0.628), (0.30, 0.43)], soft=1.0)
    cv.shape(sail, '#d6b673', bevel=0.05, depth=0.9, shadow=0.35, gloss=0.1)
    weave = [[(0.29, y), (0.72, y - 0.012)] for y in np.arange(0.27, 0.62, 0.042)] + [[(x, 0.21), (x + 0.012, 0.63)] for x in np.arange(0.36, 0.69, 0.065)]
    cv.mul(segs(weave, 0.006) * sail, 0.3)
    cv.shape(segs([[(0.285, 0.248), (0.705, 0.212)], [(0.30, 0.63), (0.725, 0.598)]], 0.016), '#5c3d24', bevel=0.005, shadow=0.2, outline=0.5, ow=0.006)
    # the voyagers
    crew = union(X.figure(0.80, 0.792, 0.23, arm='out', robe=False), line([(0.905, 0.60), (0.865, 0.90)], 0.012),
                 ell(0.215, 0.672, 0.024), poly([(0.185, 0.70), (0.245, 0.70), (0.265, 0.785), (0.165, 0.785)], soft=1.0))
    cv.shape(crew, '#33241d', bevel=0.006, shadow=0.2, outline=0.4, gloss=0)
    return fin(cv, 'gold', 'gold')


def hz_wonderwerk_hearth():
    cv = Canvas(1108)
    cv.fill(vgrad('#070b24', '#2a3a70', 0.10, 0.50))                       # night sky at the far cave mouth
    cx, cy = 0.55, 0.30
    K.stars(cv, 260, region=lambda x, y: (x - cx) ** 2 + (y - cy) ** 2 < 0.19 ** 2)
    for i, (rx, ry, col) in enumerate([(0.15, 0.16, '#1c110a'), (0.255, 0.25, '#3c2112'), (0.375, 0.35, '#633416'), (0.53, 0.47, '#874a1e')]):
        hole = blob(cv.rng, cx - i * 0.015, cy + i * 0.035, rx, ry, n=15, jit=0.13, soft=2.0)
        cv.shape(1 - hole, mottle(cv.rng, col, 0.25, 6), bevel=0.04, depth=1.25, shadow=0.55, outline=0.55, grad=0)
    ridge(cv, [(XL, 0.83), (0.0, 0.82), (0.3, 0.80), (0.7, 0.805), (1.0, 0.82), (XR, 0.83)], '#7a4520', bevel=0.02)
    d = np.sqrt((XN - 0.5) ** 2 + ((YN - 0.74) * 1.2) ** 2)
    cv.add('#ff8a2c', np.clip(1 - d / 0.62, 0, 1) ** 2 * 0.55)
    campfire(cv, 0.50, 0.875, 0.40)
    cv.add('#ffd27a', dots([(0.50 + 0.11 * math.sin(i * 2.3), 0.44 - 0.035 * i + 0.02 * math.cos(i * 1.7), 0.006) for i in range(6)], soft=1.2) * 0.9)
    if WIDE:
        for x, h in ((-0.16, 0.30), (-0.05, 0.18), (1.08, 0.22), (1.18, 0.34)):
            cv.shape(poly([(x - 0.035, -0.02), (x + 0.035, -0.02), (x + 0.008, h), (x - 0.008, h)], soft=1.2), '#5a3016', bevel=0.02, shadow=0.4)
    return fin(cv, 'gold', 'gold')


def tongue(cx, base, w, h, lean=0.0, wig=0.0, n=14):
    """Outline points of one flame tongue: broad low down, tapering to a tip."""
    a, b = [], []
    for i in range(n + 1):
        t = i / n
        hw = w / 2 * (1 - t) ** 0.8 * (1 + 0.55 * math.sin(math.pi * t))
        xc = cx + lean * h * t ** 1.4 + wig * w * math.sin(t * 6.0)
        a.append((xc - hw, base - h * t))
        b.append((xc + hw, base - h * t))
    return a + b[::-1]


def bigflame(cv, cx, base, s, glow=True):
    """Layered fire for scenes where the fire is a main subject (s = flame height)."""
    def lay(k):
        return polys([tongue(cx, base, s * 0.50 * k, s * k, 0.04, 0.05),
                      tongue(cx - s * 0.20, base, s * 0.34 * k, s * 0.66 * k, -0.22, 0.04),
                      tongue(cx + s * 0.21, base, s * 0.32 * k, s * 0.58 * k, 0.26, -0.04)], soft=1.6)
    if glow:
        cv.glow(ell(cx, base - s * 0.4, s * 0.4), '#ff8a2c', s * 0.5, 0.8)
    cv.shape(lay(1.0), '#e2481a', bevel=s * 0.06, gloss=0.1, shadow=0, outline=0.3)
    cv.shape(lay(0.72), '#ff961e', bevel=s * 0.05, gloss=0.1, shadow=0, outline=0)
    cv.shape(lay(0.46), '#ffd84a', bevel=s * 0.03, gloss=0.2, shadow=0, outline=0)
    cv.flat(ell(cx, base - s * 0.10, s * 0.07, s * 0.12, soft=2.5), '#fff8d8', 0.9)


def hz_dolni_vestonice():
    cv = Canvas(1109)
    cv.fill(vgrad('#26346a', '#b4c4de', 0.0, 0.56))                        # cold ice-age twilight
    cv.over('#dfe8f5', np.clip((noise(cv.rng, 5, 3) - 0.55) * 2.4, 0, 1) * 0.3 * np.clip(1.1 - YN / 0.56, 0, 1))
    K.hills(cv, 0.50, '#aebcd6', 0.05)
    K.hills(cv, 0.565, '#d3deee', 0.02)
    ground_band(cv, 0.59, '#e4ecf6', rough=0.08)
    # mammoth-hide tents of the camp
    K.tent(cv, 0.155, 0.655, 0.26, col='#a98c6c')
    if WIDE:
        K.tent(cv, -0.10, 0.69, 0.32, col='#b3946f'); K.tent(cv, 1.12, 0.70, 0.34, col='#9d8062'); K.tent(cv, 0.98, 0.645, 0.17, col='#a98c6c')
    # horseshoe kiln of clay, open towards us and glowing
    kx, kb = 0.39, 0.885
    cv.add('#ff8a2c', np.clip(1 - np.sqrt((XN - kx) ** 2 + ((YN - kb + 0.08) * 1.3) ** 2) / 0.55, 0, 1) ** 2 * 0.5)
    dome = union(ell(kx, kb - 0.03, 0.30, 0.335) * band(-1, kb - 0.03), rect(kx - 0.30, kb - 0.035, kx + 0.30, kb))
    cv.shape(dome, mottle(cv.rng, '#9c6438', 0.25, 8), bevel=0.07, depth=1.4, gloss=0.15, shadow=0.4)
    opening = union(ell(kx, kb - 0.13, 0.155, 0.17), rect(kx - 0.155, kb - 0.13, kx + 0.155, kb))
    cv.shape(sub(union(ell(kx, kb - 0.13, 0.195, 0.21), rect(kx - 0.195, kb - 0.13, kx + 0.195, kb)), opening), '#bb8250', bevel=0.016, shadow=0, outline=0.4)
    cv.shape(opening, rgrad(kx, kb - 0.05, 0.24, '#fff3a8', '#d83a12'), bevel=0.03, depth=-1.2, shadow=0, outline=0.6, gloss=0, grad=0)
    K.flame(cv, kx, kb, 0.22)
    cv.over('#eef4fb', dots([(kx - 0.31, kb + 0.01, 0.09, 0.03), (kx + 0.31, kb + 0.012, 0.08, 0.028), (0.80, 0.915, 0.13, 0.03)], soft=2.5) * 0.95)   # snow drifts
    # the fired clay Venus beside the kiln
    vx, vb, q = 0.785, 0.905, 1.16
    body = union(ell(vx, vb - 0.335 * q, 0.034 * q, 0.045 * q),
                 poly([(vx - 0.022 * q, vb - 0.305 * q), (vx + 0.022 * q, vb - 0.305 * q), (vx + 0.07 * q, vb - 0.255 * q), (vx + 0.062 * q, vb - 0.165 * q),
                       (vx - 0.062 * q, vb - 0.165 * q), (vx - 0.07 * q, vb - 0.255 * q)], soft=1.2),
                 ell(vx, vb - 0.125 * q, 0.09 * q, 0.062 * q),
                 poly([(vx - 0.085 * q, vb - 0.115 * q), (vx + 0.085 * q, vb - 0.115 * q), (vx + 0.03 * q, vb), (vx - 0.03 * q, vb)], soft=1.0))
    cv.shape(body, '#4d3a2e', bevel=0.03, depth=1.4, gloss=0.3, shadow=0.4)
    cv.shape(dots([(vx - 0.032 * q, vb - 0.205 * q, 0.033 * q, 0.046 * q), (vx + 0.032 * q, vb - 0.205 * q, 0.033 * q, 0.046 * q)]), '#5a4536',
             bevel=0.022, depth=1.4, gloss=0.3, shadow=0.25, outline=0.45, ow=0.008)
    cv.mul(segs([[(vx, vb - 0.085 * q), (vx, vb - 0.005)], [(vx - 0.08 * q, vb - 0.125 * q), (vx + 0.08 * q, vb - 0.125 * q)],
                 [(vx - 0.022 * q, vb - 0.345 * q), (vx - 0.006 * q, vb - 0.332 * q)], [(vx + 0.022 * q, vb - 0.345 * q), (vx + 0.006 * q, vb - 0.332 * q)]], 0.007) * body, 0.55)
    cv.add('#ff9a3c', np.clip(body - shift(body, 0.012, -0.003), 0, 1) * 0.55)       # kiln light on the side facing the fire
    cv.add('#ffffff', dots([(randx(cv.rng), cv.rng.random() * 0.8, 0.005) for _ in range(int(26 * (XMAX - XMIN)))], soft=1.0) * 0.7)   # snowflakes
    return fin(cv, 'gold', 'gold')


def hz_nabta_playa():
    cv = Canvas(1110)
    K.sky(cv, 'night', horizon=0.57, clouds=0.12)
    cv.add('#d0703a', np.clip(1 - np.abs(YN - 0.57) / 0.16, 0, 1) ** 1.5 * 0.5)       # first light before dawn
    K.stars(cv, 110, region=lambda x, y: y < 0.53)
    mw = np.clip(1 - np.abs((YN - 0.28) + (XN - 0.5) * 0.45) / 0.10, 0, 1) * np.clip((noise(cv.rng, 7, 3) - 0.3) * 2, 0, 1)
    cv.add('#8f9fd0', mw * band(-1, 0.52, 8.0) * 0.4)                                 # the Milky Way
    sx, sy = 0.60, 0.445                                                             # Sirius rising
    cv.glow(ell(sx, sy, 0.014), '#cfe0ff', 0.06, 1.0)
    cv.add('#ffffff', union(taper(sx - 0.10, sy, sx + 0.10, sy, 0.001, 0.001, wm=0.012), taper(sx, sy - 0.13, sx, sy + 0.13, 0.001, 0.001, wm=0.012)) * 0.9)
    cv.add('#ffffff', ell(sx, sy, 0.017, soft=1.0))
    K.hills(cv, 0.57, '#5c4c3e', 0.012, seed_scale=4)
    K.land(cv, '#8f775a', 0.585, haze_col='#d0703a', haze=0.25, rough=0.2)
    # the calendar circle: a ring of small upright slabs around two taller pairs
    cx, cy, rx, ry = 0.5, 0.765, 0.37, 0.125
    cv.add('#e8d2a8', np.clip(ell(cx, cy, rx * 0.93, ry * 0.9, soft=6.0), 0, 1) * 0.10)
    st = []
    n = 18
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        st.append((cy + ry * math.sin(a), cx + rx * math.cos(a), 0.062, 0.036))
    st += [(cy - 0.022, cx - 0.075, 0.13, 0.046), (cy - 0.016, cx - 0.012, 0.115, 0.044), (cy + 0.026, cx + 0.045, 0.125, 0.046), (cy + 0.032, cx + 0.108, 0.105, 0.044)]
    if WIDE:
        st += [(0.80, -0.14, 0.09, 0.05), (0.86, 1.15, 0.10, 0.055), (0.74, 1.08, 0.06, 0.04)]
    for y, x, h, w in sorted(st):
        k = 0.70 + 0.6 * (y - (cy - ry)) / (2 * ry)                                   # nearer stones are bigger
        h, w = h * k * (0.9 + 0.2 * cv.rng.random()), w * k
        m = poly([(x - w / 2, y), (x - w * 0.44, y - h * 0.78), (x - w * 0.12, y - h), (x + w * 0.30, y - h * 0.93), (x + w / 2, y - h * 0.5), (x + w * 0.46, y)], soft=0.9)
        cv.mul(blur(poly([(x - w / 2, y), (x + w / 2, y), (x + w / 2 - h * 0.9, y + h * 0.42), (x - w / 2 - h * 0.9, y + h * 0.42)], soft=2.0), 0.006), 0.3)   # starlight shadow
        cv.shape(m, '#a39a94', bevel=w * 0.38, depth=1.4, gloss=0.2, shadow=0.2, outline=0.6)
    return fin(cv, 'gold', 'gold')


def hz_catalhoyuk():
    cv = Canvas(1111)
    K.sky(cv, 'noon', horizon=0.36, clouds=0.3)
    # Hasan Dag, the twin-peaked volcano of the wall painting
    KS.volcano(cv, 0.625, 0.37, 0.150, 0.50, '#8c8eb0', snow=0.258, seed=6, crater=0.05, haze=0.5, hazec='#dcd6c4')
    KS.volcano(cv, 0.765, 0.37, 0.200, 0.62, '#8486a8', snow=0.245, seed=9, crater=0.05, haze=0.5, hazec='#dcd6c4')
    ground_band(cv, 0.355, '#b9a06c', rough=0.2)
    T = ['#cf9c66', '#c28d58', '#d7a873', '#b98452', '#c9965f', '#dab07c']
    rows = [(0.585, 0.045, 0.05, [(-0.02, 0.17, 0.455), (0.17, 0.36, 0.415), (0.36, 0.55, 0.46), (0.55, 0.76, 0.405), (0.76, 0.98, 0.445)],
             [(-0.36, -0.19, 0.44), (-0.19, -0.02, 0.41), (0.98, 1.17, 0.425), (1.17, 1.36, 0.45)]),
            (0.75, 0.05, 0.055, [(-0.05, 0.22, 0.595), (0.22, 0.47, 0.555), (0.47, 0.70, 0.61), (0.70, 1.0, 0.565)],
             [(-0.36, -0.05, 0.57), (1.0, 1.36, 0.59)]),
            (0.97, 0.055, 0.06, [(-0.04, 0.34, 0.765), (0.34, 0.66, 0.725), (0.66, 1.02, 0.78)],
             [(-0.38, -0.04, 0.735), (1.02, 1.38, 0.75)])]
    ci = 0
    for base, d, dy, mid, wide in rows:
        for x0, x1, top in sorted(mid + (wide if WIDE else [])):
            box(cv, x0, x1, top, base, d, T[ci % len(T)], dy=dy)
            ci += 1
        if base < 0.6:
            ladder(cv, 0.455, 0.585, 0.475, 0.42, 0.045)
        elif base < 0.8:
            ladder(cv, 0.135, 0.76, 0.155, 0.575, 0.05)
            ladder(cv, 0.855, 0.775, 0.835, 0.545, 0.05)
    hat = [[(x, y), (x + 0.07, y), (x + 0.085, y - 0.022), (x + 0.015, y - 0.022)] for x, y in ((0.26, 0.535), (0.60, 0.395), (0.73, 0.75), (0.20, 0.74), (0.87, 0.435))]
    cv.over('#2a1a12', polys(hat) * 0.85)                                             # roof hatches
    if WIDE:                                                                          # life on the roofs: the doors are up here
        for (x, b, s, d_, a_, a2, c, rb) in ((0.905, 0.413, 0.088, -1, 70, 10, '#b0583a', 0.12), (0.985, 0.411, 0.084, 1, 25, 40, '#d8c090', 0.30), (0.13, 0.565, 0.115, 1, 120, 20, '#7a4a34', 0.14),
                                             (-0.10, 0.553, 0.080, 1, 40, 60, '#c89a4a', 0.32), (1.085, 0.575, 0.120, -1, 30, 70, '#8a5a3a', 0.12), (0.655, 0.715, 0.140, 1, 60, 30, '#c0704a', 0.14)):
            EV.person(cv, x, b, s, c, skin='#a86c46', d=d_, arm=a_, arm2=a2, robe=rb, legs='#a86c46', hatc='#241812')
        for (x, y) in ((0.27, 0.548), (0.80, 0.765), (-0.16, 0.415)):                 # smoke from the hearths, out of the roof hatches
            K.puff(cv, x, y - 0.035, 0.030, n=5, col='#ddd6cc', drift=(0.012, -0.030), a=0.55)
    # bull horns set on a red-plastered wall panel
    cv.shape(rect(0.40, 0.775, 0.60, 0.94), '#b4573a', bevel=0.01, shadow=0, outline=0.45, gloss=0.05)
    horns = union(arc(0.50, 0.835, 0.075, 0.06, 5, 175, 0.024), dots([(0.426, 0.83, 0.012, 0.02), (0.574, 0.83, 0.012, 0.02)]))
    cv.shape(horns, '#f6eed6', bevel=0.01, depth=1.3, gloss=0.4, shadow=0.3, outline=0.6)
    cv.shape(poly([(0.468, 0.875), (0.532, 0.875), (0.52, 0.93), (0.48, 0.93)], soft=1.0), '#e7d6b4', bevel=0.012, shadow=0.2)
    return fin(cv, 'gold', 'gold')


def hz_trail_cairn():
    cv = Canvas(1112)
    K.sky(cv, 'day', horizon=0.60, clouds=0.5)
    K.hills(cv, 0.54, '#7c9cae', 0.05)
    K.hills(cv, 0.61, '#8fae5c', 0.03, seed_scale=4)
    ground_band(cv, 0.655, '#86a84e', rough=0.22)
    path = poly([(0.50, 1.03), (0.62, 0.88), (0.72, 0.79), (0.735, 0.725), (0.70, 0.685), (0.715, 0.655), (0.75, 0.655), (0.78, 0.69),
                 (0.82, 0.73), (0.84, 0.80), (0.82, 0.90), (0.86, 1.03)], soft=2.5)
    cv.over('#dcc592', path * 0.92)
    cv.shape(union(ell(0.735, 0.648, 0.022, 0.012), ell(0.735, 0.632, 0.015, 0.01), ell(0.735, 0.62, 0.009, 0.007)), '#8c8a88', bevel=0.006, shadow=0.2)   # the next marker, far off
    if WIDE:
        K.tree(cv, -0.12, 0.70, 0.26); K.tree(cv, 1.16, 0.72, 0.3)
    cx, y = 0.37, 0.90
    cols = ['#9c968c', '#868c94', '#aaa090', '#7d848c', '#b4ab9a', '#8f8a84']
    for i, (rx, ry) in enumerate([(0.185, 0.078), (0.15, 0.066), (0.118, 0.058), (0.088, 0.048), (0.06, 0.04), (0.036, 0.03)]):
        x = cx + (0.018, -0.022, 0.014, -0.012, 0.01, 0.0)[i]
        cyy = y - ry
        m = rot(blob(cv.rng, x, cyy, rx, ry, n=11, jit=0.07, soft=1.6), (4, -6, 5, -3, 6, 0)[i], x, cyy)
        cv.shape(m, mottle(cv.rng, cols[i], 0.14, 10), bevel=min(rx, ry) * 0.75, depth=1.5, gloss=0.25, shadow=0.45, sh_off=(0.012, 0.022))
        y = cyy - ry * 0.80
    tufts = []
    for x in (0.13, 0.19, 0.57, 0.62, 0.26, 0.50):
        for k in (-1, 0, 1):
            tufts.append([(x + k * 0.012, 0.905), (x + k * 0.028, 0.855 - 0.012 * (k == 0))])
    cv.shape(segs(tufts, 0.01), '#5f8a3a', bevel=0.003, shadow=0.1, outline=0.4, ow=0.005)
    return fin(cv, 'bronze')


def hz_hide_scraping_rack():
    cv = Canvas(1113)
    K.sky(cv, 'day', ground='#97905a', horizon=0.72, clouds=0.4)
    K.hills(cv, 0.675, '#6c8c5c', 0.035)
    ground_band(cv, 0.725, '#9a925c', rough=0.2)
    K.tent(cv, 0.875, 0.775, 0.22)
    if WIDE:
        K.tent(cv, 1.13, 0.80, 0.30); K.tree(cv, -0.12, 0.80, 0.42); K.tent(cv, -0.02, 0.77, 0.16)
    # frame of four lashed poles
    P = '#7a5230'
    cv.shape(segs([[(0.135, 0.895), (0.155, 0.085)], [(0.745, 0.895), (0.725, 0.085)]], 0.036), P, bevel=0.012, depth=1.3, shadow=0.3)
    cv.shape(segs([[(0.085, 0.165), (0.795, 0.165)], [(0.085, 0.805), (0.795, 0.805)]], 0.032), lighten(P, 0.08), bevel=0.011, depth=1.3, shadow=0.3)
    cv.shape(dots([(0.152, 0.165, 0.03), (0.728, 0.165, 0.03), (0.138, 0.805, 0.03), (0.742, 0.805, 0.03)]), '#d8c49a', bevel=0.012, shadow=0.15)   # lashings
    hide = [(0.235, 0.235), (0.315, 0.285), (0.385, 0.27), (0.44, 0.235), (0.50, 0.275), (0.565, 0.27), (0.645, 0.235), (0.60, 0.33), (0.585, 0.42),
            (0.605, 0.50), (0.585, 0.60), (0.60, 0.675), (0.645, 0.745), (0.555, 0.705), (0.485, 0.72), (0.44, 0.76), (0.395, 0.72), (0.325, 0.705),
            (0.235, 0.745), (0.28, 0.675), (0.295, 0.60), (0.275, 0.50), (0.295, 0.42), (0.28, 0.33)]
    ties = [((0.235, 0.235), (0.158, 0.17)), ((0.645, 0.235), (0.722, 0.17)), ((0.235, 0.745), (0.142, 0.80)), ((0.645, 0.745), (0.738, 0.80)),
            ((0.44, 0.235), (0.44, 0.17)), ((0.44, 0.76), (0.44, 0.80)), ((0.275, 0.50), (0.147, 0.50)), ((0.605, 0.50), (0.735, 0.50)),
            ((0.28, 0.33), (0.152, 0.31)), ((0.60, 0.33), (0.728, 0.31)), ((0.28, 0.675), (0.143, 0.69)), ((0.60, 0.675), (0.737, 0.69))]
    cv.shape(segs([list(t) for t in ties], 0.008), '#e6d6b0', bevel=0.003, shadow=0.2, outline=0.45, ow=0.005)
    hm = poly(hide, soft=1.4)
    cv.shape(hm, rgrad(0.44, 0.49, 0.30, '#ecd2a2', '#b4824e'), bevel=0.02, depth=0.9, gloss=0.1, shadow=0.35, outline=0.7, grad=0)
    cv.add('#fff4dc', segs([[(0.34, 0.40), (0.42, 0.36)], [(0.36, 0.47), (0.50, 0.40)], [(0.38, 0.55), (0.54, 0.47)], [(0.42, 0.62), (0.55, 0.555)]], 0.016, soft=2.0) * hm * 0.4)
    # stone scraper lying ready
    sc = poly([(0.80, 0.885), (0.815, 0.835), (0.865, 0.805), (0.925, 0.825), (0.945, 0.875), (0.90, 0.91), (0.84, 0.915)], soft=1.2)
    cv.shape(sc, '#7f8086', bevel=0.03, depth=1.5, gloss=0.4, shadow=0.4)
    cv.shape(poly([(0.80, 0.885), (0.815, 0.835), (0.865, 0.805), (0.865, 0.845), (0.835, 0.885)], soft=0.8), '#b2b4ba', bevel=0.008, depth=-0.8, shadow=0, outline=0.3, ow=0.006)
    return fin(cv, 'bronze')


def hz_chopping_ground():
    cv = Canvas(1114)
    K.sky(cv, 'jungle', ground='#607c3e', horizon=0.56, clouds=0.3)
    xs = [(0.06, 0.50, 'round'), (0.29, 0.44, 'pine'), (0.50, 0.52, 'round'), (0.72, 0.42, 'pine'), (0.93, 0.50, 'round')]
    if WIDE:
        xs += [(-0.17, 0.48, 'pine'), (1.16, 0.46, 'pine'), (-0.05, 0.40, 'pine')]
    for x, s, kind in xs:
        K.tree(cv, x, 0.635, s, kind, leaf='#356e36' if kind == 'pine' else '#3f7f3a')
    ground_band(cv, 0.63, '#66803f', rough=0.25)
    # felled trunk lying behind the stump
    cv.shape(rrect(0.50, 0.615, 1.10, 0.735, 0.02), mottle(cv.rng, '#6e4c30', 0.2, 12), bevel=0.05, depth=1.4, shadow=0.4)
    cv.mul(segs([[(0.56 + 0.07 * i, 0.625 + 0.02 * (i % 2)), (0.60 + 0.07 * i, 0.725 - 0.02 * (i % 3))] for i in range(8)], 0.006) * rect(0.5, 0.615, 1.1, 0.735), 0.3)
    cv.shape(ell(0.505, 0.675, 0.04, 0.062), '#e3c592', bevel=0.012, shadow=0, outline=0.5)
    cv.mul(union(ring(0.505, 0.675, 0.024, 0.038, 0.006), ring(0.505, 0.675, 0.009, 0.015, 0.006)), 0.35)
    cv.shape(line([(1.10, 0.675), (1.19, 0.62)], 0.03), '#6e4c30', bevel=0.012, shadow=0.3)
    # the stump
    st = poly([(0.185, 0.655), (0.475, 0.655), (0.485, 0.80), (0.545, 0.895), (0.115, 0.895), (0.175, 0.80)], soft=1.2)
    cv.shape(st, mottle(cv.rng, '#7c5838', 0.2, 12), bevel=0.05, depth=1.3, shadow=0.45)
    cv.mul(segs([[(0.21 + 0.045 * i, 0.69), (0.20 + 0.05 * i - 0.01, 0.89)] for i in range(7)], 0.007) * st, 0.3)
    cv.shape(ell(0.33, 0.655, 0.15, 0.052), '#e6c996', bevel=0.014, shadow=0, outline=0.55, gloss=0.1)
    cv.mul(union(ring(0.33, 0.655, 0.10, 0.034, 0.006), ring(0.33, 0.655, 0.05, 0.017, 0.006)), 0.3)
    # heavy stone chopper bitten into the stump
    ch = poly([(0.295, 0.655), (0.27, 0.56), (0.31, 0.455), (0.40, 0.405), (0.475, 0.445), (0.485, 0.545), (0.43, 0.63), (0.36, 0.675)], soft=1.5)
    cv.shape(ch, mottle(cv.rng, '#8b8c93', 0.16, 10), bevel=0.05, depth=1.5, gloss=0.4, shadow=0.45)
    cv.shape(polys([[(0.295, 0.655), (0.285, 0.60), (0.33, 0.615), (0.36, 0.675)], [(0.36, 0.675), (0.385, 0.615), (0.435, 0.60), (0.43, 0.63)]], soft=0.8), '#c2c3c9',
             bevel=0.008, depth=-0.8, shadow=0, outline=0.3, ow=0.006)
    chips = []
    for i in range(int(12 * (1.6 if WIDE else 1))):
        x, y = 0.08 + 0.74 * cv.rng.random(), 0.865 + 0.07 * cv.rng.random()
        a = cv.rng.random() * 3.1
        chips.append([(x - 0.022 * math.cos(a), y - 0.012 * math.sin(a)), (x + 0.004, y - 0.012), (x + 0.022 * math.cos(a), y + 0.012 * math.sin(a)), (x - 0.004, y + 0.01)])
    cv.shape(polys(chips, soft=0.7), '#ecd3a0', bevel=0.004, shadow=0.3, outline=0.5, ow=0.005)
    return fin(cv, 'bronze')


def hz_awl_makers_hearth():
    cv = Canvas(1115)
    K.interior(cv, '#241710', '#7c5230', cx=0.74, cy=0.30)
    campfire(cv, 0.765, 0.375, 0.25)
    # flat working stone
    slab = blob(cv.rng, 0.43, 0.68, 0.385, 0.215, n=12, jit=0.07, soft=2.0)
    cv.shape(shift(slab, 0.0, 0.035), '#4c4a48', bevel=0.02, shadow=0.5, gloss=0)
    cv.shape(slab, mottle(cv.rng, '#96938e', 0.14, 9), bevel=0.03, depth=1.1, gloss=0.15, shadow=0)
    cv.add('#ff9a3c', slab * np.clip(1 - np.sqrt((XN - 0.76) ** 2 + (YN - 0.36) ** 2) / 0.6, 0, 1) ** 2 * 0.35)
    # bone awls and an eyed needle
    bone = '#f3e9cf'
    for (x0, y0, x1, y1, w) in ((0.115, 0.70, 0.455, 0.495, 0.07), (0.15, 0.775, 0.60, 0.585, 0.062)):
        cv.shape(stick(x0, y0, x1, y1, [(0, w * 0.75), (0.05, w), (0.16, w * 0.72), (0.6, w * 0.5), (1.0, 0.004)]), bone,
                 bevel=w * 0.42, depth=1.5, gloss=0.4, shadow=0.45, sh_off=(0.01, 0.016))
        cv.shape(ell(x0 + (x1 - x0) * 0.035, y0 + (y1 - y0) * 0.035, w * 0.62, w * 0.5), '#e6d7b4', bevel=w * 0.3, gloss=0.3, shadow=0)
    nx0, ny0, nx1, ny1 = 0.23, 0.845, 0.70, 0.705
    cv.shape(stick(nx0, ny0, nx1, ny1, [(0, 0.016), (0.06, 0.034), (0.5, 0.026), (1.0, 0.003)]), bone, bevel=0.009, depth=1.5, gloss=0.4, shadow=0.4, sh_off=(0.008, 0.012))
    cv.over('#3a2a20', ell(nx0 + (nx1 - nx0) * 0.07, ny0 + (ny1 - ny0) * 0.07, 0.008, 0.006) * 0.9)
    # string of pierced shell beads
    bd = [(0.50 + 0.30 * math.cos(math.radians(a)), 0.60 + 0.215 * math.sin(math.radians(a))) for a in (20, 34, 48, 62, 76)]
    cv.shape(segs([bd], 0.007), '#5a3a26', bevel=0, shadow=0.2, outline=0.3, gloss=0)
    cv.shape(dots([(x, y, 0.03, 0.026) for x, y in bd]), '#f6ead8', bevel=0.014, depth=1.4, gloss=0.5, shadow=0.35, sh_off=(0.006, 0.01))
    cv.over('#4a3020', dots([(x, y, 0.009) for x, y in bd]) * 0.9)
    cv.add('#ffb0a0', dots([(x + 0.006, y + 0.006, 0.018, 0.014) for x, y in bd], soft=2.0) * 0.18)
    return fin(cv, 'bronze')


def hz_spear_hardening_pit():
    cv = Canvas(1116)
    K.sky(cv, 'dusk', horizon=0.33, clouds=0.35)
    crowns = [(x, 0.31 + 0.02 * math.sin(x * 31.0), 0.05 + 0.018 * math.sin(x * 19.0)) for x in np.linspace(XMIN, XMAX, int(13 * (XMAX - XMIN)))]
    cv.over('#2a2436', dots(crowns, soft=1.5))                                       # dark tree line
    ground_band(cv, 0.33, '#4c3828', rough=0.25)
    px, py = 0.5, 0.73
    cv.add('#ff8a2c', np.clip(1 - np.sqrt((XN - px) ** 2 + ((YN - py) * 1.5) ** 2) / 0.6, 0, 1) ** 2 * 0.6)
    # rail on two forked posts for the shafts to lean on
    cv.shape(segs([[(0.15, 0.66), (0.15, 0.40)], [(0.85, 0.66), (0.85, 0.40)], [(0.15, 0.42), (0.115, 0.355)], [(0.15, 0.42), (0.185, 0.355)],
                   [(0.85, 0.42), (0.815, 0.355)], [(0.85, 0.42), (0.885, 0.355)]], 0.026), '#4f3420', bevel=0.009, shadow=0.3)
    cv.shape(line([(0.08, 0.405), (0.92, 0.395)], 0.026), '#5e4028', bevel=0.009, shadow=0.3)
    # the pit: stones round a bed of embers
    for i in range(13):
        a = math.radians(-20 + 220 * i / 12.0)
        x, y = px + 0.37 * math.cos(a), py + 0.165 * math.sin(a) - 0.01
        if math.sin(a) < 0.25:
            cv.shape(blob(cv.rng, x, y, 0.05, 0.036, n=8, jit=0.12), '#6c635c', bevel=0.02, shadow=0.3)
    pit = ell(px, py, 0.325, 0.145)
    cv.shape(pit, rgrad(px, py + 0.02, 0.33, '#ffbe4a', '#8a1e08'), bevel=0.03, depth=-1.3, shadow=0, outline=0.6, grad=0)
    em = [(px + 0.27 * (cv.rng.random() * 2 - 1), py + 0.10 * (cv.rng.random() * 2 - 1), 0.012 + 0.016 * cv.rng.random()) for _ in range(34)]
    cv.over('#3a140a', dots([(x, y, r * 1.5, r) for x, y, r in em[:14]], soft=1.0) * pit * 0.8)
    cv.add('#ffe27a', dots([(x, y, r, r * 0.7) for x, y, r in em[14:]], soft=1.5) * pit * 0.8)
    # spears with their points in the embers
    for (x0, y0, x1, y1, c) in ((0.17, 0.085, 0.41, 0.725, '#c9a06a'), (0.50, 0.06, 0.505, 0.70, '#d2ab74'), (0.86, 0.10, 0.60, 0.73, '#bf9560')):
        spear(cv, x0, y0, x1, y1, 0.04, c, shadow=0.35)
        xa, ya = x0 + (x1 - x0) * 0.84, y0 + (y1 - y0) * 0.84
        cv.over('#241008', taper(xa, ya, x1, y1, 0.03, 0.002) * 0.85)                   # charred, hardened point
        cv.glow(ell(x1, y1, 0.012), '#ffb040', 0.025, 0.9)
    for (x, s) in ((0.33, 0.13), (0.50, 0.17), (0.67, 0.12)):
        K.flame(cv, x, py + 0.045, s, glow=False)
    for i in range(13):
        a = math.radians(20 + 140 * i / 12.0)
        cv.shape(blob(cv.rng, px + 0.37 * math.cos(a), py + 0.165 * math.sin(a) + 0.005, 0.056, 0.04, n=8, jit=0.12), '#7b726a', bevel=0.022, shadow=0.3)
    return fin(cv, 'bronze')


def hz_hafting_bench():
    cv = Canvas(1117)
    K.interior(cv, '#1f2a1c', '#6a7c4c', cx=0.5, cy=0.12)
    # split-log bench: bark front, flat top with grain
    cv.shape(rect(-0.07, 0.90, 0.0, 1.03), '#4a3220', bevel=0.02, shadow=0.3)
    cv.shape(rect(1.0, 0.90, 1.07, 1.03), '#4a3220', bevel=0.02, shadow=0.3)
    cv.shape(rrect(-0.13, 0.80, 1.13, 0.955, 0.04), mottle(cv.rng, '#5e4026', 0.25, 14), bevel=0.04, depth=1.3, shadow=0.5)
    top = rrect(-0.13, 0.27, 1.13, 0.86, 0.035)
    cv.shape(top, mottle(cv.rng, '#c4955c', 0.12, 5), bevel=0.02, depth=0.9, shadow=0.2, gloss=0.1, grad=0.1)
    grain = [[(-0.13, y), (0.2, y + 0.012 * math.sin(i * 1.7)), (0.5, y - 0.01 * math.cos(i * 2.3)), (0.8, y + 0.012 * math.sin(i * 0.9)), (1.13, y)] for i, y in enumerate(np.arange(0.305, 0.85, 0.045))]
    cv.mul(segs(grain, 0.005, soft=1.0) * top, 0.2)
    cv.mul(ring(0.16, 0.40, 0.04, 0.022, 0.006) * top, 0.3)
    # the axe: wooden haft, polished greenstone head, sinew binding
    x0, y0, x1, y1 = 0.10, 0.80, 0.70, 0.40
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy, ux                                                                 # points down-right, towards the blade
    hx, hy = x0 + (x1 - x0) * 0.88, y0 + (y1 - y0) * 0.88

    def P(a, b):
        return (hx + ux * a + nx * b, hy + uy * a + ny * b)

    head = poly([P(-0.045, -0.15), P(0.045, -0.15), P(0.068, 0.02), P(0.112, 0.20), P(0.07, 0.262), P(0.0, 0.282), P(-0.07, 0.262), P(-0.112, 0.20), P(-0.068, 0.02)], soft=1.8)
    cv.shape(head, mottle(cv.rng, '#4f7f74', 0.18, 10), bevel=0.05, depth=1.5, gloss=0.6, shadow=0.5, sh_off=(0.014, 0.024))
    cv.add('#ffffff', poly([P(-0.095, 0.205), P(0.095, 0.205), P(0.062, 0.255), P(0.0, 0.272), P(-0.062, 0.255)], soft=1.5) * 0.25)      # ground cutting edge
    cv.shape(stick(x0, y0, x1, y1, [(0, 0.045), (0.04, 0.06), (0.6, 0.056), (0.84, 0.078), (1.0, 0.07)]), '#6a4222', bevel=0.024, depth=1.4, gloss=0.25, shadow=0.5, sh_off=(0.012, 0.022))
    wraps = [[P(-0.088, -0.05), P(0.088, 0.04)], [P(-0.088, 0.04), P(0.088, -0.05)], [P(-0.09, -0.01), P(0.09, 0.075)], [P(-0.09, 0.075), P(0.09, -0.01)],
             [P(-0.082, -0.085), P(0.082, 0.0)], [P(-0.082, 0.0), P(0.082, -0.085)]]
    cv.shape(segs(wraps, 0.015), '#efe0bc', bevel=0.005, shadow=0.25, outline=0.5, ow=0.006, gloss=0.2)
    # loose end of the sinew and a spare coil
    cv.shape(segs([[P(-0.08, 0.04), P(-0.14, 0.10), P(-0.12, 0.19), P(-0.19, 0.24)]], 0.012), '#efe0bc', bevel=0.004, shadow=0.25, outline=0.5, ow=0.006)
    cv.shape(union(ring(0.33, 0.44, 0.058, 0.034, 0.015), ring(0.345, 0.435, 0.034, 0.019, 0.013)), '#e6d5ae', bevel=0.005, shadow=0.3, outline=0.5, ow=0.006)
    return fin(cv, 'bronze')


def hz_raft_landing():
    cv = Canvas(1118)
    K.sky(cv, 'day', horizon=0.34, clouds=0.4)
    K.hills(cv, 0.30, '#5d8f58', 0.03)
    crowns = [(x, 0.315 + 0.012 * math.sin(x * 41.0), 0.04 + 0.012 * math.sin(x * 23.0)) for x in np.linspace(XMIN, XMAX, int(16 * (XMAX - XMIN)))]
    cv.shape(dots(crowns, soft=1.2), '#3f7440', bevel=0.02, shadow=0.1, outline=0.3)
    cv.over(vgrad('#7fbccc', '#2f6f96', 0.34, 0.85), band(0.345, 1.02, 1.0))             # the river
    n = noise(cv.rng, 30, 2)
    yy = np.clip((YN - 0.345) / 0.655, 0, 1)
    rip = ndi.gaussian_filter((np.sin((yy ** 0.6) * 40 + n * 5.0) > 0.75).astype(np.float32), (0.8 * U / 384.0, 5.0 * U / 384.0))
    cv.add('#ffffff', rip * band(0.345, 1.02, 1.0) * 0.2)
    # muddy bank in the foreground
    bank = ridge(cv, [(XL, 0.60), (0.0, 0.645), (0.2, 0.70), (0.45, 0.775), (0.7, 0.835), (1.0, 0.88), (XR, 0.905)], '#b59a68', bevel=0.02, shadow=0.25)
    cv.add('#ffffff', np.clip(blur(bank, 0.012) - bank, 0, 1) * 0.5)                   # wet edge
    reeds(cv, 0.085, 0.70, 0.34, 5, 0.06)
    if WIDE:
        reeds(cv, -0.16, 0.66, 0.36, 6, 0.08); reeds(cv, 1.14, 0.93, 0.36, 6, 0.08)
    # the log raft, hauled half out of the water
    wood = ['#8f6638', '#7c5630', '#96703f', '#845c34', '#8a6238']
    for i in range(5):
        bx, tx = 0.19 + i * 0.098, 0.345 + i * 0.076
        cv.shape(stick(bx, 0.885, tx, 0.50, [(0, 0.092), (1.0, 0.068)]), mottle(cv.rng, wood[i], 0.15, 14), bevel=0.034, depth=1.5, gloss=0.2,
                 shadow=0.35 if i == 4 else 0.12)
    for t, w in ((0.24, 0.02), (0.74, 0.017)):
        xa, xb = 0.19 + (0.345 - 0.19) * t - 0.055, 0.19 + 4 * 0.098 + (0.345 + 4 * 0.076 - 0.19 - 4 * 0.098) * t + 0.055
        y = 0.885 + (0.50 - 0.885) * t
        cv.shape(line([(xa, y + 0.006), (xb, y - 0.006)], w * 1.6), '#5c3d24', bevel=0.008, shadow=0.25)
        cv.shape(segs([[(xa + (xb - xa) * (k + 0.5) / 5 - 0.012, y - 0.03), (xa + (xb - xa) * (k + 0.5) / 5 + 0.012, y + 0.03)] for k in range(5)], w * 0.6), '#e2d2a6',
                 bevel=0.004, shadow=0.15, outline=0.5, ow=0.005)
    for i in range(5):
        bx = 0.19 + i * 0.098
        cv.shape(ell(bx, 0.887, 0.045, 0.026), '#dfc18e', bevel=0.01, shadow=0.2, outline=0.55)
        cv.mul(ring(bx, 0.887, 0.022, 0.012, 0.006), 0.35)
    cv.add('#ffffff', arc(0.50, 0.515, 0.20, 0.03, 180, 360, 0.01, soft=2.0) * 0.5)      # ripple round the floating end
    # punting pole stuck in the mud, reeds
    cv.shape(stick(0.845, 0.90, 0.775, 0.10, [(0, 0.03), (1.0, 0.018)]), '#6f4e2c', bevel=0.01, depth=1.4, shadow=0.35, gloss=0.2)
    reeds(cv, 0.925, 0.925, 0.30, 4, 0.04)
    return fin(cv, 'bronze')


def hz_night_watch_fire():
    cv = Canvas(1119)
    K.sky(cv, 'night', horizon=0.95, clouds=0.15)
    K.stars(cv, 90, region=lambda x, y: y < 0.62)
    mx, my = 0.215, 0.205
    moon = sub(ell(mx, my, 0.075), ell(mx - 0.04, my - 0.018, 0.068))
    cv.glow(moon, '#cfd8ff', 0.04, 0.6)
    cv.over('#f6f1d8', moon)
    K.hills(cv, 0.665, '#131936', 0.05)
    rise = ridge(cv, [(XL, 0.88), (0.0, 0.855), (0.22, 0.765), (0.45, 0.725), (0.72, 0.745), (1.0, 0.83), (XR, 0.87)], '#1a1d2c', bevel=0.02, shadow=0.2, outline=0.3)
    fx, fb = 0.345, 0.775
    d = np.sqrt((XN - fx) ** 2 + ((YN - fb + 0.06) * 1.25) ** 2)
    cv.add('#ff8a2c', np.clip(1 - d / 0.5, 0, 1) ** 2 * 0.6)
    cv.add('#c8642a', rise * np.clip(1 - d / 0.42, 0, 1) * 0.5)
    campfire(cv, fx, fb, 0.31)
    # the sentinel and his spear
    sx, sb, s = 0.665, 0.765, 0.50
    man = union(X.figure(sx, sb, s, robe=False), poly([(sx - 0.17 * s, sb - 0.76 * s), (sx + 0.17 * s, sb - 0.76 * s), (sx + 0.2 * s, sb - 0.34 * s), (sx - 0.2 * s, sb - 0.34 * s)], soft=1.5),
                line([(sx + 0.235 * s, sb + 0.012), (sx + 0.235 * s, sb - 1.12 * s)], 0.016),
                taper(sx + 0.235 * s, sb - 1.10 * s, sx + 0.235 * s, sb - 1.30 * s, 0.034, 0.002))
    cv.shape(man, '#0d0e18', bevel=0.012, shadow=0.3, outline=0.3, gloss=0)
    cv.add('#ff8f38', np.clip(man - shift(man, 0.012, -0.002), 0, 1) * 0.75)             # firelight on the side facing the fire
    if WIDE:
        K.tent(cv, 1.08, 0.86, 0.26, col='#2a2c3c', dark='#0c0c14'); K.tent(cv, -0.13, 0.90, 0.3, col='#23263a', dark='#0c0c14')
    return fin(cv, 'bronze')


def hz_tower_of_jericho():
    cv = Canvas(1201)
    K.sky(cv, 'noon', horizon=0.50, clouds=0.3, sun=(0.82, 0.15, 0.05, '#fff1b0'))
    K.hills(cv, 0.40, '#cfae86', 0.07, seed_scale=2)
    K.hills(cv, 0.47, '#b98f5e', 0.04)
    # the great town wall
    xs = np.linspace(XL, XR, 26)
    wl = poly([(x, 0.455 + 0.012 * math.sin(x * 47.0) + 0.008 * math.sin(x * 19.0)) for x in xs] + [(XR, 0.88), (XL, 0.88)], soft=1.0)
    cv.shape(wl, mottle(cv.rng, '#a48a6a', 0.2, 12), bevel=0.02, depth=1.0, shadow=0.3, gloss=0.05)
    masonry(cv, wl, XL, XR, 0.47, 0.88, rows=8, bw=0.085, strength=0.3, jit=0.8)
    ground_band(cv, 0.865, '#c2a06a', rough=0.2)
    for x, sz in ((0.12, 0.50), (0.895, 0.57)) + (((-0.15, 0.56), (1.17, 0.62), (-0.03, 0.42)) if WIDE else ()):
        K.tree(cv, x, 0.90, sz, 'palm', leaf='#4f8a3c')
    # the round tower, built against the wall
    tw = poly([(0.255, 0.895), (0.30, 0.335), (0.70, 0.335), (0.745, 0.895)], soft=1.0)
    cv.shape(tw, mottle(cv.rng, '#c2aa88', 0.16, 12), bevel=0.13, depth=0.8, shadow=0.45, sh_off=(0.03, 0.02), gloss=0.1, grad=0.08)
    masonry(cv, tw, 0.24, 0.76, 0.345, 0.895, rows=11, bw=0.075, strength=0.3, jit=0.7)
    cv.mul(tw * np.clip((XN - 0.52) / 0.24, 0, 1), 0.3)
    cv.shape(ell(0.5, 0.335, 0.20, 0.04), '#dcc8a6', bevel=0.012, shadow=0, outline=0.5, gloss=0.1)
    cv.mul(ell(0.5, 0.338, 0.14, 0.022), 0.2)
    cv.shape(union(rect(0.462, 0.775, 0.538, 0.90), ell(0.5, 0.775, 0.038, 0.02)), '#241810', bevel=0.012, depth=-1.2, shadow=0, outline=0.5, gloss=0)
    cv.shape(rect(0.445, 0.745, 0.555, 0.768), '#d6c2a0', bevel=0.008, shadow=0.2)      # lintel slab
    return fin(cv, 'gold', 'gold')


def hz_newgrange():
    cv = Canvas(1202)
    K.sky(cv, 'dawn', horizon=0.66, sun=(0.895, 0.565, 0.05, '#fff0c0'), clouds=0.45)
    K.hills(cv, 0.625, '#4f6f66', 0.03)
    ground_band(cv, 0.665, '#6a8f50', rough=0.2)
    mx, hw, base, top = 0.445, 0.405, 0.80, 0.405
    pts = [(mx - hw * math.cos(t), base - (base - top) * math.sin(t) ** 0.42) for t in np.linspace(0, math.pi, 30)]
    mound = poly(pts, soft=1.0)
    cv.shape(mound, mottle(cv.rng, '#5f9c4a', 0.14, 9), bevel=0.09, depth=1.1, shadow=0.35, gloss=0.08)
    # white quartz retaining wall studded with dark granite cobbles, kerbstones at its foot
    qw = mound * band(0.655, 0.81)
    cv.shape(qw, '#f1eee6', bevel=0.014, shadow=0.0, outline=0.45, gloss=0.2, grad=0.1)
    cob = [(mx - hw + 2 * hw * cv.rng.random(), 0.672 + 0.09 * cv.rng.random(), 0.0075) for _ in range(70)]
    cv.over('#5a5a62', dots(cob, soft=0.8) * qw * 0.8)
    kb = mound * band(0.772, 0.812)
    cv.shape(kb, '#8c8a86', bevel=0.012, shadow=0, outline=0.4)
    cv.mul(segs([[(x, 0.77), (x, 0.815)] for x in np.arange(mx - hw, mx + hw, 0.058)], 0.006) * kb, 0.4)
    # entrance, roof-box and the carved entrance stone
    cv.shape(rect(mx - 0.062, 0.652, mx + 0.062, 0.80), '#b8b2a6', bevel=0.012, shadow=0.2)
    cv.shape(rect(mx - 0.036, 0.705, mx + 0.036, 0.80), '#120c08', bevel=0.01, depth=-1.2, shadow=0, outline=0.4, gloss=0)
    cv.shape(rect(mx - 0.032, 0.664, mx + 0.032, 0.688), '#1a100a', bevel=0.006, depth=-1.0, shadow=0, outline=0.4, gloss=0)
    cv.shape(rrect(mx - 0.115, 0.782, mx + 0.115, 0.842, 0.02), '#9a9690', bevel=0.02, depth=1.3, shadow=0.35)
    cv.mul(union(*[ring(mx + dx, 0.812, r, r * 0.8, 0.005) for dx in (-0.065, 0.0, 0.065) for r in (0.008, 0.019)]), 0.4)
    # the midwinter sunrise beam reaching the roof-box
    X.beam(cv, 0.895, 0.565, mx + 0.01, 0.676, '#ffe9a0', 0.016, strength=0.8)
    cv.glow(ell(mx, 0.69, 0.03, 0.04), '#ffd27a', 0.03, 0.9)
    if WIDE:
        K.tree(cv, -0.16, 0.74, 0.3); K.tree(cv, 1.12, 0.76, 0.34)
        cv.shape(blob(cv.rng, 1.02, 0.80, 0.04, 0.05, n=8, jit=0.1), '#8c8a86', bevel=0.02, shadow=0.3)
    return fin(cv, 'gold', 'gold')


def hz_skara_brae():
    cv = Canvas(1203)
    K.sky(cv, 'storm', horizon=0.29, clouds=0.6)
    K.sea(cv, '#587486', 0.29, waves=0.6)
    cv.over('#e9eef0', band(0.385, 0.41, 2.5) * 0.7)                                  # surf on the bay
    ridge(cv, [(XL, 0.44), (0.0, 0.425), (0.3, 0.395), (0.6, 0.405), (1.0, 0.43), (XR, 0.45)], '#6f9a4c', bevel=0.03, shadow=0.15)

    def house(cx, cy, rx, ry, full=True):
        rim = ell(cx, cy, rx, ry)
        cv.shape(rim, mottle(cv.rng, '#a79e8e', 0.2, 16), bevel=0.02, depth=1.0, shadow=0.2, gloss=0.05)
        cv.mul(segs([[(cx - rx, cy + ry * k), (cx + rx, cy + ry * k)] for k in np.linspace(-0.9, 0.9, 9)], 0.005) * rim, 0.22)
        inner = ell(cx, cy + ry * 0.05, rx * 0.80, ry * 0.76)
        cv.shape(inner, '#5c5248', bevel=0.02, depth=-1.2, shadow=0, outline=0.5, gloss=0, grad=0)
        cv.mul(segs([[(cx - rx, cy + ry * k), (cx + rx, cy + ry * k)] for k in np.linspace(-0.7, 0.3, 7)], 0.005) * inner, 0.3)
        floor = ell(cx, cy + ry * 0.26, rx * 0.74, ry * 0.56)
        cv.shape(floor * inner, '#8a7860', bevel=0.012, shadow=0, outline=0.35, gloss=0, grad=0)
        if not full:
            return
        s = rx / 0.42
        # stone dresser against the back wall
        dx, dy = cx, cy - ry * 0.02
        dr = union(*[rect(dx + k * 0.105 * s - 0.012 * s, dy - 0.115 * s, dx + k * 0.105 * s + 0.012 * s, dy) for k in (-1, 0, 1)],
                   *[rect(dx - 0.135 * s, dy - yy * s - 0.016 * s, dx + 0.135 * s, dy - yy * s) for yy in (0.0, 0.058, 0.115)])
        cv.shape(dr, '#d4cdbe', bevel=0.007, shadow=0.35, outline=0.6, gloss=0.1)
        # central hearth and the two box beds
        cv.shape(poly([(cx - 0.065 * s, cy + ry * 0.22), (cx + 0.065 * s, cy + ry * 0.22), (cx + 0.08 * s, cy + ry * 0.50), (cx - 0.08 * s, cy + ry * 0.50)]), '#b9b2a4',
                 bevel=0.008, shadow=0.25, outline=0.5)
        cv.over('#2a1810', poly([(cx - 0.045 * s, cy + ry * 0.27), (cx + 0.045 * s, cy + ry * 0.27), (cx + 0.055 * s, cy + ry * 0.45), (cx - 0.055 * s, cy + ry * 0.45)]) * 0.9)
        K.flame(cv, cx, cy + ry * 0.44, 0.09 * s)
        for sg in (-1, 1):
            bed = poly([(cx + sg * 0.13 * s, cy + ry * 0.12), (cx + sg * 0.27 * s, cy + ry * 0.06), (cx + sg * 0.285 * s, cy + ry * 0.42), (cx + sg * 0.14 * s, cy + ry * 0.52)])
            cv.shape(bed, '#c4bcac', bevel=0.007, shadow=0.25, outline=0.5)
            cv.over('#6c5a3c', poly([(cx + sg * 0.15 * s, cy + ry * 0.17), (cx + sg * 0.255 * s, cy + ry * 0.125), (cx + sg * 0.265 * s, cy + ry * 0.39), (cx + sg * 0.158 * s, cy + ry * 0.46)]) * 0.9)
        cv.shape(rect(cx - 0.035 * s, cy + ry * 0.80, cx + 0.035 * s, cy + ry * 1.04), '#3a3028', bevel=0.008, depth=-1.0, shadow=0, outline=0.4, gloss=0)   # entrance passage

    house(0.85, 0.475, 0.16, 0.075, full=False)
    house(0.16, 0.455, 0.13, 0.06, full=False)
    if WIDE:
        house(-0.14, 0.60, 0.17, 0.10, full=False); house(1.16, 0.64, 0.18, 0.11, full=False)
    house(0.5, 0.68, 0.42, 0.255)
    return fin(cv, 'gold', 'gold')


def hz_step_pyramid():
    cv = Canvas(1204)
    K.sky(cv, 'noon', ground='#d8b06c', horizon=0.80, sun=(0.80, 0.155, 0.055, '#fff4c0'), clouds=0.25)
    if WIDE:
        K.pyramid(cv, -0.08, 0.74, 0.22, 0.13, '#d0b684'); K.pyramid(cv, 1.12, 0.74, 0.18, 0.10, '#d0b684')
    K.pyramid(cv, 0.5, 0.725, 0.79, 0.50, '#e4cf9f', steps=6)
    # panelled enclosure wall with bastions
    cv.shape(rect(XL, 0.715, XR, 0.875), '#ecdcb6', bevel=0.014, shadow=0.35, gloss=0.1)
    bast = [rect(x - 0.045, 0.69, x + 0.045, 0.88) for x in np.arange(-0.19, XR, 0.23)]
    cv.shape(union(*bast), '#f2e4c2', bevel=0.012, shadow=0.3, gloss=0.1)
    nich = [[(x, 0.735), (x, 0.862)] for x in np.arange(XL, XR, 0.0383)]
    cv.mul(segs(nich, 0.011, soft=0.8) * rect(XL, 0.72, XR, 0.87), 0.26)
    cv.shape(rect(XL, 0.708, XR, 0.728), '#f6ebcf', bevel=0.006, shadow=0.15, outline=0.35)
    cv.shape(rect(0.714, 0.765, 0.754, 0.88), '#2a1c12', bevel=0.008, depth=-1.2, shadow=0, outline=0.4, gloss=0)     # the single doorway
    ground_band(cv, 0.872, '#d2a862', rough=0.2)
    return fin(cv, 'gold', 'gold')


# ---- registry ----
ICONS = {k: v for k, v in list(globals().items()) if k.startswith('hz_') and callable(v)}

if __name__ == '__main__':
    from sheet import run
    run('icons_h1', 'h1', procs=6)
