"""Horizons icons, batch H1b: the remaining Ancient (HA) wonders and buildings - 15 scenes.

Scene id = building type in lower case without the leading 'building_'.
World Wonders finish with fin(cv, 'gold', 'gold'), ordinary buildings with fin(cv, 'bronze').
Helpers adapted from icons_h1.py.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paint import *            # Canvas, masks, gradients, fin, WIDE, XMIN, XMAX, MODE ...
import kit as K
import kit_extra as X

ICONS = {}
XL, XR = XMIN - 0.06, XMAX + 0.06          # "past the picture edge" on both sides


# ====================================================================== helpers
def _img():
    im = Image.new('L', (W, H), 0)
    return im, ImageDraw.Draw(im)


def _mask(im, soft=0.6):
    a = np.asarray(im, np.float32) / 255.0
    return ndi.gaussian_filter(a, soft * U / 384.0) if soft else a


def polys(pp, soft=0.6):
    """Many polygons in one mask."""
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
    """Rotate points about (cx, cy); positive deg = counter-clockwise on screen."""
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * ca + (y - cy) * sa, cy - (x - cx) * sa + (y - cy) * ca) for x, y in pts]


def stick(x0, y0, x1, y1, st, soft=0.6):
    """Stick with a width profile st = [(t, width), ...] from (x0, y0) at t=0 to (x1, y1) at t=1."""
    dx, dy = x1 - x0, y1 - y0
    L = max(1e-6, math.hypot(dx, dy))
    nx, ny = -dy / L, dx / L
    a, b = [], []
    for t, w in st:
        px, py = x0 + dx * t, y0 + dy * t
        a.append((px + nx * w / 2, py + ny * w / 2))
        b.append((px - nx * w / 2, py - ny * w / 2))
    return poly(a + b[::-1], soft)


def mottle(rng, col, amt=0.25, scale=7, col2=None):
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


def ground_band(cv, y0, col, y1=1.02, rough=0.25, edge=1.0):
    g = vgrad(lighten(col, 0.12), darken(col, 0.32), y0, min(1.0, y1))
    g = g * (1 - rough / 2 + rough * noise(cv.rng, 12, 3)[..., None])
    cv.over(np.clip(g, 0, 1), band(y0, y1, edge))


def ridge(cv, pts, col, base=1.05, bevel=0.03, shadow=0.2, outline=0.4, soft=1.2, depth=1.1):
    m = poly([(pts[0][0], base)] + list(pts) + [(pts[-1][0], base)], soft)
    cv.shape(m, col, bevel=bevel, depth=depth, shadow=shadow, outline=outline, gloss=0.08)
    return m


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
            if k == 0:
                pts = [(x - s * 0.34, y - s * 0.5), (x + s * 0.34, y - s * 0.5), (x, y + s * 0.5)]
            elif k == 1:
                pts = [(x - s * 0.5, y - s * 0.34), (x - s * 0.5, y + s * 0.34), (x + s * 0.6, y)]
            else:
                pts = [(x - s * 0.4, y), (x + s * 0.3, y - s * 0.45), (x + s * 0.05, y), (x + s * 0.3, y + s * 0.45)]
            pp.append(rp(pts, deg, cx, cy) if deg else pts)
            x += size * gap * (0.8 + 0.5 * rng.random())
    return polys(pp, soft=0.5)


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


def potted_tree(cv, cx, base, s=0.12, leaf='#4f8a3a', pot='#b8643a'):
    """Small tree in a clay pot (incense tree, garden shrub)."""
    cv.shape(poly([(cx - s * 0.30, base - s * 0.34), (cx + s * 0.30, base - s * 0.34), (cx + s * 0.20, base), (cx - s * 0.20, base)]), pot,
             bevel=0.008, shadow=0.25, outline=0.5)
    cv.shape(line([(cx, base - s * 0.3), (cx + s * 0.04, base - s * 0.62)], s * 0.10), '#5a3a22', bevel=0.003, shadow=0.1, outline=0.4, ow=0.005)
    cv.shape(dots([(cx, base - s * 0.86, s * 0.36, s * 0.26), (cx - s * 0.22, base - s * 0.72, s * 0.22, s * 0.17),
                   (cx + s * 0.24, base - s * 0.74, s * 0.22, s * 0.17)], soft=1.0), leaf, bevel=s * 0.12, depth=1.2, shadow=0.15, outline=0.45)


def murex(cv, cx, cy, s=0.12, ang=20, col='#ead2b4'):
    """Spiny murex sea shell: body, spines and the long siphonal canal (pointing down-left before rotation)."""
    pts_body = [(cx - s * 0.30, cy), (cx - s * 0.18, cy - s * 0.30), (cx + s * 0.12, cy - s * 0.36), (cx + s * 0.42, cy - s * 0.12),
                (cx + s * 0.40, cy + s * 0.14), (cx + s * 0.10, cy + s * 0.30), (cx - s * 0.20, cy + s * 0.22)]
    canal = [(cx - s * 0.24, cy - s * 0.08), (cx - s * 0.85, cy + s * 0.05), (cx - s * 0.24, cy + s * 0.14)]
    spines = []
    for a in range(200, 520, 40):
        r = math.radians(a)
        bx, by = cx + s * 0.06 + s * 0.32 * math.cos(r), cy + s * 0.25 * math.sin(r)
        tx, ty = cx + s * 0.06 + s * 0.52 * math.cos(r), cy + s * 0.45 * math.sin(r)
        nx, ny = -math.sin(r) * s * 0.06, math.cos(r) * s * 0.06
        spines.append([(bx - nx, by - ny), (tx, ty), (bx + nx, by + ny)])
    m = polys([rp(p, ang, cx, cy) for p in [pts_body, canal] + spines], soft=0.8)
    cv.shape(m, col, bevel=s * 0.12, depth=1.3, gloss=0.4, shadow=0.35, outline=0.55)
    cv.over('#7a2a6a', ell(cx + s * 0.06, cy, s * 0.13, s * 0.08) * 0.8)        # the purple aperture
    cv.mul(segs([rp([(cx + s * k, cy - s * 0.3), (cx + s * k + s * 0.04, cy + s * 0.26)], ang, cx, cy) for k in (-0.08, 0.10, 0.26)], 0.005) * m, 0.3)


# ====================================================================== ANCIENT WONDERS
def hz_expedition_to_punt():
    cv = Canvas(1301)
    K.sky(cv, 'noon', horizon=0.60, clouds=0.3, sun=(0.84, 0.15, 0.05, '#fff2c0'))
    ridge(cv, [(XL, 0.585), (0.0, 0.57), (0.14, 0.53), (0.30, 0.555), (0.46, 0.595), (0.8, 0.605), (XR, 0.60)], '#c9a46a', base=0.63, bevel=0.012, shadow=0, outline=0.3)
    cv.shape(dots([(x, 0.545 + 0.02 * math.sin(x * 29), 0.03) for x in np.linspace(XMIN, 0.36, int(12 * (0.36 - XMIN)))], soft=1.2), '#4f7a3a', bevel=0.012, shadow=0.1, outline=0.3)
    K.sea(cv, '#1f9aa6', 0.60, waves=0.5)
    if WIDE:
        K.tree(cv, -0.12, 0.60, 0.22, 'palm', leaf='#4f7a3a'); K.tree(cv, 1.12, 0.62, 0.16, 'palm', leaf='#4f7a3a')
    # oars and steering oar (behind the hull)
    cv.shape(segs([[(x, 0.66), (x - 0.07, 0.83)] for x in np.arange(0.30, 0.80, 0.075)], 0.013), '#6a4424', bevel=0.003, shadow=0.15, outline=0.45, ow=0.005)
    cv.shape(stick(0.20, 0.55, 0.13, 0.86, [(0, 0.018), (0.75, 0.018), (0.8, 0.04), (1.0, 0.035)]), '#7a5030', bevel=0.008, shadow=0.2)
    # hull with the papyrus-umbel stern and the raised bow
    hull = [(0.075, 0.42), (0.11, 0.50), (0.155, 0.60), (0.21, 0.66), (0.50, 0.672), (0.80, 0.662), (0.885, 0.60), (0.935, 0.535),
            (0.94, 0.565), (0.875, 0.70), (0.75, 0.775), (0.50, 0.792), (0.28, 0.776), (0.17, 0.715), (0.10, 0.58), (0.06, 0.44)]
    hm = poly(hull, soft=1.0)
    cv.shape(hm, '#9a6436', bevel=0.022, depth=1.2, gloss=0.25, shadow=0.35)
    cv.shape(hm * band(0.665, 0.70), '#e6d6a6', bevel=0.006, shadow=0, outline=0.3)               # painted gunwale strake
    cv.shape(pie(0.07, 0.43, 0.06, 200, 340), '#4f8a3a', bevel=0.01, shadow=0.2, outline=0.5)        # umbel finial
    cv.add('#ffffff', arc(0.50, 0.79, 0.30, 0.02, 0, 180, 0.01, soft=2) * 0.5)                         # wake foam
    # mast, yards and the broad square sail
    cv.shape(line([(0.54, 0.67), (0.54, 0.20)], 0.022), '#6a4424', bevel=0.006, shadow=0.2)
    sail = poly([(0.29, 0.25), (0.54, 0.235), (0.80, 0.25), (0.83, 0.39), (0.80, 0.52), (0.54, 0.505), (0.29, 0.52), (0.31, 0.39)], soft=1.0)
    cv.shape(sail, vgrad('#fbf3dc', '#d9c8a0', 0.23, 0.53), bevel=0.04, depth=0.9, gloss=0.15, shadow=0.35)
    cv.mul(segs([[(x, 0.25), (x, 0.51)] for x in (0.38, 0.46, 0.62, 0.71)], 0.005) * sail, 0.18)
    cv.shape(segs([[(0.27, 0.262), (0.54, 0.232), (0.82, 0.262)], [(0.27, 0.528), (0.54, 0.505), (0.84, 0.528)]], 0.014), '#5a3a22', bevel=0.004, shadow=0.2)
    # incense trees in pots on deck
    for x, s in ((0.25, 0.13), (0.37, 0.12), (0.69, 0.13), (0.80, 0.115)):
        potted_tree(cv, x, 0.668, s, leaf='#5f9a3a')
    return fin(cv, 'gold', 'gold')


ICONS['hz_expedition_to_punt'] = hz_expedition_to_punt


def trireme(cv, cx, cy, s, ang=0.0, hull='#7a5434', stripe='#2a5aa8'):
    """Side view of a trireme, bow (with bronze ram) to the left; (cx, cy) = waterline centre, s = length."""
    P = lambda pts: rp([(cx + x * s, cy + y * s) for x, y in pts], ang, cx, cy)
    cv.shape(segs([P([(x, 0.035 + 0.02 * k), (x - 0.05, 0.13 + 0.03 * k)]) for k in range(3) for x in np.arange(-0.30 + 0.02 * k, 0.32, 0.055)], 0.008),
             '#d8c08a', bevel=0, shadow=0.2, outline=0.5, ow=0.004)
    hm = poly(P([(-0.43, 0.0), (-0.45, -0.07), (-0.40, -0.075), (-0.36, -0.045), (0.36, -0.045), (0.43, -0.10), (0.47, -0.19), (0.51, -0.20),
                 (0.50, -0.15), (0.46, -0.05), (0.40, 0.04), (0.30, 0.075), (-0.34, 0.075), (-0.42, 0.04)]), soft=1.0)
    cv.shape(hm, hull, bevel=0.022, depth=1.2, gloss=0.3, shadow=0.4)
    cv.shape(poly(P([(-0.40, -0.035), (0.40, -0.035), (0.39, -0.005), (-0.41, -0.005)])) * hm, stripe, bevel=0.006, shadow=0, outline=0.3)
    cv.over('#100c0a', dots([(x, y, 0.008) for x, y in P([(-0.28 + 0.055 * i, 0.025) for i in range(11)])]) * 0.85)
    cv.shape(poly(P([(-0.40, 0.01), (-0.53, 0.035), (-0.40, 0.06)])), '#c98a3a', bevel=0.008, gloss=0.7, shadow=0.25)
    ex, ey = P([(-0.37, -0.02)])[0]
    cv.shape(ell(ex, ey, 0.02, 0.013), '#f2ead8', bevel=0.004, shadow=0, outline=0.5)
    cv.over('#141414', ell(ex - 0.003, ey, 0.007))


def hz_shipsheds_of_zea():
    cv = Canvas(1302)
    K.sky(cv, 'day', horizon=0.34, clouds=0.35)
    K.hills(cv, 0.26, '#8a9a7a', 0.03)
    bw = 0.205
    xs = np.arange(0.5 - bw / 2 - bw * 4, XR, bw)
    cv.shape(rect(XL, 0.33, XR, 0.56), vgrad('#120d0a', '#3a2c22', 0.34, 0.56), bevel=0, shadow=0.3, outline=0.4)    # dark shed interiors
    roofs = polys([[(x - 0.005, 0.34), (x + bw / 2, 0.255), (x + bw + 0.005, 0.34)] for x in xs], soft=0.8)
    cv.shape(roofs, '#c0643c', bevel=0.016, shadow=0.25, gloss=0.2)
    cv.shape(rect(XL, 0.33, XR, 0.36), '#ece4d2', bevel=0.008, shadow=0.25)                         # architrave
    cv.shape(union(*[rect(x - 0.018, 0.355, x + 0.018, 0.57) for x in xs]), '#f0e9d8', bevel=0.012, shadow=0.35, gloss=0.2)   # columns
    ramps = polys([[(x + 0.02, 0.56), (x + bw - 0.02, 0.56), (x + bw, 0.65), (x, 0.65)] for x in xs])
    cv.shape(ramps, '#cbbd9e', bevel=0.008, shadow=0.15, outline=0.45)
    cv.mul(segs([[(x - 0.01, y), (x + bw + 0.01, y)] for x in xs for y in (0.59, 0.62)], 0.004) * ramps, 0.25)
    K.sea(cv, '#2a73a8', 0.64, waves=0.5)
    # a trireme being hauled bow-first up the central slip
    cv.shape(segs([[(0.08, 0.66), (0.40, 0.50)], [(0.09, 0.675), (0.42, 0.51)]], 0.006), '#e2d2a6', bevel=0, shadow=0.2, outline=0.4, ow=0.004)
    trireme(cv, 0.50, 0.745, 0.84, ang=-9)
    return fin(cv, 'gold', 'gold')


ICONS['hz_shipsheds_of_zea'] = hz_shipsheds_of_zea


def relief_plant(cx, base, s, kind):
    """Mask of one stylised plant for an Egyptian relief: 0 papyrus umbel, 1 leafy herb, 2 lotus-like flower."""
    stem = [line([(cx, base), (cx, base - s * 0.75)], s * 0.08)]
    if kind == 0:
        head = [poly([(cx, base - s * 0.70), (cx - s * 0.30, base - s * 1.0), (cx + s * 0.30, base - s * 1.0)])]
    elif kind == 1:
        head = [rot(ell(cx + sg * s * 0.17, base - s * y, s * 0.17, s * 0.07), -sg * 30, cx + sg * s * 0.17, base - s * y)
                for sg in (-1, 1) for y in (0.35, 0.62)] + [ell(cx, base - s * 0.86, s * 0.08, s * 0.16)]
    else:
        head = [ell(cx, base - s * 0.86, s * 0.16), ell(cx - s * 0.16, base - s * 0.92, s * 0.09, s * 0.12), ell(cx + s * 0.16, base - s * 0.92, s * 0.09, s * 0.12)]
    return union(*(stem + head))


def hz_garden_of_thutmose():
    cv = Canvas(1303)
    K.sky(cv, 'noon', horizon=0.60, clouds=0.2)
    # temple wall carved with registers of exotic plants
    wall = rect(XL, 0.20, XR, 0.62)
    cv.shape(wall, mottle(cv.rng, '#e2c48e', 0.12, 10), bevel=0.012, shadow=0.2, gloss=0.05)
    cv.shape(rect(XL, 0.175, XR, 0.215), '#d7b67a', bevel=0.01, shadow=0.3)                        # cavetto cornice
    cv.over('#3a6aa8', band(0.188, 0.196) * 0.7)
    cv.mul(band(0.405, 0.412), 0.35)
    for row, (base, s) in enumerate(((0.395, 0.15), (0.595, 0.15))):
        ms = [relief_plant(x, base, s, (i + row) % 3) for i, x in enumerate(np.arange(-0.24 + row * 0.04, XMAX + 0.1, 0.11))]
        m = union(*ms)
        cv.mul(np.clip(shift(m, 0.004, 0.005) - m, 0, 1), 0.55)                                     # incised shadow edge
        cv.add('#fff6dc', np.clip(shift(m, -0.003, -0.004) - m, 0, 1) * 0.5)
        cv.over(mix('#e2c48e', '#3f8a5a', 0.5), m * 0.55)
    ground_band(cv, 0.615, '#b9a37a', rough=0.15)
    # lotus pool in perspective
    rim = poly([(0.20, 0.665), (0.80, 0.665), (0.95, 0.94), (0.05, 0.94)], soft=0.8)
    cv.shape(rim, '#e8dcc0', bevel=0.012, shadow=0.3)
    water = poly([(0.235, 0.685), (0.765, 0.685), (0.895, 0.915), (0.105, 0.915)], soft=0.8)
    cv.shape(water, vgrad('#4aa8c8', '#1f5f8a', 0.68, 0.92), bevel=0.01, depth=-1.0, shadow=0, outline=0.5, gloss=0)
    pads = [(0.30, 0.74, 0.05), (0.42, 0.80, 0.055), (0.60, 0.73, 0.045), (0.70, 0.83, 0.06), (0.25, 0.86, 0.055), (0.52, 0.875, 0.05)]
    cv.shape(dots([(x, y, r, r * 0.42) for x, y, r in pads]), '#4f9a4a', bevel=0.008, shadow=0.15, outline=0.45)
    for x, y, r in pads[::2]:
        fl = polys([[(x + dx * r, y - 0.01), (x + dx * r * 0.6 + 0.012 * dx, y - r * 0.9), (x + dx * r * 0.2, y - 0.01)] for dx in (-0.5, 0.0, 0.5)], soft=0.8)
        cv.shape(fl, '#f2a6c8', bevel=0.006, gloss=0.3, shadow=0.1, outline=0.45, ow=0.006)
    for x, base, s in ((0.11, 0.70, 0.54), (0.90, 0.71, 0.56)) + (((-0.12, 0.70, 0.5), (1.14, 0.70, 0.48)) if WIDE else ()):
        K.tree(cv, x, base, s, 'palm', leaf='#3f7f3a')
    return fin(cv, 'gold', 'gold')


ICONS['hz_garden_of_thutmose'] = hz_garden_of_thutmose


def hz_epic_of_gilgamesh():
    cv = Canvas(1304)
    K.sky(cv, 'night', horizon=0.70, clouds=0.15)
    K.stars(cv, 70, region=lambda x, y: y < 0.55)
    cv.over('#c87a3a', np.clip(1 - np.abs(YN - 0.70) / 0.16, 0, 1) * 0.35)                          # last glow over the plain
    K.pyramid(cv, 0.22, 0.71, 0.40, 0.34, '#3a2a3a', steps=4)
    if WIDE:
        K.pyramid(cv, -0.12, 0.71, 0.22, 0.12, '#2e2234', steps=3); K.pyramid(cv, 1.15, 0.71, 0.18, 0.10, '#2e2234', steps=3)
    ground_band(cv, 0.70, '#4a3626', rough=0.2)
    cv.shape(band(0.80, 1.05), vgrad('#7a4a2a', '#3a2214', 0.80, 1.0), bevel=0.01, shadow=0, outline=0.5)      # table
    # the clay tablet, propped up and lit by the lamp
    tc, ty, ang = 0.60, 0.53, -6
    tab = rot(rrect(0.37, 0.20, 0.83, 0.86, 0.06), ang, tc, ty)
    cv.shape(tab, mottle(cv.rng, '#c9a26a', 0.12, 9), bevel=0.04, depth=1.3, gloss=0.15, shadow=0.55, sh_off=(0.02, 0.02))
    cw = cuneiform(cv.rng, 0.41, 0.25, 0.79, 0.81, rows=9, size=0.034, deg=ang)
    cw = cw * tab
    cv.mul(cw, 0.55)
    cv.add('#fff0c8', np.clip(shift(cw, -0.004, -0.004) - cw, 0, 1) * 0.35)
    cv.mul(rot(rect(0.40, 0.535, 0.80, 0.542), ang, tc, ty) * tab, 0.3)
    cv.mul(tab * np.clip((XN - 0.55) / 0.35, 0, 1), 0.35)                                             # lamp light falls off to the right
    # oil lamp in front
    lx, ly = 0.20, 0.87
    cv.add('#ff9a3a', np.clip(1 - np.sqrt((XN - lx) ** 2 + (YN - ly + 0.1) ** 2) / 0.5, 0, 1) ** 2 * 0.55)
    lamp = union(ell(lx, ly, 0.10, 0.045), poly([(lx + 0.04, ly - 0.035), (lx + 0.16, ly - 0.06), (lx + 0.17, ly - 0.035), (lx + 0.06, ly + 0.03)]))
    cv.shape(lamp, '#b8743a', bevel=0.02, gloss=0.3, shadow=0.4)
    cv.shape(ell(lx - 0.02, ly - 0.02, 0.045, 0.016), '#2a1a10', bevel=0.006, depth=-1, shadow=0, outline=0.3)
    K.flame(cv, lx + 0.165, ly - 0.05, 0.11)
    return fin(cv, 'gold', 'gold')


ICONS['hz_epic_of_gilgamesh'] = hz_epic_of_gilgamesh


def hz_tyrian_purple():
    cv = Canvas(1305)
    K.sky(cv, 'day', horizon=0.50, clouds=0.3)
    K.sea(cv, '#2a7fb0', 0.50, waves=0.5)
    # island city of Tyre on the horizon
    cv.shape(union(rect(0.62, 0.455, 0.96, 0.505), *[rect(x, 0.43, x + 0.035, 0.505) for x in (0.64, 0.74, 0.86, 0.93)]), '#d8c8a8', bevel=0.004, shadow=0, outline=0.35)
    if WIDE:
        cv.shape(union(rect(1.0, 0.465, 1.2, 0.505), rect(1.05, 0.44, 1.08, 0.505)), '#d8c8a8', bevel=0.004, shadow=0, outline=0.35)
    ridge(cv, [(XL, 0.62), (0.0, 0.62), (0.4, 0.60), (0.7, 0.63), (1.0, 0.66), (XR, 0.67)], '#cdb48a', bevel=0.015, shadow=0.15)      # stone quay
    # drying line with purple cloths
    cv.shape(segs([[(0.30, 0.66), (0.30, 0.18)], [(0.92, 0.66), (0.92, 0.17)]], 0.02), '#6a4424', bevel=0.006, shadow=0.3)
    cv.shape(line([(0.29, 0.205), (0.93, 0.195)], 0.008), '#3a2a20', bevel=0, shadow=0.2, outline=0.3)
    for x0, x1, yb, col in ((0.33, 0.52, 0.56, '#6a1f6a'), (0.53, 0.71, 0.50, '#8e2f86'), (0.72, 0.90, 0.58, '#5a1a5e')):
        xs = np.linspace(x0, x1, 7)
        bot = [(x, yb + 0.02 * math.sin(i * 1.9)) for i, x in enumerate(xs[::-1])]
        cl = poly([(x0, 0.20), (x1, 0.198)] + bot, soft=0.8)
        cv.shape(cl, col, bevel=0.02, depth=0.9, gloss=0.25, shadow=0.35)
        cv.mul(segs([[(x, 0.21), (x + 0.004, yb)] for x in np.linspace(x0 + 0.03, x1 - 0.03, 3)], 0.012, soft=2.5) * cl, 0.35)
    # the dye vat and the murex shells
    def vat(x, y, k):
        cv.shape(ell(x, y, 0.25 * k, 0.12 * k), '#bdb19a', bevel=0.03, shadow=0.45, gloss=0.15)
        cv.shape(rect(x - 0.25 * k, y, x + 0.25 * k, y + 0.10 * k), '#a89c86', bevel=0.012, shadow=0, outline=0.5)
        cv.shape(ell(x, y + 0.10 * k, 0.25 * k, 0.06 * k) * band(y + 0.10 * k, 1.1), '#a89c86', bevel=0.012, shadow=0, outline=0.5)
        cv.shape(ell(x, y, 0.205 * k, 0.085 * k), vgrad('#3a0a3a', '#7a1f72', y - 0.08 * k, y + 0.08 * k), bevel=0.012, depth=-1.0, shadow=0, outline=0.6, gloss=0)
        cv.add('#e8a8e8', ell(x - 0.06 * k, y - 0.02 * k, 0.08 * k, 0.02 * k, soft=3) * 0.4)
    if WIDE:
        vat(-0.10, 0.74, 0.6); vat(1.10, 0.80, 0.5)
    vat(0.36, 0.80, 1.0)
    murex(cv, 0.77, 0.84, 0.22, ang=25)
    murex(cv, 0.62, 0.93, 0.13, ang=-10, col='#e2c2a4')
    return fin(cv, 'gold', 'gold')


ICONS['hz_tyrian_purple'] = hz_tyrian_purple


def bee(cv, x, y, s=0.03, ang=0):
    """Tiny honey bee: striped body and pale wings."""
    cv.shape(rot(ell(x, y, s * 0.6, s * 0.36), ang, x, y), '#f2b51e', bevel=s * 0.2, gloss=0.4, shadow=0.2, outline=0.6, ow=0.005)
    cv.mul(rot(segs([[(x + s * k, y - s * 0.4), (x + s * k, y + s * 0.4)] for k in (-0.15, 0.2)], s * 0.16), ang, x, y) * rot(ell(x, y, s * 0.6, s * 0.36), ang, x, y), 0.8)
    cv.add('#e8f4ff', dots([(x - s * 0.15, y - s * 0.5, s * 0.32, s * 0.2), (x + s * 0.2, y - s * 0.55, s * 0.28, s * 0.18)], soft=0.8) * 0.65)


def hz_apiary_of_tel_rehov():
    cv = Canvas(1306)
    K.sky(cv, 'noon', horizon=0.40, clouds=0.25, sun=(0.85, 0.14, 0.045, '#fff2c0'))
    wl = rect(XL, 0.22, XR, 0.42)
    cv.shape(wl, mottle(cv.rng, '#c49a68', 0.14, 10), bevel=0.01, shadow=0.2)                        # courtyard wall
    masonry(cv, wl, XL, XR, 0.22, 0.42, rows=5, bw=0.09, strength=0.25)
    ground_band(cv, 0.415, '#c8a874', rough=0.2)
    if WIDE:
        K.tree(cv, -0.13, 0.50, 0.30, 'round', leaf='#6a8a3a'); K.tree(cv, 1.13, 0.52, 0.28, 'round', leaf='#6a8a3a')
    # block of hives: clay cylinders laid in mud, three rows high
    x0, x1, y0, y1, d = 0.10, 0.78, 0.33, 0.80, 0.08
    cv.shape(poly([(x1, y0), (x1 + d, y0 - d * 0.6), (x1 + d, y1 - d * 0.6), (x1, y1)]), '#8a6040', bevel=0.008, shadow=0.35)
    cv.shape(poly([(x0, y0), (x1, y0), (x1 + d, y0 - d * 0.6), (x0 + d, y0 - d * 0.6)]), '#d2ac7a', bevel=0.008, shadow=0, outline=0.5)
    cv.shape(rect(x0, y0, x1, y1), '#ad8458', bevel=0.012, shadow=0.35)
    ends = [(0.185 + 0.17 * c, 0.41 + 0.155 * r) for r in range(3) for c in range(4)]
    cv.shape(dots([(x, y, 0.074) for x, y in ends]), '#d9b384', bevel=0.02, depth=1.2, gloss=0.2, shadow=0.25)
    cv.mul(union(*[ring(x, y, 0.056, 0.056, 0.008) for x, y in ends]), 0.25)
    cv.shape(dots([(x, y + 0.01, 0.016) for x, y in ends]), '#21140a', bevel=0.006, depth=-1.0, shadow=0, outline=0.4, gloss=0)
    # honey jar in front
    jx, jb = 0.80, 0.93
    jar = union(ell(jx, jb - 0.10, 0.10, 0.10), rect(jx - 0.05, jb - 0.22, jx + 0.05, jb - 0.16), rect(jx - 0.04, jb - 0.02, jx + 0.04, jb))
    cv.shape(jar, '#c2793a', bevel=0.03, gloss=0.4, shadow=0.45)
    cv.shape(ell(jx, jb - 0.22, 0.065, 0.02), '#e8a028', bevel=0.006, shadow=0, outline=0.5, gloss=0.6)
    cv.shape(poly([(jx - 0.05, jb - 0.215), (jx - 0.03, jb - 0.215), (jx - 0.035, jb - 0.12), (jx - 0.045, jb - 0.13)], soft=1.2), '#f0a820', bevel=0.006, gloss=0.8, shadow=0, outline=0.3)
    for x, y, a in ((0.46, 0.20, 20), (0.70, 0.15, -15), (0.92, 0.36, 30), (0.27, 0.88, 10), (0.44, 0.49, -20), (0.60, 0.88, 0)):
        bee(cv, x, y, 0.05, a)
    return fin(cv, 'gold', 'gold')


ICONS['hz_apiary_of_tel_rehov'] = hz_apiary_of_tel_rehov


def hz_royal_game_of_ur():
    cv = Canvas(1307)
    K.interior(cv, '#2a140c', '#7a4222', cy=0.55)
    c, x0, y0 = 0.096, 0.116, 0.30
    cells = [(i, r) for i in range(8) for r in range(3) if i not in (4, 5) or r == 1]
    rose = {(0, 0), (0, 2), (3, 1), (6, 0), (6, 2)}

    def cell(i, r, pad=0.0):
        return (x0 + i * c + pad, y0 + r * c + pad, x0 + (i + 1) * c - pad, y0 + (r + 1) * c - pad)
    body = union(*[rect(*cell(i, r, -0.012)) for i, r in cells])
    cv.shape(shift(body, 0, 0.03), '#3a1e10', bevel=0.01, shadow=0.55, sh_off=(0.02, 0.03))       # board thickness
    cv.shape(body, '#20307a', bevel=0.012, gloss=0.3, shadow=0)                                        # lapis inlay
    tiles = union(*[rect(*cell(i, r, 0.008)) for i, r in cells])
    cv.shape(tiles, '#f0e6cf', bevel=0.008, gloss=0.3, shadow=0, outline=0.4)
    rm, dm = [], []
    for i, r in cells:
        ax, ay = x0 + (i + 0.5) * c, y0 + (r + 0.5) * c
        if (i, r) in rose:
            rm.append(union(*[ell(ax + 0.022 * math.cos(a), ay + 0.022 * math.sin(a), 0.014) for a in np.arange(0, 6.28, 0.785)]))
        else:
            dm.append(dots([(ax + dx, ay + dy, 0.010) for dx, dy in ((0, 0), (-0.022, -0.022), (0.022, -0.022), (-0.022, 0.022), (0.022, 0.022))]))
    cv.shape(union(*rm), '#c0392b', bevel=0.006, gloss=0.3, shadow=0, outline=0.45)
    cv.over('#20307a', union(*dm) * 0.85)
    cv.over('#f2c84a', dots([(x0 + (i + 0.5) * c, y0 + (r + 0.5) * c, 0.009) for i, r in rose]))
    # counters on the board and in front, pyramid dice
    for x, y, col in ((x0 + 2.5 * c, y0 + 1.5 * c, '#f2eee4'), (x0 + 6.5 * c, y0 + 1.5 * c, '#1c1c22'), (0.62, 0.79, '#1c1c22'), (0.80, 0.84, '#f2eee4'), (0.70, 0.91, '#f2eee4')) + \
            (((-0.12, 0.62, '#1c1c22'), (-0.04, 0.70, '#1c1c22'), (-0.15, 0.76, '#1c1c22'), (1.06, 0.56, '#f2eee4'), (1.14, 0.64, '#f2eee4')) if WIDE else ()):
        cv.shape(ell(x, y, 0.045, 0.036), col, bevel=0.016, gloss=0.5, shadow=0.45)
        cv.over(mix(col, '#808080', 0.5), dots([(x + dx, y + dy, 0.006) for dx, dy in ((0, 0), (-0.02, 0), (0.02, 0), (0, -0.016), (0, 0.016))]) * 0.8)
    for x, y, s in ((0.22, 0.86, 0.10), (0.38, 0.81, 0.085), (0.34, 0.93, 0.08)) + (((1.08, 0.84, 0.09),) if WIDE else ()):
        cv.shape(poly([(x - s * 0.6, y + s * 0.3), (x, y - s * 0.6), (x + s * 0.6, y + s * 0.3)]), '#e8dcc0', bevel=0.012, gloss=0.3, shadow=0.45)
        cv.flat(poly([(x, y - s * 0.6), (x + s * 0.6, y + s * 0.3), (x + s * 0.1, y + s * 0.3)]), '#8a7a5a', 0.6)
        cv.over('#1a1a20', ell(x, y - s * 0.48, s * 0.09))
    return fin(cv, 'gold', 'gold')


ICONS['hz_royal_game_of_ur'] = hz_royal_game_of_ur


def hz_nebra_sky_disc():
    cv = Canvas(1308)
    K.space(cv, '#0c1838', neb='#1f3a5a', nstars=60)
    cx, cy, r = 0.53, 0.545, 0.375
    disc = ell(cx, cy, r)
    cv.glow(disc, '#5fc0a0', 0.05, 0.4)
    cv.shape(disc, mottle(cv.rng, '#2f8a72', 0.3, 8, col2='#1a4f4a'), bevel=0.05, depth=1.3, gloss=0.3, shadow=0.6, sh_off=(0.02, 0.03))
    cv.mul(ring(cx, cy, r - 0.012, r - 0.012, 0.006), 0.3)
    gold = '#f2c24a'
    cv.shape(ell(0.36, 0.56, 0.105), gold, bevel=0.03, gloss=0.7, shadow=0.3)                        # sun / full moon
    cv.shape(sub(ell(0.71, 0.40, 0.105), ell(0.765, 0.365, 0.095)), gold, bevel=0.025, gloss=0.7, shadow=0.3)   # crescent
    st = [(0.50, 0.28), (0.535, 0.305), (0.485, 0.325), (0.52, 0.35), (0.555, 0.335), (0.495, 0.365), (0.535, 0.38),     # Pleiades
          (0.26, 0.40), (0.37, 0.31), (0.44, 0.44), (0.27, 0.70), (0.42, 0.72), (0.62, 0.52), (0.72, 0.58), (0.79, 0.50), (0.64, 0.25), (0.53, 0.47)]
    cv.shape(dots([(x, y, 0.016) for x, y in st]), gold, bevel=0.006, gloss=0.6, shadow=0.25, outline=0.4)
    cv.shape(arc(cx, cy, r - 0.035, r - 0.035, -48, 42, 0.03), gold, bevel=0.01, gloss=0.6, shadow=0.25)   # horizon arc
    cv.mul(arc(cx, cy, r - 0.035, r - 0.035, 138, 228, 0.03), 0.35)                                      # the lost one
    boat = arc(0.60, 0.72, 0.12, 0.055, 15, 165, 0.024)                                                # sun boat, low on the rim
    cv.shape(boat, gold, bevel=0.01, gloss=0.6, shadow=0.25)
    cv.mul(segs([[(0.60 + 0.12 * math.cos(math.radians(a)), 0.72 + 0.055 * math.sin(math.radians(a))),
                  (0.60 + 0.12 * math.cos(math.radians(a)), 0.72 + 0.055 * math.sin(math.radians(a)) + 0.012)] for a in range(35, 150, 16)], 0.004) * boat, 0.5)
    cv.mul(dots([(cx + (r - 0.012) * math.cos(a), cy + (r - 0.012) * math.sin(a), 0.006) for a in np.linspace(0, 6.28, 40, endpoint=False)]), 0.6)
    return fin(cv, 'gold', 'gold')


ICONS['hz_nebra_sky_disc'] = hz_nebra_sky_disc


def wheel(cv, cx, cy, r, col='#5a3a22', spokes=6, w=0.02):
    """Light spoked chariot wheel."""
    cv.shape(ring(cx, cy, r, r, w * 1.4), col, bevel=0.008, gloss=0.3, shadow=0.35)
    cv.shape(segs([[(cx - r * math.cos(a), cy - r * math.sin(a)), (cx + r * math.cos(a), cy + r * math.sin(a))] for a in np.arange(0, math.pi, math.pi / (spokes / 2))], w * 0.6),
             col, bevel=0.004, shadow=0.2, outline=0.5)
    cv.shape(ell(cx, cy, r * 0.2), lighten(col, 0.2), bevel=0.008, gloss=0.4, shadow=0.2)


def hz_stables_of_kikkuli():
    cv = Canvas(1309)
    K.sky(cv, 'day', horizon=0.56, clouds=0.35)
    K.hills(cv, 0.40, '#9a8a64', 0.06, seed_scale=2)
    K.hills(cv, 0.48, '#a8875a', 0.04)
    ground_band(cv, 0.55, '#b8995e', rough=0.2)
    # the long stone stable with stall openings
    sx0, sx1 = (0.05, 0.95) if not WIDE else (-0.22, 1.22)
    st = rect(sx0, 0.33, sx1, 0.60)
    cv.shape(st, mottle(cv.rng, '#cdb592', 0.12, 10), bevel=0.012, shadow=0.35)
    masonry(cv, st * band(0.47, 0.60), sx0, sx1, 0.47, 0.60, rows=3, bw=0.08, strength=0.25)
    cv.shape(rect(sx0 - 0.02, 0.31, sx1 + 0.02, 0.345), '#8a6a44', bevel=0.008, shadow=0.3)
    cv.shape(dots([(x, 0.328, 0.011) for x in np.arange(sx0 + 0.02, sx1, 0.06)]), '#6a4a2c', bevel=0.004, shadow=0, outline=0.4)
    doors = [x for x in np.arange(-0.22, 1.25, 0.20) if sx0 + 0.04 < x < sx1 - 0.04]
    cv.shape(union(*[rect(x - 0.055, 0.39, x + 0.055, 0.60) for x in doors]), '#24180f', bevel=0.008, depth=-1.0, shadow=0, outline=0.5, gloss=0)
    for i, x in enumerate(doors):
        hm = horse(x + 0.075, 0.60, 0.22, parts=('neck', 'head', 'ear'))
        cv.shape(hm * rect(x - 0.055, 0.39, x + 0.055, 0.60), ('#7a4a2a', '#d8c8b0', '#4a3428')[i % 3], bevel=0.01, shadow=0, outline=0.4)
    # chariot hitched to a horse
    cv.shape(line([(0.27, 0.735), (0.78, 0.65)], 0.016), '#6a4424', bevel=0.004, shadow=0.25)
    cv.shape(horse(0.63, 0.94, 0.44, flip=True), '#8a4a26', bevel=0.03, depth=1.2, gloss=0.3, shadow=0.45)
    cv.shape(horse(0.63, 0.94, 0.44, flip=True, parts=('tail',)), '#2a1a12', bevel=0.01, shadow=0, outline=0.4)
    cv.shape(stick(0.75, 0.56, 0.88, 0.67, [(0, 0.04), (1, 0.03)]), '#2a1a12', bevel=0.008, shadow=0, outline=0.4)      # mane
    cv.shape(poly([(0.12, 0.59), (0.32, 0.59), (0.31, 0.73), (0.15, 0.73)]), '#b07a3a', bevel=0.014, gloss=0.3, shadow=0.35)
    cv.mul(segs([[(0.15, y), (0.31, y)] for y in (0.635, 0.68)], 0.006) * rect(0.12, 0.59, 0.32, 0.73), 0.3)
    wheel(cv, 0.23, 0.79, 0.135)
    return fin(cv, 'gold', 'gold')


ICONS['hz_stables_of_kikkuli'] = hz_stables_of_kikkuli


def hz_babylonian_kitchen():
    cv = Canvas(1310)
    K.interior(cv, '#3a2214', '#a8683a', cx=0.5, cy=0.62)
    wl = band(-0.1, 0.70)
    masonry(cv, wl, XL, XR, 0.0, 0.70, rows=8, bw=0.13, strength=0.18)
    ground_band(cv, 0.70, '#7a5236', rough=0.15)
    # domed clay oven with a glowing mouth
    ov = union(ell(0.22, 0.70, 0.17, 0.25) * band(0.40, 0.70), rect(0.05, 0.69, 0.39, 0.73))
    cv.shape(ov, mottle(cv.rng, '#b5733e', 0.15, 10), bevel=0.06, depth=1.1, gloss=0.15, shadow=0.4)
    mouth = union(ell(0.22, 0.64, 0.065, 0.06), rect(0.155, 0.64, 0.285, 0.70))
    cv.glow(mouth, '#ff8a2c', 0.05, 0.9)
    cv.shape(mouth, vgrad('#ffd25a', '#e2481a', 0.58, 0.70), bevel=0.012, depth=-1.0, shadow=0, outline=0.6, gloss=0)
    # bronze cauldron over the fire
    px, py = 0.60, 0.66
    cv.add('#ff8a2c', np.clip(1 - np.sqrt((XN - px) ** 2 + (YN - 0.82) ** 2) / 0.35, 0, 1) ** 2 * 0.6)
    for dx in (-0.10, 0.0, 0.10):
        K.flame(cv, px + dx, 0.90, 0.10 + (0.03 if dx == 0 else 0))
    pot = union(ell(px, py, 0.21, 0.17) * band(py, 1.0), rect(px - 0.21, py - 0.01, px + 0.21, py + 0.01))
    cv.shape(pot, '#9a6a32', bevel=0.05, depth=1.2, gloss=0.6, shadow=0.4)
    cv.shape(ring(px, py, 0.205, 0.05, 0.022), '#c8954a', bevel=0.01, gloss=0.6, shadow=0)
    cv.shape(ell(px, py, 0.19, 0.04), '#8a4a1c', bevel=0.008, depth=-0.8, shadow=0, outline=0.4, gloss=0)
    cv.shape(dots([(px - 0.08, py - 0.005, 0.022, 0.012), (px + 0.04, py + 0.01, 0.018, 0.01), (px + 0.11, py - 0.008, 0.014, 0.008)]), '#c86a2a', bevel=0.005, gloss=0.8, shadow=0, outline=0.3)
    K.puff(cv, px - 0.02, py - 0.10, 0.06, n=4, col='#efe6dc', drift=(0.03, -0.05), a=0.55)
    # herbs, onions and the little recipe tablet
    cv.shape(segs([[(0.82, 0.08), (0.82, 0.22)]], 0.008), '#5a3a22', bevel=0, shadow=0.2, outline=0.3)
    herbs = union(*[rot(ell(0.82 + 0.09 * math.sin(math.radians(a)), 0.22 + 0.09 * math.cos(math.radians(a)), 0.022, 0.075), a, 0.82, 0.22) for a in (-28, -12, 4, 20, 34)])
    cv.shape(herbs, '#5f8a3a', bevel=0.012, gloss=0.2, shadow=0.3)
    cv.shape(ell(0.82, 0.225, 0.03, 0.014), '#c0392b', bevel=0.004, shadow=0, outline=0.4)
    for x, y in ((0.86, 0.86), (0.93, 0.92), (0.80, 0.93)):
        cv.shape(union(ell(x, y, 0.045, 0.04), poly([(x - 0.012, y - 0.03), (x, y - 0.075), (x + 0.012, y - 0.03)])), '#b05a6a', bevel=0.016, gloss=0.5, shadow=0.35)
    tb = rot(rrect(0.08, 0.78, 0.25, 0.93, 0.02), 8, 0.165, 0.855)
    cv.shape(tb, '#c9a26a', bevel=0.014, gloss=0.15, shadow=0.45)
    cv.mul(cuneiform(cv.rng, 0.10, 0.80, 0.23, 0.91, rows=4, size=0.018, deg=8) * tb, 0.5)
    return fin(cv, 'gold', 'gold')


ICONS['hz_babylonian_kitchen'] = hz_babylonian_kitchen


def disc_wheel(cv, cx, cy, r, col='#a8743e', thick=0.03):
    """Solid plank wheel seen face-on, with its rim thickness, plank seams and a square axle hole."""
    cv.shape(ell(cx + thick, cy + thick * 0.3, r * 0.97, r), darken(col, 0.4), bevel=0.01, shadow=0.45)
    face = ell(cx, cy, r * 0.97, r)
    cv.shape(face, mottle(cv.rng, col, 0.14, 12), bevel=r * 0.12, depth=1.1, gloss=0.25, shadow=0)
    cv.mul(segs([[(cx + k * r, cy - r), (cx + k * r * 1.05, cy + r)] for k in (-0.62, -0.3, 0.33, 0.6)], 0.004, soft=1.5) * face, 0.25)   # grain
    cv.mul(segs([[(cx - r * 0.12, cy - r), (cx - r * 0.12, cy + r)], [(cx + r * 0.12, cy - r), (cx + r * 0.12, cy + r)]], max(0.005, r * 0.035)) * face, 0.5)
    cv.shape(rect(cx - r * 0.13, cy - r * 0.13, cx + r * 0.13, cy + r * 0.13), '#4a3020', bevel=r * 0.04, depth=1.2, shadow=0.3, gloss=0.3)


def hz_ljubljana_wheel():
    cv = Canvas(1311)
    K.sky(cv, 'dawn', horizon=0.56, clouds=0.4)
    K.hills(cv, 0.44, '#5a6a7a', 0.04, seed_scale=2)
    cv.over(vgrad('#9ab0b8', '#4a6a72', 0.50, 0.72), band(0.50, 1.02, 1.0))                          # the marsh lake
    cv.add('#ffffff', segs([[(x, 0.55 + 0.04 * (i % 3)), (x + 0.12, 0.55 + 0.04 * (i % 3))] for i, x in enumerate(np.linspace(XMIN, XMAX, 13))], 0.005, soft=1.5) * 0.3)
    # pile dwellings on stilts
    for x, s in ((0.18, 0.18), (0.42, 0.14), (0.86, 0.17)) + (((-0.15, 0.17), (1.12, 0.15)) if WIDE else ()):
        cv.shape(segs([[(x + k * s * 0.4, 0.475), (x + k * s * 0.4, 0.545)] for k in (-1, -0.33, 0.33, 1)], 0.008), '#4a3424', bevel=0, shadow=0.1, outline=0.3)
        cv.shape(rect(x - s * 0.55, 0.465, x + s * 0.55, 0.48), '#6a4a30', bevel=0.004, shadow=0.15, outline=0.4)
        K.hut(cv, x, 0.468, s, wallc='#9a7a52', roofc='#b89a5a')
    ridge(cv, [(XL, 0.70), (0.0, 0.69), (0.3, 0.665), (0.6, 0.675), (1.0, 0.70), (XR, 0.71)], '#6a6a3a', bevel=0.02, shadow=0.15)
    reeds(cv, 0.06, 0.74, 0.30, 5, 0.05)
    if WIDE:
        reeds(cv, -0.18, 0.74, 0.32, 6, 0.07); reeds(cv, 1.17, 0.76, 0.3, 6, 0.07)
    # the cart behind, the great wheel with its axle in front
    cv.shape(rect(0.60, 0.60, 0.94, 0.69), '#8a5e34', bevel=0.012, gloss=0.2, shadow=0.35)
    cv.mul(segs([[(0.60, 0.63), (0.94, 0.63)], [(0.60, 0.66), (0.94, 0.66)]], 0.004) * rect(0.60, 0.60, 0.94, 0.69), 0.35)
    cv.shape(line([(0.60, 0.665), (0.48, 0.73)], 0.018), '#6a4424', bevel=0.005, shadow=0.25)
    disc_wheel(cv, 0.80, 0.745, 0.095, thick=0.015)
    cv.shape(stick(0.10, 0.70, 0.74, 0.60, [(0, 0.032), (1, 0.030)]), '#7a5432', bevel=0.012, gloss=0.3, shadow=0.35)  # axle
    disc_wheel(cv, 0.40, 0.63, 0.25)
    cv.shape(rect(0.36, 0.61, 0.44, 0.65), '#7a5432', bevel=0.012, gloss=0.3, shadow=0)
    reeds(cv, 0.86, 0.96, 0.26, 4, 0.05)
    return fin(cv, 'gold', 'gold')


ICONS['hz_ljubljana_wheel'] = hz_ljubljana_wheel


def hz_dholavira():
    cv = Canvas(1312)
    K.sky(cv, 'noon', horizon=0.32, clouds=0.2, sun=(0.86, 0.12, 0.04, '#fff4c8'))
    ground_band(cv, 0.31, '#d8b87e', rough=0.2)
    # citadel wall with bastions and houses peeping over it
    cv.shape(dots([(x, 0.255, 0.035, 0.03) for x in np.arange(XMIN, XMAX, 0.09)], soft=0.8) * band(0.2, 0.27), '#c8a070', bevel=0.008, shadow=0.1, outline=0.3)
    wl = rect(XL, 0.24, XR, 0.38)
    cv.shape(wl, mottle(cv.rng, '#d7b58a', 0.12, 10), bevel=0.01, shadow=0.3)
    masonry(cv, wl, XL, XR, 0.24, 0.38, rows=4, bw=0.06, strength=0.2)
    cv.shape(union(*[rect(x - 0.035, 0.215, x + 0.035, 0.385) for x in np.arange(-0.23, XR, 0.24)]), '#e2c398', bevel=0.01, shadow=0.3)
    cv.shape(rect(0.465, 0.30, 0.535, 0.385), '#3a2618', bevel=0.006, depth=-1, shadow=0, outline=0.4, gloss=0)
    ground_band(cv, 0.38, '#cfae74', rough=0.2)
    # the great stepped reservoir: tiers descending to the water
    tiers = 4
    for k in range(tiers + 1):
        yt = 0.45 + 0.04 * k
        xa, xb = 0.10 + 0.045 * k, 0.90 - 0.045 * k
        m = poly([(xa, yt), (xb, yt), (xb + 0.28 - 0.02 * k, 1.05), (xa - 0.28 + 0.02 * k, 1.05)], soft=0.8)
        if k < tiers:
            cv.shape(m, mottle(cv.rng, mix('#d6b68a', '#8a6e4c', k / tiers), 0.12, 14), bevel=0.006, shadow=0.25, outline=0.45, gloss=0.05)
            masonry(cv, m * band(yt, yt + 0.04), XL, XR, yt, yt + 0.04, rows=1, bw=0.07, strength=0.25)
        else:
            cv.shape(m, vgrad('#4f9a92', '#1c4a52', yt, 1.0), bevel=0.01, depth=-1, shadow=0.2, outline=0.5, gloss=0)
            cv.add('#ffffff', segs([[(0.30 + 0.12 * i, 0.70 + 0.07 * (i % 2)), (0.40 + 0.12 * i, 0.70 + 0.07 * (i % 2))] for i in range(4)], 0.006, soft=1.5) * m * 0.45)
    cv.shape(union(*[rect(0.45, 0.45 + 0.04 * k, 0.55, 0.47 + 0.04 * k) for k in range(tiers)]), '#e6cfa2', bevel=0.004, shadow=0.3, outline=0.45)  # stair flight
    cv.shape(band(0.93, 1.05), mottle(cv.rng, '#c8a87c', 0.14, 12), bevel=0.012, shadow=0.4, outline=0.5)        # near parapet
    masonry(cv, band(0.93, 1.05), XL, XR, 0.93, 1.0, rows=2, bw=0.08, strength=0.25)
    return fin(cv, 'gold', 'gold')


ICONS['hz_dholavira'] = hz_dholavira


# ====================================================================== ANCIENT BUILDINGS
def hz_pathfinders_lodge():
    cv = Canvas(1313)
    K.sky(cv, 'day', horizon=0.62, clouds=0.4)
    K.mountains(cv, 0.52, '#7a8aa0', n=3, height=0.22)
    K.hills(cv, 0.56, '#5f8a52', 0.05)
    ground_band(cv, 0.66, '#7a9a4a', rough=0.25)
    # the timber lodge
    lx, lb = 0.36, 0.84
    wl = rect(lx - 0.24, lb - 0.27, lx + 0.24, lb)
    cv.shape(wl, '#8a5a34', bevel=0.012, shadow=0.4)
    cv.shape(segs([[(lx - 0.25, y), (lx + 0.25, y)] for y in np.arange(lb - 0.25, lb, 0.045)], 0.036), '#9a6a3c', bevel=0.012, depth=1.3, gloss=0.2, shadow=0, outline=0.45)
    cv.shape(poly([(lx - 0.31, lb - 0.25), (lx, lb - 0.50), (lx + 0.31, lb - 0.25)]), '#6a5a3a', bevel=0.03, depth=1.3, shadow=0.35)
    cv.mul(segs([[(lx + k * 0.06, lb - 0.47 + abs(k) * 0.012), (lx + k * 0.12, lb - 0.27)] for k in (-2, -1, 0, 1, 2)], 0.006) * poly([(lx - 0.31, lb - 0.25), (lx, lb - 0.50), (lx + 0.31, lb - 0.25)]), 0.3)
    cv.shape(rect(lx - 0.05, lb - 0.17, lx + 0.05, lb), '#24160c', bevel=0.006, depth=-1, shadow=0, outline=0.5, gloss=0)
    # staff leaning on the wall, bedroll on the ground
    cv.shape(stick(lx + 0.15, lb + 0.01, lx + 0.25, lb - 0.40, [(0, 0.016), (1, 0.02)]), '#c9a46a', bevel=0.006, gloss=0.3, shadow=0.35)
    br = rrect(0.50, 0.83, 0.70, 0.90, 0.035)
    cv.shape(br, '#b8452c', bevel=0.025, depth=1.3, gloss=0.2, shadow=0.4)
    cv.shape(ell(0.70, 0.865, 0.022, 0.036), '#d86a4a', bevel=0.01, shadow=0, outline=0.5)
    cv.mul(ring(0.70, 0.865, 0.011, 0.018, 0.004), 0.5)
    cv.shape(segs([[(0.55, 0.825), (0.55, 0.905)], [(0.645, 0.825), (0.645, 0.905)]], 0.012), '#4a3020', bevel=0.003, shadow=0, outline=0.4)
    # way-marker post with notches, a red rag and a small cairn
    px = 0.82
    cv.shape(dots([(px - 0.04, 0.88, 0.045, 0.03), (px + 0.04, 0.885, 0.04, 0.028), (px, 0.855, 0.035, 0.026)]), '#9a958a', bevel=0.012, shadow=0.35)
    cv.shape(rect(px - 0.025, 0.36, px + 0.025, 0.86), '#7a5432', bevel=0.012, gloss=0.2, shadow=0.4)
    cv.shape(poly([(px - 0.025, 0.40), (px + 0.11, 0.42), (px + 0.025, 0.46)]), '#e8d8a8', bevel=0.008, shadow=0.3)   # pointing arm
    cv.mul(segs([[(px - 0.025, y), (px + 0.01, y + 0.01)] for y in (0.52, 0.56, 0.60)], 0.007), 0.6)
    cv.shape(poly([(px + 0.02, 0.48), (px + 0.09, 0.50), (px + 0.075, 0.535), (px + 0.02, 0.51)], soft=1.0), '#c0392b', bevel=0.006, shadow=0.2)
    return fin(cv, 'bronze')


ICONS['hz_pathfinders_lodge'] = hz_pathfinders_lodge


def hz_war_galley_slip():
    cv = Canvas(1314)
    K.sky(cv, 'dawn', horizon=0.50, clouds=0.4, sun=(0.80, 0.42, 0.06, '#ffe0a0'))
    K.sea(cv, '#3a5a8a', 0.50, waves=0.55)
    ridge(cv, [(XL, 0.60), (0.0, 0.62), (0.3, 0.70), (0.6, 0.80), (0.85, 0.90), (1.0, 0.96), (XR, 1.0)], '#d8b47a', bevel=0.02, shadow=0.2)
    if WIDE:
        K.tree(cv, -0.14, 0.62, 0.30, 'pine', leaf='#3f6a3a')
    ang, cx, cy = -12, 0.5, 0.60
    slope = lambda x: 0.70 + (x - 0.5) * 0.2126
    # wooden slipway: rail on cross sleepers running down into the water
    cv.shape(segs([[(x - 0.02, slope(x) + 0.005), (x + 0.03, slope(x) + 0.03)] for x in np.arange(-0.2, 1.3, 0.09)], 0.022), '#5a3a22', bevel=0.004, shadow=0.25, outline=0.5)
    cv.shape(stick(XL, slope(XL), XR, slope(XR), [(0, 0.03), (1, 0.03)]), '#8a5e34', bevel=0.01, gloss=0.2, shadow=0.35)
    # the galley: tarred hull, painted strake, oar-ports, eye and bronze ram
    hull = [(0.08, 0.37), (0.12, 0.45), (0.17, 0.55), (0.84, 0.555), (0.88, 0.50), (0.905, 0.56), (0.89, 0.62), (0.86, 0.675),
            (0.78, 0.69), (0.25, 0.69), (0.15, 0.645), (0.09, 0.50), (0.055, 0.38)]
    hm = poly(rp(hull, ang, cx, cy), soft=1.0)
    cv.shape(hm, '#2e2a28', bevel=0.022, depth=1.2, gloss=0.35, shadow=0.45)
    strake = poly(rp([(0.16, 0.555), (0.86, 0.555), (0.87, 0.59), (0.17, 0.59)], ang, cx, cy))
    cv.shape(strake * hm, '#c0392b', bevel=0.006, shadow=0, outline=0.3)
    cv.over('#0c0a0a', dots([(x, y, 0.011) for x, y in rp([(0.24 + 0.075 * i, 0.625) for i in range(8)], ang, cx, cy)]) * 0.9)
    ex, ey = rp([(0.80, 0.605)], ang, cx, cy)[0]
    cv.shape(ell(ex, ey, 0.024, 0.016), '#f2ead8', bevel=0.004, shadow=0, outline=0.5)
    cv.over('#141414', ell(ex + 0.004, ey, 0.009))
    cv.shape(poly(rp([(0.85, 0.635), (0.985, 0.66), (0.85, 0.685)], ang, cx, cy)), '#c98a3a', bevel=0.01, gloss=0.7, shadow=0.3)
    cv.shape(line(rp([(0.30, 0.55), (0.30, 0.30)], ang, cx, cy), 0.016), '#6a4424', bevel=0.004, shadow=0.25)        # stub mast
    cv.shape(line(rp([(0.12, 0.30), (0.62, 0.30)], ang, cx, cy), 0.014), '#7a5030', bevel=0.004, shadow=0.25)        # lowered yard
    return fin(cv, 'bronze')


ICONS['hz_war_galley_slip'] = hz_war_galley_slip


def hz_specimen_house():
    cv = Canvas(1315)
    K.interior(cv, '#4a2c18', '#b8845a', cx=0.55, cy=0.40)
    masonry(cv, band(-0.1, 0.88), XL, XR, 0.0, 0.88, rows=9, bw=0.14, strength=0.16)
    ground_band(cv, 0.88, '#6a4a30', rough=0.15)
    for y in (0.44, 0.74):                                                          # two plank shelves
        cv.shape(rect(XL, y, XR, y + 0.035), '#7a5030', bevel=0.01, gloss=0.2, shadow=0.45)
    # top shelf: jars, a scallop and a jar of feathers
    cv.shape(union(ell(0.22, 0.37, 0.065, 0.075), rect(0.19, 0.27, 0.25, 0.32), rect(0.20, 0.42, 0.24, 0.445)), '#b8643a', bevel=0.02, gloss=0.4, shadow=0.4)
    cv.shape(ell(0.22, 0.27, 0.04, 0.012), '#8a4a2a', bevel=0.004, shadow=0, outline=0.4)
    sc = pie(0.42, 0.44, 0.10, 200, 340)
    cv.shape(union(sc, rect(0.40, 0.40, 0.44, 0.44)), '#f0c8a8', bevel=0.014, gloss=0.4, shadow=0.4)
    cv.mul(segs([[(0.42, 0.435), (0.42 + 0.10 * math.cos(math.radians(a)), 0.44 + 0.10 * math.sin(math.radians(a)))] for a in range(210, 340, 18)], 0.005) * sc, 0.35)
    for a, col in ((-18, '#3a6ab8'), (2, '#e8e0d0'), (20, '#c0392b')):
        fx, fy = 0.66 + 0.25 * math.sin(math.radians(a)) * 0.4, 0.36
        tip = (0.66 + 0.24 * math.sin(math.radians(a)), 0.36 - 0.24 * math.cos(math.radians(a)))
        cv.shape(stick(0.66, 0.36, tip[0], tip[1], [(0, 0.008), (0.3, 0.05), (0.8, 0.045), (1, 0.01)], soft=1.0), col, bevel=0.012, gloss=0.3, shadow=0.3)
        cv.mul(line([(0.66, 0.36), tip], 0.004), 0.4)
    cv.shape(union(ell(0.66, 0.40, 0.055, 0.045), rect(0.625, 0.355, 0.695, 0.40)), '#d8c8a0', bevel=0.016, gloss=0.4, shadow=0.4)
    cv.shape(ell(0.84, 0.40, 0.06, 0.045), '#7a8a6a', bevel=0.018, gloss=0.4, shadow=0.4)
    # bottom shelf: board of pressed leaves, conch, little jars
    cv.shape(rot(rect(0.12, 0.50, 0.44, 0.735), 4, 0.28, 0.62), '#e8dcbc', bevel=0.01, shadow=0.45)
    for x, y, s, a in ((0.21, 0.62, 0.18, -40), (0.35, 0.61, 0.16, -60)):
        lf = X.leaf(x, y, s, ang=a)
        cv.shape(lf, '#6a9a3a' if x < 0.3 else '#a8902a', bevel=0.008, gloss=0.1, shadow=0.15, outline=0.4)
    cv.shape(union(ell(0.60, 0.70, 0.08, 0.045), poly([(0.66, 0.68), (0.74, 0.71), (0.66, 0.73)])), '#f2d8b8', bevel=0.016, gloss=0.5, shadow=0.4)
    cv.mul(segs([[(0.55, 0.69), (0.65, 0.68)], [(0.55, 0.71), (0.65, 0.71)]], 0.005), 0.3)
    for x, h, col in ((0.80, 0.10, '#5a7aa0'), (0.89, 0.07, '#b8643a')):
        cv.shape(union(ell(x, 0.74 - h * 0.45, 0.04, h * 0.45), rect(x - 0.018, 0.74 - h - 0.01, x + 0.018, 0.74 - h * 0.6)), col, bevel=0.012, gloss=0.4, shadow=0.4)
    return fin(cv, 'bronze')


ICONS['hz_specimen_house'] = hz_specimen_house


if __name__ == '__main__':
    from sheet import run
    run('icons_h1b', 'h1b', procs=6)
