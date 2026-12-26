"""Horizons round 2, batch LD: twelve leader portraits and four civilization emblems.

Every leader is painted in the art of his or her own culture and age (terracotta, limestone relief, rock relief,
copperplate engraving, Mughal and Persian miniature, Maya vase, azulejo tiles, Scythian gold, thangka, stained glass,
Benin brass).  Portraits render in PAINT_MODE=portrait (352 x 452, visible x 0.11 .. 0.89); the civilizations render
in PAINT_MODE=flag (white emblem on black) and PAINT_MODE=icon (the 64 px civilization button).

Layout of the module: generic helpers -> stylised heads (profile / frontal / three-quarter) -> medium finishes ->
portraits -> civilizations -> ICONS.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paint import *            # Canvas, masks, gradients, fin, WIDE, XMIN, XMAX, MODE ...
from paint import _p           # normalised -> pixel point list
import kit as K
import kit_people as KP

XL, XR = XMIN - 0.06, XMAX + 0.06


# ====================================================================== generic helpers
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
        if len(pts) >= 3:
            d.polygon(_p(pts), fill=255)
    return _mask(im, soft)


def dots(dd, soft=0.6):
    """Many ellipses in one mask: items are (x, y, r) or (x, y, rx, ry)."""
    im, d = _img()
    for it in dd:
        x, y, rx = it[0], it[1], it[2]
        ry = it[3] if len(it) > 3 else rx
        d.ellipse([X0 + (x - rx) * U, (y - ry) * U, X0 + (x + rx) * U, (y + ry) * U], fill=255)
    return _mask(im, soft)


def strokes(ss, w, closed=False, soft=0.6):
    """Many polylines of one width (round joints and caps) in one mask."""
    im, d = _img()
    ww = max(1, int(round(w * U)))
    r = w * U / 2.0
    for pts in ss:
        P = _p(pts)
        if closed:
            P = P + [P[0]]
        d.line(P, fill=255, width=ww, joint='curve')
        if r >= 1.0:
            for (x, y) in P:
                d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    return _mask(im, soft)


def brush(pts, w, w_end=0.25, soft=0.6):
    """Calligraphic stroke along an open polyline: full width w in the middle, tapering to w*w_end at both ends."""
    n = len(pts)
    if n < 2:
        return Z()
    L = [0.0]
    for i in range(1, n):
        L.append(L[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
    tot = max(1e-6, L[-1])
    left, right = [], []
    for i in range(n):
        a = pts[max(0, i - 1)]
        b = pts[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = max(1e-9, math.hypot(dx, dy))
        nx, ny = -dy / ln, dx / ln
        t = L[i] / tot
        ww = w * (w_end + (1 - w_end) * math.sin(math.pi * t)) / 2
        left.append((pts[i][0] + nx * ww, pts[i][1] + ny * ww))
        right.append((pts[i][0] - nx * ww, pts[i][1] - ny * ww))
    return poly(left + right[::-1], soft)


def cr(pts, n=6, closed=True):
    """Catmull-Rom spline through the points (repeat a point to make a corner)."""
    P = list(pts)
    m = len(P)
    out = []
    segs_ = range(m) if closed else range(m - 1)
    for i in segs_:
        p0 = P[(i - 1) % m] if closed else P[max(i - 1, 0)]
        p1 = P[i]
        p2 = P[(i + 1) % m] if closed else P[i + 1]
        p3 = P[(i + 2) % m] if closed else P[min(i + 2, m - 1)]
        for k in range(n):
            t = k / float(n)
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    if not closed:
        out.append(tuple(P[-1]))
    return out


def tf(pts, cx, cy, s, flip=False, ang=0.0):
    """Local (u, v) points -> picture: scale s, optional mirror (u -> -u) and rotation (deg, CCW on screen)."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    out = []
    for u, v in pts:
        if flip:
            u = -u
        x, y = u * ca + v * sa, -u * sa + v * ca
        out.append((cx + s * x, cy + s * y))
    return out


def mirror(pts, cx=0.5):
    return [(2 * cx - x, y) for x, y in pts]


def sym(half, cx=0.5):
    """Close a left half-outline (top to bottom) into a symmetric polygon about x = cx."""
    return list(half) + mirror(half[::-1], cx)


def arcpts(cx, cy, rx, ry, a0, a1, n=24):
    """Points on an ellipse arc, angles in degrees clockwise on screen from +x."""
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def sdist(m):
    """Signed distance in pixels to the 0.5 contour of a mask (positive inside)."""
    inside = m > 0.5
    return ndi.distance_transform_edt(inside) - ndi.distance_transform_edt(~inside)


def edge(m, w):
    """Anti-aliased line of width w (units) centred on the outline of mask m."""
    sd = sdist(m)
    return np.clip(w * U / 2.0 - np.abs(sd) + 0.5, 0, 1).astype(np.float32)


def inner_edge(m, w):
    """Band of width w just inside the outline of m."""
    sd = sdist(m)
    return (np.clip(w * U - sd + 0.5, 0, 1) * np.clip(sd + 0.5, 0, 1)).astype(np.float32)


def grow(m, w):
    """Dilate (w > 0) or erode (w < 0) a mask by w units."""
    sd = sdist(m)
    return np.clip(sd + w * U + 0.5, 0, 1).astype(np.float32)


def lum(img):
    return img[..., 0] * 0.3 + img[..., 1] * 0.55 + img[..., 2] * 0.15


def ink(cv, m, col='#1a120c', a=1.0):
    cv.over(col, m * a)


def frame_rect(x0, y0, x1, y1, w):
    return sub(rect(x0, y0, x1, y1), rect(x0 + w, y0 + w, x1 - w, y1 - w))


VX0, VX1 = XMIN, XMAX            # visible x range (portrait: 0.1106 .. 0.8894)


# ====================================================================== stylised heads
def almond(cx, cy, w, h, tilt=0.0, inner_drop=0.0, n=14):
    """Almond eye outline (frontal convention). tilt raises the outer (right-hand) corner; inner_drop lowers the
    left-hand corner.  Returns points."""
    x0, x1 = cx - w / 2, cx + w / 2
    y0, y1 = cy + inner_drop - tilt / 2, cy + tilt / 2
    up, lo = [], []
    for i in range(n + 1):
        t = i / float(n)
        x = x0 + (x1 - x0) * t
        yb = y0 + (y1 - y0) * t
        up.append((x, yb - h * math.sin(math.pi * t) ** 0.8 * (1.0 + 0.25 * (t - 0.5))))
        lo.append((x, yb + h * 0.75 * math.sin(math.pi * t) ** 1.1))
    return up + lo[::-1][1:-1]


def profile_pts(nose=1.0, slope=0.0, chin=0.0, lip=1.0, brow=0.0, jaw=0.0, back=0.0):
    """Head + neck outline in profile facing LEFT, local units (crown v=-0.5 .. chin v~0.45, face front u~-0.38)."""
    nz = 0.11 * nose
    P = [
        (0.20 + back * 0.3, 0.70), (0.22 + back * 0.3, 0.42), (0.36 + back, 0.22), (0.42 + back, -0.02),
        (0.34 + back * 0.7, -0.30), (0.12, -0.48), (-0.12 + slope * 0.6, -0.50),
        (-0.30 + slope * 1.1, -0.38), (-0.37 + slope * 0.55, -0.20), (-0.385 - brow, -0.10),
        (-0.36, -0.05), (-0.36 - nz * 0.45, 0.03), (-0.36 - nz, 0.12), (-0.36 - nz, 0.12),
        (-0.36 - nz * 0.55, 0.165), (-0.375, 0.175), (-0.375, 0.175),
        (-0.385 - 0.012 * lip, 0.21), (-0.365, 0.237), (-0.375 - 0.012 * lip, 0.265), (-0.35, 0.305),
        (-0.36 - chin, 0.37), (-0.33 - chin * 0.8, 0.43), (-0.24 + jaw, 0.46), (-0.15, 0.52), (-0.13, 0.70),
    ]
    return cr(P, 5, closed=True)


def profile_feats(nose=1.0, eye='front'):
    """Feature anchors for profile_pts (facing left, local units)."""
    return dict(eye=(-0.235, -0.025), brow=[(-0.33, -0.10), (-0.24, -0.125), (-0.14, -0.10)],
                mouth=[(-0.37, 0.237), (-0.30, 0.245)], nostril=[(-0.38, 0.13), (-0.34, 0.15), (-0.37, 0.16)],
                ear=(0.08, 0.02), jaw=[(0.06, 0.25), (-0.06, 0.38), (-0.24, 0.45)])


def front_pts(wf=0.36, wc=0.40, wj=0.30, chin=0.12):
    """Frontal face + neck outline, local units (forehead top v=-0.42 .. chin v=0.45)."""
    half = [(0.0, -0.46), (-wf * 0.62, -0.42), (-wf, -0.25), (-wc, -0.02), (-wc * 0.96, 0.12), (-wj, 0.30),
            (-chin, 0.44), (0.0, 0.47)]
    pts = half + [(-x, y) for x, y in half[::-1][1:-1]]
    return cr(pts, 6, closed=True)


def threeq_pts(turn=1.0):
    """Three-quarter face outline turned towards the picture LEFT (flip for right), local units."""
    P = [(0.02, -0.50), (-0.24, -0.45), (-0.36, -0.28), (-0.385, -0.12), (-0.355, -0.05), (-0.375, 0.04),
         (-0.35, 0.18), (-0.29, 0.31), (-0.20, 0.41), (-0.10, 0.45), (0.02, 0.43), (0.18, 0.34), (0.32, 0.18),
         (0.39, 0.0), (0.41, -0.18), (0.34, -0.38), (0.20, -0.48)]
    return cr(P, 6, closed=True)


def threeq_feats():
    return dict(eye_near=(0.04, -0.03), eye_far=(-0.27, -0.03), mid=-0.15, nose_tip=(-0.22, 0.17),
                mouth=(-0.12, 0.29), ear=(0.36, 0.02))


# ====================================================================== medium finishes
def hatch_lines(angle, period, phase=0.0):
    """0..1 periodic ramp across lines at `angle` degrees (0 = horizontal lines)."""
    a = math.radians(angle)
    t = (-XN * math.sin(a) + YN * math.cos(a)) / period + phase
    return np.abs((t % 1.0) - 0.5) * 2.0     # 0 on the line centre, 1 between lines


def engrave(L, angle=35.0, period=0.0085, levels=(0.82, 0.55, 0.30)):
    """Copperplate hatching from a tone map L (1 = paper, 0 = black): parallel lines thickening with darkness,
    cross-hatching below levels[1] and a third direction below levels[2].  Returns ink 0..1."""
    px = 1.0 / U
    out = Z()
    dark = np.clip(1.0 - L, 0, 1)
    for k, (ang, lev) in enumerate(((angle, levels[0]), (angle + 70, levels[1]), (angle - 50, levels[2]))):
        r = hatch_lines(ang, period * (1.0 + 0.12 * k))
        width = np.clip((lev - L) / max(1e-3, lev) * 0.9, 0, 0.75)      # fraction of the period inked
        line_ = np.clip((width - r) / (2.0 * px / period) + 0.5, 0, 1)
        out = np.maximum(out, line_ * (L < lev))
    return out


def plaster(cv, rng, amt=0.08, cracks=8, col='#3a2a1a', area=None):
    """Fresco / stone wear: mottled tone, pits and fine cracks."""
    n = noise(rng, 6, 4) - 0.5
    cv.img = np.clip(cv.img * (1 + n[..., None] * amt * 2), 0, 1)
    pts_ = [(VX0 + rng.random() * (VX1 - VX0), rng.random(), 0.0012 + rng.random() * 0.0022) for _ in range(260)]
    pits = dots(pts_) * (noise(rng, 4, 2) > 0.4)
    if area is not None:
        pits = pits * area
    cv.mul(pits, 0.30)
    cv.add('#fff6e6', np.clip(shift(pits, 0.0015, 0.0015) - pits, 0, 1) * 0.15)
    cl = []
    for _ in range(cracks):
        x, y = VX0 + rng.random() * (VX1 - VX0), rng.random()
        a = rng.random() * 6.28
        pts = [(x, y)]
        for _ in range(int(8 + rng.random() * 14)):
            a += (rng.random() - 0.5) * 1.3
            x += math.cos(a) * 0.012
            y += math.sin(a) * 0.012
            pts.append((x, y))
        cl.append(pts)
    m = strokes(cl, 0.0016)
    if area is not None:
        m = m * area
    cv.over(col, m * 0.45)
    cv.add('#ffffff', shift(m, -0.0015, -0.0015) * 0.12)


# ====================================================================== head test (dev only)
def _test_heads():
    cv = Canvas(3)
    cv.fill('#d9cdb4')
    # profiles
    for i, (cx, prm) in enumerate(((0.27, dict()), (0.50, dict(nose=1.5, slope=0.18, lip=1.6)),
                                   (0.73, dict(nose=1.3, brow=0.02, chin=0.02)))):
        pts = tf(profile_pts(**prm), cx, 0.17, 0.2, flip=(i == 2))
        m = poly(pts)
        cv.flat(m, '#c88a5a')
        f = profile_feats()
        cv.flat(strokes([pts], 0.004, closed=True), '#2a1a10')
        e = tf([f['eye']], cx, 0.17, 0.2, flip=(i == 2))[0]
        ep = almond(e[0], e[1], 0.032, 0.011)
        cv.flat(poly(ep), '#f4ecd8')
        cv.flat(ell(e[0] - 0.002, e[1] + 0.001, 0.007), '#1a120c')
        cv.flat(strokes([ep], 0.0025, closed=True), '#1a120c')
    # frontal
    for i, (cx, prm) in enumerate(((0.3, dict()), (0.7, dict(wc=0.44, wj=0.36, chin=0.16)))):
        pts = tf(front_pts(**prm), cx, 0.45, 0.2)
        cv.flat(poly(pts), '#b06a3a')
        cv.flat(strokes([pts], 0.004, closed=True), '#2a1a10')
        for sx in (-1, 1):
            ep = almond(cx + sx * 0.035, 0.445, 0.035, 0.012, tilt=0.004 * sx)
            cv.flat(poly(ep), '#f4ecd8')
            cv.flat(strokes([ep], 0.0025, closed=True), '#1a120c')
    # three-quarter
    for i, cx in enumerate((0.3, 0.7)):
        pts = tf(threeq_pts(), cx, 0.75, 0.2, flip=(i == 1))
        cv.flat(poly(pts), '#e0b090')
        cv.flat(strokes([pts], 0.004, closed=True), '#2a1a10')
    return fin(cv)


# ====================================================================== relief / sculpture helpers
def relief(cv, m, col, h=0.007, sh=0.5, gloss=0.06, amb=0.55, depth=1.2, grad=0.06):
    """Raised carved form lit from the top left, casting a short shadow on the ground."""
    cv.shape(m, col, bevel=h, depth=depth, gloss=gloss, shadow=sh, sh_off=(h * 0.6, h * 0.9), sh_blur=h * 0.6,
             outline=0, ambient=amb, grad=grad)


def groove(cv, m, dark=0.5, light=0.3, lc='#fff2dc', off=0.0018):
    """Incised line: dark floor plus a lit lower-right wall."""
    cv.mul(m, dark)
    cv.add(lc, np.clip(shift(m, off, off * 1.3) - m, 0, 1) * light)


def tesserae(cv, area, colour_fn, size, rng, grout='#2a2420', jit=0.25, gap=0.18):
    """Mosaic: fill `area` with small square stones; colour_fn(x, y, rng) -> colour string per stone."""
    cv.flat(area, grout)
    ys, xs = np.where(area > 0.5)
    if not len(ys):
        return
    x0 = (xs.min() - X0) / float(U)
    x1 = (xs.max() - X0) / float(U)
    y0, y1 = ys.min() / float(U), ys.max() / float(U)
    groups = {}
    yy = y0
    row = 0
    while yy < y1 + size:
        xx = x0 - (size * 0.5 if row % 2 else 0)
        while xx < x1 + size:
            cx, cy = xx + size / 2, yy + size / 2
            px, py = int(X0 + cx * U), int(cy * U)
            if 0 <= px < W and 0 <= py < H and area[py, px] > 0.5:
                g = size * gap / 2
                j = size * jit
                q = [(xx + g + (rng.random() - .5) * j, yy + g + (rng.random() - .5) * j),
                     (xx + size - g + (rng.random() - .5) * j, yy + g + (rng.random() - .5) * j),
                     (xx + size - g + (rng.random() - .5) * j, yy + size - g + (rng.random() - .5) * j),
                     (xx + g + (rng.random() - .5) * j, yy + size - g + (rng.random() - .5) * j)]
                groups.setdefault(colour_fn(cx, cy, rng), []).append(q)
            xx += size
        yy += size
        row += 1
    for col, qq in groups.items():
        m = polys(qq) * area
        cv.shape(m, col, bevel=size * 0.25, depth=0.8, gloss=0.25, shadow=0, outline=0, grad=0, ambient=0.7)


def stag_pts():
    """Kostromskaya-style recumbent stag facing RIGHT, legs folded under, head stretched forward, antlers sweeping
    back along the whole body as a row of S-curled tines.  Local units: ~1.4 wide, ~1.07 tall (antler tips -0.78 ..
    folded hooves 0.29).  Returns (body polygon, ear polygon, list of antler polygons)."""
    body = cr([(-0.52, -0.06), (-0.58, 0.06), (-0.55, 0.20), (-0.42, 0.27), (-0.22, 0.28), (-0.04, 0.29), (-0.04, 0.29),
               (0.02, 0.24), (0.14, 0.25), (0.32, 0.27), (0.52, 0.29), (0.52, 0.29), (0.50, 0.21), (0.42, 0.13), (0.44, 0.0),
               (0.50, -0.10), (0.58, -0.17), (0.68, -0.19), (0.80, -0.21), (0.80, -0.21), (0.79, -0.27), (0.68, -0.33),
               (0.57, -0.36), (0.48, -0.33), (0.40, -0.24), (0.28, -0.13), (0.10, -0.10), (-0.20, -0.10)], 5)
    ear = cr([(0.50, -0.33), (0.40, -0.43), (0.33, -0.46), (0.40, -0.36), (0.47, -0.29)], 4)
    beam = [(0.56, -0.35), (0.44, -0.46), (0.28, -0.52), (0.08, -0.52), (-0.12, -0.49), (-0.30, -0.43), (-0.46, -0.32),
            (-0.55, -0.18)]
    ant = [brush_pts(beam, 0.10, 0.55)]
    bases = [(0.38, -0.50), (0.18, -0.53), (-0.02, -0.51), (-0.21, -0.46), (-0.38, -0.38)]
    for i, (tx, ty) in enumerate(bases):
        h = 0.27 - i * 0.02
        tine = [(tx, ty), (tx - 0.02, ty - h * 0.50), (tx + 0.03, ty - h * 0.92), (tx + 0.11, ty - h * 0.98),
                (tx + 0.145, ty - h * 0.72), (tx + 0.10, ty - h * 0.56)]
        ant.append(brush_pts(tine, 0.095, 0.40))
    return body, ear, ant


def brush_pts(pts, w, w_end=0.25):
    """Polygon points of a tapered stroke (see brush)."""
    pts = cr(pts, 4, closed=False)
    n = len(pts)
    L = [0.0]
    for i in range(1, n):
        L.append(L[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
    tot = max(1e-6, L[-1])
    left, right = [], []
    for i in range(n):
        a = pts[max(0, i - 1)]
        b = pts[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = max(1e-9, math.hypot(dx, dy))
        nx, ny = -dy / ln, dx / ln
        t = L[i] / tot
        ww = w * (w_end + (1 - w_end) * (1 - t) ** 0.6) / 2
        left.append((pts[i][0] + nx * ww, pts[i][1] + ny * ww))
        right.append((pts[i][0] - nx * ww, pts[i][1] - ny * ww))
    return left + right[::-1]


def stag_mask(cx, cy, s, flip=False):
    body, ear, ant = stag_pts()
    pp = [tf(body, cx, cy, s, flip=flip), tf(ear, cx, cy, s, flip=flip)] + [tf(a, cx, cy, s, flip=flip) for a in ant]
    return pp


def stag_lines(cx, cy, s, flip=False):
    """Incised inner lines of the stag (folded legs, shoulder, haunch) as polylines, and the eye position."""
    L = [cr([(-0.42, 0.27), (-0.30, 0.13), (-0.42, 0.0)], 4, closed=False),        # haunch
         cr([(-0.30, 0.20), (-0.14, 0.23), (-0.04, 0.24)], 4, closed=False),        # hind leg folded forward
         cr([(0.38, 0.13), (0.22, 0.08), (0.12, 0.18)], 4, closed=False),           # shoulder
         cr([(0.14, 0.22), (0.32, 0.23), (0.48, 0.25)], 4, closed=False)]           # front leg folded forward
    return [tf(p, cx, cy, s, flip=flip) for p in L], tf([(0.63, -0.29)], cx, cy, s, flip=flip)[0]


# ====================================================================== 1. UR-NAMMU - limestone relief
def hz_ur_nammu():
    cv = Canvas(2101)
    rng = cv.rng
    STONE, GROUND = '#e0d5bb', '#a99a7c'
    LAPIS, SHELL, RED = '#23408f', '#efe8d6', '#a8412c'
    cv.fill(GROUND)
    n = noise(rng, 7, 4)
    cv.img = np.clip(cv.img * (0.9 + 0.2 * n[..., None]), 0, 1)
    hx, hy, s = 0.44, 0.275, 0.25

    def Lp(pts):
        return tf(pts, hx, hy, s, flip=True)

    # --- registers: frame lines of the stele
    relief(cv, rect(XL, 0.855, XR, 0.872), STONE, h=0.004, sh=0.4)
    # --- cuneiform panel behind the head
    pan = rect(0.15, 0.07, 0.305, 0.31)
    cv.mul(pan, 0.06)
    rows = []
    for r in range(8):
        y = 0.085 + r * 0.028
        rows.append([(0.155, y + 0.022), (0.30, y + 0.022)])
        x = 0.16 + rng.random() * 0.01
        while x < 0.29:
            k = rng.integers(0, 3)
            if k == 0:      # horizontal wedge
                wedge = [(x, y + 0.006), (x + 0.016, y + 0.01), (x, y + 0.014)]
                x += 0.02
            elif k == 1:    # vertical wedge
                wedge = [(x, y + 0.002), (x + 0.008, y + 0.002), (x + 0.004, y + 0.019)]
                x += 0.012
            else:           # oblique
                wedge = [(x, y + 0.003), (x + 0.010, y + 0.006), (x + 0.012, y + 0.017)]
                x += 0.016
            rows.append(None)
            groove(cv, poly(wedge), 0.45, 0.35)
    groove(cv, strokes([r_ for r_ in rows if r_], 0.0014), 0.35, 0.2)
    # --- crescent of Nanna
    cres = sub(ell(0.765, 0.165, 0.055), ell(0.765, 0.135, 0.05))
    relief(cv, cres, STONE, h=0.008)
    cv.over(SHELL, grow(cres, -0.006) * 0.35)
    # --- ziggurat of Ur
    zx = 0.80
    tiers = [(0.155, 0.775, 0.855), (0.12, 0.705, 0.775), (0.085, 0.645, 0.705), (0.045, 0.60, 0.645)]
    for hw, y0, y1 in tiers:
        relief(cv, poly([(zx - hw, y1), (zx - hw + 0.012, y0), (zx + hw - 0.012, y0), (zx + hw, y1)]), STONE, h=0.005, sh=0.45)
        # recessed buttresses
        bb = []
        xx = zx - hw + 0.02
        while xx < zx + hw - 0.02:
            bb.append([(xx, y0 + 0.012), (xx, y1 - 0.006)])
            xx += 0.018
        groove(cv, strokes(bb, 0.0016), 0.35, 0.2)
    stair = poly([(zx - 0.012, 0.855), (zx - 0.008, 0.645), (zx + 0.008, 0.645), (zx + 0.012, 0.855)])
    relief(cv, stair, lighten(STONE, 0.1), h=0.003, sh=0.3)
    sl = [[(zx - 0.011, y), (zx + 0.011, y)] for y in np.arange(0.66, 0.85, 0.012)]
    groove(cv, strokes(sl, 0.0012), 0.3, 0.1)
    # --- basket of bricks on the back shoulder
    bask = poly(cr([(0.175, 0.385), (0.33, 0.37), (0.335, 0.385), (0.31, 0.50), (0.21, 0.505), (0.18, 0.40)], 4))
    relief(cv, bask, STONE, h=0.007)
    weave = []
    for i in range(9):
        weave.append([(0.185 + i * 0.016, 0.39), (0.20 + i * 0.013, 0.50)])
    for j in range(5):
        y = 0.405 + j * 0.02
        weave.append([(0.185 + j * 0.004, y), (0.325 - j * 0.004, y - 0.002)])
    groove(cv, strokes(weave, 0.0014) * grow(bask, -0.004), 0.4, 0.2)
    bricks = []
    for i in range(4):
        bx = 0.19 + i * 0.034
        bricks.append([(bx, 0.385), (bx + 0.03, 0.383), (bx + 0.03, 0.362), (bx, 0.364)])
    relief(cv, polys(bricks), mix(STONE, RED, 0.35), h=0.004)
    # --- torso: frontal shoulders, robe over the back shoulder
    torso = poly(cr([(0.235, 0.545), (0.265, 0.495), (0.35, 0.468), (0.50, 0.466), (0.60, 0.48), (0.645, 0.525),
                     (0.64, 0.68), (0.63, 0.90), (0.27, 0.90), (0.25, 0.70)], 5))
    relief(cv, torso, STONE, h=0.016, sh=0.5)
    groove(cv, strokes([cr([(0.52, 0.565), (0.57, 0.595), (0.62, 0.59)], 4, closed=False)], 0.0022), 0.35, 0.25)
    edge_l = [(0.40, 0.466), (0.47, 0.52), (0.55, 0.60), (0.60, 0.68), (0.645, 0.74)]
    robe = poly([(0.18, 0.48), (0.30, 0.462)] + edge_l + [(0.68, 0.76), (0.68, 0.93), (0.18, 0.93)]) * torso
    relief(cv, robe, lighten(STONE, 0.03), h=0.008, sh=0.55)
    hem = strokes([[(x - 0.012, y + 0.012) for x, y in edge_l]], 0.02) * robe
    relief(cv, hem, lighten(STONE, 0.06), h=0.005, sh=0.3)
    fr = []
    for i in range(22):
        t = i / 21.0
        x = 0.40 + (0.645 - 0.40) * t
        y = 0.466 + (0.74 - 0.466) * t
        fr.append([(x - 0.006, y + 0.006), (x - 0.017, y + 0.019)])
    groove(cv, strokes(fr, 0.0015) * hem, 0.45, 0.25)
    tl = []
    for yy in (0.70, 0.785):
        tl.append([(0.27, yy), (0.62, yy + 0.02)])
        for xx in np.arange(0.275, 0.62, 0.011):
            yb = yy + (xx - 0.27) / 0.35 * 0.02
            tl.append([(xx, yb + 0.004), (xx + 0.001, yb + 0.03)])
    groove(cv, strokes(tl, 0.0014) * grow(robe, -0.004) * (1 - grow(hem, 0.006)), 0.4, 0.22)
    groove(cv, strokes([cr([(0.27, 0.53), (0.33, 0.58), (0.42, 0.64)], 4, closed=False),
                        cr([(0.28, 0.60), (0.36, 0.64), (0.47, 0.68)], 4, closed=False)], 0.0018) * robe, 0.35, 0.2)
    # --- bare front arm raised, fist on the shaft of the pick
    arm = union(poly(cr([(0.595, 0.495), (0.645, 0.50), (0.66, 0.60), (0.655, 0.72), (0.615, 0.73), (0.60, 0.62)], 4)),
                poly(cr([(0.615, 0.73), (0.64, 0.66), (0.665, 0.60), (0.70, 0.59), (0.705, 0.64), (0.66, 0.74)], 4)))
    # pick: shaft and bronze head
    shaft = rect(0.664, 0.33, 0.688, 0.855)
    relief(cv, shaft, STONE, h=0.006)
    pick = poly(cr([(0.645, 0.335), (0.66, 0.318), (0.70, 0.316), (0.76, 0.33), (0.815, 0.37), (0.815, 0.37),
                    (0.76, 0.356), (0.70, 0.352), (0.66, 0.355)], 3))
    relief(cv, pick, lighten(STONE, 0.05), h=0.007, sh=0.55)
    groove(cv, strokes([[(0.662, 0.322), (0.662, 0.352)], [(0.69, 0.32), (0.69, 0.352)]], 0.0018), 0.4, 0.2)
    relief(cv, arm, STONE, h=0.010)
    fist = poly(cr([(0.655, 0.575), (0.70, 0.565), (0.71, 0.60), (0.695, 0.635), (0.66, 0.632), (0.65, 0.60)], 4))
    relief(cv, fist, STONE, h=0.007)
    groove(cv, strokes([[(0.668, 0.585 + k * 0.014), (0.70, 0.583 + k * 0.014)] for k in range(3)], 0.0014), 0.4, 0.2)
    # --- head
    head = poly(Lp(profile_pts(nose=1.15, brow=0.012, chin=0.01)))
    relief(cv, head, STONE, h=0.010, sh=0.5)
    ear = Lp(cr([(0.04, -0.06), (0.11, -0.07), (0.13, 0.04), (0.08, 0.12), (0.04, 0.10)], 5))
    relief(cv, poly(ear), STONE, h=0.004, sh=0.25)
    groove(cv, strokes([Lp([(0.10, -0.03), (0.07, 0.02), (0.09, 0.07)])], 0.0022), 0.45, 0.2)
    # beard with rows of curls
    beard_pts = Lp(cr([(0.02, -0.15), (0.02, 0.05), (0.07, 0.30), (0.10, 0.62), (0.08, 1.02), (0.04, 1.12),
                       (-0.36, 1.12), (-0.42, 1.04), (-0.44, 0.72), (-0.42, 0.40), (-0.37, 0.285), (-0.31, 0.215),
                       (-0.22, 0.12), (-0.10, 0.0)], 5))
    beard = poly(beard_pts)
    relief(cv, beard, STONE, h=0.010, sh=0.6)
    inb = grow(beard, -0.003)
    # tiers of wavy strands, each ending in a tight curl (Ur III court style)
    st, tiers = [], []
    for r, v0 in enumerate((0.30, 0.47, 0.64, 0.81, 0.98)):
        tiers.append(Lp([(-0.46, v0), (0.12, v0)]))
        uu = -0.42 + (0.025 if r % 2 else 0.0)
        while uu < 0.10:
            st.append(Lp(cr([(uu, v0 + 0.01), (uu + 0.022, v0 + 0.05), (uu - 0.005, v0 + 0.10), (uu + 0.02, v0 + 0.135),
                             (uu + 0.045, v0 + 0.13), (uu + 0.04, v0 + 0.105)], 3, closed=False)))
            uu += 0.06
    groove(cv, strokes(st, 0.0017) * inb, 0.42, 0.28)
    groove(cv, strokes(tiers, 0.0022) * inb, 0.4, 0.25)
    cheek = []
    for i in range(5):
        u = -0.27 + i * 0.065
        cheek.append(Lp(cr([(u + 0.06, 0.12 - i * 0.03), (u + 0.04, 0.18), (u + 0.055, 0.24), (u + 0.04, 0.29)], 3, closed=False)))
    groove(cv, strokes(cheek, 0.0016) * inb, 0.35, 0.2)
    # moustache
    mou = poly(Lp(cr([(-0.375, 0.178), (-0.25, 0.15), (-0.10, 0.18), (-0.20, 0.215), (-0.38, 0.205)], 4)))
    relief(cv, mou, STONE, h=0.005, sh=0.4)
    groove(cv, strokes([Lp([(-0.36, 0.19), (-0.24, 0.175), (-0.13, 0.19)])], 0.0016), 0.4, 0.2)
    # cap: dome and thick rolled brim
    dome = poly(Lp(arcpts(0.0, -0.30, 0.42, 0.26, 180, 360) + [(0.42, -0.28), (-0.42, -0.28)]))
    relief(cv, dome, STONE, h=0.012, sh=0.45)
    brim = poly(Lp(cr([(-0.45, -0.34), (-0.46, -0.215), (0.0, -0.185), (0.46, -0.235), (0.47, -0.35), (0.0, -0.37)], 5)))
    relief(cv, brim, lighten(STONE, 0.05), h=0.014, sh=0.55)
    groove(cv, strokes([Lp(cr([(-0.44, -0.28), (0.0, -0.265), (0.46, -0.295)], 5, closed=False))], 0.0016), 0.3, 0.2)
    # eye: shell, lapis and bitumen inlay, frontal in profile; inlaid lapis brow
    e = Lp([(-0.215, -0.03)])[0]
    ep = almond(e[0], e[1], 0.038, 0.0105)
    cv.flat(grow(poly(ep), 0.0025), '#1b1712')
    cv.shape(poly(ep), SHELL, bevel=0.004, gloss=0.4, shadow=0, outline=0, grad=0)
    cv.shape(ell(e[0] + 0.004, e[1] + 0.001, 0.0075), LAPIS, bevel=0.003, gloss=0.5, shadow=0, outline=0, grad=0)
    cv.flat(ell(e[0] + 0.004, e[1] + 0.001, 0.003), '#0c0f1f')
    brow = brush(Lp(cr([(-0.355, -0.105), (-0.24, -0.135), (-0.08, -0.12)], 5, closed=False)), 0.012, 0.45)
    cv.shape(brow, LAPIS, bevel=0.004, gloss=0.35, shadow=0.3, outline=0, grad=0)
    hb = [Lp([(-0.32 + i * 0.04, -0.125 + 0.005 * i * 0.3), (-0.30 + i * 0.04, -0.105)]) for i in range(7)]
    cv.over('#11204a', strokes(hb, 0.0013) * brow * 0.8)
    groove(cv, strokes([Lp([(-0.385, 0.237), (-0.33, 0.247)])], 0.0018), 0.5, 0.2)
    groove(cv, strokes([Lp([(-0.38, 0.135), (-0.335, 0.15), (-0.35, 0.165)])], 0.0016), 0.45, 0.2)
    # --- Standard-of-Ur mosaic band and border
    def lapis_fn(x, y, r):
        if r.random() < 0.06:
            return '#3a5aa8'
        return LAPIS if r.random() < 0.8 else '#1c3478'
    tesserae(cv, rect(XL, 0.885, XR, 0.965), lambda x, y, r: (SHELL if (abs(((x - 0.5) / 0.04) % 2 - 1) < 0.5 and 0.9 < y < 0.95
                                                                 and abs(((x - 0.5) / 0.04) % 2 - 1) + abs((y - 0.925) / 0.025) < 0.9)
                                                                else lapis_fn(x, y, r)), 0.012, rng)
    cv.flat(rect(XL, 0.872, XR, 0.885), RED)
    cv.flat(rect(XL, 0.965, XR, 0.975), RED)
    brd = sub(rect(XL, -0.1, XR, 1.1), rect(VX0 + 0.03, 0.03, VX1 - 0.03, 0.975))
    tesserae(cv, brd, lambda x, y, r: lapis_fn(x, y, r) if r.random() > 0.12 else SHELL, 0.012, rng)
    cv.flat(edge(rect(VX0 + 0.03, 0.03, VX1 - 0.03, 0.975), 0.006), RED)
    plaster(cv, rng, 0.05, 5, '#5a4a36', area=rect(VX0 + 0.034, 0.034, VX1 - 0.034, 0.87))
    return fin(cv)


# ====================================================================== 2. PUDUHEPA - Hittite rock relief
def hz_puduhepa():
    cv = Canvas(2102)
    rng = cv.rng
    ROCK, FIG, GOLDM = '#a87b4e', '#c19468', '#b08a3e'
    cv.fill(ROCK)
    n = noise(rng, 5, 5)
    cv.img = np.clip(cv.img * (0.78 + 0.4 * n[..., None]), 0, 1)
    strata = (np.sin((YN * 38 + n * 6)) * 0.5 + 0.5)
    cv.mul(strata * 0.08)
    hx, hy, s = 0.50, 0.36, 0.215

    def Lp(pts):
        return tf(pts, hx, hy, s)

    # --- winged sun disc
    wing = []
    for side in (-1, 1):
        pts = [(0.5 + side * 0.03, 0.058), (0.5 + side * 0.15, 0.045), (0.5 + side * 0.27, 0.052),
               (0.5 + side * 0.24, 0.07), (0.5 + side * 0.14, 0.088), (0.5 + side * 0.03, 0.085)]
        wing.append(pts)
    wm = polys(wing)
    relief(cv, wm, GOLDM, h=0.006, sh=0.55)
    fe = []
    for side in (-1, 1):
        for i in range(9):
            x = 0.5 + side * (0.05 + i * 0.024)
            fe.append([(x, 0.054 - 0.003 * (i / 8.0)), (x + side * 0.008, 0.078 - i * 0.002)])
    groove(cv, strokes(fe, 0.0016) * wm, 0.5, 0.25)
    relief(cv, ell(0.5, 0.068, 0.034), GOLDM, h=0.01, sh=0.55, gloss=0.2)
    groove(cv, ring(0.5, 0.068, 0.022, 0.022, 0.003), 0.45, 0.3)
    # --- Luwian hieroglyphs in front of her face
    glyph = []
    glyph.append(polys([[(0.18, 0.17), (0.20, 0.17), (0.20, 0.205), (0.26, 0.205), (0.26, 0.218), (0.25, 0.218),
                         (0.25, 0.245), (0.238, 0.245), (0.238, 0.218), (0.196, 0.218), (0.196, 0.245), (0.18, 0.245)]]))
    glyph.append(sub(ell(0.22, 0.29, 0.032), ell(0.232, 0.276, 0.028)))
    glyph.append(polys([[(0.18, 0.37), (0.205, 0.33), (0.23, 0.37)], [(0.235, 0.37), (0.255, 0.335), (0.275, 0.37)]]))
    for gm in glyph:
        relief(cv, gm, FIG, h=0.005, sh=0.5)
    # --- veil falling down the back
    veil = poly(cr([(0.53, 0.15), (0.60, 0.16), (0.645, 0.25), (0.69, 0.43), (0.735, 0.64), (0.77, 0.83),
                    (0.80, 1.02), (0.60, 1.02), (0.61, 0.80), (0.60, 0.60), (0.575, 0.45), (0.56, 0.30)], 5))
    relief(cv, veil, FIG, h=0.012, sh=0.6)
    vf = [[(0.60 + i * 0.03, 0.30 + i * 0.05), (0.62 + i * 0.035, 0.6 + i * 0.03), (0.63 + i * 0.04, 1.0)] for i in range(4)]
    groove(cv, strokes([cr(v, 5, closed=False) for v in vf], 0.0022) * grow(veil, -0.006), 0.45, 0.25)
    # --- robe
    robe = poly(cr([(0.435, 0.49), (0.39, 0.54), (0.37, 0.64), (0.355, 0.80), (0.335, 1.02), (0.665, 1.02),
                    (0.655, 0.78), (0.635, 0.57), (0.59, 0.49), (0.52, 0.475)], 5))
    relief(cv, robe, FIG, h=0.013, sh=0.65)
    folds = [cr([(0.40 + i * 0.05, 0.70), (0.39 + i * 0.055, 0.85), (0.38 + i * 0.06, 1.0)], 4, closed=False) for i in range(6)]
    groove(cv, strokes(folds, 0.0022) * grow(robe, -0.005) * band(0.70, 1.1), 0.4, 0.25)
    belt = poly([(0.36, 0.625), (0.645, 0.62), (0.648, 0.675), (0.358, 0.68)]) * robe
    relief(cv, belt, lighten(FIG, 0.08), h=0.006, sh=0.5)
    groove(cv, strokes([[(0.36, 0.65), (0.645, 0.647)]], 0.0018) * belt, 0.4, 0.2)
    # back arm: sleeve to the jug
    arm2 = poly(cr([(0.55, 0.50), (0.60, 0.54), (0.57, 0.66), (0.50, 0.725), (0.42, 0.745), (0.40, 0.705),
                    (0.48, 0.665), (0.52, 0.58)], 5))
    relief(cv, arm2, FIG, h=0.011, sh=0.6)
    # Hittite beak-spouted jug, held by its handle
    jug = union(poly(cr([(0.335, 0.66), (0.375, 0.69), (0.385, 0.75), (0.36, 0.805), (0.31, 0.815), (0.27, 0.79),
                         (0.262, 0.74), (0.285, 0.69)], 5)),
                poly(cr([(0.29, 0.695), (0.275, 0.655), (0.245, 0.60), (0.215, 0.575), (0.212, 0.585), (0.235, 0.62),
                         (0.255, 0.675), (0.268, 0.72)], 3)))
    relief(cv, jug, FIG, h=0.011, sh=0.6)
    handle = arc(0.385, 0.71, 0.03, 0.035, -80, 80, 0.008)
    relief(cv, handle, FIG, h=0.004, sh=0.5)
    groove(cv, strokes([cr([(0.27, 0.74), (0.32, 0.725), (0.38, 0.74)], 4, closed=False),
                        cr([(0.268, 0.765), (0.32, 0.75), (0.382, 0.765)], 4, closed=False)], 0.0018), 0.45, 0.2)
    drip = dots([(0.208, 0.60, 0.004), (0.205, 0.625, 0.0035), (0.203, 0.65, 0.003)])
    relief(cv, drip, FIG, h=0.002, sh=0.4)
    hand2 = poly(cr([(0.395, 0.70), (0.43, 0.695), (0.435, 0.73), (0.41, 0.745), (0.39, 0.73)], 4))
    relief(cv, hand2, FIG, h=0.006, sh=0.4)
    # front arm raised with the cup
    arm1 = poly(cr([(0.45, 0.495), (0.49, 0.53), (0.46, 0.61), (0.40, 0.625), (0.33, 0.50), (0.32, 0.455),
                    (0.355, 0.45), (0.395, 0.535), (0.42, 0.55)], 5))
    relief(cv, arm1, FIG, h=0.011, sh=0.6)
    groove(cv, strokes([cr([(0.44, 0.53), (0.43, 0.57), (0.405, 0.585)], 4, closed=False)], 0.002), 0.4, 0.2)
    hand1 = poly(cr([(0.315, 0.455), (0.355, 0.445), (0.36, 0.47), (0.335, 0.485), (0.315, 0.475)], 4))
    relief(cv, hand1, FIG, h=0.006, sh=0.4)
    cup = poly(cr([(0.29, 0.415), (0.37, 0.415), (0.36, 0.44), (0.33, 0.452), (0.30, 0.44)], 4))
    relief(cv, cup, FIG, h=0.007, sh=0.55)
    # --- head: stocky, big nose
    head = poly(Lp(profile_pts(nose=1.75, slope=0.05, chin=0.03, lip=1.3, jaw=-0.02)))
    relief(cv, head, FIG, h=0.012, sh=0.6)
    # hair curl at the nape
    curl = poly(Lp(cr([(0.20, -0.05), (0.38, 0.05), (0.40, 0.30), (0.30, 0.42), (0.22, 0.34), (0.26, 0.22), (0.18, 0.10)], 4)))
    relief(cv, curl, FIG, h=0.008, sh=0.5)
    groove(cv, strokes([Lp(cr([(0.24, 0.0), (0.33, 0.12), (0.33, 0.28), (0.28, 0.34)], 4, closed=False))], 0.002), 0.4, 0.2)
    ear = Lp(cr([(0.04, -0.06), (0.12, -0.06), (0.14, 0.05), (0.09, 0.13), (0.05, 0.10)], 5))
    relief(cv, poly(ear), FIG, h=0.004, sh=0.3)
    relief(cv, ring(*Lp([(0.08, 0.20)])[0], 0.012, 0.016, 0.004), GOLDM, h=0.003, sh=0.4)
    # headdress: tall rounded polos with bands
    fringe = poly(Lp(cr([(-0.36, -0.36), (-0.30, -0.22), (-0.10, -0.24), (0.20, -0.20), (0.40, -0.24), (0.42, -0.36)], 4)))
    relief(cv, fringe, FIG, h=0.006, sh=0.5)
    groove(cv, strokes([Lp([(-0.30 + k * 0.07, -0.34), (-0.31 + k * 0.07, -0.23)]) for k in range(10)], 0.0016) * fringe, 0.4, 0.2)
    polos = poly(Lp(cr([(-0.37, -0.30), (-0.40, -0.62), (-0.43, -1.00), (-0.30, -1.17), (0.0, -1.21), (0.32, -1.17),
                        (0.47, -1.00), (0.45, -0.62), (0.43, -0.30)], 5)))
    relief(cv, polos, lighten(FIG, 0.04), h=0.014, sh=0.65)
    bands = [Lp(cr([(-0.40, v), (0.0, v + 0.03), (0.45, v)], 4, closed=False)) for v in (-0.42, -0.48, -0.82, -0.88)]
    groove(cv, strokes(bands, 0.0022) * polos, 0.45, 0.25)
    # face details: large frontal eye, brow, mouth, nostril
    e = Lp([(-0.215, -0.03)])[0]
    ep = almond(e[0], e[1], 0.044, 0.0125, inner_drop=0.002)
    groove(cv, strokes([ep], 0.003, closed=True), 0.6, 0.35)
    relief(cv, poly(ep), FIG, h=0.003, sh=0.2)
    groove(cv, ell(e[0] - 0.007, e[1] + 0.001, 0.0068), 0.6, 0.3)
    groove(cv, brush(Lp(cr([(-0.36, -0.10), (-0.25, -0.13), (-0.10, -0.11)], 5, closed=False)), 0.006, 0.4), 0.5, 0.3)
    groove(cv, strokes([Lp([(-0.385, 0.237), (-0.33, 0.247)])], 0.002), 0.55, 0.2)
    groove(cv, strokes([Lp([(-0.43, 0.13), (-0.37, 0.15), (-0.40, 0.17)])], 0.0018), 0.5, 0.2)
    groove(cv, strokes([Lp(cr([(-0.30, 0.03), (-0.26, 0.10), (-0.30, 0.16)], 4, closed=False))], 0.0014), 0.25, 0.1)
    # --- weathering: worn patches, cracks, lichen
    plaster(cv, rng, 0.10, 12, '#3a2614')
    wear = np.clip((noise(rng, 14, 3) - 0.62) * 4, 0, 1)
    cv.over(lighten(ROCK, 0.12), wear * 0.35)
    lich = np.clip((noise(rng, 30, 2) - 0.74) * 5, 0, 1) * np.clip((noise(rng, 4, 2) - 0.45) * 4, 0, 1)
    cv.over('#8a7a52', lich * 0.3 * (1 - band(0.2, 0.55) * rect(0.36, 0.0, 0.62, 1.0)))
    # natural rock margin
    rim = sub(rect(XL, -0.1, XR, 1.1), poly(cr([(VX0 + 0.03, 0.03), (0.5, 0.022), (VX1 - 0.03, 0.035), (VX1 - 0.024, 0.5),
                                               (VX1 - 0.032, 0.975), (0.5, 0.982), (VX0 + 0.026, 0.97), (VX0 + 0.034, 0.5)], 6), 2.0))
    cv.mul(blur(rim, 0.008), 0.55)
    return fin(cv)


# ====================================================================== 3. SUNDIATA - Djenne terracotta on bogolan
def bogolan(cv, rng, x0=XL, x1=XR, y0=0.0, y1=1.0, ph=0.135, pw=0.19):
    """Malian mud cloth: dark brown ground, hand-painted cream motifs in panels."""
    BR, CR = '#3b2517', '#e4d4b2'
    cv.fill(BR)
    n = noise(rng, 10, 3)
    cv.img = np.clip(cv.img * (0.85 + 0.3 * n[..., None]), 0, 1)
    lines, dd = [], []

    def j():
        return (rng.random() - 0.5) * 0.004
    row = 0
    y = y0 + 0.02
    while y < y1:
        x = x0 - (pw / 2 if row % 2 else 0)
        col = 0
        while x < x1:
            kind = (row * 3 + col * 2 + (row // 2)) % 5
            ax, ay, bx, by = x + 0.012, y + 0.012, x + pw - 0.012, y + ph - 0.012
            lines.append([(ax + j(), ay + j()), (bx + j(), ay + j()), (bx + j(), by + j()), (ax + j(), by + j()), (ax + j(), ay + j())])
            if kind == 0:      # zigzags
                for k in range(3):
                    yy = ay + 0.025 + k * (by - ay - 0.04) / 2.5
                    pts = []
                    xx = ax + 0.01
                    up = True
                    while xx < bx - 0.005:
                        pts.append((xx + j(), yy + (0 if up else 0.022) + j()))
                        up = not up
                        xx += 0.016
                    lines.append(pts)
            elif kind == 1:    # dot grid
                for yy in np.arange(ay + 0.016, by - 0.008, 0.022):
                    for xx in np.arange(ax + 0.016, bx - 0.008, 0.022):
                        dd.append((xx + j(), yy + j(), 0.0042))
            elif kind == 2:    # crosses
                for yy in np.arange(ay + 0.022, by - 0.01, 0.036):
                    for xx in np.arange(ax + 0.022, bx - 0.01, 0.036):
                        lines.append([(xx - 0.009, yy + j()), (xx + 0.009, yy + j())])
                        lines.append([(xx + j(), yy - 0.009), (xx + j(), yy + 0.009)])
            elif kind == 3:    # concentric diamonds
                cx_, cy_ = (ax + bx) / 2, (ay + by) / 2
                for r in (0.016, 0.034, 0.052):
                    lines.append([(cx_ - r * 1.3, cy_), (cx_, cy_ - r), (cx_ + r * 1.3, cy_), (cx_, cy_ + r), (cx_ - r * 1.3, cy_)])
                dd.append((cx_, cy_, 0.005))
            else:              # vertical stripes with dots between
                xx = ax + 0.012
                k = 0
                while xx < bx - 0.006:
                    if k % 2 == 0:
                        lines.append([(xx + j(), ay + 0.008), (xx + j(), by - 0.008)])
                    else:
                        for yy in np.arange(ay + 0.014, by - 0.006, 0.02):
                            dd.append((xx + j(), yy, 0.0038))
                    xx += 0.016
                    k += 1
            x += pw
            col += 1
        y += ph
        row += 1
    m = union(strokes(lines, 0.0045), dots(dd))
    cv.over(CR, m * (0.75 + 0.25 * noise(rng, 40, 2)))


def hz_sundiata():
    cv = Canvas(2201)
    rng = cv.rng
    bogolan(cv, rng)
    TC = '#b5653a'
    hx, hy, s = 0.5, 0.25, 0.27

    def Lf(pts):
        return tf(pts, hx, hy, s)

    def clay(m, col=TC, h=0.02, sh=0.55, gloss=0.12):
        cv.shape(m, col, bevel=h, depth=1.0, gloss=gloss, shadow=sh, sh_off=(0.012, 0.018), sh_blur=0.015,
                 outline=0.35, ow=0.004, ambient=0.45, grad=0.12)

    def cut(m, d=0.55, l=0.25):
        groove(cv, m, d, l, lc='#f0b080', off=0.0016)
    # bow (behind the hand)
    bow = brush(cr([(0.795, 0.28), (0.845, 0.44), (0.862, 0.62), (0.845, 0.80), (0.795, 0.96)], 5, closed=False), 0.026, 0.4)
    cv.flat(strokes([[(0.795, 0.28), (0.795, 0.96)]], 0.003), '#d8c49a')
    clay(bow, '#8a5a32', h=0.008, sh=0.55, gloss=0.2)
    # torso and tunic
    torso = poly(cr(sym([(0.5, 0.385), (0.41, 0.392), (0.33, 0.41), (0.275, 0.44), (0.25, 0.50), (0.25, 0.62),
                         (0.262, 0.78), (0.27, 1.04)]), 3))
    clay(torso, TC, h=0.045)
    cut(strokes([[(0.40, 0.415), (0.5, 0.53), (0.60, 0.415)]], 0.003))
    cut(strokes([[(0.5 + k * 0.05, 0.60), (0.5 + k * 0.052, 1.0)] for k in (-4, -3, -2, -1, 0, 1, 2, 3, 4)], 0.0024) * torso, 0.35)
    belt = poly([(0.25, 0.80), (0.75, 0.80), (0.75, 0.835), (0.25, 0.835)]) * torso
    clay(belt, '#8e4a2a', h=0.008, sh=0.4)
    # leather bandolier and amulet pouches
    strap = strokes([[(0.33, 0.41), (0.46, 0.55), (0.60, 0.68), (0.72, 0.79)]], 0.026) * torso
    clay(strap, '#8e4a2a', h=0.007, sh=0.45)
    cut(strokes([[(0.33 + t * 0.39 - 0.008, 0.41 + t * 0.38 + 0.008), (0.33 + t * 0.39 + 0.008, 0.41 + t * 0.38 - 0.008)]
                 for t in np.arange(0.04, 1.0, 0.06)], 0.0018) * strap, 0.4)
    am = [(0.42, 0.535), (0.53, 0.635), (0.64, 0.735), (0.33, 0.87), (0.43, 0.875), (0.57, 0.875), (0.67, 0.87)]
    cut(strokes([[(x, y - 0.03), (x, y - 0.015)] for x, y in am], 0.0024), 0.5)
    pm = polys([cr([(x - 0.024, y - 0.018), (x + 0.024, y - 0.018), (x + 0.021, y + 0.028), (x, y + 0.034),
                    (x - 0.021, y + 0.028)], 2) for x, y in am])
    clay(pm, '#7e4224', h=0.010, sh=0.5, gloss=0.2)
    cut(strokes([[(x - 0.02, y - 0.012), (x, y + 0.01), (x + 0.02, y - 0.012)] for x, y in am], 0.0022), 0.5)
    horns = polys([cr([(x - 0.009, y), (x + 0.009, y), (x + 0.006, y + 0.04), (x + 0.016, y + 0.065),
                       (x - 0.002, y + 0.05)], 3) for x, y in ((0.375, 0.84), (0.625, 0.84))])
    clay(horns, '#d8b080', h=0.005, sh=0.4, gloss=0.25)
    # arms: the left forearm folded across the belly, the right hand gripping the bow
    armL = poly(cr([(0.222, 0.47), (0.282, 0.445), (0.30, 0.55), (0.31, 0.645), (0.36, 0.66), (0.44, 0.665),
                    (0.47, 0.685), (0.465, 0.73), (0.38, 0.745), (0.28, 0.745), (0.235, 0.71), (0.218, 0.60)], 5))
    clay(armL, TC, h=0.028)
    cut(strokes([[(0.442 + k * 0.007, 0.672), (0.446 + k * 0.007, 0.728)] for k in range(3)], 0.0018), 0.45)
    cut(strokes([cr([(0.30, 0.66), (0.31, 0.70), (0.30, 0.74)], 3, closed=False)], 0.0018), 0.3)
    armR = poly(cr([(0.718, 0.445), (0.778, 0.47), (0.80, 0.58), (0.815, 0.595), (0.86, 0.585), (0.87, 0.64),
                    (0.81, 0.665), (0.765, 0.645), (0.735, 0.56)], 5))
    clay(armR, TC, h=0.025)
    cut(strokes([[(0.845, 0.60), (0.842, 0.648)], [(0.832, 0.603), (0.828, 0.652)], [(0.858, 0.60), (0.856, 0.645)]],
                0.0018), 0.45)
    br = union(strokes([[(0.36, 0.655), (0.355, 0.745)], [(0.375, 0.655), (0.37, 0.745)]], 0.009),
               strokes([[(0.79, 0.58), (0.80, 0.655)]], 0.012))
    clay(br, '#6a3a20', h=0.004, sh=0.3, gloss=0.3)
    neck = rect(0.44, 0.34, 0.56, 0.44)
    clay(neck, TC, h=0.03, sh=0.3)
    # heavy bead necklaces
    for rx, ry, br_, colb in ((0.09, 0.045, 0.0115, '#6a3a22'), (0.125, 0.10, 0.0135, '#c9a070'), (0.16, 0.15, 0.015, '#7a3a20')):
        beads = []
        for a in np.linspace(12, 168, int(rx * 120)):
            beads.append((0.5 + rx * math.cos(math.radians(a)), 0.40 + ry * math.sin(math.radians(a)), br_))
        cv.shape(dots(beads), colb, bevel=br_ * 0.8, depth=1.0, gloss=0.35, shadow=0.45, sh_off=(0.004, 0.006),
                 sh_blur=0.004, outline=0.4, ow=0.003, ambient=0.45, grad=0)
    # head
    face = poly(Lf(front_pts(wf=0.36, wc=0.41, wj=0.35, chin=0.17)))
    ears = polys([Lf(cr([(sx * 0.37, -0.04), (sx * 0.47, -0.06), (sx * 0.50, 0.06), (sx * 0.45, 0.20), (sx * 0.38, 0.18)], 4))
                  for sx in (-1, 1)])
    clay(ears, TC, h=0.01)
    cut(strokes([Lf(cr([(sx * 0.45, -0.01), (sx * 0.47, 0.07), (sx * 0.43, 0.15)], 4, closed=False)) for sx in (-1, 1)], 0.0026))
    clay(face, TC, h=0.05, sh=0.5)
    cap = poly(Lf(arcpts(0, -0.24, 0.395, 0.30, 180, 360) + [(0.40, -0.22), (-0.40, -0.22)]))
    clay(cap, '#8e4a2a', h=0.03)
    capband = poly(Lf(cr([(-0.41, -0.30), (0.0, -0.33), (0.41, -0.30), (0.41, -0.21), (0.0, -0.24), (-0.41, -0.21)], 4)))
    clay(capband, '#a45a34', h=0.008, sh=0.4)
    cut(strokes([Lf([(-0.40 + k * 0.05, -0.30 + abs(-0.40 + k * 0.05) * 0.06), (-0.37 + k * 0.05, -0.225 + abs(-0.37 + k * 0.05) * 0.06)])
                 for k in range(17)], 0.0018) * capband, 0.4)
    # bulging almond eyes with heavy lids and a slit; raised scarification on the temples
    for sx in (-1, 1):
        ex, ey = Lf([(sx * 0.155, -0.03)])[0]
        lid = poly(almond(ex, ey, 0.058, 0.02, tilt=0.008 * sx))
        clay(lid, '#a85c36', h=0.008, sh=0.35, gloss=0.2)
        ball = poly(almond(ex, ey + 0.001, 0.044, 0.0135, tilt=0.006 * sx))
        clay(ball, '#c27448', h=0.008, sh=0.2, gloss=0.35)
        cut(strokes([[(ex - 0.02, ey + 0.002 - 0.003 * sx), (ex + 0.02, ey + 0.002 + 0.003 * sx)]], 0.0028), 0.65)
        cut(brush([(ex - 0.03, ey - 0.026 + 0.004 * sx), (ex, ey - 0.033), (ex + 0.03, ey - 0.026 - 0.004 * sx)], 0.005), 0.5)
        sc = strokes([[(ex + sx * (0.033 + k * 0.009), ey - 0.022), (ex + sx * (0.035 + k * 0.009), ey + 0.018)] for k in range(3)], 0.0045)
        clay(sc, '#c27448', h=0.003, sh=0.35, gloss=0.25)
    nose = poly(Lf(cr([(-0.035, -0.07), (0.035, -0.07), (0.06, 0.08), (0.095, 0.15), (0.06, 0.185), (-0.06, 0.185),
                       (-0.095, 0.15), (-0.06, 0.08)], 4)))
    clay(nose, TC, h=0.012, sh=0.45)
    cut(dots([tuple(Lf([(sx * 0.045, 0.165)])[0]) + (0.006, 0.004) for sx in (-1, 1)]), 0.6)
    mouth = poly(Lf(cr([(-0.13, 0.30), (0.0, 0.245), (0.13, 0.30), (0.0, 0.36)], 6)))
    clay(mouth, '#a95b36', h=0.014, sh=0.45, gloss=0.2)
    cut(strokes([Lf(cr([(-0.12, 0.30), (0.0, 0.293), (0.12, 0.30)], 4, closed=False))], 0.003), 0.6)
    cut(strokes([Lf(cr([(-0.08, 0.40), (0.0, 0.41), (0.08, 0.40)], 4, closed=False))], 0.002), 0.3)
    # terracotta surface: speckle, slip and earth crust
    sp = dots([(0.2 + rng.random() * 0.6, 0.1 + rng.random() * 0.9, 0.0009 + rng.random() * 0.0012) for _ in range(500)])
    fig = union(torso, face, cap, armL, armR, neck, ears)
    cv.mul(sp * fig, 0.35)
    crust = np.clip((noise(rng, 9, 3) - 0.55) * 3, 0, 1) * fig
    cv.over('#7a5a3e', crust * 0.35)
    slip = np.clip((noise(rng, 6, 3) - 0.5) * 3, 0, 1) * fig
    cv.add('#f4c090', slip * 0.10)
    # border: mud-cloth selvedge stripe
    brd = sub(rect(XL, -0.1, XR, 1.1), rect(VX0 + 0.025, 0.025, VX1 - 0.025, 0.975))
    cv.flat(brd, '#24160d')
    tk = []
    for t in np.arange(0, 1, 0.022):
        tk.append([(VX0 + 0.006, t), (VX0 + 0.018, t + 0.011)])
        tk.append([(VX1 - 0.006, t), (VX1 - 0.018, t + 0.011)])
    for t in np.arange(VX0, VX1, 0.022):
        tk.append([(t, 0.006), (t + 0.011, 0.018)])
        tk.append([(t, 0.994), (t + 0.011, 0.982)])
    cv.over('#e4d4b2', strokes(tk, 0.003) * 0.8)
    return fin(cv)


# ====================================================================== 4. TOMYRIS - Scythian gold plaque
def gold(cv, m, col='#d6a63a', h=0.006, sh=0.6, gloss=0.55, amb=0.42):
    cv.shape(m, col, bevel=h, depth=1.3, gloss=gloss, shadow=sh, sh_off=(0.004, 0.006), sh_blur=0.004, outline=0.5,
             ow=0.003, ambient=amb, grad=0.15)


def griffin_pts():
    """Crouching griffin facing RIGHT: lion body, eagle head with a hooked beak and knobbed crest, a broad sickle wing
    rising from the shoulder and curling forward, lion tail with a tuft.  Local units ~1.2 wide.
    Returns body, wing, crest, tail polygons."""
    body = cr([(-0.48, -0.02), (-0.54, 0.10), (-0.48, 0.22), (-0.30, 0.25), (-0.10, 0.26), (-0.10, 0.26),
               (-0.04, 0.21), (0.10, 0.22), (0.30, 0.24), (0.44, 0.26), (0.44, 0.26), (0.40, 0.18), (0.30, 0.10),
               (0.30, -0.06), (0.33, -0.20), (0.34, -0.32), (0.40, -0.40), (0.50, -0.42), (0.60, -0.38),
               (0.68, -0.32), (0.70, -0.22), (0.70, -0.22), (0.65, -0.25), (0.60, -0.24), (0.55, -0.20),
               (0.46, -0.18), (0.42, -0.08), (0.40, 0.0), (0.16, -0.06), (-0.20, -0.06)], 5)
    wing = cr([(0.30, -0.02), (0.08, -0.06), (-0.14, -0.16), (-0.28, -0.34), (-0.26, -0.54), (-0.12, -0.64), (0.02, -0.62),
               (0.08, -0.52), (0.0, -0.46), (-0.08, -0.50), (-0.12, -0.40), (-0.02, -0.26), (0.16, -0.16), (0.32, -0.12)], 5)
    crest = cr([(0.42, -0.40), (0.38, -0.52), (0.44, -0.60), (0.52, -0.56), (0.48, -0.44)], 4)
    tail = cr([(-0.50, 0.04), (-0.62, -0.02), (-0.66, -0.16), (-0.60, -0.26), (-0.52, -0.30), (-0.50, -0.22), (-0.57, -0.18),
               (-0.58, -0.08), (-0.48, -0.02)], 4)
    return body, wing, crest, tail


def hz_tomyris():
    cv = Canvas(2301)
    rng = cv.rng
    G, GD, DARK, TQ = '#d9a93c', '#a8782a', '#0c1d1f', '#2bb0a2'
    cv.fill(DARK)
    n = noise(rng, 8, 3)
    cv.img = np.clip(cv.img * (0.7 + 0.6 * n[..., None]), 0, 1)
    cv.over('#123c3a', np.clip(noise(rng, 4, 2) - 0.3, 0, 1) * 0.6)
    hx, hy, s = 0.5, 0.335, 0.20

    def Lf(pts):
        return tf(pts, hx, hy, s)
    # --- background repousse: griffins at the top, recumbent stags beside the head
    for flip, cx in ((False, 0.262), (True, 0.738)):
        gy, gs = 0.175, 0.165
        b, w_, c, t = griffin_pts()
        gm = polys([tf(b, cx, gy, gs, flip=flip), tf(t, cx, gy, gs, flip=flip), tf(c, cx, gy, gs, flip=flip)])
        gold(cv, gm, GD, h=0.005, sh=0.5, gloss=0.35)
        wm = poly(tf(w_, cx, gy, gs, flip=flip))
        gold(cv, wm, '#b8862e', h=0.004, sh=0.45, gloss=0.4)
        groove(cv, strokes([tf(cr([(0.22 - k * 0.09, -0.09 - k * 0.05), (0.02 - k * 0.07, -0.20 - k * 0.07),
                                   (-0.14 + k * 0.01, -0.38 - k * 0.04)], 3, closed=False), cx, gy, gs, flip=flip)
                            for k in range(3)], 0.0016) * wm, 0.5, 0.2, lc='#ffe08a')
        groove(cv, strokes([tf(cr([(-0.42, 0.24), (-0.36, 0.10), (-0.44, 0.0)], 4, closed=False), cx, gy, gs, flip=flip),
                            tf(cr([(0.38, 0.24), (0.32, 0.12), (0.36, 0.0)], 4, closed=False), cx, gy, gs, flip=flip)],
                           0.0016), 0.5, 0.2, lc='#ffe08a')
        ex, ey = tf([(0.52, -0.33)], cx, gy, gs, flip=flip)[0]
        cv.flat(ell(ex, ey, 0.005), TQ)
        scx, scy, ss = (0.215 if not flip else 0.785), 0.42, 0.155
        sm = polys(stag_mask(scx, scy, ss, flip=flip))
        gold(cv, sm, GD, h=0.005, sh=0.5, gloss=0.35)
        ll, eye = stag_lines(scx, scy, ss, flip=flip)
        groove(cv, strokes(ll, 0.0018), 0.5, 0.2, lc='#ffe08a')
        cv.flat(ell(eye[0], eye[1], 0.005), TQ)
    # --- gorytos (bow case) behind the left shoulder
    gor = poly(cr([(0.165, 0.43), (0.27, 0.395), (0.31, 0.46), (0.305, 0.70), (0.21, 0.74), (0.165, 0.62)], 4))
    gold(cv, gor, GD, h=0.007)
    cv.shape(polys([[(0.19 + 0.02 * (k % 2), 0.50 + k * 0.04), (0.21 + 0.02 * (k % 2), 0.50 + k * 0.04),
                     (0.21 + 0.02 * (k % 2), 0.52 + k * 0.04), (0.19 + 0.02 * (k % 2), 0.52 + k * 0.04)] for k in range(5)]),
             TQ, bevel=0.004, gloss=0.4, shadow=0, outline=0.5, ow=0.002, grad=0)
    gold(cv, strokes([[(0.19, 0.40), (0.235, 0.33)], [(0.21, 0.40), (0.265, 0.345)]], 0.006), G, h=0.003)
    # --- jacket of overlapping gold scales
    jacket = poly(cr(sym([(0.5, 0.47), (0.42, 0.476), (0.34, 0.495), (0.285, 0.53), (0.255, 0.59), (0.245, 0.70),
                          (0.248, 1.04)]), 3))
    cv.flat(jacket, '#3a2a10')
    y = 1.02
    row = 0
    while y > 0.46:
        dd = []
        off = 0.0 if row % 2 else 0.0175
        x = 0.20 + off
        while x < 0.82:
            dd.append((x, y, 0.0185, 0.023))
            x += 0.035
        gold(cv, dots(dd) * jacket, G if row % 3 else '#e2b448', h=0.006, sh=0.35, gloss=0.5)
        y -= 0.03
        row += 1
    trim = strokes([[(0.33, 0.49), (0.5, 0.505), (0.67, 0.49)]], 0.022) * grow(jacket, 0.01)
    gold(cv, trim, G, h=0.006)
    cells = dots([(0.36 + k * 0.035, 0.495 + 0.004 * (1 - abs(k - 4) / 4.0), 0.0065) for k in range(9)])
    cv.shape(cells, TQ, bevel=0.003, gloss=0.5, shadow=0, outline=0.6, ow=0.002, grad=0)
    # --- neck, braids, torque
    neck = rect(0.462, 0.40, 0.538, 0.50)
    gold(cv, neck, G, h=0.02, sh=0.3, gloss=0.35)
    for sx in (-1, 1):
        bx0 = 0.5 + sx * 0.083
        pts = cr([(bx0, 0.29), (bx0 + sx * 0.012, 0.40), (bx0 + sx * 0.016, 0.52), (bx0 + sx * 0.012, 0.66)], 6, closed=False)
        gold(cv, dots([(pts[i][0], pts[i][1], 0.017, 0.012) for i in range(0, len(pts), 2)]), G, h=0.006, sh=0.5)
        groove(cv, strokes([[(p[0] - 0.012, p[1] - 0.006 * sx), (p[0] + 0.012, p[1] + 0.006 * sx)] for p in pts[::2]], 0.0016),
               0.45, 0.2, lc='#ffe08a')
    # torque: thick twisted ring with lion-head terminals meeting at the front
    tor = union(arc(0.5, 0.462, 0.105, 0.06, -20, 72, 0.024), arc(0.5, 0.462, 0.105, 0.06, 108, 200, 0.024))
    gold(cv, tor, '#eabd4c', h=0.010, gloss=0.7)
    tw = []
    for a in list(np.arange(-15, 70, 9)) + list(np.arange(112, 198, 9)):
        x, y = 0.5 + 0.105 * math.cos(math.radians(a)), 0.462 + 0.06 * math.sin(math.radians(a))
        tw.append([(x - 0.006, y - 0.009), (x + 0.006, y + 0.009)])
    groove(cv, strokes(tw, 0.0018) * tor, 0.45, 0.2, lc='#fff0b0')
    for sx in (-1, 1):
        hd = poly(cr([(0.5 + sx * 0.05, 0.505), (0.5 + sx * 0.028, 0.50), (0.5 + sx * 0.012, 0.512), (0.5 + sx * 0.010, 0.528),
                      (0.5 + sx * 0.028, 0.538), (0.5 + sx * 0.052, 0.53)], 4))
        gold(cv, hd, '#eabd4c', h=0.006, gloss=0.6)
        gold(cv, poly([(0.5 + sx * 0.034, 0.503), (0.5 + sx * 0.04, 0.488), (0.5 + sx * 0.046, 0.504)]), '#eabd4c', h=0.002)
        cv.flat(ell(0.5 + sx * 0.03, 0.514, 0.0042), TQ)
        groove(cv, strokes([[(0.5 + sx * 0.013, 0.524), (0.5 + sx * 0.024, 0.526)]], 0.0015), 0.5, 0.2, lc='#fff0b0')
    for sx in (-1, 1):
        ex = 0.5 + sx * 0.078
        gold(cv, union(ring(ex, 0.395, 0.008, 0.008, 0.004), poly([(ex - 0.008, 0.405), (ex + 0.008, 0.405), (ex, 0.43)])),
             '#e8bb4a', h=0.003)
    # --- face
    face = poly(Lf(front_pts(wf=0.33, wc=0.37, wj=0.27, chin=0.12)))
    gold(cv, face, '#e0b04a', h=0.03, sh=0.55, gloss=0.4, amb=0.5)
    for sx in (-1, 1):
        ex, ey = Lf([(sx * 0.15, -0.035)])[0]
        ep = almond(ex, ey, 0.04, 0.012, tilt=0.008 * sx)
        cv.shape(poly(ep), '#c89838', bevel=0.004, depth=-1, gloss=0.2, shadow=0, outline=0, grad=0)
        groove(cv, strokes([ep], 0.0028, closed=True), 0.6, 0.3, lc='#fff0b0')
        cv.shape(ell(ex, ey + 0.001, 0.0062), '#140c04', bevel=0.003, depth=-1, gloss=0, shadow=0, outline=0, grad=0)
        cv.add('#fff4c0', ell(ex - 0.002, ey - 0.002, 0.0016) * 0.8)
        gold(cv, brush([(ex - 0.026, ey - 0.016 - 0.002 * sx), (ex, ey - 0.025), (ex + 0.026, ey - 0.016 + 0.002 * sx)], 0.0065),
             '#e8bb4a', h=0.003, sh=0.3)
    nose = poly(Lf(cr([(-0.03, -0.06), (0.03, -0.06), (0.05, 0.10), (0.075, 0.155), (0.04, 0.18), (-0.04, 0.18),
                       (-0.075, 0.155), (-0.05, 0.10)], 4)))
    gold(cv, nose, '#e0b04a', h=0.008, sh=0.45, gloss=0.5)
    lips = poly(Lf(cr([(-0.11, 0.285), (0.0, 0.26), (0.11, 0.285), (0.0, 0.33)], 5)))
    gold(cv, lips, '#d29a3a', h=0.006, sh=0.4, gloss=0.5)
    groove(cv, strokes([Lf(cr([(-0.10, 0.287), (0.0, 0.283), (0.10, 0.287)], 4, closed=False))], 0.0022), 0.6, 0.2, lc='#ffe08a')
    # --- tall pointed cap covered with gold plaques
    cap = poly(cr([(0.5, 0.025), (0.53, 0.07), (0.565, 0.15), (0.60, 0.22), (0.618, 0.262), (0.5, 0.272),
                   (0.382, 0.262), (0.40, 0.22), (0.435, 0.15), (0.47, 0.07)], 5))
    cv.shape(cap, '#4a2a14', bevel=0.02, gloss=0.1, shadow=0.6, outline=0.5, ow=0.003, grad=0)
    pl = []
    for r in range(9):
        yy = 0.08 + r * 0.02
        half = 0.012 + (yy - 0.03) * 0.42
        xx = 0.5 - half + 0.01
        while xx < 0.5 + half - 0.006:
            pl.append([(xx - 0.007, yy + 0.008), (xx, yy - 0.009), (xx + 0.007, yy + 0.008)])
            xx += 0.018
    gold(cv, polys(pl) * grow(cap, -0.004), G, h=0.003, sh=0.5, gloss=0.6)
    spine = polys([[(0.5, 0.035 + k * 0.024), (0.508, 0.05 + k * 0.024), (0.5, 0.058 + k * 0.024), (0.492, 0.05 + k * 0.024)]
                   for k in range(9)])
    gold(cv, spine, '#f0c860', h=0.003, gloss=0.7)
    capband = poly(cr([(0.385, 0.243), (0.5, 0.25), (0.615, 0.243), (0.62, 0.27), (0.5, 0.278), (0.38, 0.27)], 4))
    gold(cv, capband, G, h=0.006)
    cv.shape(dots([(0.395 + k * 0.026, 0.26 + 0.004 * (1 - abs(k - 4) / 4.0), 0.0065, 0.0075) for k in range(9)]), TQ,
             bevel=0.003, gloss=0.5, shadow=0, outline=0.6, ow=0.002, grad=0)
    # --- short recurved bow in the right hand
    bowp = cr([(0.745, 0.55), (0.722, 0.57), (0.705, 0.62), (0.718, 0.68), (0.70, 0.74), (0.718, 0.80), (0.705, 0.86),
               (0.722, 0.91), (0.745, 0.93)], 5, closed=False)
    cv.flat(strokes([[(0.745, 0.55), (0.745, 0.93)]], 0.0022), '#c8a050')
    gold(cv, brush(bowp, 0.016, 0.4), '#c08a34', h=0.004)
    fist = poly(cr([(0.685, 0.72), (0.73, 0.715), (0.738, 0.75), (0.72, 0.775), (0.685, 0.77)], 4))
    gold(cv, fist, '#e0b04a', h=0.008)
    groove(cv, strokes([[(0.692, 0.735 + k * 0.012), (0.728, 0.733 + k * 0.012)] for k in range(3)], 0.0016), 0.5, 0.2, lc='#ffe08a')
    # --- border: twisted gold rope and turquoise cells
    inner = rect(VX0 + 0.045, 0.045, VX1 - 0.045, 0.955)
    brd = sub(rect(XL, -0.1, XR, 1.1), inner)
    cv.flat(brd, '#1a1206')
    gold(cv, sub(rect(XL, -0.1, XR, 1.1), rect(VX0 + 0.012, 0.012, VX1 - 0.012, 0.988)), G, h=0.006, sh=0)
    rope = []
    for t in np.arange(0.0, 1.0, 0.016):
        for x in (VX0 + 0.024, VX1 - 0.024):
            rope.append([(x - 0.008, t + 0.008), (x + 0.008, t - 0.004), (x + 0.008, t + 0.002), (x - 0.008, t + 0.014)])
    for t in np.arange(VX0, VX1, 0.016):
        for y in (0.024, 0.976):
            rope.append([(t + 0.008, y - 0.008), (t - 0.004, y + 0.008), (t + 0.002, y + 0.008), (t + 0.014, y - 0.008)])
    gold(cv, polys(rope), '#e8bb4a', h=0.004, sh=0.3, gloss=0.6)
    gold(cv, sub(rect(VX0 + 0.036, 0.036, VX1 - 0.036, 0.964), inner), G, h=0.004, sh=0.2)
    cl = []
    for t in np.arange(0.05, 0.96, 0.03):
        cl.append((VX0 + 0.0405, t, 0.0035, 0.009))
        cl.append((VX1 - 0.0405, t, 0.0035, 0.009))
    for t in np.arange(VX0 + 0.05, VX1 - 0.04, 0.03):
        cl.append((t, 0.0405, 0.009, 0.0035))
        cl.append((t, 0.9595, 0.009, 0.0035))
    cv.shape(dots(cl), TQ, bevel=0.002, gloss=0.5, shadow=0, outline=0.6, ow=0.002, grad=0)
    # hammered surface
    ham = noise(rng, 70, 1)
    gl = np.clip(lum(cv.img) * 2 - 0.6, 0, 1)
    cv.img = np.clip(cv.img * (1 + (ham[..., None] - 0.5) * 0.12 * gl[..., None]), 0, 1)
    return fin(cv)


# ====================================================================== flat painting helpers
def pf(cv, m, col, w=0.0022, oc='#2a1810', a=1.0):
    """Flat opaque colour with a fine outline (miniature / vase painting)."""
    cv.flat(m, col, a)
    if w:
        cv.over(oc, edge(m, w) * a)


def soft_model(cv, m, col='#000000', w=0.02, a=0.25):
    """Gentle tonal modelling just inside a shape's edge (miniature faces, cloth)."""
    sd = sdist(m)
    t = np.clip(1.0 - sd / (w * U), 0, 1) * (m > 0.5)
    cv.over(col, t * a)


def diaper(cv, area, x0, y0, x1, y1, step, col, col2=None, r=0.0032):
    """Regular brocade diaper: small four-petal flowers in quincunx over `area`."""
    pet, ctr = [], []
    j = 0
    y = y0
    while y < y1:
        x = x0 + (step / 2 if j % 2 else 0)
        while x < x1:
            for dx, dy in ((r * 1.3, 0), (-r * 1.3, 0), (0, r * 1.3), (0, -r * 1.3)):
                pet.append((x + dx, y + dy, r * 0.75))
            ctr.append((x, y, r * 0.6))
            x += step
        y += step * 0.8
        j += 1
    cv.flat(dots(pet) * area, col)
    if col2:
        cv.flat(dots(ctr) * area, col2)


def flower_sprig(x, y, s, ang=0.0):
    """Small flowering plant (stem, two leaves, five-dot blossom) -> (stem lines, leaf polygons, blossom dots)."""
    stem = [tf([(0, 0.5), (0.05, 0.1), (0, -0.3)], x, y, s, ang=ang)]
    leaves = [tf(cr([(0.02, 0.25), (0.35, 0.05), (0.45, 0.12), (0.10, 0.30)], 3), x, y, s, ang=ang),
              tf(cr([(0.0, 0.05), (-0.35, -0.12), (-0.42, -0.05), (-0.08, 0.10)], 3), x, y, s, ang=ang)]
    fx, fy = tf([(0, -0.38)], x, y, s, ang=ang)[0]
    bl = [(fx + 0.12 * s * math.cos(a), fy + 0.12 * s * math.sin(a), 0.09 * s) for a in np.linspace(0, 2 * math.pi, 6)[:-1]]
    bl.append((fx, fy, 0.06 * s))
    return stem, leaves, bl


def ruled_border(cv, rng, inset, margin_col, rule_cols, motif='sprig', motif_col='#c99a2e', motif_dark='#7a5410', r_w=0.006):
    """Album-page border: coloured margin with a repeating gold motif, then a series of thin coloured rules.
    Returns the inner painting rectangle (x0, y0, x1, y1)."""
    outer = rect(XL, -0.1, XR, 1.1)
    x0, y0, x1, y1 = VX0 + inset, inset, VX1 - inset, 1 - inset
    marg = sub(outer, rect(x0, y0, x1, y1))
    cv.flat(marg, margin_col)
    cv.img = np.clip(cv.img * (1 + (noise(rng, 30, 2)[..., None] - 0.5) * 0.06 * marg[..., None]), 0, 1)
    if motif == 'sprig':
        st, lv, bl = [], [], []
        pos = []
        step = 0.052
        for t in np.arange(x0 + 0.01, x1, step):
            pos += [(t, inset * 0.5, 0), (t + step / 2, 1 - inset * 0.5, 0)]
        for t in np.arange(y0 + 0.02, y1, step):
            pos += [(VX0 + inset * 0.5, t, 0), (VX1 - inset * 0.5, t + step / 2, 0)]
        for (x, y, a) in pos:
            s_ = inset * 0.62
            a_, b_, c_ = flower_sprig(x, y, s_, ang=(rng.random() - 0.5) * 30)
            st += a_
            lv += b_
            bl += c_
        cv.over(motif_dark, strokes(st, 0.0018))
        m1 = polys(lv)
        cv.flat(m1, motif_col)
        m2 = dots(bl)
        cv.flat(m2, lighten(motif_col, 0.25))
        cv.over(motif_dark, union(edge(m1, 0.0012), edge(m2, 0.0012)) * 0.8)
    elif motif == 'arabesque':
        sc = []
        lv = []
        for side in range(4):
            if side < 2:
                yy = inset * 0.5 if side == 0 else 1 - inset * 0.5
                ts = np.arange(VX0 - 0.02, VX1 + 0.02, 0.004)
                pts = [(t, yy + inset * 0.22 * math.sin((t - VX0) / 0.06 * 2 * math.pi)) for t in ts]
            else:
                xx = VX0 + inset * 0.5 if side == 2 else VX1 - inset * 0.5
                ts = np.arange(-0.02, 1.02, 0.004)
                pts = [(xx + inset * 0.22 * math.sin(t / 0.06 * 2 * math.pi), t) for t in ts]
            sc.append(pts)
            for i in range(0, len(pts) - 8, 15):
                px_, py_ = pts[i]
                k = 1 if (i // 15) % 2 else -1
                if side < 2:
                    lv.append(cr([(px_, py_), (px_ + 0.012, py_ + k * 0.010), (px_ + 0.024, py_ + k * 0.004)], 3))
                else:
                    lv.append(cr([(px_, py_), (px_ + k * 0.010, py_ + 0.012), (px_ + k * 0.004, py_ + 0.024)], 3))
        cv.flat(strokes(sc, 0.0022) * marg, motif_col)
        lvm = polys([l + [l[0]] for l in lv]) * marg
        cv.flat(union(lvm, strokes(lv, 0.0035) * marg), motif_col)
    # rules
    off = 0.0
    for col in rule_cols:
        cv.flat(frame_rect(x0 - off - r_w, y0 - off - r_w, x1 + off + r_w, y1 + off + r_w, r_w), col)
        off += r_w
    return x0, y0, x1, y1


# ====================================================================== 5. AKBAR - Mughal court miniature
def hz_akbar():
    cv = Canvas(2401)
    rng = cv.rng
    OL = '#3a1e12'
    SKIN, WHITE, GOLDC = '#d6a47a', '#f4f0e4', '#d4a22e'
    SAND, SANDD = '#b8553a', '#8a3a28'
    hx, hy, s = 0.49, 0.245, 0.19

    def Lp(pts):
        return tf(pts, hx, hy, s)
    # --- ground and sky
    cv.fill('#5d8a3c')
    cv.over(vgrad('#c8dde6', '#f2ecd8', 0.06, 0.40), band(-0.1, 0.40))
    cv.over(vgrad('#8db35c', '#4c7a36', 0.40, 0.98), band(0.40, 1.1))
    for _ in range(220):
        rng.random()
    rg = np.random.default_rng(24011)
    tufts, stems, leaves, petals = [], [], [], {}
    for _ in range(420):                                                       # short grass
        x, y = VX0 + rg.random() * (VX1 - VX0), 0.415 + rg.random() * 0.55
        q = 0.006 + 0.007 * (y - 0.4)
        tufts += [[(x, y), (x + q * math.sin(math.radians(a)), y - q)] for a in (-28, 4, 32)]
    cv.over('#3a6a2a', strokes(tufts, 0.0013) * 0.55)
    kinds = (('#d8322e', '#7a1414'), ('#f2ead2', '#e0a42a'), ('#7a4aa8', '#e8c040'), ('#f08a2a', '#a83a14'), ('#e86a96', '#8a1c44'))
    j = 0
    y = 0.452
    while y < 0.96:
        z = 0.62 + 1.05 * (y - 0.40)
        for i in range(-1, 14):
            x = VX0 + 0.030 + (i + 0.5 * (j % 2)) * 0.066 + 0.012 * (rg.random() - 0.5)
            yb, kd = y + 0.010 * (rg.random() - 0.5), int(rg.integers(5))
            hh = 0.044 * z * (0.85 + 0.3 * rg.random())
            for a in (-62, -34, 30, 58):                                        # leaves in a fan from the ground
                L = hh * (0.62 + 0.2 * rg.random())
                tx, ty = x + L * math.sin(math.radians(a)), yb - L * math.cos(math.radians(a)) * 0.9
                mx, my = (x + tx) / 2, (yb + ty) / 2
                nx, ny = -(ty - yb) * 0.16, (tx - x) * 0.16
                leaves.append([(x, yb), (mx + nx, my + ny), (tx, ty), (mx - nx, my - ny)])
            for a in ((-20, 3, 24) if kd != 2 else (-9, 12)):
                tx, ty = x + hh * math.sin(math.radians(a)), yb - hh * math.cos(math.radians(a)) * (1.0 if abs(a) < 10 else 0.86)
                stems.append([(x, yb), ((x + tx) / 2 + 0.002, (yb + ty) / 2), (tx, ty)])
                r_ = 0.0056 * z
                P_ = petals.setdefault(kd, ([], []))
                P_[0].extend([(tx - 0.8 * r_, ty, r_, 0.85 * r_), (tx + 0.8 * r_, ty, r_, 0.85 * r_), (tx, ty - 0.9 * r_, 0.85 * r_, r_)] + ([(tx, ty + 0.8 * r_, 0.8 * r_, 0.8 * r_)] if kd != 3 else []))
                P_[1].append((tx, ty - 0.1 * r_, 0.42 * r_))
        y += 0.046 * z / 0.72
        j += 1
    cv.over('#244a1c', strokes(stems, 0.0017) * 0.95)
    pf(cv, polys(leaves), '#3f7a2e', 0.0012, '#1e3f18')
    for kd, (a, b) in sorted(petals.items()):
        pf(cv, dots(a), kinds[kd][0], 0.0012, kinds[kd][1])
        cv.flat(dots(b), kinds[kd][1])
    # --- red sandstone pavilion of Fatehpur Sikri with domed kiosks
    def chhatri(cx, base, w, h, dome='#efe6d6'):
        ms = []
        plat = rect(cx - w * 0.6, base - h * 0.08, cx + w * 0.6, base)
        pf(cv, plat, SAND, 0.0016, OL)
        for px_ in (cx - w * 0.45, cx - w * 0.15, cx + w * 0.15, cx + w * 0.45):
            pf(cv, rect(px_ - w * 0.05, base - h * 0.55, px_ + w * 0.05, base - h * 0.08), SAND, 0.0014, OL)
        cv.flat(rect(cx - w * 0.4, base - h * 0.5, cx + w * 0.4, base - h * 0.1), '#4a2418', 0.6)
        eave = poly([(cx - w * 0.7, base - h * 0.55), (cx + w * 0.7, base - h * 0.55), (cx + w * 0.55, base - h * 0.64),
                     (cx - w * 0.55, base - h * 0.64)])
        pf(cv, eave, SANDD, 0.0016, OL)
        dm = poly(cr([(cx - w * 0.45, base - h * 0.64), (cx - w * 0.42, base - h * 0.80), (cx - w * 0.2, base - h * 0.93),
                      (cx, base - h * 1.0), (cx + w * 0.2, base - h * 0.93), (cx + w * 0.42, base - h * 0.80),
                      (cx + w * 0.45, base - h * 0.64)], 4))
        pf(cv, dm, dome, 0.0016, OL)
        pf(cv, rect(cx - 0.002, base - h * 1.12, cx + 0.002, base - h * 1.0), GOLDC, 0.0, OL)
        pf(cv, ell(cx, base - h * 1.04, 0.004), GOLDC, 0.001, OL)
    # main pavilion block
    pb = rect(0.60, 0.27, 0.86, 0.40)
    pf(cv, pb, SAND, 0.002, OL)
    arches = []
    for k in range(4):
        ax = 0.625 + k * 0.06
        arches.append(cr([(ax - 0.018, 0.395), (ax - 0.018, 0.33), (ax, 0.305), (ax + 0.018, 0.33), (ax + 0.018, 0.395)], 3))
    am = polys(arches)
    pf(cv, am, '#5a2a1c', 0.0014, OL)
    cv.over('#f0d8a8', strokes([[(0.60, 0.29), (0.86, 0.29)]], 0.003))
    pf(cv, poly([(0.585, 0.27), (0.875, 0.27), (0.86, 0.255), (0.60, 0.255)]), SANDD, 0.0016, OL)
    chhatri(0.655, 0.255, 0.05, 0.10)
    chhatri(0.80, 0.255, 0.05, 0.10)
    chhatri(0.73, 0.255, 0.035, 0.07, dome=SAND)
    chhatri(0.245, 0.40, 0.04, 0.08)
    trees = dots([(0.30, 0.375, 0.022, 0.03), (0.33, 0.385, 0.018, 0.022)])
    pf(cv, trees, '#3f6a30', 0.0014, OL)
    # --- gold nimbus
    nim = ell(hx + 0.005, hy - 0.01, 0.118)
    cv.flat(nim, GOLDC)
    rays = [[(hx + 0.005 + 0.03 * math.cos(a), hy - 0.01 + 0.03 * math.sin(a)),
             (hx + 0.005 + 0.112 * math.cos(a), hy - 0.01 + 0.112 * math.sin(a))] for a in np.linspace(0, 2 * math.pi, 49)[:-1]]
    cv.over('#f6dc8a', strokes(rays, 0.0012) * nim * 0.7)
    cv.over('#8a5a10', ring(hx + 0.005, hy - 0.01, 0.118, 0.118, 0.003))
    # --- sword scabbard behind
    scab = poly([(0.545, 0.585), (0.562, 0.578), (0.69, 0.845), (0.675, 0.855)])
    pf(cv, scab, '#9a2020', 0.0018, OL)
    pf(cv, poly([(0.66, 0.815), (0.678, 0.808), (0.69, 0.845), (0.675, 0.855)]), GOLDC, 0.0014, OL)
    # --- jama: slim fitted bodice, flared transparent skirt, tied at the side
    skirt = poly(cr([(0.425, 0.565), (0.39, 0.68), (0.35, 0.82), (0.315, 0.94), (0.40, 0.928), (0.50, 0.942),
                     (0.60, 0.928), (0.69, 0.948), (0.655, 0.82), (0.615, 0.68), (0.585, 0.565)], 4))
    pf(cv, skirt, WHITE, 0.002, OL)
    cv.over('#e6d2b8', poly([(0.45, 0.62), (0.47, 0.94), (0.50, 0.94), (0.49, 0.62)]) * 0.35)
    cv.over('#e6d2b8', poly([(0.52, 0.62), (0.53, 0.94), (0.56, 0.94), (0.545, 0.62)]) * 0.35)
    folds = [cr([(0.44 + k * 0.024, 0.60), (0.42 + k * 0.032, 0.78), (0.39 + k * 0.042, 0.935)], 4, closed=False) for k in range(7)]
    cv.over('#e0a070', poly([(0.445, 0.60), (0.495, 0.60), (0.490, 0.935), (0.420, 0.935)]) * skirt * 0.16)                                     # the trousers show through the thin cotton
    cv.over('#e0a070', poly([(0.515, 0.60), (0.565, 0.60), (0.590, 0.935), (0.520, 0.935)]) * skirt * 0.16)
    KP.folds(cv, skirt, [cr([(0.430 + k * 0.0185, 0.60), (0.400 + k * 0.0265, 0.78), (0.345 + k * 0.039, 0.938)], 5, closed=False) for k in range(9)], 0.016, 0.30)
    cv.over('#a8a49a', strokes(folds, 0.0014) * skirt * 0.75)
    cv.over('#b9bcc8', inner_edge(skirt, 0.014) * 0.45)
    body = poly(cr([(0.45, 0.365), (0.42, 0.39), (0.41, 0.47), (0.425, 0.57), (0.585, 0.57), (0.595, 0.47),
                    (0.585, 0.39), (0.555, 0.365), (0.50, 0.358)], 4))
    pf(cv, body, WHITE, 0.002, OL)
    cv.over('#c8ccd0', inner_edge(body, 0.010) * 0.35)
    cv.over(OL, strokes([cr([(0.465, 0.37), (0.50, 0.43), (0.555, 0.49), (0.585, 0.52)], 4, closed=False)], 0.0015))
    cv.over('#c03028', strokes([[(0.575, 0.505), (0.588, 0.545)], [(0.58, 0.50), (0.60, 0.53)]], 0.0026))
    # pearl strands and an emerald pendant
    for k, (rx, ry) in enumerate(((0.045, 0.05), (0.058, 0.08))):
        pr = [(0.495 + rx * math.cos(math.radians(a)), 0.355 + ry * math.sin(math.radians(a)), 0.0038)
              for a in np.linspace(25, 155, 18 + k * 4)]
        pf(cv, dots(pr), '#fbf8ee', 0.0012, '#7a6a58')
    pf(cv, ell(0.495, 0.442, 0.0075, 0.0095), '#1f8a5a', 0.0012, OL)
    # patka: gold sash, end hanging in front with a flowered end panel
    sash = poly([(0.418, 0.555), (0.592, 0.555), (0.592, 0.588), (0.418, 0.588)])
    pf(cv, sash, '#e6c66a', 0.0018, OL)
    cv.over('#a8302a', strokes([[(0.42, 0.565), (0.59, 0.565)], [(0.42, 0.578), (0.59, 0.578)]], 0.0016) * sash)
    end = poly([(0.448, 0.585), (0.485, 0.585), (0.488, 0.775), (0.45, 0.778)])
    pf(cv, end, '#efe0b0', 0.0016, OL)
    cv.over('#c9952a', strokes([[(0.452, 0.60), (0.452, 0.715)], [(0.484, 0.60), (0.485, 0.715)]], 0.0014))
    panel = poly([(0.4495, 0.715), (0.4865, 0.715), (0.488, 0.775), (0.45, 0.778)])
    cv.flat(panel, '#a8302a')
    pfl = [(0.457 + (k % 3) * 0.0115, 0.725 + (k // 3) * 0.016, 0.0035) for k in range(12)]
    cv.flat(dots(pfl) * panel, '#f0d070')
    cv.over('#c9952a', strokes([[(0.452 + k * 0.0045, 0.778), (0.452 + k * 0.0045, 0.795)] for k in range(9)], 0.0014))
    # back arm: hand on the jewelled sword hilt
    arm2 = union(strokes([[(0.575, 0.395), (0.605, 0.49)]], 0.036), strokes([[(0.605, 0.49), (0.57, 0.555)]], 0.030))
    pf(cv, arm2, WHITE, 0.002, OL)
    cv.over('#c8ccd0', inner_edge(arm2, 0.007) * 0.35)
    hilt = union(poly([(0.528, 0.565), (0.578, 0.555), (0.581, 0.568), (0.531, 0.578)]), rect(0.536, 0.535, 0.548, 0.57))
    pf(cv, hilt, GOLDC, 0.0016, OL)
    cv.flat(dots([(0.542, 0.542, 0.0038), (0.533, 0.571, 0.0028), (0.572, 0.561, 0.0028)]), '#c02040')
    hand2 = poly(cr([(0.548, 0.545), (0.575, 0.542), (0.582, 0.562), (0.56, 0.572), (0.546, 0.563)], 3))
    pf(cv, hand2, SKIN, 0.0016, OL)
    # front arm: elbow down at the waist, forearm raised, a rose held up before the face
    arm1 = union(strokes([[(0.43, 0.395), (0.415, 0.515)]], 0.036), strokes([[(0.415, 0.515), (0.375, 0.405)]], 0.030))
    pf(cv, arm1, WHITE, 0.002, OL)
    cv.over('#c8ccd0', inner_edge(arm1, 0.007) * 0.35)
    cv.over(OL, strokes([[(0.362, 0.408), (0.39, 0.398)]], 0.0014))
    hand1 = poly(cr([(0.358, 0.402), (0.362, 0.385), (0.378, 0.372), (0.39, 0.38), (0.385, 0.40), (0.37, 0.41)], 3))
    pf(cv, hand1, SKIN, 0.0016, OL)
    cv.flat(strokes([cr([(0.372, 0.385), (0.362, 0.35), (0.356, 0.322)], 3, closed=False)], 0.002), '#2f6a2a')
    leaf = poly(cr([(0.363, 0.355), (0.343, 0.347), (0.334, 0.358), (0.352, 0.364)], 3))
    pf(cv, leaf, '#3f8a3a', 0.0012, OL)
    rose = dots([(0.355, 0.312, 0.0105), (0.349, 0.307, 0.0065), (0.361, 0.305, 0.0065)])
    pf(cv, rose, '#d8406a', 0.0014, OL)
    cv.over('#8a1838', strokes([cr([(0.349, 0.312), (0.356, 0.306), (0.361, 0.314)], 3, closed=False)], 0.0013))
    # --- head in strict profile
    head = poly(Lp(profile_pts(nose=1.05, chin=0.01, lip=0.9, jaw=-0.01)))
    pf(cv, head, SKIN, 0.0022, OL)
    soft_model(cv, head, '#8a4a2a', 0.02, 0.18)
    cv.over('#7a6a60', poly(Lp(cr([(-0.36, 0.30), (-0.30, 0.42), (-0.12, 0.47), (0.0, 0.30), (-0.15, 0.24)], 4))) * head * 0.12)
    # ear, pearl earring, hair at the temple
    hair = poly(Lp(cr([(0.16, -0.24), (0.36, -0.20), (0.42, -0.02), (0.36, 0.14), (0.26, 0.10), (0.20, -0.06)], 4))) * head
    pf(cv, hair, '#2a1a14', 0.0, OL)
    cv.over('#2a1a14', strokes([Lp(cr([(0.02, -0.20), (0.0, -0.08), (0.02, 0.02)], 3, closed=False))], 0.004))
    ear = poly(Lp(cr([(0.04, -0.07), (0.12, -0.08), (0.14, 0.04), (0.09, 0.13), (0.04, 0.10)], 4)))
    pf(cv, ear, SKIN, 0.0016, OL)
    cv.over(OL, strokes([Lp(cr([(0.10, -0.04), (0.07, 0.02), (0.09, 0.08)], 3, closed=False))], 0.0012))
    pe = Lp([(0.08, 0.15)])[0]
    cv.over('#c9952a', ring(pe[0], pe[1] + 0.004, 0.004, 0.004, 0.0015))
    pf(cv, ell(pe[0], pe[1] + 0.012, 0.0045, 0.0052), '#fbf8ee', 0.001, '#6a5a50')
    # eye in profile, brow, moustache, mouth
    e = Lp([(-0.25, -0.01)])[0]
    eye = poly(cr([(e[0] - 0.019, e[1] + 0.001), (e[0] - 0.006, e[1] - 0.0065), (e[0] + 0.012, e[1] - 0.005),
                   (e[0] + 0.016, e[1] + 0.001), (e[0] + 0.004, e[1] + 0.0055), (e[0] - 0.008, e[1] + 0.004)], 3))
    pf(cv, eye, '#faf6ec', 0.0013, OL)
    cv.flat(ell(e[0] - 0.007, e[1] - 0.0005, 0.0042) * eye, '#3a2414')
    cv.flat(ell(e[0] - 0.007, e[1] - 0.0005, 0.0022) * eye, '#0a0604')
    cv.over(OL, strokes([cr([(e[0] - 0.019, e[1] + 0.0005), (e[0] - 0.004, e[1] - 0.0075), (e[0] + 0.016, e[1] - 0.004)], 3,
                            closed=False)], 0.0016))
    cv.over('#2a1a14', brush(Lp(cr([(-0.36, -0.14), (-0.26, -0.17), (-0.12, -0.155)], 4, closed=False)), 0.0038, 0.3))
    mou = poly(Lp(cr([(-0.37, 0.172), (-0.30, 0.155), (-0.18, 0.165), (-0.10, 0.215), (-0.16, 0.225), (-0.28, 0.21),
                      (-0.385, 0.205)], 3)))
    pf(cv, mou, '#2a1a14', 0.0, OL)
    cv.over('#8a3a2a', strokes([Lp([(-0.385, 0.238), (-0.33, 0.243)])], 0.0018))
    cv.over(OL, strokes([Lp([(-0.42, 0.135), (-0.385, 0.15), (-0.40, 0.165)])], 0.0012))
    # small turban with a jewelled aigrette
    tur = poly(Lp(cr([(-0.37, -0.20), (-0.40, -0.40), (-0.30, -0.56), (-0.05, -0.64), (0.25, -0.60), (0.42, -0.44),
                      (0.43, -0.24), (0.20, -0.20), (-0.10, -0.17)], 4)))
    pf(cv, tur, '#f2ecd6', 0.002, OL)
    tf_ = [Lp(cr([(-0.36, -0.24 - k * 0.07), (0.0, -0.30 - k * 0.09), (0.42, -0.30 - k * 0.05)], 4, closed=False)) for k in range(4)]
    cv.over('#b8a878', strokes(tf_, 0.0016) * tur)
    band_ = poly(Lp(cr([(-0.38, -0.22), (0.0, -0.25), (0.43, -0.28), (0.43, -0.34), (0.0, -0.31), (-0.39, -0.29)], 3)))
    pf(cv, band_, GOLDC, 0.0014, OL)
    cv.over('#b02828', strokes([Lp([(-0.38, -0.255), (0.43, -0.31)])], 0.0022) * band_)
    plume = brush(Lp(cr([(-0.20, -0.58), (-0.12, -0.80), (0.05, -0.95), (0.28, -0.98)], 4, closed=False)), 0.012, 0.3)
    pf(cv, plume, '#f6f6f0', 0.0012, '#6a6a70')
    jw = Lp([(-0.20, -0.56)])[0]
    pf(cv, ell(jw[0], jw[1], 0.008, 0.010), '#c02040', 0.0014, OL)
    pf(cv, ell(jw[0], jw[1] + 0.016, 0.004), '#f8f4ea', 0.001, OL)
    # --- page border: buff margin with gold flowering plants, gold / blue / red rules
    ruled_border(cv, rng, 0.062, '#e8d8b4', ['#c9952a', '#1f3f8a', '#f4f0e4', '#b02828'])
    return fin(cv)


# ====================================================================== 6. ABBAS - Isfahan-school Persian miniature
def cloud_scroll(cx, cy, s, flip=False):
    """Chinese-style 'tchi' cloud ribbon used in Persian skies: returns a polyline."""
    pts = []
    for i in range(60):
        t = i / 59.0
        a = t * 4.2 * math.pi
        r = 0.35 * (1 - t) + 0.05
        x = -0.8 + 1.6 * t + r * 0.35 * math.cos(a)
        y = 0.25 * math.sin(t * 2 * math.pi) + r * 0.3 * math.sin(a)
        pts.append((x, y))
    return tf(pts, cx, cy, s, flip=flip)


def hz_abbas():
    cv = Canvas(2501)
    rng = cv.rng
    OL = '#3a2014'
    SKIN, GOLDS, TQ, COB = '#f0d6b6', '#dcb455', '#2fa8b0', '#1d3c9a'
    hx, hy, s = 0.49, 0.30, 0.155

    def Lf(pts, flip=False):
        return tf(pts, hx, hy, s, flip=flip)
    # --- gold sky with cloud ribbons
    cv.fill(GOLDS)
    cv.img = np.clip(cv.img * (0.94 + 0.12 * noise(rng, 20, 2)[..., None]), 0, 1)
    for (cx, cy, sc, fl) in ((0.30, 0.115, 0.085, False), (0.72, 0.105, 0.075, True)):
        cl = cloud_scroll(cx, cy, sc, fl)
        m = brush(cl, 0.016, 0.3)
        pf(cv, m, '#f4f0f0', 0.0016, '#4a6ab0')
        cv.over('#9ab0e0', brush([(x, y + 0.004) for x, y in cl], 0.005, 0.3) * m * 0.7)
    # --- turquoise dome of the Shah Mosque, behind on the right
    dome = poly(cr([(0.57, 0.40), (0.565, 0.33), (0.60, 0.25), (0.66, 0.205), (0.70, 0.18), (0.70, 0.18), (0.74, 0.205),
                    (0.80, 0.25), (0.835, 0.33), (0.83, 0.40)], 5))
    pf(cv, dome, TQ, 0.002, OL)
    net = []
    for k in range(-6, 7):
        x0 = 0.70 + k * 0.03
        net.append(cr([(x0, 0.40), (x0 + 0.012, 0.36), (x0 - 0.004, 0.30), (0.70 + k * 0.012, 0.22)], 4, closed=False))
    cv.over('#f4e070', strokes(net, 0.0022) * grow(dome, -0.004) * 0.9)
    sp = [(0.70 + rng.normal() * 0.06, 0.25 + rng.random() * 0.15, 0.003) for _ in range(40)]
    cv.flat(dots(sp) * grow(dome, -0.006), '#f8f4f0')
    cv.over('#1a6e80', inner_edge(dome, 0.012) * 0.4)
    fin_ = union(rect(0.697, 0.14, 0.703, 0.185), ell(0.70, 0.165, 0.007))
    pf(cv, fin_, '#e8c040', 0.0012, OL)
    drum = rect(0.565, 0.40, 0.835, 0.47)
    pf(cv, drum, COB, 0.002, OL)
    cv.flat(rect(0.565, 0.415, 0.835, 0.445), '#f4f0e8')
    cal = []
    xx = 0.57
    while xx < 0.83:
        h_ = 0.012 + rng.random() * 0.012
        cal.append([(xx, 0.44), (xx, 0.44 - h_)])
        cal.append([(xx, 0.44), (xx + 0.008, 0.437)])
        xx += 0.011
    cv.over(COB, strokes(cal, 0.0018) * rect(0.565, 0.415, 0.835, 0.445))
    # --- iwan portal on the left: cobalt tile frame, pointed arch, muqarnas niche
    port = rect(0.15, 0.17, 0.37, 0.60)
    pf(cv, port, COB, 0.002, OL)
    tl = []
    for xx in np.arange(0.15, 0.37, 0.022):
        for yy in np.arange(0.17, 0.60, 0.022):
            tl.append((xx + 0.011, yy + 0.011, 0.0055))
    cv.flat(dots(tl) * port, '#f0d860', 0.6)
    cv.flat(dots([(x + 0.011, y + 0.011, 0.0025) for (x, y, _) in [(p[0] - 0.011, p[1] - 0.011, 0) for p in tl]]) * port, TQ)
    arch = poly(cr([(0.19, 0.60), (0.19, 0.36), (0.205, 0.31), (0.24, 0.265), (0.26, 0.24), (0.26, 0.24), (0.28, 0.265),
                    (0.315, 0.31), (0.33, 0.36), (0.33, 0.60)], 5))
    pf(cv, arch, '#123060', 0.002, OL)
    muq = []
    for r in range(4):
        for k in range(r + 2):
            x = 0.26 + (k - (r + 1) / 2.0) * 0.026
            y = 0.30 + r * 0.035
            muq.append(cr([(x - 0.012, y + 0.02), (x - 0.012, y + 0.006), (x, y - 0.006), (x + 0.012, y + 0.006), (x + 0.012, y + 0.02)], 3))
    mm = polys(muq) * arch
    cv.flat(mm, TQ, 0.8)
    cv.over(OL, edge(mm, 0.0012) * arch)
    cv.flat(rect(0.20, 0.45, 0.32, 0.60) * arch, '#0c1c40')
    cv.over('#f4f0e8', frame_rect(0.157, 0.177, 0.363, 0.593, 0.005))
    # --- carpet
    car = rect(XL, 0.60, XR, 1.1)
    cv.flat(car, '#a62a26')
    cb = sub(rect(XL, 0.60, XR, 1.1), rect(XL, 0.645, XR, 1.1))
    cv.flat(cb, '#1d2c6a')
    cv.flat(dots([(x, 0.6225, 0.007) for x in np.arange(VX0, VX1, 0.03)]), '#e8c04a')
    cv.flat(dots([(x + 0.015, 0.6225, 0.004) for x in np.arange(VX0, VX1, 0.03)]), '#f4f0e8')
    med = poly([(0.5, 0.70), (0.66, 0.80), (0.5, 0.90), (0.34, 0.80)])
    pf(cv, med, '#1d2c6a', 0.0016, '#e8c04a')
    cv.flat(poly([(0.5, 0.74), (0.60, 0.80), (0.5, 0.86), (0.40, 0.80)]), '#e8c04a')
    fl_ = [(VX0 + 0.02 + rng.random() * (VX1 - VX0 - 0.04), 0.66 + rng.random() * 0.26, 0.005) for _ in range(40)]
    cv.flat(sub(dots(fl_), grow(med, 0.01)), '#e8d070', 0.8)
    # --- seated figure: knees, blue coat, gold brocade robe, sash
    legs = poly(cr([(0.37, 0.58), (0.31, 0.66), (0.245, 0.76), (0.26, 0.83), (0.40, 0.85), (0.60, 0.85), (0.74, 0.83),
                    (0.755, 0.76), (0.69, 0.66), (0.63, 0.58)], 5))
    pf(cv, legs, COB, 0.002, OL)
    skirt = sub(legs, poly([(0.47, 0.60), (0.53, 0.60), (0.60, 0.86), (0.40, 0.86)]))
    pf(cv, skirt, '#e3b440', 0.0018, OL)
    diaper(cv, grow(skirt, -0.004), 0.24, 0.60, 0.77, 0.86, 0.024, '#b07a2a', '#c03a2a')
    cv.over(OL, strokes([cr([(0.26, 0.80), (0.36, 0.765), (0.45, 0.78)], 4, closed=False),
                         cr([(0.74, 0.80), (0.64, 0.765), (0.55, 0.78)], 4, closed=False),
                         cr([(0.30, 0.70), (0.33, 0.75)], 3, closed=False), cr([(0.70, 0.70), (0.67, 0.75)], 3, closed=False)], 0.0016))
    shoes = dots([(0.44, 0.845, 0.026, 0.011), (0.56, 0.845, 0.026, 0.011)])
    pf(cv, shoes, '#7a2a1e', 0.0016, OL)
    coat = poly(cr([(0.44, 0.40), (0.38, 0.41), (0.36, 0.50), (0.37, 0.60), (0.63, 0.60), (0.64, 0.50), (0.62, 0.41),
                    (0.56, 0.40)], 4))
    pf(cv, coat, COB, 0.002, OL)
    robe = poly(cr([(0.43, 0.395), (0.37, 0.405), (0.345, 0.47), (0.355, 0.60), (0.46, 0.60), (0.47, 0.50), (0.50, 0.43),
                    (0.53, 0.50), (0.54, 0.60), (0.645, 0.60), (0.655, 0.47), (0.63, 0.405), (0.57, 0.395)], 4))
    pf(cv, robe, '#e3b440', 0.002, OL)
    diaper(cv, grow(robe, -0.004), 0.34, 0.40, 0.67, 0.61, 0.024, '#b07a2a', '#c03a2a')
    sash = poly([(0.355, 0.565), (0.645, 0.565), (0.648, 0.605), (0.352, 0.605)])
    pf(cv, sash, '#f4f0e8', 0.0018, OL)
    cv.over('#c03a2a', strokes([[(0.355, 0.575), (0.645, 0.575)], [(0.355, 0.593), (0.645, 0.593)]], 0.0035) * sash)
    # arms in blue sleeves, holding an open book in the lap
    armL = union(strokes([[(0.375, 0.42), (0.345, 0.55)]], 0.045), strokes([[(0.345, 0.55), (0.42, 0.635)]], 0.036))
    armR = union(strokes([[(0.625, 0.42), (0.655, 0.55)]], 0.045), strokes([[(0.655, 0.55), (0.58, 0.635)]], 0.036))
    for am_ in (armL, armR):
        pf(cv, am_, COB, 0.002, OL)
    cuffs = union(strokes([[(0.405, 0.615), (0.43, 0.645)]], 0.010), strokes([[(0.595, 0.615), (0.57, 0.645)]], 0.010))
    cv.flat(cuffs, '#e3b440')
    book = poly([(0.42, 0.615), (0.50, 0.632), (0.58, 0.615), (0.585, 0.675), (0.50, 0.69), (0.415, 0.675)])
    pf(cv, book, '#a82a26', 0.002, OL)
    pages = poly([(0.425, 0.62), (0.50, 0.635), (0.575, 0.62), (0.578, 0.668), (0.50, 0.683), (0.422, 0.668)])
    pf(cv, pages, '#f6f0dc', 0.0014, OL)
    cv.over(OL, strokes([[(0.50, 0.635), (0.50, 0.683)]], 0.0016))
    txt = []
    for k in range(5):
        y = 0.632 + k * 0.009
        txt.append([(0.432, y + 0.002), (0.492, y + 0.012)])
        txt.append([(0.508, y + 0.012), (0.568, y + 0.002)])
    cv.over('#2a2a3a', strokes(txt, 0.0014) * pages * 0.8)
    hands = dots([(0.43, 0.65, 0.012, 0.010), (0.57, 0.65, 0.012, 0.010)])
    pf(cv, hands, SKIN, 0.0014, OL)
    # neck
    neck = rect(0.47, 0.35, 0.525, 0.41)
    pf(cv, neck, SKIN, 0.0016, OL)
    cv.over('#f4f0e8', strokes([cr([(0.445, 0.40), (0.50, 0.425), (0.555, 0.40)], 4, closed=False)], 0.006))
    # --- three-quarter face turned to the left
    face = poly(Lf(threeq_pts()))
    pf(cv, face, SKIN, 0.002, OL)
    soft_model(cv, face, '#b07050', 0.018, 0.16)
    ear = poly(Lf(cr([(0.33, -0.06), (0.42, -0.08), (0.45, 0.04), (0.40, 0.14), (0.34, 0.10)], 4)))
    pf(cv, ear, SKIN, 0.0016, OL)
    for (u, v, w_, sc) in ((0.04, -0.03, 0.17, 1.0), (-0.255, -0.03, 0.12, 0.85)):
        ex, ey = Lf([(u, v)])[0]
        ep = poly(almond(ex, ey, w_ * s, 0.035 * s * sc, tilt=0.01 * s))
        pf(cv, ep, '#f8f4ec', 0.0, OL)
        cv.flat(ell(ex - 0.012 * s, ey + 0.002 * s, 0.04 * s * sc) * ep, '#1a1008')
        cv.over(OL, brush([(ex - w_ * s * 0.55, ey - 0.002), (ex, ey - 0.042 * s), (ex + w_ * s * 0.55, ey - 0.012 * s)], 0.0035, 0.4))
        cv.over('#1a1008', brush([(ex - w_ * s * 0.55, ey - 0.09 * s), (ex, ey - 0.12 * s), (ex + w_ * s * 0.6, ey - 0.10 * s)], 0.0045, 0.3))
    cv.over(OL, brush(Lf(cr([(-0.13, -0.08), (-0.17, 0.05), (-0.23, 0.15), (-0.19, 0.18), (-0.14, 0.175)], 3, closed=False)),
                      0.003, 0.5))
    lips = poly(Lf(cr([(-0.20, 0.30), (-0.13, 0.285), (-0.04, 0.30), (-0.12, 0.325)], 4)))
    pf(cv, lips, '#c0605a', 0.0012, OL)
    # long drooping moustache, no beard
    mus = union(brush(Lf(cr([(-0.15, 0.225), (-0.04, 0.24), (0.06, 0.32), (0.12, 0.45), (0.13, 0.58)], 4, closed=False)), 0.012, 0.15),
                brush(Lf(cr([(-0.15, 0.225), (-0.25, 0.25), (-0.31, 0.32), (-0.34, 0.44), (-0.35, 0.54)], 4, closed=False)), 0.010, 0.15))
    pf(cv, mus, '#1e140e', 0.0, OL)
    # --- large Safavid turban wound round the red taj baton
    taj = rrect(0.483, 0.085, 0.507, 0.20, 0.008)
    pf(cv, taj, '#c02a22', 0.0018, OL)
    cv.over('#e86a50', rect(0.487, 0.095, 0.492, 0.19) * 0.6)
    tur = poly(Lf(cr([(-0.40, -0.24), (-0.55, -0.40), (-0.58, -0.62), (-0.42, -0.82), (-0.10, -0.92), (0.22, -0.90),
                      (0.52, -0.76), (0.62, -0.55), (0.56, -0.34), (0.42, -0.22), (0.0, -0.17)], 5)))
    pf(cv, tur, '#f8f6ee', 0.002, OL)
    wr = [Lf(cr([(-0.55, -0.40 - k * 0.09), (0.0, -0.30 - k * 0.12), (0.58, -0.48 - k * 0.07)], 4, closed=False)) for k in range(5)]
    wr += [Lf(cr([(-0.50, -0.75 + k * 0.10), (0.0, -0.62 + k * 0.03), (0.55, -0.70 + k * 0.08)], 4, closed=False)) for k in range(2)]
    cv.over('#a8a8b0', strokes(wr, 0.0016) * tur)
    cv.over('#c8c8d0', inner_edge(tur, 0.008) * 0.4)
    feather = brush(Lf(cr([(0.30, -0.80), (0.42, -1.05), (0.55, -1.22), (0.70, -1.28)], 4, closed=False)), 0.010, 0.3)
    pf(cv, feather, '#1e140e', 0.0, OL)
    jw = Lf([(0.30, -0.78)])[0]
    pf(cv, ell(jw[0], jw[1], 0.007), '#e8c040', 0.0012, OL)
    # --- page border: lapis margin with gold arabesque, gold / white / red rules
    ruled_border(cv, rng, 0.058, '#1b2c66', ['#d8b04a', '#f4f0e4', '#b02828', '#d8b04a'], motif='arabesque', motif_col='#d8b04a')
    return fin(cv)


# ====================================================================== 7. LADY SIX SKY - Classic Maya polychrome vase
def maya_glyph(rng, x, y, w):
    """One Maya glyph block (main sign + affixes) as (fill polygons/dots, outline mask). Returns masks."""
    h = w
    blk = rrect(x, y, x + w, y + h, w * 0.22)
    parts = []
    # prefix on the left and superfix on top
    pre = rrect(x + w * 0.04, y + w * 0.2, x + w * 0.26, y + h * 0.92, w * 0.08)
    sup = rrect(x + w * 0.3, y + w * 0.04, x + w * 0.94, y + h * 0.26, w * 0.08)
    main = rrect(x + w * 0.3, y + h * 0.32, x + w * 0.94, y + h * 0.94, w * 0.18)
    k = rng.integers(0, 4)
    det = []
    if k == 0:     # ahau-like face
        det += [('d', (x + w * 0.52, y + h * 0.56, w * 0.05)), ('d', (x + w * 0.72, y + h * 0.56, w * 0.05)),
                ('d', (x + w * 0.62, y + h * 0.80, w * 0.06)), ('l', [(x + w * 0.42, y + h * 0.45), (x + w * 0.82, y + h * 0.45)])]
    elif k == 1:   # cartouche with dots
        det += [('l', [(x + w * 0.38, y + h * 0.5), (x + w * 0.86, y + h * 0.5)])]
        det += [('d', (x + w * (0.42 + i * 0.14), y + h * 0.72, w * 0.045)) for i in range(4)]
    elif k == 2:   # curl
        det += [('l', [(x + w * 0.4, y + h * 0.8), (x + w * 0.5, y + h * 0.45), (x + w * 0.75, y + h * 0.42),
                       (x + w * 0.8, y + h * 0.65), (x + w * 0.62, y + h * 0.7), (x + w * 0.6, y + h * 0.58)])]
    else:          # cross-hatched
        det += [('l', [(x + w * 0.35, y + h * 0.4), (x + w * 0.9, y + h * 0.9)]), ('l', [(x + w * 0.9, y + h * 0.4), (x + w * 0.35, y + h * 0.9)])]
    det += [('l', [(x + w * 0.1, y + h * (0.35 + i * 0.18)), (x + w * 0.2, y + h * (0.35 + i * 0.18))]) for i in range(3)]
    det += [('d', (x + w * (0.4 + i * 0.16), y + h * 0.15, w * 0.04)) for i in range(4)]
    return union(pre, sup, main), det


def draw_glyphs(cv, rng, cells, fill='#f0d8a8', ol='#1a120c', w_line=0.0026):
    fills, lines, dd = [], [], []
    for (x, y, w) in cells:
        m, det = maya_glyph(rng, x, y, w)
        fills.append(m)
        for t, d in det:
            (lines if t == 'l' else dd).append(d)
    m = union(*fills)
    cv.flat(m, fill)
    cv.over(ol, edge(m, w_line))
    cv.over(ol, strokes(lines, w_line * 0.8))
    cv.flat(dots(dd), ol)


def hz_lady_six_sky():
    cv = Canvas(2601)
    rng = cv.rng
    OL = '#160e0a'
    CREAM, ORANGE, RED, DRED = '#ecd2a0', '#d8783a', '#b33a26', '#7a1e16'
    JADE, MBLUE, SKIN = '#3f9a72', '#4ea6b4', '#c8784a'
    hx, hy, s = 0.53, 0.335, 0.165

    def Lp(pts):
        return tf(pts, hx, hy, s)

    def ink(m, col, w=0.0035):
        pf(cv, m, col, w, OL)
    cv.fill(CREAM)
    cv.img = np.clip(cv.img * (0.93 + 0.12 * noise(rng, 12, 3)[..., None]), 0, 1)
    # rim bands and the glyph band (Primary Standard Sequence)
    cv.flat(band(-0.1, 0.032), DRED)
    cv.flat(band(0.032, 0.040), OL)
    draw_glyphs(cv, rng, [(VX0 + 0.03 + i * 0.124, 0.048, 0.072) for i in range(6)])
    cv.flat(band(0.128, 0.136), OL)
    cv.flat(band(0.136, 0.148), RED)
    cv.flat(band(0.94, 0.948), OL)
    cv.flat(band(0.948, 1.1), DRED)
    # glyph column behind her
    draw_glyphs(cv, rng, [(0.745, 0.44 + i * 0.094, 0.082) for i in range(5)])
    # --- spear (behind the arm)
    shaft = strokes([[(0.355, 0.21), (0.355, 0.935)]], 0.010)
    ink(shaft, '#8a5a30', 0.0028)
    blade = poly(cr([(0.355, 0.155), (0.37, 0.19), (0.366, 0.225), (0.344, 0.225), (0.34, 0.19)], 3))
    ink(blade, '#3a3a3e', 0.0028)
    tuft = polys([cr([(0.355, 0.225), (0.33 - k * 0.006, 0.25 + k * 0.006), (0.34, 0.255), (0.355, 0.235)], 3) for k in range(3)]
                 + [cr([(0.355, 0.225), (0.38 + k * 0.006, 0.25 + k * 0.006), (0.37, 0.255), (0.355, 0.235)], 3) for k in range(3)])
    ink(tuft, RED, 0.0022)
    # --- feather panache arching back from the headdress
    plumes = []
    base = Lp([(0.05, -0.80)])[0]
    for k in range(7):
        a = -60 + k * 17
        L_ = 0.25 + 0.07 * math.sin(k)
        ex = base[0] + L_ * math.cos(math.radians(a)) * 0.9
        ey = base[1] + L_ * math.sin(math.radians(a)) * 0.55
        mx = base[0] + L_ * 0.5 * math.cos(math.radians(a - 25))
        my = base[1] + L_ * 0.5 * math.sin(math.radians(a - 25)) * 0.8 - 0.03
        plumes.append(brush(cr([base, (mx, my), (ex, ey)], 6, closed=False), 0.032, 0.15))
    for k, pm in enumerate(plumes):
        ink(pm, (JADE, MBLUE)[k % 2], 0.0026)
    rib = [cr([base, ((base[0] * 2 + (base[0] + 0.25 * math.cos(math.radians(-60 + k * 17)) * 0.9)) / 3,
                      base[1] - 0.05), (base[0] + 0.25 * math.cos(math.radians(-60 + k * 17)) * 0.85,
                                         base[1] + 0.25 * math.sin(math.radians(-60 + k * 17)) * 0.5)], 6, closed=False)
           for k in range(7)]
    cv.over(OL, strokes(rib, 0.0014) * 0.6)
    # --- hair falling behind
    hair = poly(Lp(cr([(0.10, -0.40), (0.40, -0.25), (0.48, 0.20), (0.46, 0.80), (0.30, 0.92), (0.20, 0.50), (0.10, 0.10)], 4)))
    ink(hair, '#1e140e', 0.0)
    # --- body: netted jade skirt, waist, torso
    skirt = poly(cr([(0.43, 0.62), (0.40, 0.75), (0.38, 0.93), (0.68, 0.93), (0.66, 0.75), (0.63, 0.62)], 4))
    ink(skirt, '#d8c08a')
    net = []
    for k in range(-12, 13):
        x0 = 0.53 + k * 0.03
        net.append([(x0, 0.62), (x0 + 0.33, 0.95)])
        net.append([(x0, 0.62), (x0 - 0.33, 0.95)])
    cv.over(OL, strokes(net, 0.0018) * skirt)
    bd = []
    for k in range(-12, 13):
        for j in range(12):
            x = 0.53 + k * 0.03 + (j % 2) * 0.015
            y = 0.62 + j * 0.0275 + 0.0137
            bd.append((x, y, 0.0058))
    jm = dots(bd) * skirt
    cv.flat(jm, JADE)
    cv.over(OL, edge(jm, 0.0012) * skirt * 0.8)
    fringe = dots([(0.39 + k * 0.0145, 0.935, 0.0065) for k in range(21)])
    ink(fringe, JADE, 0.0016)
    torso = poly(cr([(0.47, 0.43), (0.44, 0.47), (0.435, 0.56), (0.44, 0.63), (0.63, 0.63), (0.64, 0.55), (0.63, 0.47),
                     (0.60, 0.43)], 4))
    ink(torso, SKIN)
    huipil = poly(cr([(0.445, 0.50), (0.44, 0.63), (0.635, 0.63), (0.63, 0.50), (0.54, 0.52)], 4))
    ink(huipil, '#f2e2c0', 0.0026)
    cv.over(RED, strokes([[(0.445, 0.535), (0.63, 0.535)]], 0.004) * huipil)
    belt = poly([(0.425, 0.605), (0.645, 0.605), (0.65, 0.645), (0.42, 0.645)])
    ink(belt, DRED)
    pl = dots([(0.45 + k * 0.035, 0.625, 0.009, 0.013) for k in range(6)])
    ink(pl, JADE, 0.0018)
    # --- shield on the back arm
    sh = ell(0.635, 0.585, 0.058)
    ink(sh, '#e8c070')
    cv.flat(ring(0.635, 0.585, 0.046, 0.046, 0.008), RED)
    spots = dots([(0.635 + 0.022 * math.cos(a), 0.585 + 0.022 * math.sin(a), 0.006) for a in np.linspace(0, 2 * math.pi, 6)[:-1]]
                 + [(0.635, 0.585, 0.008)])
    cv.flat(spots, OL)
    feathers = polys([cr([(0.635 + 0.05 * math.cos(math.radians(a)), 0.585 + 0.05 * math.sin(math.radians(a))),
                          (0.635 + 0.085 * math.cos(math.radians(a - 6)), 0.585 + 0.085 * math.sin(math.radians(a - 6))),
                          (0.635 + 0.085 * math.cos(math.radians(a + 6)), 0.585 + 0.085 * math.sin(math.radians(a + 6)))], 2)
                      for a in range(30, 160, 22)])
    ink(sub(feathers, sh), JADE, 0.0022)
    # --- front arm gripping the spear
    arm = union(strokes([[(0.465, 0.45), (0.43, 0.535)]], 0.036), strokes([[(0.43, 0.535), (0.365, 0.49)]], 0.03))
    ink(arm, SKIN)
    cuff = strokes([[(0.40, 0.495), (0.392, 0.528)]], 0.012)
    ink(cuff, JADE, 0.0018)
    fist = poly(cr([(0.34, 0.47), (0.375, 0.468), (0.385, 0.50), (0.37, 0.515), (0.34, 0.51)], 3))
    ink(fist, SKIN, 0.0026)
    cv.over(OL, strokes([[(0.343, 0.483), (0.37, 0.48)], [(0.343, 0.496), (0.37, 0.494)]], 0.0016))
    # --- head: sloping forehead, long nose, jade ear spool
    head = poly(Lp(profile_pts(nose=1.45, slope=0.22, chin=-0.02, lip=1.4, back=-0.04)))
    ink(head, SKIN)
    e = Lp([(-0.21, -0.03)])[0]
    ep = almond(e[0], e[1], 0.026, 0.0075, inner_drop=0.003)
    ink(poly(ep), '#f6efe0', 0.0022)
    cv.flat(ell(e[0] - 0.006, e[1] + 0.001, 0.0035), OL)
    cv.over(OL, strokes([Lp([(-0.385, 0.24), (-0.33, 0.25)])], 0.0022))
    cv.over(OL, strokes([Lp([(-0.43, 0.13), (-0.38, 0.15), (-0.40, 0.165)])], 0.0018))
    spool = ell(*Lp([(0.08, 0.04)])[0], 0.016)
    ink(spool, JADE, 0.0026)
    sx_, sy_ = Lp([(0.08, 0.04)])[0]
    cv.flat(ell(sx_, sy_, 0.006), '#f0e8d0')
    ink(strokes([[(sx_, sy_ + 0.016), (sx_, sy_ + 0.04)]], 0.006), JADE, 0.0018)
    # jade bead collar
    col = []
    for r_, n_ in ((0.055, 13), (0.075, 17)):
        for a in np.linspace(15, 165, n_):
            col.append((0.535 + r_ * 1.2 * math.cos(math.radians(a)), 0.425 + r_ * 0.8 * math.sin(math.radians(a)), 0.0095))
    ink(dots(col), JADE, 0.0018)
    # --- jaguar headdress: the animal's head above her own, jaws open over her brow
    jag = poly(Lp(cr([(-0.30, -0.40), (-0.46, -0.40), (-0.62, -0.42), (-0.72, -0.50), (-0.70, -0.60), (-0.58, -0.70),
                      (-0.42, -0.80), (-0.18, -0.92), (0.10, -0.92), (0.30, -0.82), (0.40, -0.62), (0.36, -0.42), (0.10, -0.34)], 5)))
    ink(jag, '#e0a040')
    ear_ = poly(Lp(cr([(0.02, -0.88), (0.06, -1.02), (0.18, -1.02), (0.20, -0.88)], 3)))
    ink(ear_, '#e0a040')
    cv.flat(poly(Lp(cr([(0.07, -0.90), (0.10, -0.98), (0.16, -0.98), (0.16, -0.90)], 3))), RED)
    ros = [(-0.10, -0.80), (0.12, -0.78), (0.26, -0.64), (0.04, -0.62), (-0.20, -0.66), (0.20, -0.48), (-0.02, -0.46)]
    for (u, v) in ros:
        x, y = Lp([(u, v)])[0]
        cv.over(OL, ring(x, y, 0.0085, 0.0085, 0.003) * jag)
        cv.flat(ell(x, y, 0.0028) * jag, OL)
    je = Lp([(-0.42, -0.66)])[0]
    ink(ell(je[0], je[1], 0.012, 0.009), '#f6efe0', 0.0024)
    cv.flat(ell(je[0] - 0.003, je[1] + 0.001, 0.0045), OL)
    cv.over(OL, brush([(je[0] - 0.02, je[1] - 0.012), (je[0], je[1] - 0.02), (je[0] + 0.022, je[1] - 0.014)], 0.005, 0.3))
    nose_ = Lp([(-0.70, -0.56)])[0]
    cv.flat(ell(nose_[0], nose_[1], 0.007, 0.006), OL)
    cv.over(OL, strokes([Lp(cr([(-0.70, -0.47), (-0.58, -0.49), (-0.46, -0.47)], 3, closed=False))], 0.0024))
    fang = polys([Lp([(-0.66, -0.43), (-0.60, -0.43), (-0.63, -0.31)]), Lp([(-0.50, -0.41), (-0.44, -0.41), (-0.47, -0.31)])])
    ink(fang, '#f6efe0', 0.0018)
    hb = poly(Lp(cr([(-0.44, -0.33), (0.0, -0.29), (0.36, -0.36), (0.36, -0.24), (0.0, -0.18), (-0.43, -0.23)], 3)))
    ink(hb, RED, 0.0026)
    cv.flat(dots([tuple(Lp([(u, -0.265 + 0.05 * abs(u))])[0]) + (0.007,) for u in np.linspace(-0.36, 0.30, 6)]), MBLUE)
    # --- bound captive kneeling at her feet, head bowed, arms tied behind
    CS = '#a8603a'
    thigh = brush([(0.19, 0.885), (0.25, 0.888), (0.305, 0.892)], 0.042, 0.8)
    shin = brush([(0.30, 0.905), (0.24, 0.925), (0.17, 0.928)], 0.03, 0.7)
    ink(union(shin, thigh), CS, 0.003)
    torso_c = poly(cr([(0.18, 0.885), (0.175, 0.83), (0.19, 0.795), (0.235, 0.79), (0.25, 0.83), (0.24, 0.885)], 4))
    ink(torso_c, CS, 0.003)
    loin = poly([(0.172, 0.86), (0.25, 0.86), (0.255, 0.905), (0.17, 0.90)])
    ink(loin, '#f2e8d0', 0.0026)
    arm_c = brush([(0.19, 0.805), (0.165, 0.84), (0.17, 0.865)], 0.022, 0.8)
    ink(arm_c, CS, 0.0026)
    cv.flat(strokes([[(0.158, 0.85), (0.185, 0.855)], [(0.158, 0.86), (0.185, 0.865)]], 0.0035), OL)
    cap_head = poly(tf(profile_pts(nose=1.2, slope=0.1), 0.235, 0.762, 0.07, flip=True, ang=-25))
    ink(cap_head, CS, 0.003)
    cv.flat(poly(tf(cr([(0.0, -0.52), (0.40, -0.36), (0.44, 0.05), (0.24, 0.0), (0.10, -0.20)], 3), 0.235, 0.762, 0.07,
                    flip=True, ang=-25)), OL)
    ce = tf([(-0.21, -0.03)], 0.235, 0.762, 0.07, flip=True, ang=-25)[0]
    cv.over(OL, strokes([[(ce[0] - 0.005, ce[1] + 0.003), (ce[0] + 0.005, ce[1] + 0.005)]], 0.0022))
    cv.flat(strokes([cr([(0.23, 0.795), (0.225, 0.81), (0.235, 0.83)], 3, closed=False)], 0.006), '#f2e8d0')
    # --- vessel curvature, worn slip and fine crazing
    t = np.clip(np.abs(XN - 0.5) / 0.40, 0, 1)
    cv.mul(t ** 3, 0.32)
    plaster(cv, rng, 0.04, 5, '#5a3a20')
    wear = np.clip((noise(rng, 8, 3) - 0.62) * 3, 0, 1)
    cv.over(CREAM, wear * 0.25)
    return fin(cv)


# ====================================================================== 8. SONGTSEN GAMPO - Tibetan thangka
def ti_cloud(cx, cy, s):
    """Tibetan cloud: a cluster of lobes with curled edges -> (fill mask points list of circles, curl lines)."""
    lobes = [(cx - 0.9 * s, cy + 0.15 * s, 0.45 * s), (cx - 0.35 * s, cy - 0.15 * s, 0.6 * s), (cx + 0.3 * s, cy - 0.1 * s, 0.55 * s),
             (cx + 0.85 * s, cy + 0.15 * s, 0.42 * s), (cx, cy + 0.2 * s, 0.5 * s)]
    curls = []
    for (x, y, r) in lobes[:4]:
        curls.append(arcpts(x, y + r * 0.15, r * 0.55, r * 0.5, 200, 340, 10))
    return lobes, curls


def hz_songtsen_gampo():
    cv = Canvas(2701)
    rng = cv.rng
    OL = '#4a1a10'
    GOLDT, MAL, AZU, CIN, OCH = '#e0b040', '#2f8a5a', '#2a5aa8', '#c8382a', '#d89a40'
    SKIN = '#ecc48a'
    hx, hy, s = 0.5, 0.235, 0.145

    def Lf(pts):
        return tf(pts, hx, hy, s)

    def gl(m, col, w=0.0022, oc=GOLDT):
        pf(cv, m, col, w, oc)
    # --- sky, clouds, snow peaks, green hills
    cv.fill(vgrad('#123a5a', '#4f86a0', 0.0, 0.62))
    for (cx, cy, sc) in ((0.24, 0.12, 0.045), (0.77, 0.15, 0.04), (0.20, 0.34, 0.035), (0.80, 0.36, 0.038)):
        lobes, curls = ti_cloud(cx, cy, sc)
        m = dots(lobes)
        pf(cv, m, '#f4ecf0', 0.0018, '#6a7ab0')
        cv.over('#e8a0b0', blur(shift(m, 0, 0.006), 0.004) * m * 0.35)
        cv.over('#6a7ab0', strokes(curls, 0.0014))
    for side in (-1, 1):
        peaks = []
        for k, (dx, h_, w_) in enumerate(((0.33, 0.20, 0.13), (0.24, 0.16, 0.10), (0.39, 0.13, 0.10))):
            px_ = 0.5 + side * dx
            peaks.append([(px_ - w_, 0.64), (px_ - w_ * 0.2, 0.64 - h_ * 0.85), (px_, 0.64 - h_), (px_ + w_ * 0.25, 0.64 - h_ * 0.8),
                          (px_ + w_, 0.64)])
        pm = polys(peaks)
        pf(cv, pm, '#f4f6fa', 0.0018, '#3a5a90')
        cv.over('#9ab4d8', polys([[(p[2][0], p[2][1]), (p[4][0], p[4][1]), (p[2][0] + 0.02, p[4][1])] for p in peaks]) * pm * 0.6)
    hills = poly(cr([(XL, 0.60), (0.25, 0.62), (0.5, 0.60), (0.75, 0.62), (XR, 0.60), (XR, 1.1), (XL, 1.1)], 4))
    pf(cv, hills, '#3f8a4a', 0.0018, OL)
    cv.over('#2a6a3a', strokes([cr([(XL, 0.70 + k * 0.06), (0.3, 0.68 + k * 0.06), (0.7, 0.71 + k * 0.06), (XR, 0.69 + k * 0.06)], 4,
                                   closed=False) for k in range(5)], 0.0018) * hills * 0.7)
    # lake with lotus on the right
    lake = ell(0.74, 0.86, 0.11, 0.045)
    pf(cv, lake, '#5ab0c8', 0.0018, OL)
    cv.over('#f4f6fa', strokes([[(0.68, 0.85), (0.72, 0.85)], [(0.75, 0.875), (0.80, 0.875)]], 0.0016) * lake)
    # --- the Red Hill of Lhasa with the palace, lower left
    hill = poly(cr([(0.13, 0.94), (0.16, 0.84), (0.22, 0.79), (0.30, 0.78), (0.36, 0.83), (0.38, 0.94)], 4))
    pf(cv, hill, '#a8482e', 0.0018, OL)
    pal = rect(0.175, 0.725, 0.335, 0.80)
    pf(cv, pal, '#f4f0e6', 0.0018, OL)
    red = rect(0.225, 0.70, 0.29, 0.765)
    pf(cv, red, '#9a2a24', 0.0018, OL)
    pf(cv, rect(0.22, 0.692, 0.295, 0.702), GOLDT, 0.0012, OL)
    win = []
    for yy in (0.745, 0.77):
        for xx in np.arange(0.185, 0.33, 0.016):
            if not (0.22 < xx < 0.29 and yy < 0.765):
                win.append([(xx, yy), (xx + 0.007, yy), (xx + 0.007, yy + 0.01), (xx, yy + 0.01)])
    for xx in np.arange(0.232, 0.285, 0.014):
        win.append([(xx, 0.715), (xx + 0.006, 0.715), (xx + 0.006, 0.725), (xx, 0.725)])
    cv.flat(polys(win), '#2a1a14')
    # --- aureole (body halo) and head halo
    aur = ell(0.5, 0.47, 0.265, 0.31)
    cv.flat(ell(0.5, 0.47, 0.285, 0.33), CIN)
    cv.flat(ell(0.5, 0.47, 0.275, 0.32), GOLDT)
    cv.flat(aur, MAL)
    rays = [[(0.5, 0.47), (0.5 + 0.3 * math.cos(a), 0.47 + 0.34 * math.sin(a))] for a in np.linspace(0, 2 * math.pi, 73)[:-1]]
    cv.over('#7ac08a', strokes(rays, 0.0016) * aur * 0.45)
    halo = ell(hx, hy - 0.01, 0.112)
    cv.flat(ell(hx, hy - 0.01, 0.122), GOLDT)
    cv.flat(halo, '#8a3a24')
    cv.flat(ring(hx, hy - 0.01, 0.09, 0.09, 0.006), '#a8502e')
    # --- throne and lotus seat
    thr = rect(0.31, 0.76, 0.69, 0.86)
    gl(thr, AZU)
    cv.flat(rect(0.31, 0.785, 0.69, 0.80), CIN)
    cloth = poly([(0.40, 0.77), (0.60, 0.77), (0.58, 0.87), (0.50, 0.895), (0.42, 0.87)])
    gl(cloth, CIN)
    cv.over(GOLDT, strokes([[(0.43, 0.80), (0.5, 0.86), (0.57, 0.80)], [(0.5, 0.79), (0.5, 0.87)]], 0.0022) * cloth)
    pet = []
    for k in range(9):
        px_ = 0.33 + k * 0.0425
        pet.append(cr([(px_ - 0.024, 0.765), (px_ - 0.02, 0.735), (px_, 0.715), (px_ + 0.02, 0.735), (px_ + 0.024, 0.765)], 3))
    pm = polys(pet)
    pf(cv, pm, '#f0a8b8', 0.0018, OL)
    cv.over('#d86080', polys([[(p[0][0] + 0.01, p[0][1]), (p[2][0], p[2][1] + 0.012), (p[4][0] - 0.01, p[4][1])] for p in pet]) * pm * 0.5)
    pet2 = []
    for k in range(8):
        px_ = 0.35 + k * 0.043
        pet2.append(cr([(px_ - 0.022, 0.74), (px_ - 0.016, 0.712), (px_, 0.698), (px_ + 0.016, 0.712), (px_ + 0.022, 0.74)], 3))
    pf(cv, polys(pet2), '#f8d0d8', 0.0018, OL)
    # --- seated figure: crossed legs, white-and-gold brocade robe, red inner garment
    legs = poly(cr([(0.37, 0.56), (0.30, 0.62), (0.265, 0.68), (0.29, 0.72), (0.40, 0.725), (0.60, 0.725), (0.71, 0.72),
                    (0.735, 0.68), (0.70, 0.62), (0.63, 0.56)], 5))
    gl(legs, '#f6f2e8')
    cv.over('#c8b890', strokes([cr([(0.29, 0.70), (0.42, 0.66), (0.50, 0.69)], 4, closed=False),
                                cr([(0.71, 0.70), (0.58, 0.66), (0.50, 0.69)], 4, closed=False)], 0.002))
    torso = poly(cr([(0.44, 0.33), (0.385, 0.345), (0.36, 0.42), (0.37, 0.58), (0.63, 0.58), (0.64, 0.42), (0.615, 0.345),
                     (0.56, 0.33)], 4))
    gl(torso, '#f6f2e8')
    inner = poly([(0.46, 0.335), (0.54, 0.335), (0.535, 0.45), (0.50, 0.50), (0.465, 0.45)])
    gl(inner, CIN, 0.0018)
    robe_area = grow(union(legs, torso), -0.004) * (1 - grow(inner, 0.004))
    rnd = []
    j = 0
    for yy in np.arange(0.35, 0.73, 0.034):
        for xx in np.arange(0.26 + (0.019 if j % 2 else 0), 0.75, 0.038):
            rnd.append((xx, yy, 0.0085))
        j += 1
    cv.over(GOLDT, ring_dots(rnd, 0.0022) * robe_area)
    cv.flat(dots([(x, y, 0.0028) for (x, y, r) in rnd]) * robe_area, GOLDT)
    cv.over(GOLDT, strokes([cr([(0.40, 0.36), (0.44, 0.50), (0.46, 0.58)], 4, closed=False),
                            cr([(0.60, 0.36), (0.56, 0.50), (0.54, 0.58)], 4, closed=False)], 0.004))
    sash = poly([(0.37, 0.545), (0.63, 0.545), (0.632, 0.575), (0.368, 0.575)])
    gl(sash, AZU, 0.0018)
    # left hand resting in the lap
    lh = poly(cr([(0.52, 0.60), (0.60, 0.595), (0.615, 0.625), (0.57, 0.64), (0.52, 0.632)], 3))
    gl(lh, SKIN, 0.0018, OL)
    sleeveL = strokes([[(0.62, 0.38), (0.645, 0.50), (0.60, 0.605)]], 0.05)
    gl(sleeveL, '#f6f2e8')
    cv.over(GOLDT, ring_dots([(0.635, 0.42 + k * 0.04, 0.008) for k in range(5)], 0.0022) * grow(sleeveL, -0.004))
    # right hand raised in the teaching gesture
    sleeveR = union(strokes([[(0.38, 0.38), (0.355, 0.50)]], 0.05), strokes([[(0.355, 0.50), (0.40, 0.445)]], 0.042))
    gl(sleeveR, '#f6f2e8')
    cv.over(GOLDT, ring_dots([(0.365, 0.42 + k * 0.04, 0.008) for k in range(3)], 0.0022) * grow(sleeveR, -0.004))
    palm = poly(cr([(0.395, 0.455), (0.392, 0.415), (0.405, 0.39), (0.43, 0.392), (0.438, 0.43), (0.43, 0.46)], 3))
    fingers = strokes([[(0.40, 0.415), (0.398, 0.37)], [(0.41, 0.41), (0.411, 0.365)], [(0.421, 0.41), (0.424, 0.37)]], 0.0085)
    hand = union(palm, fingers)
    gl(hand, SKIN, 0.0018, OL)
    cv.over(OL, ring(0.432, 0.405, 0.008, 0.008, 0.0018))
    # neck and necklaces
    neck = rect(0.475, 0.30, 0.525, 0.345)
    gl(neck, SKIN, 0.0018, OL)
    neckl = arc(0.5, 0.335, 0.05, 0.035, 15, 165, 0.006)
    gl(neckl, GOLDT, 0.0012, OL)
    cv.flat(dots([(0.5 + 0.05 * math.cos(math.radians(a)), 0.335 + 0.035 * math.sin(math.radians(a)), 0.004) for a in (40, 90, 140)]),
            '#2ab0a0')
    # --- calm frontal face with a thin moustache
    face = poly(Lf(front_pts(wf=0.36, wc=0.40, wj=0.31, chin=0.13)))
    gl(face, SKIN, 0.0022, OL)
    soft_model(cv, face, '#c08050', 0.016, 0.18)
    ears = polys([Lf(cr([(sx * 0.37, -0.06), (sx * 0.47, -0.08), (sx * 0.49, 0.10), (sx * 0.45, 0.30), (sx * 0.39, 0.26)], 4))
                  for sx in (-1, 1)])
    gl(ears, SKIN, 0.0018, OL)
    for sx in (-1, 1):
        ex, ey = Lf([(sx * 0.175, -0.02)])[0]
        ep = poly(cr([(ex - 0.016, ey), (ex - 0.006, ey - 0.0042), (ex + 0.006, ey - 0.0038 + 0.0015 * sx),
                      (ex + 0.017, ey - 0.0015 * sx), (ex + 0.006, ey + 0.0032), (ex - 0.006, ey + 0.0032)], 3))
        pf(cv, ep, '#f8f4ec', 0.0, OL)
        cv.flat(ell(ex, ey + 0.002, 0.0036) * ep, '#1a1008')
        cv.over(OL, brush([(ex - 0.018, ey + 0.0005), (ex, ey - 0.0055), (ex + 0.018, ey - 0.0015 * sx)], 0.0032, 0.3))
        cv.over('#2a1a14', brush([(ex - 0.015, ey - 0.014), (ex, ey - 0.021), (ex + 0.016, ey - 0.016)], 0.0028, 0.25))
        pf(cv, ell(*Lf([(sx * 0.45, 0.33)])[0], 0.008), GOLDT, 0.0012, OL)
    cv.over(OL, strokes([Lf(cr([(-0.04, 0.08), (-0.065, 0.16), (-0.035, 0.185), (0.0, 0.19), (0.035, 0.185), (0.065, 0.16)], 3,
                               closed=False))], 0.0016))
    cv.over('#2a1a14', brush(Lf(cr([(-0.02, 0.238), (-0.10, 0.242), (-0.16, 0.232), (-0.20, 0.205)], 3, closed=False)), 0.0028, 0.2))
    cv.over('#2a1a14', brush(Lf(cr([(0.02, 0.238), (0.10, 0.242), (0.16, 0.232), (0.20, 0.205)], 3, closed=False)), 0.0028, 0.2))
    cv.over('#2a1a14', brush(Lf(cr([(0.0, 0.36), (0.0, 0.42)], 3, closed=False)), 0.004, 0.3))
    lips = poly(Lf(cr([(-0.085, 0.295), (0.0, 0.285), (0.085, 0.295), (0.0, 0.325)], 4)))
    pf(cv, lips, '#c84a3a', 0.0012, OL)
    cv.over(OL, strokes([Lf(cr([(-0.085, 0.296), (0.0, 0.302), (0.085, 0.296)], 3, closed=False))], 0.0012))
    # --- tall white turban crowned by a small red Buddha head
    tur = poly(cr([(0.425, 0.185), (0.412, 0.14), (0.418, 0.10), (0.44, 0.072), (0.47, 0.058), (0.5, 0.054), (0.53, 0.058),
                   (0.56, 0.072), (0.582, 0.10), (0.588, 0.14), (0.575, 0.185), (0.5, 0.175)], 5))
    gl(tur, '#f8f6f0', 0.0022, OL)
    wraps = [cr([(0.415, 0.17 - k * 0.026), (0.5, 0.135 - k * 0.026), (0.585, 0.105 - k * 0.022)], 4, closed=False) for k in range(4)]
    wraps += [cr([(0.415, 0.105 + k * 0.024), (0.5, 0.075 + k * 0.03), (0.585, 0.12 + k * 0.024)], 4, closed=False) for k in range(2)]
    cv.over('#a8a8ba', strokes(wraps, 0.0018) * tur)
    cv.over('#d8d8e4', inner_edge(tur, 0.006) * 0.6)
    band_ = poly(cr([(0.42, 0.17), (0.5, 0.162), (0.58, 0.17), (0.58, 0.19), (0.5, 0.182), (0.42, 0.19)], 3))
    gl(band_, GOLDT, 0.0012, OL)
    cv.flat(ell(0.5, 0.178, 0.007), '#2ab0a0')
    bud_face = ell(0.5, 0.044, 0.02, 0.022)
    pf(cv, bud_face, '#d8402e', 0.0018, OL)
    ush = union(ell(0.5, 0.026, 0.02, 0.011), ell(0.5, 0.013, 0.009))
    pf(cv, ush, '#1f3a8a', 0.0016, OL)
    cv.flat(ell(0.5, 0.003, 0.004), GOLDT)
    cv.over(OL, strokes([[(0.49, 0.044), (0.496, 0.045)], [(0.504, 0.045), (0.51, 0.044)], [(0.496, 0.056), (0.504, 0.056)]], 0.0013))
    # --- silk brocade mounting: red and yellow strips, dark blue brocade with gold clouds
    inner_r = rect(VX0 + 0.06, 0.062, VX1 - 0.06, 0.938)
    brd = sub(rect(XL, -0.1, XR, 1.1), inner_r)
    cv.flat(brd, '#162a5a')
    motifs = []
    for t in np.arange(0.0, 1.0, 0.07):
        for x in (VX0 + 0.024, VX1 - 0.024):
            motifs.append(cr([(x - 0.012, t + 0.012), (x - 0.012, t), (x, t - 0.008), (x + 0.012, t), (x + 0.012, t + 0.012),
                              (x, t + 0.006)], 3))
    for t in np.arange(VX0 + 0.04, VX1, 0.07):
        for y in (0.024, 0.976):
            motifs.append(cr([(t - 0.012, y + 0.008), (t - 0.012, y - 0.004), (t, y - 0.012), (t + 0.012, y - 0.004), (t + 0.012, y + 0.008),
                              (t, y + 0.002)], 3))
    mm = polys(motifs) * brd
    cv.over('#c8a040', edge(mm, 0.0022) * brd)
    cv.flat(dots([(m_[0][0] + 0.012, m_[0][1] - 0.006, 0.003) for m_ in motifs]) * brd, '#c8a040')
    cv.flat(frame_rect(VX0 + 0.044, 0.046, VX1 - 0.044, 0.954, 0.009), '#d8a020')
    cv.flat(frame_rect(VX0 + 0.053, 0.055, VX1 - 0.053, 0.945, 0.008), '#b0281e')
    cv.over('#000000', edge(inner_r, 0.002) * 0.5)
    # mineral pigment grain and a faint cloth texture
    cv.img = np.clip(cv.img * (0.95 + 0.1 * noise(rng, 60, 2)[..., None]), 0, 1)
    return fin(cv)


# ====================================================================== 9. GUSTAVUS ADOLPHUS - hand-coloured copperplate engraving
def engrave_finish(cv, rng, regions, base_angle=0.0, washes=(), outlines=(), lo=0.18, hi=0.95, paper='#efe5c8',
                   inkc='#1c1610', period=0.0085, ow=0.0022, post=()):
    """Turn the shaded composition in cv into an engraving: hatching from its tone, hand-coloured washes, key lines.
    regions: [(mask, angle)] hatch direction per area (later ones win); washes: [(mask, colour, strength)]."""
    comp = cv.img.copy()
    L = np.clip((lum(comp) - lo) / (hi - lo), 0, 1)
    ink_m = engrave(L, base_angle, period)
    for m, a in regions:
        ink_m = ink_m * (1 - m) + engrave(L, a, period) * m
    pap = C(paper)[None, None, :] * (0.95 + 0.08 * noise(rng, 6, 3)[..., None])
    fox = dots([(VX0 + rng.random() * (VX1 - VX0), rng.random(), 0.004 + rng.random() * 0.01) for _ in range(14)])
    pap = pap * (1 - blur(fox, 0.006)[..., None] * 0.10 * C('#30a0e0')[None, None, :])
    out = pap.copy()
    for m, col, a in washes:
        mm = np.clip(blur(shift(m, 0.002, 0.0015), 0.002), 0, 1)[..., None] * a
        wc = C(col)[None, None, :] if isinstance(col, str) else col
        out = out * (1 - mm) + pap * wc * mm          # a later wash replaces an earlier one (white = clean paper)
    out = out * (1 - ink_m[..., None] * 0.9) + C(inkc)[None, None, :] * ink_m[..., None] * 0.9 * 0.3
    cv.img = np.clip(out, 0, 1).astype(np.float32)
    occ = Z()
    for m, w in reversed(list(outlines)):          # a shape drawn later hides the outlines of earlier ones
        cv.over(inkc, edge(m, w or ow) * (1 - occ) * 0.95)
        occ = np.maximum(occ, np.clip((m - 0.5) * 4, 0, 1))
    for col, m, a in post:
        cv.over(col, m * a)


def hz_gustavus_adolphus():
    cv = Canvas(2801)
    rng = cv.rng
    hx, hy, s = 0.50, 0.285, 0.245
    BLUE, GOLDY = '#3a62b8', '#e8b830'

    def Lf(pts, flip=False):
        return tf(pts, hx, hy, s, flip=flip)

    def tone(m, col, bevel=0.03, amb=0.62, gloss=0.08, sh=0.25):
        cv.shape(m, col, bevel=bevel, depth=0.9, gloss=gloss, shadow=sh, outline=0, ambient=amb, grad=0.12)
    outl, regions, washes, post = [], [], [], []

    def P(col, m, a=1.0):
        post.append((col, m, a))
    cv.fill('#c8c2b2')
    # --- oval cartouche field: sky and a small battlefield with cannon smoke
    ocx, ocy, orx, ory = 0.5, 0.425, 0.32, 0.375
    oval = ell(ocx, ocy, orx, ory)
    cv.flat(oval, vgrad('#c4c4c0', '#e2e2dc', 0.06, 0.55))
    ground = poly(cr([(0.15, 0.60), (0.26, 0.585), (0.38, 0.61), (0.50, 0.59), (0.66, 0.615), (0.85, 0.60), (0.85, 0.85),
                      (0.15, 0.85)], 4)) * oval
    cv.shape(ground, '#a8a294', bevel=0.0, shadow=0, outline=0, grad=0.3)
    smoke = dots([(0.235, 0.565, 0.03), (0.275, 0.548, 0.025), (0.21, 0.535, 0.022), (0.30, 0.575, 0.018),
                  (0.76, 0.555, 0.028), (0.80, 0.57, 0.02), (0.73, 0.535, 0.02)]) * oval
    cv.shape(smoke, '#eeece6', bevel=0.014, gloss=0.0, shadow=0, outline=0, ambient=0.7, grad=0.2)
    can = []
    for (cx_, cy_, fl) in ((0.265, 0.60, False), (0.765, 0.595, True)):
        d = -1 if fl else 1
        can.append([(cx_ - 0.02 * d, cy_ - 0.002), (cx_ + 0.035 * d, cy_ - 0.016), (cx_ + 0.036 * d, cy_ - 0.008),
                    (cx_ - 0.018 * d, cy_ + 0.006)])
    cv.flat(polys(can), '#4a463e')
    cv.flat(dots([(0.263, 0.606, 0.009), (0.767, 0.601, 0.009)]), '#5a5448')
    pikes = strokes([[(0.20 + k * 0.012, 0.64), (0.205 + k * 0.012, 0.59)] for k in range(5)] +
                    [[(0.71 + k * 0.012, 0.645), (0.716 + k * 0.012, 0.595)] for k in range(5)], 0.0016) * oval
    cv.flat(pikes, '#5a564e')
    regions.append((oval, 0.0))
    washes.append((sub(oval, union(ground, smoke)), '#c8daf0', 1.0))
    washes.append((ground, '#d4d8a8', 1.0))
    # --- bust: buff leather coat
    coat = poly(cr([(0.41, 0.40), (0.31, 0.44), (0.22, 0.49), (0.17, 0.60), (0.16, 0.84), (0.84, 0.84), (0.83, 0.60),
                    (0.78, 0.49), (0.69, 0.44), (0.59, 0.40)], 4)) * oval
    tone(coat, '#e0c69a', bevel=0.05, amb=0.6)
    outl.append((coat, 0))
    regions.append((coat, -38.0))
    washes.append((coat, '#eec67a', 1.0))
    seams = [cr([(0.30, 0.47), (0.27, 0.60), (0.26, 0.80)], 4, closed=False), cr([(0.70, 0.47), (0.73, 0.60), (0.74, 0.80)], 4, closed=False)]
    P('#5a4630', strokes(seams, 0.002) * coat, 0.8)
    # steel cuirass (breastplate) with a central ridge and rivets
    cuir = poly(cr([(0.385, 0.47), (0.35, 0.56), (0.365, 0.80), (0.50, 0.83), (0.635, 0.80), (0.65, 0.56), (0.615, 0.47)], 4)) * oval
    tone(cuir, '#c8ced4', bevel=0.06, amb=0.5, gloss=0.6, sh=0.35)
    outl.append((cuir, 0))
    regions.append((cuir, 80.0))
    washes.append((cuir, '#c8d0da', 1.0))
    cv.over('#4a4e54', strokes([cr([(0.50, 0.48), (0.497, 0.64), (0.50, 0.82)], 4, closed=False)], 0.0035) * cuir * 0.8)
    cv.add('#ffffff', strokes([cr([(0.487, 0.49), (0.483, 0.64), (0.487, 0.80)], 4, closed=False)], 0.006) * cuir * 0.5)
    tone(dots([(0.395 + k * 0.026, 0.49 + 0.008 * math.sin(k * 0.7), 0.0045) for k in range(9)]) * cuir, '#eef0f2', bevel=0.003,
         amb=0.7, gloss=0.6, sh=0.3)
    # blue silk sash from the left shoulder to the right hip, gold edged
    sash = strokes([cr([(0.73, 0.47), (0.62, 0.56), (0.48, 0.66), (0.35, 0.74), (0.22, 0.80)], 4, closed=False)], 0.065) * oval
    tone(sash, '#b4c4e0', bevel=0.022, amb=0.55, gloss=0.25, sh=0.4)
    outl.append((sash, 0))
    regions.append((sash, -30.0))
    washes.append((sash, '#5a7ccc', 1.0))
    fold = strokes([cr([(0.72 + k * 0.006, 0.475 + k * 0.012), (0.50, 0.65 + k * 0.01), (0.25, 0.79 + k * 0.006)], 4,
                       closed=False) for k in (-2, 2)], 0.003) * sash
    cv.mul(fold, 0.3)
    gedge = sub(grow(sash, 0.002), grow(sash, -0.009))
    washes.append((gedge, GOLDY, 0.95))
    knot = poly(cr([(0.27, 0.74), (0.32, 0.73), (0.34, 0.78), (0.31, 0.84), (0.26, 0.84), (0.25, 0.79)], 4)) * oval
    tone(knot, '#b4c4e0', bevel=0.015, amb=0.55, gloss=0.25)
    outl.append((knot, 0))
    washes.append((knot, '#5a7ccc', 1.0))
    # baton held in the right hand (picture left), gold capped
    bat = strokes([[(0.265, 0.545), (0.355, 0.80)]], 0.024) * oval
    tone(bat, '#9a8a6a', bevel=0.008, amb=0.5, gloss=0.4, sh=0.4)
    outl.append((bat, 0))
    regions.append((bat, 55.0))
    washes.append((bat, '#b88a58', 1.0))
    capm = strokes([[(0.266, 0.548), (0.274, 0.572)]], 0.029) * oval
    tone(capm, '#ece0b0', bevel=0.006, amb=0.7, gloss=0.5)
    washes.append((capm, GOLDY, 1.0))
    outl.append((capm, 0.0014))
    glove = poly(cr([(0.28, 0.655), (0.315, 0.645), (0.345, 0.665), (0.35, 0.71), (0.32, 0.732), (0.285, 0.715)], 4)) * oval
    tone(glove, '#e4d0a8', bevel=0.014, amb=0.55)
    outl.append((glove, 0))
    washes.append((glove, '#f0d498', 1.0))
    P('#5a4630', strokes([[(0.29, 0.675), (0.335, 0.668)], [(0.292, 0.69), (0.338, 0.683)], [(0.296, 0.705), (0.338, 0.70)]],
                         0.0016) * glove, 0.8)
    # --- wide lace collar with a scalloped edge
    col = poly(cr([(0.40, 0.385), (0.30, 0.42), (0.235, 0.47), (0.32, 0.525), (0.42, 0.515), (0.50, 0.535), (0.58, 0.515),
                   (0.68, 0.525), (0.765, 0.47), (0.70, 0.42), (0.60, 0.385), (0.50, 0.40)], 4))
    scal_pts = [(0.5 + 0.255 * math.cos(math.radians(a)), 0.405 + 0.115 * math.sin(math.radians(a)), 0.017) for a in np.linspace(10, 170, 15)]
    collar = union(col, dots(scal_pts) * band(0.42, 0.56))
    cv.mul(blur(shift(collar, 0.006, 0.01), 0.008), 0.35)
    tone(collar, '#fbfaf6', bevel=0.012, amb=0.85, gloss=0.05, sh=0.0)
    outl.append((collar, 0))
    washes.append((collar, '#ffffff', 1.0))
    regions.append((collar, 90.0))
    lace = ring_dots([(x, y, 0.009) for (x, y, _) in scal_pts], 0.0016)
    lace = union(lace, strokes([cr([(0.27, 0.465), (0.40, 0.495), (0.50, 0.51), (0.60, 0.495), (0.73, 0.465)], 5, closed=False)], 0.0018))
    holes = dots([(0.5 + 0.21 * math.cos(math.radians(a)), 0.40 + 0.085 * math.sin(math.radians(a)), 0.0035) for a in np.linspace(14, 166, 23)])
    P('#4a4a46', union(lace, holes) * collar, 0.85)
    tassel = union(strokes([[(0.49, 0.50), (0.485, 0.55)], [(0.51, 0.50), (0.515, 0.55)]], 0.004), dots([(0.484, 0.556, 0.006), (0.516, 0.556, 0.006)]))
    tone(tassel, '#f4f2ec', bevel=0.003, amb=0.8)
    outl.append((tassel, 0.0012))
    # --- head: three-quarter view turned slightly left, fair and plump
    neck = rect(0.455, 0.36, 0.55, 0.42)
    tone(neck, '#eadccc', bevel=0.02, amb=0.6)
    face = poly(Lf(cr([(0.02, -0.50), (-0.24, -0.45), (-0.36, -0.28), (-0.385, -0.12), (-0.36, -0.04), (-0.385, 0.06),
                       (-0.38, 0.20), (-0.33, 0.33), (-0.22, 0.44), (-0.08, 0.485), (0.10, 0.465), (0.26, 0.375), (0.37, 0.22),
                       (0.42, 0.02), (0.42, -0.18), (0.34, -0.38), (0.20, -0.48)], 6)))
    tone(face, '#f8f0e8', bevel=0.035, amb=0.86, gloss=0.03, sh=0.3)
    cv.mul(blur(ell(*Lf([(0.34, 0.10)])[0], 0.035, 0.08), 0.014) * face, 0.12)
    cv.mul(blur(ell(*Lf([(0.0, 0.47)])[0], 0.08, 0.02), 0.01) * face, 0.15)
    outl.append((face, 0))
    regions.append((union(face, neck), 28.0))
    washes.append((union(face, neck), '#fbe0d0', 1.0))
    washes.append((dots([tuple(Lf([(0.10, 0.12)])[0]) + (0.025,), tuple(Lf([(-0.28, 0.12)])[0]) + (0.018,)]) * face, '#f4b0a0', 0.3))
    ear = poly(Lf(cr([(0.36, -0.06), (0.45, -0.08), (0.48, 0.04), (0.43, 0.15), (0.37, 0.12)], 4)))
    tone(ear, '#f0e2d4', bevel=0.008, amb=0.6)
    outl.append((ear, 0))
    P('#4a3a2a', strokes([Lf(cr([(0.43, -0.04), (0.40, 0.03), (0.42, 0.10)], 3, closed=False))], 0.0014))
    # hair: short, swept back from a high forehead, reddish blond
    hair = poly(Lf(cr([(-0.34, -0.30), (-0.22, -0.50), (0.02, -0.60), (0.28, -0.55), (0.46, -0.38), (0.52, -0.10), (0.50, 0.14),
                       (0.42, 0.16), (0.42, -0.08), (0.33, -0.25), (0.10, -0.33), (-0.14, -0.34)], 5)))
    tone(hair, '#cdb480', bevel=0.02, amb=0.55, gloss=0.15)
    outl.append((hair, 0))
    regions.append((hair, -62.0))
    washes.append((hair, '#dca460', 1.0))
    hl = [Lf(cr([(-0.20 + k * 0.08, -0.43 - 0.03 * (k % 2)), (0.05 + k * 0.06, -0.50), (0.30 + k * 0.035, -0.30 + k * 0.06)], 4,
                closed=False)) for k in range(6)]
    P('#5a4a30', strokes(hl, 0.0016) * hair)
    # eyes, brows, nose, mouth (engraver's line)
    for (u, v, w_, sc) in ((0.085, -0.06, 0.20, 1.15), (-0.235, -0.06, 0.15, 1.0)):
        ex, ey = Lf([(u, v)])[0]
        ep = poly(almond(ex, ey, w_ * s, 0.042 * s * sc, tilt=0.004))
        cv.flat(ep, '#fbfaf6')
        P('#5a6878', ell(ex - 0.014 * s, ey + 0.004 * s, 0.03 * s * sc) * ep)
        P('#141414', ell(ex - 0.014 * s, ey + 0.004 * s, 0.013 * s * sc) * ep)
        outl.append((ep, 0.0016))
        P('#2a2018', strokes([arcpts(ex, ey + 0.003 * s, w_ * s * 0.55, 0.075 * s, 205, 335, 10)], 0.0016))
        P('#6a5030', brush([(ex - w_ * s * 0.62, ey - 0.10 * s), (ex, ey - 0.15 * s), (ex + w_ * s * 0.62, ey - 0.125 * s)],
                                 0.0045, 0.3))
    nose = Lf(cr([(-0.10, -0.05), (-0.15, 0.07), (-0.215, 0.17), (-0.18, 0.215), (-0.10, 0.215), (-0.05, 0.19)], 4, closed=False))
    P('#2a2018', strokes([nose], 0.0018))
    cv.mul(blur(poly(Lf([(-0.08, -0.04), (-0.02, 0.17), (-0.09, 0.19)])), 0.004), 0.15)
    P('#6a3028', strokes([Lf(cr([(-0.23, 0.33), (-0.12, 0.34), (0.04, 0.325)], 4, closed=False))], 0.0026))
    cv.mul(blur(poly(Lf([(-0.20, 0.355), (-0.02, 0.355), (-0.10, 0.39)])), 0.003), 0.2)
    # upturned moustache and small pointed beard
    must = union(brush(Lf(cr([(-0.10, 0.275), (0.03, 0.265), (0.16, 0.22), (0.24, 0.13), (0.25, 0.05)], 4, closed=False)), 0.014, 0.15),
                 brush(Lf(cr([(-0.10, 0.275), (-0.20, 0.275), (-0.30, 0.225), (-0.355, 0.14), (-0.36, 0.08)], 4, closed=False)), 0.012, 0.15))
    tone(must, '#c8a870', bevel=0.004, amb=0.55, gloss=0.2, sh=0.25)
    outl.append((must, 0.0014))
    beard = poly(Lf(cr([(-0.21, 0.40), (-0.10, 0.385), (0.01, 0.40), (-0.04, 0.53), (-0.10, 0.65), (-0.16, 0.53)], 4)))
    tone(beard, '#c8a870', bevel=0.006, amb=0.55, gloss=0.2)
    outl.append((beard, 0.0014))
    regions.append((union(beard, must), 80.0))
    washes.append((union(beard, must), '#dca460', 1.0))
    # --- cartouche frame, corner ornament, the Swedish arms on a plinth
    oframe = sub(ell(ocx, ocy, orx + 0.032, ory + 0.032), oval)
    tone(oframe, '#d4cbb4', bevel=0.014, amb=0.55, gloss=0.25, sh=0.4)
    outl.append((oframe, 0))
    beads = [(ocx + (orx + 0.016) * math.cos(a), ocy + (ory + 0.016) * math.sin(a), 0.0058) for a in np.linspace(0, 2 * math.pi, 91)[:-1]]
    tone(dots(beads), '#f0ead8', bevel=0.004, amb=0.6, gloss=0.3, sh=0.3)
    regions.append((oframe, 60.0))
    outside = sub(rect(XL, -0.1, XR, 1.1), ell(ocx, ocy, orx + 0.032, ory + 0.032))
    regions.append((outside, 45.0))
    scr = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx_, cy_ = 0.5 + sx * 0.30, 0.425 + sy * 0.36
            scr.append(arcpts(cx_, cy_, 0.05, 0.05, 0, 300, 20))
            scr.append(arcpts(cx_ - sx * 0.02, cy_ - sy * 0.02, 0.025, 0.025, 60, 360, 16))
    tone(strokes(scr, 0.008) * outside, '#ece6d4', bevel=0.003, amb=0.7, gloss=0.2, sh=0.3)
    plinth = rect(0.22, 0.84, 0.78, 0.955)
    tone(plinth, '#d4ccb6', bevel=0.008, amb=0.7, sh=0.4)
    outl.append((plinth, 0))
    regions.append((plinth, 0.0))
    letters = [[(0.25 + k * 0.02, 0.92), (0.258 + k * 0.02, 0.898)] for k in range(26) if k % 7 != 6]
    P('#3a3020', strokes(letters, 0.0022), 0.75)
    shield = poly(cr([(0.425, 0.765), (0.575, 0.765), (0.575, 0.845), (0.555, 0.885), (0.50, 0.912), (0.445, 0.885), (0.425, 0.845)], 3))
    tone(shield, '#b4c4e0', bevel=0.008, amb=0.6, gloss=0.2, sh=0.5)
    outl.append((shield, 0))
    regions.append((shield, 0.0))
    washes.append((shield, '#4a6cc0', 1.0))
    crowns = []
    for (cx_, cy_) in ((0.472, 0.80), (0.528, 0.80), (0.50, 0.857)):
        crowns.append([(cx_ - 0.019, cy_ + 0.014), (cx_ - 0.021, cy_ - 0.009), (cx_ - 0.009, cy_ + 0.0), (cx_, cy_ - 0.014),
                       (cx_ + 0.009, cy_ + 0.0), (cx_ + 0.021, cy_ - 0.009), (cx_ + 0.019, cy_ + 0.014)])
    crm = polys(crowns)
    tone(crm, '#f8f0c8', bevel=0.003, amb=0.85, gloss=0.4, sh=0.3)
    outl.append((crm, 0.0012))
    washes.append((crm, GOLDY, 1.0))
    rc = polys([[(0.462, 0.762), (0.458, 0.733), (0.476, 0.746), (0.49, 0.724), (0.50, 0.738), (0.51, 0.724), (0.524, 0.746),
                 (0.542, 0.733), (0.538, 0.762)]])
    tone(rc, '#f8f0c8', bevel=0.003, amb=0.85, gloss=0.4, sh=0.3)
    outl.append((rc, 0.0014))
    washes.append((rc, GOLDY, 1.0))
    # --- engrave
    engrave_finish(cv, rng, regions, 0.0, washes, outl, lo=0.05, hi=0.97, post=post)
    cv.over('#1c1610', frame_rect(VX0 + 0.02, 0.02, VX1 - 0.02, 0.98, 0.003))
    cv.over('#1c1610', frame_rect(VX0 + 0.028, 0.028, VX1 - 0.028, 0.972, 0.0015))
    return fin(cv)


def ring_dots(dd, w):
    """Outline rings for a list of dots."""
    return strokes([arcpts(x, y, r, r, 0, 360, 16) for (x, y, r) in dd], w)


# ====================================================================== 10. ISABEL - Portuguese-Brazilian azulejo panel
def coffee_branch(pts, rng, leaf=0.022):
    """Coffee branch along a polyline: paired glossy leaves and clusters of berries.
    Returns (stem polylines, leaf polygons, berry dots, vein lines)."""
    pts = cr(pts, 6, closed=False)
    lv, br, vn = [], [], []
    for i in range(2, len(pts) - 1, 4):
        (x0, y0), (x1, y1) = pts[i - 1], pts[i]
        a = math.atan2(y1 - y0, x1 - x0)
        for side in (-1, 1):
            b = a + side * 1.0
            tipx, tipy = x1 + math.cos(b) * leaf * 1.6, y1 + math.sin(b) * leaf * 1.6
            nx, ny = -math.sin(b) * leaf * 0.38, math.cos(b) * leaf * 0.38
            mx, my = (x1 + tipx) / 2, (y1 + tipy) / 2
            lv.append(cr([(x1, y1), (mx + nx, my + ny), (tipx, tipy), (mx - nx, my - ny)], 4))
            vn.append([(x1, y1), (tipx, tipy)])
        if i % 8 == 2:
            for k in range(3):
                br.append((x1 + (rng.random() - 0.5) * 0.012, y1 + (rng.random() - 0.5) * 0.012, leaf * 0.22))
    return [pts], lv, br, vn


def tobacco_leaf(cx, cy, L, ang):
    """Broad pointed tobacco leaf -> (polygon, vein polylines)."""
    pts = tf(cr([(0.0, 0.0), (0.25, -0.22), (0.6, -0.20), (1.0, 0.0), (0.6, 0.20), (0.25, 0.22)], 5), cx, cy, L, ang=ang)
    veins = [tf([(0.0, 0.0), (0.95, 0.0)], cx, cy, L, ang=ang)]
    for t in (0.2, 0.4, 0.6):
        veins.append(tf([(t, 0.0), (t + 0.15, -0.14)], cx, cy, L, ang=ang))
        veins.append(tf([(t, 0.0), (t + 0.15, 0.14)], cx, cy, L, ang=ang))
    return pts, veins


def azulejo_finish(cv, rng, outlines=(), post=(), yellow=None, white='#f4f4ee', cobalt='#1c3a94', tile=None):
    """Turn the tonal composition into cobalt brushwork on white tin glaze, laid on a grid of square tiles."""
    L = lum(cv.img)
    d = np.clip(1.0 - L, 0, 1)
    d = d + (noise(rng, 26, 3) - 0.5) * 0.16 + (hatch_lines(8, 0.007) - 0.5) * 0.06 * (d > 0.1)
    q = Z()
    for th, step in ((0.12, 0.28), (0.34, 0.27), (0.58, 0.27), (0.80, 0.18)):
        q = q + step * np.clip((d - th) / 0.05 + 0.5, 0, 1)
    q = np.clip(q, 0, 1)
    W_ = C(white)[None, None, :]
    B_ = C(cobalt)[None, None, :]
    out = W_ * (1 - q[..., None]) + B_ * q[..., None]
    if yellow is not None:
        ym = np.clip(blur(yellow, 0.0015), 0, 1)[..., None]
        out = out * (1 - ym * 0.85) + C('#e8c454')[None, None, :] * ym * 0.85
    cv.img = out.astype(np.float32)
    occ = Z()
    for m, w in reversed(list(outlines)):
        cv.over('#16286e', edge(m, w) * (1 - occ) * 0.9)
        occ = np.maximum(occ, np.clip((m - 0.5) * 4, 0, 1))
    for col, m, a in post:
        cv.over(col, m * a)
    # tiles: grid, per-tile glaze variation, highlight, crazing
    T = tile or (VX1 - VX0) / 6.0
    xs = np.arange(VX0, VX1 + T, T)
    ys = np.arange(0.0, 1.0 + T, T)
    tv = Z()
    for i, x in enumerate(xs[:-1]):
        for j, y in enumerate(ys[:-1]):
            v = (rng.random() - 0.5) * 0.06
            tv += rect(x, y, x + T, y + T, 0) * v
    cv.img = np.clip(cv.img * (1 + tv[..., None]), 0, 1)
    grid = strokes([[(x, -0.1), (x, 1.1)] for x in xs] + [[(XL, y), (XR, y)] for y in ys], 0.0024)
    cv.over('#8a8e94', grid * 0.55)
    cv.add('#ffffff', np.clip(shift(grid, 0.0025, 0.0025) - grid, 0, 1) * 0.35)
    cr_ = []
    for _ in range(40):
        x, y = VX0 + rng.random() * (VX1 - VX0), rng.random()
        a = rng.random() * 6.28
        p = [(x, y)]
        for _ in range(5):
            a += (rng.random() - 0.5) * 1.5
            x += math.cos(a) * 0.01
            y += math.sin(a) * 0.01
            p.append((x, y))
        cr_.append(p)
    cv.over('#7a7a70', strokes(cr_, 0.0011) * 0.18)
    gl_ = Z()
    for x in xs[:-1]:
        for y in ys[:-1]:
            gl_ += ell(x + T * 0.3, y + T * 0.3, T * 0.25, T * 0.18, soft=8)
    cv.add('#ffffff', np.clip(gl_, 0, 1) * 0.05)


def hz_isabel():
    cv = Canvas(2901)
    rng = cv.rng
    hx, hy, s = 0.50, 0.40, 0.215
    outl, post, yel = [], [], []

    def Lf(pts, flip=False):
        return tf(pts, hx, hy, s, flip=flip)

    def P(col, m, a=1.0):
        post.append((col, m, a))

    def T(m, lv, ol=0.0024):
        """Paint mask m at tone lv (1 = white glaze, 0 = darkest cobalt) and register its outline."""
        cv.flat(m, (lv, lv, lv))
        if ol:
            outl.append((m, ol))
    DK = '#16286e'
    # --- sky with horizontal brush strokes
    cv.fill('#f0f0f0')
    sky = []
    for _ in range(26):
        x, y = VX0 + rng.random() * 0.7, 0.07 + rng.random() * 0.8
        sky.append([(x, y), (x + 0.06 + rng.random() * 0.12, y + (rng.random() - 0.5) * 0.004)])
    cv.flat(strokes(sky, 0.004), (0.84, 0.84, 0.84))
    cl = dots([(0.24, 0.62, 0.05, 0.03), (0.30, 0.60, 0.04, 0.028), (0.78, 0.66, 0.05, 0.03), (0.72, 0.64, 0.035, 0.025)])
    cv.flat(cl, (0.96, 0.96, 0.96))
    cv.flat(edge(cl, 0.006) * band(0.0, 0.64), (0.70, 0.70, 0.70))
    # --- imperial arms of Brazil at the top: armillary sphere on the cross, ring of stars, crown, branches
    sh = poly(cr([(0.44, 0.15), (0.56, 0.15), (0.565, 0.21), (0.55, 0.245), (0.50, 0.265), (0.45, 0.245), (0.435, 0.21)], 3))
    T(sh, 0.55)
    cross = union(rect(0.494, 0.165, 0.506, 0.25), rect(0.465, 0.193, 0.535, 0.205))
    T(cross, 0.88, 0.0016)
    T(ring(0.50, 0.20, 0.032, 0.032, 0.006), 0.9, 0.0016)
    T(ring(0.50, 0.20, 0.032, 0.012, 0.004), 0.9, 0.0012)
    stars = [(0.50 + 0.046 * math.cos(a), 0.205 + 0.05 * math.sin(a), 0.0042) for a in np.linspace(0, 2 * math.pi, 21)[:-1]]
    T(sub(dots(stars), sh), 0.25, 0.0)
    T(dots(stars) * sh, 0.95, 0.0)
    crown = poly([(0.455, 0.145), (0.448, 0.105), (0.465, 0.115), (0.475, 0.09), (0.488, 0.11), (0.50, 0.08), (0.512, 0.11),
                  (0.525, 0.09), (0.535, 0.115), (0.552, 0.105), (0.545, 0.145)])
    T(crown, 0.82)
    yel.append(crown)
    T(union(ell(0.50, 0.072, 0.007), rect(0.498, 0.055, 0.502, 0.07)), 0.82, 0.0014)
    yel.append(ell(0.50, 0.072, 0.007))
    st, lv, br, vn = coffee_branch([(0.43, 0.27), (0.38, 0.23), (0.37, 0.17), (0.40, 0.12)], rng, 0.016)
    T(strokes(st, 0.004), 0.3, 0.0)
    T(polys(lv), 0.62, 0.0016)
    P(DK, strokes(vn, 0.0012), 0.8)
    T(dots(br), 0.35, 0.0012)
    for k, (cx_, cy_, ang) in enumerate(((0.57, 0.26, 50), (0.60, 0.20, 75), (0.585, 0.14, 105))):
        lp, vv = tobacco_leaf(cx_, cy_, 0.07, ang)
        T(poly(lp), 0.7, 0.0016)
        P(DK, strokes(vv, 0.0012), 0.8)
    # --- bust: dark high-necked 1880s gown
    gown = poly(cr([(0.445, 0.528), (0.385, 0.545), (0.325, 0.575), (0.29, 0.63), (0.275, 0.74), (0.27, 0.95), (0.73, 0.95),
                    (0.725, 0.74), (0.71, 0.63), (0.675, 0.575), (0.615, 0.545), (0.555, 0.528)], 4))
    T(gown, 0.50)
    soft_model(cv, gown, '#2a2a2a', 0.03, 0.5)
    arms_ = polys([cr([(0.29, 0.63), (0.335, 0.60), (0.345, 0.75), (0.33, 0.86), (0.285, 0.86), (0.275, 0.74)], 4),
                   cr([(0.71, 0.63), (0.665, 0.60), (0.655, 0.75), (0.67, 0.86), (0.715, 0.86), (0.725, 0.74)], 4)])
    cv.over((0.36, 0.36, 0.36), edge(arms_, 0.005) * gown)
    folds = [cr([(0.40 + k * 0.05, 0.66), (0.395 + k * 0.052, 0.80), (0.39 + k * 0.055, 0.94)], 4, closed=False) for k in range(5)]
    cv.over((0.34, 0.34, 0.34), strokes(folds, 0.0035) * gown)
    cv.over((0.70, 0.70, 0.70), strokes([[(p[0] + 0.012, p[1]) for p in f] for f in folds], 0.005) * gown * 0.7)
    btn = dots([(0.50, 0.58 + k * 0.035, 0.0045) for k in range(9)])
    T(btn, 0.8, 0.0012)
    # imperial sash from the right shoulder, with the badge of the order at its end
    sash_line = cr([(0.315, 0.565), (0.42, 0.64), (0.54, 0.72), (0.65, 0.79)], 4, closed=False)
    sash = strokes([sash_line], 0.045) * gown
    T(sash, 0.80)
    cv.over((0.50, 0.50, 0.50), strokes([sash_line], 0.016) * sash)
    badge = star(0.655, 0.80, 0.03, 8, 0.55, rot=0.0)
    T(badge, 0.92, 0.0016)
    T(ell(0.655, 0.80, 0.011), 0.45, 0.0012)
    yel.append(ell(0.655, 0.80, 0.011))
    # hands at the foot of the bust: a rolled document (the Golden Law) and a quill pen
    sc_ax = [(0.29, 0.70), (0.375, 0.905)]
    scroll = strokes([sc_ax], 0.036)
    T(scroll, 0.95)
    T(ell(0.29, 0.70, 0.021, 0.012), 0.8, 0.0018)
    P(DK, strokes([[(0.282, 0.72), (0.36, 0.905)]], 0.0012), 0.6)
    ribbon = poly([(0.335, 0.82), (0.36, 0.81), (0.40, 0.87), (0.385, 0.885)])
    T(ribbon, 0.6, 0.0014)
    yel.append(ribbon)
    seal = ell(0.392, 0.885, 0.013)
    T(seal, 0.45, 0.0016)
    yel.append(seal)
    handL = poly(cr([(0.30, 0.80), (0.35, 0.785), (0.375, 0.815), (0.36, 0.85), (0.31, 0.85)], 4))
    T(handL, 0.93, 0.0018)
    P(DK, strokes([[(0.315, 0.80), (0.31, 0.845)], [(0.33, 0.797), (0.327, 0.845)], [(0.345, 0.80), (0.343, 0.84)]], 0.0012), 0.7)
    quill = poly(cr([(0.632, 0.84), (0.618, 0.78), (0.63, 0.70), (0.665, 0.62), (0.705, 0.57), (0.722, 0.565), (0.715, 0.61),
                     (0.69, 0.69), (0.66, 0.77), (0.64, 0.84)], 4))
    T(quill, 0.95, 0.0018)
    P(DK, strokes([cr([(0.62, 0.90), (0.638, 0.80), (0.67, 0.68), (0.715, 0.57)], 4, closed=False)], 0.0016), 0.85)
    P(DK, strokes([[(0.641 + k * 0.0075, 0.79 - k * 0.022), (0.625 + k * 0.009, 0.775 - k * 0.022)] for k in range(9)]
                  + [[(0.641 + k * 0.0075, 0.79 - k * 0.022), (0.66 + k * 0.007, 0.785 - k * 0.022)] for k in range(9)], 0.0010), 0.6)
    handR = poly(cr([(0.585, 0.855), (0.635, 0.84), (0.66, 0.87), (0.64, 0.905), (0.59, 0.90)], 4))
    T(handR, 0.93, 0.0018)
    P(DK, strokes([[(0.60, 0.865), (0.64, 0.858)], [(0.60, 0.88), (0.645, 0.873)]], 0.0012), 0.7)
    # high collar with a lace ruffle
    neck = rect(0.462, 0.47, 0.545, 0.53)
    T(neck, 0.92)
    collar = rect(0.455, 0.505, 0.55, 0.545)
    T(collar, 0.3)
    ruff = dots([(0.455 + k * 0.0119, 0.505, 0.0075) for k in range(9)])
    T(ruff, 0.95, 0.0014)
    # --- head: three-quarter, dark hair parted in the middle and drawn back, small diadem
    face = poly(Lf(cr([(0.02, -0.50), (-0.24, -0.45), (-0.355, -0.28), (-0.375, -0.12), (-0.35, -0.05), (-0.37, 0.05),
                       (-0.355, 0.20), (-0.29, 0.32), (-0.18, 0.42), (-0.07, 0.455), (0.06, 0.43), (0.22, 0.33), (0.33, 0.18),
                       (0.39, 0.0), (0.40, -0.18), (0.33, -0.38), (0.20, -0.48)], 6)))
    T(face, 0.96)
    soft_model(cv, face, '#b0b0b0', 0.016, 0.45)
    cv.over((0.86, 0.86, 0.86), blur(ell(*Lf([(0.30, 0.10)])[0], 0.03, 0.07), 0.012) * face)
    cv.over((0.84, 0.84, 0.84), blur(ell(*Lf([(-0.05, 0.36)])[0], 0.05, 0.02), 0.008) * face)
    bun = ell(*Lf([(0.42, -0.30)])[0], 0.045, 0.05)
    T(bun, 0.22)
    hair = poly(Lf(cr([(-0.36, -0.15), (-0.37, -0.38), (-0.22, -0.56), (0.02, -0.62), (0.28, -0.56), (0.44, -0.40), (0.48, -0.15),
                       (0.44, 0.02), (0.38, 0.10), (0.36, -0.05), (0.30, -0.25), (0.10, -0.36), (-0.12, -0.38), (-0.30, -0.24)], 5)))
    T(hair, 0.18)
    strands = [Lf(cr([(-0.06, -0.60), (-0.20 - k * 0.04, -0.50 + k * 0.02), (-0.33 - k * 0.01, -0.30 + k * 0.04)], 4, closed=False))
               for k in range(3)]
    strands += [Lf(cr([(-0.02, -0.60), (0.16 + k * 0.05, -0.52 + k * 0.03), (0.38 + k * 0.02, -0.28 + k * 0.08)], 4, closed=False))
                for k in range(4)]
    P('#9ab0e0', strokes(strands, 0.0016) * hair, 0.9)
    P('#f4f4ee', strokes([Lf([(-0.04, -0.61), (-0.06, -0.38)])], 0.0022) * hair, 0.9)
    dia = poly(Lf(cr([(-0.26, -0.50), (-0.14, -0.62), (-0.06, -0.72), (0.02, -0.64), (0.10, -0.72), (0.18, -0.62), (0.30, -0.52),
                      (0.20, -0.53), (0.02, -0.57), (-0.16, -0.53)], 3)))
    T(dia, 0.9, 0.0018)
    yel.append(dia)
    P(DK, dots([tuple(Lf([(u, -0.60)])[0]) + (0.0035,) for u in (-0.14, -0.04, 0.08, 0.18)]), 0.9)
    ear = poly(Lf(cr([(0.33, -0.04), (0.41, -0.06), (0.43, 0.04), (0.39, 0.13), (0.34, 0.10)], 4)))
    T(ear, 0.9, 0.0016)
    P(DK, ell(*Lf([(0.39, 0.17)])[0], 0.005), 0.9)
    for (u, v, w_, sc) in ((0.07, -0.05, 0.18, 1.0), (-0.235, -0.05, 0.135, 0.85)):
        ex, ey = Lf([(u, v)])[0]
        ep = poly(almond(ex, ey, w_ * s, 0.042 * s * sc, tilt=0.004))
        P(DK, strokes([almond(ex, ey, w_ * s, 0.042 * s * sc, tilt=0.004)], 0.0016, closed=True), 0.95)
        P(DK, ell(ex - 0.012 * s, ey + 0.004 * s, 0.026 * s * sc) * ep, 0.95)
        P(DK, brush([(ex - w_ * s * 0.62, ey - 0.10 * s), (ex, ey - 0.145 * s), (ex + w_ * s * 0.62, ey - 0.115 * s)], 0.0045, 0.3), 0.95)
    P(DK, strokes([Lf(cr([(-0.10, -0.05), (-0.14, 0.06), (-0.20, 0.15), (-0.17, 0.19), (-0.10, 0.19), (-0.06, 0.165)], 4,
                         closed=False))], 0.0018), 0.95)
    lips = poly(Lf(cr([(-0.21, 0.29), (-0.12, 0.275), (-0.01, 0.29), (-0.12, 0.32)], 4)))
    P('#4a6ac0', lips, 0.8)
    P(DK, strokes([Lf(cr([(-0.20, 0.293), (-0.12, 0.298), (-0.02, 0.292)], 3, closed=False))], 0.0016), 0.95)
    # --- border: coffee branches and tobacco leaves in white on blue, half a tile wide
    bw = 0.066
    inner = rect(VX0 + bw, bw, VX1 - bw, 1 - bw)
    brd = sub(rect(XL, -0.1, XR, 1.1), inner)
    cv.flat(brd, (0.45, 0.45, 0.45))
    outl.append((inner, 0.003))
    allst, alllv, allbr, allvn = [], [], [], []
    runs = [[(VX0 + 0.03 + t * 0.06, bw / 2 + 0.012 * math.sin(t * 2.2)) for t in range(14)],
            [(VX0 + 0.03 + t * 0.06, 1 - bw / 2 + 0.012 * math.sin(t * 2.2)) for t in range(14)],
            [(VX0 + bw / 2 + 0.012 * math.sin(t * 2.2), 0.05 + t * 0.06) for t in range(16)],
            [(VX1 - bw / 2 + 0.012 * math.sin(t * 2.2), 0.05 + t * 0.06) for t in range(16)]]
    for r_ in runs:
        a_, b_, c_, d_ = coffee_branch(r_, rng, 0.014)
        allst += a_
        alllv += b_
        allbr += c_
        allvn += d_
    cv.flat(strokes(allst, 0.0035) * brd, (0.92, 0.92, 0.92))
    lvm = polys(alllv) * brd
    cv.flat(lvm, (0.95, 0.95, 0.95))
    bm = dots(allbr) * brd
    cv.flat(bm, (0.95, 0.95, 0.95))
    yel.append(bm)
    corner = []
    for (cx_, cy_, ang) in ((VX0 + 0.01, 0.01, -45), (VX1 - 0.01, 0.01, -135), (VX0 + 0.01, 0.99, 45), (VX1 - 0.01, 0.99, 135)):
        lp, vv = tobacco_leaf(cx_, cy_, 0.10, ang)
        corner.append(lp)
        P(DK, strokes(vv, 0.0014) * brd, 0.7)
    cm = polys(corner) * brd
    cv.flat(cm, (0.97, 0.97, 0.97))
    yel.append(cm * 0.0)
    azulejo_finish(cv, rng, outl, post, yellow=union(*yel) if yel else None)
    return fin(cv)


# ====================================================================== 11. CASIMIR THE GREAT - Gothic stained-glass window
def glass_finish(cv, rng, pieces, leads=(), grisaille=(), lead_w=0.0065, bars=(), lead_area=None):
    """Stained glass: mottled glass, darkening towards the leads, lead cames over every piece edge, iron saddle bars."""
    occ = Z()
    lead = Z()
    for m in reversed(list(pieces)):
        lead = np.maximum(lead, edge(m, lead_w) * (1 - occ))
        occ = np.maximum(occ, np.clip((m - 0.5) * 4, 0, 1))
    if leads:
        lm = strokes(list(leads), lead_w)
        lead = np.maximum(lead, lm * (lead_area if lead_area is not None else 1))
    for y0, y1 in bars:
        lead = np.maximum(lead, rect(XL, y0, XR, y1))
    # glass: mottle, streaks, darker near the cames, glow
    mot = noise(rng, 18, 3)
    streak = noise(rng, 50, 2)
    cv.img = np.clip(cv.img * (0.82 + 0.30 * mot[..., None] + 0.08 * (streak[..., None] - 0.5)), 0, 1)
    dl = ndi.distance_transform_edt(lead < 0.5) / U
    fall = np.clip(dl / 0.03, 0, 1)
    cv.img = np.clip(cv.img * (0.62 + 0.38 * fall[..., None]) + 0.10 * (fall[..., None] ** 2) * cv.img, 0, 1)
    for col, m, a in grisaille:
        cv.over(col, m * a)
    bright = np.clip(lum(cv.img) - 0.55, 0, 1) * 2
    cv.glow(bright * (lead < 0.5), '#fff2d0', 0.012, 0.25)
    cv.over('#141210', lead)
    cv.add('#9a9aa0', np.clip(shift(lead, -0.0012, -0.0012) - lead * 0.0, 0, 1) * lead * 0.18)


def hz_casimir():
    cv = Canvas(3001)
    rng = cv.rng
    hx, hy, s = 0.50, 0.325, 0.19
    RUBY, COBALT, GOLDG, WHITEG, GREEN = '#b81428', '#1a3aa8', '#f0b820', '#f4ecd8', '#2a8a3a'
    AMBER = '#d08a28'
    pieces, leads, gris = [], [], []

    def G(m, col):
        cv.flat(m, col)
        pieces.append(m)

    def GR(col, m, a=0.85):
        gris.append((col, m, a))

    def Lf(pts):
        return tf(pts, hx, hy, s)
    # --- stone wall and the pointed lancet
    cv.fill('#4a4440')
    blocks = []
    for j, y in enumerate(np.arange(-0.02, 1.0, 0.07)):
        off = 0.06 if j % 2 else 0.0
        for x in np.arange(XL - off, XR, 0.12):
            blocks.append([(x, y), (x + 0.12, y)])
            blocks.append([(x, y), (x, y + 0.07)])
    cv.over('#2a2624', strokes(blocks, 0.003))
    cv.img = np.clip(cv.img * (0.85 + 0.3 * noise(rng, 10, 3)[..., None]), 0, 1)
    sx0, sx1, spring, rad = 0.165, 0.835, 0.43, 0.42
    c_off = rad - (sx1 - sx0) / 2
    arch = union(rect(sx0, spring, sx1, 0.985),
                 inter(ell(sx0 + rad, spring, rad, rad), ell(sx1 - rad, spring, rad, rad)) * (YN <= spring + 0.01))
    cv.mul(blur(shift(arch, 0.006, 0.008), 0.01), 0.5)
    win = grow(arch, -0.012)
    # --- background diaper of red and blue diamond quarries
    q = 0.062
    qs = []
    for j in range(-2, 28):
        for i in range(-6, 14):
            cx_ = 0.5 + (i + (j % 2) * 0.5) * q
            cy_ = j * q * 0.62
            qs.append(([(cx_, cy_ - q * 0.62), (cx_ + q / 2, cy_), (cx_, cy_ + q * 0.62), (cx_ - q / 2, cy_)], (i + j) % 2))
    for k, colq in ((0, COBALT), (1, RUBY)):
        mq = polys([p for p, kk in qs if kk == k]) * win
        cv.flat(mq, colq)
    for p, kk in qs:
        leads.append(p + [p[0]])
    G(win * 0.0, COBALT)
    cv.flat(dots([(p[0][0], p[0][1], 0.006) for p, kk in qs]) * win, GOLDG)
    # border of white and gold beads inside the lancet
    bd = sub(win, grow(win, -0.028))
    cv.flat(bd, WHITEG)
    pieces.append(bd)
    beads = []
    ys, xs = np.where(edge(grow(win, -0.014), 0.002) > 0.5)
    for k in range(0, len(ys), 55):
        beads.append(((xs[k] - X0) / float(U), ys[k] / float(U), 0.0075))
    bm = dots(beads) * bd
    cv.flat(bm, GOLDG)
    pieces.append(bm)
    # --- canopy with tracery above the head
    can = poly([(0.30, 0.215), (0.30, 0.13), (0.36, 0.13), (0.40, 0.09), (0.5, 0.045), (0.60, 0.09), (0.64, 0.13), (0.70, 0.13),
                (0.70, 0.215)])
    G(can * win, WHITEG)
    G(poly([(0.355, 0.215), (0.355, 0.165), (0.40, 0.125), (0.5, 0.10), (0.60, 0.125), (0.645, 0.165), (0.645, 0.215)]), COBALT)
    tref = union(ell(0.5, 0.075, 0.016), ell(0.483, 0.098, 0.016), ell(0.517, 0.098, 0.016))
    G(tref, RUBY)
    for x in (0.30, 0.70):
        pin = poly([(x - 0.022, 0.215), (x - 0.022, 0.12), (x, 0.06), (x + 0.022, 0.12), (x + 0.022, 0.215)])
        G(pin * win, GOLDG)
    # --- shield of Poland at the base: white crowned eagle on red
    shd = poly(cr([(0.40, 0.81), (0.60, 0.81), (0.60, 0.88), (0.58, 0.925), (0.50, 0.955), (0.42, 0.925), (0.40, 0.88)], 3))
    G(grow(shd, 0.012), GOLDG)
    G(shd, RUBY)
    eagle_pp = eagle_parts(0.5, 0.875, 0.16)
    em = polys(eagle_pp['body'])
    G(em, WHITEG)
    G(polys(eagle_pp['crown']), GOLDG)
    G(polys(eagle_pp['beak_claws']), GOLDG)
    # --- figure: ruby mantle with ermine, green robe, hands with sceptre and orb
    mant = poly(cr([(0.40, 0.455), (0.30, 0.49), (0.225, 0.56), (0.20, 0.68), (0.205, 0.80), (0.795, 0.80), (0.80, 0.68),
                    (0.775, 0.56), (0.70, 0.49), (0.60, 0.455)], 4))
    mparts = [mant * (XN < 0.36), mant * (XN >= 0.36) * (XN < 0.64), mant * (XN >= 0.64)]
    for m in mparts:
        G(m, RUBY)
    robe = poly([(0.465, 0.52), (0.535, 0.52), (0.55, 0.80), (0.45, 0.80)])
    G(robe, GREEN)
    erm_edges = union(poly([(0.43, 0.50), (0.47, 0.50), (0.455, 0.80), (0.415, 0.80)]), poly([(0.53, 0.50), (0.57, 0.50), (0.585, 0.80), (0.545, 0.80)]))
    erm_col = poly(cr([(0.34, 0.47), (0.42, 0.455), (0.50, 0.47), (0.58, 0.455), (0.66, 0.47), (0.70, 0.50), (0.62, 0.53), (0.50, 0.51),
                       (0.38, 0.53), (0.30, 0.50)], 4))
    erm = union(erm_edges, erm_col)
    G(erm, WHITEG)
    tails = []
    for (x, y) in [(0.44, 0.56), (0.44, 0.64), (0.435, 0.72), (0.56, 0.56), (0.56, 0.64), (0.565, 0.72), (0.37, 0.49), (0.42, 0.485),
                   (0.58, 0.485), (0.63, 0.49), (0.50, 0.49)]:
        tails.append([(x - 0.004, y - 0.008), (x + 0.004, y - 0.008), (x + 0.002, y + 0.008), (x, y + 0.012), (x - 0.002, y + 0.008)])
    GR('#141210', polys(tails), 0.9)
    fold = [cr([(0.27, 0.56), (0.25, 0.68), (0.26, 0.80)], 4, closed=False), cr([(0.73, 0.56), (0.75, 0.68), (0.74, 0.80)], 4, closed=False)]
    GR('#3a0a10', strokes(fold, 0.004), 0.7)
    GR('#3a0a10', blur(strokes(fold, 0.01), 0.008), 0.35)
    # sceptre in the right hand (picture left), orb in the left hand
    sce = strokes([[(0.315, 0.79), (0.37, 0.43)]], 0.012)
    G(sce, GOLDG)
    fleur = polys([[(0.372, 0.43), (0.36, 0.405), (0.372, 0.385), (0.384, 0.405)], [(0.372, 0.425), (0.35, 0.415), (0.355, 0.44)],
                   [(0.372, 0.425), (0.394, 0.418), (0.39, 0.443)]])
    G(fleur, GOLDG)
    handR = poly(cr([(0.31, 0.62), (0.355, 0.605), (0.375, 0.63), (0.36, 0.665), (0.315, 0.665)], 4))
    G(handR, '#f2dcc8')
    GR('#5a2a14', strokes([[(0.32, 0.632), (0.36, 0.626)], [(0.322, 0.648), (0.362, 0.642)]], 0.002))
    orb = ell(0.655, 0.635, 0.042)
    G(orb, GOLDG)
    G(rect(0.613, 0.632, 0.697, 0.642) * orb, '#c88a10')
    G(union(rect(0.651, 0.56, 0.659, 0.595), rect(0.638, 0.572, 0.672, 0.58)), GOLDG)
    handL = poly(cr([(0.615, 0.665), (0.66, 0.672), (0.695, 0.665), (0.69, 0.70), (0.62, 0.70)], 4))
    G(handL, '#f2dcc8')
    # --- head: long curled hair, curled beard, open lily crown
    hairb = poly(Lf(cr([(-0.42, -0.30), (-0.50, 0.05), (-0.55, 0.40), (-0.48, 0.70), (-0.30, 0.78), (0.30, 0.78), (0.48, 0.70),
                        (0.55, 0.40), (0.50, 0.05), (0.42, -0.30), (0.0, -0.55)], 5)))
    G(hairb, AMBER)
    hparts = [hairb * (XN < 0.5), hairb * (XN >= 0.5)]
    for m in hparts:
        pieces.append(m)
    curls = []
    for side in (-1, 1):
        for k in range(6):
            u = side * (0.40 + 0.06 * (k % 2))
            v = -0.15 + k * 0.15
            curls.append(Lf(arcpts(u, v, 0.06, 0.05, 180 if side < 0 else 0, 450 if side < 0 else 270, 10)))
    GR('#5a2a08', strokes(curls, 0.003), 0.8)
    face = poly(Lf(front_pts(wf=0.34, wc=0.37, wj=0.30, chin=0.14)))
    G(face, '#f2d6c4')
    beard = poly(Lf(cr([(-0.34, 0.10), (-0.28, 0.32), (-0.18, 0.50), (0.0, 0.62), (0.18, 0.50), (0.28, 0.32), (0.34, 0.10), (0.20, 0.30),
                        (0.08, 0.36), (0.0, 0.40), (-0.08, 0.36), (-0.20, 0.30)], 5)))
    G(beard, AMBER)
    GR('#5a2a08', strokes([Lf(arcpts(u, v, 0.05, 0.04, 0, 300, 10)) for (u, v) in ((-0.20, 0.40), (0.0, 0.50), (0.20, 0.40), (-0.10, 0.52),
                                                                                    (0.10, 0.52))], 0.003), 0.8)
    must = poly(Lf(cr([(0.0, 0.25), (-0.12, 0.24), (-0.22, 0.30), (-0.12, 0.28), (0.0, 0.29), (0.12, 0.28), (0.22, 0.30), (0.12, 0.24)], 3)))
    GR('#6a3410', must, 0.9)
    for sx in (-1, 1):
        ex, ey = Lf([(sx * 0.15, -0.04)])[0]
        GR('#3a1c0c', strokes([arcpts(ex, ey + 0.002, 0.017, 0.009, 200, 340, 10)], 0.0026), 0.95)
        GR('#3a1c0c', strokes([arcpts(ex, ey - 0.002, 0.015, 0.006, 20, 160, 8)], 0.0016), 0.7)
        GR('#3a1c0c', ell(ex, ey + 0.0015, 0.0045), 0.95)
        GR('#3a1c0c', brush([(ex - 0.022, ey - 0.016 + 0.003 * sx), (ex, ey - 0.023), (ex + 0.022, ey - 0.018 - 0.003 * sx)], 0.0036, 0.3), 0.85)
        GR('#8a5a40', blur(ell(ex, ey - 0.01, 0.022, 0.008), 0.004), 0.3)
        GR('#c87860', blur(ell(ex, ey + 0.035, 0.016, 0.01), 0.006), 0.3)
    GR('#2a1408', strokes([Lf(cr([(-0.04, -0.06), (-0.06, 0.10), (-0.08, 0.16), (-0.03, 0.19), (0.03, 0.19), (0.08, 0.16)], 3,
                                closed=False))], 0.0026), 0.9)
    GR('#7a4a30', blur(poly(Lf([(0.03, -0.04), (0.09, 0.16), (0.03, 0.18)])), 0.004), 0.3)
    GR('#2a1408', strokes([Lf(cr([(-0.08, 0.33), (0.0, 0.345), (0.08, 0.33)], 3, closed=False))], 0.0026), 0.9)
    crown = poly(Lf([(-0.36, -0.30), (-0.38, -0.48), (-0.30, -0.56), (-0.36, -0.66), (-0.24, -0.62), (-0.20, -0.78), (-0.12, -0.62),
                     (0.0, -0.66), (0.0, -0.86), (0.0, -0.66), (0.12, -0.62), (0.20, -0.78), (0.24, -0.62), (0.36, -0.66), (0.30, -0.56),
                     (0.38, -0.48), (0.36, -0.30), (0.0, -0.36)]))
    lil = polys([Lf([(0.0, -0.94), (0.05, -0.78), (0.0, -0.66), (-0.05, -0.78)]), Lf([(-0.20, -0.86), (-0.16, -0.74), (-0.20, -0.62), (-0.24, -0.74)]),
                 Lf([(0.20, -0.86), (0.24, -0.74), (0.20, -0.62), (0.16, -0.74)])])
    G(union(crown, lil), GOLDG)
    cband = poly(Lf([(-0.37, -0.30), (-0.38, -0.44), (0.0, -0.50), (0.38, -0.44), (0.37, -0.30), (0.0, -0.36)]))
    G(cband, GOLDG)
    G(dots([tuple(Lf([(u, -0.40 - 0.05 * (1 - abs(u) / 0.3))])[0]) + (0.008,) for u in (-0.24, 0.0, 0.24)]) * cband,
      RUBY)
    figure = np.clip(union(*pieces[3:]), 0, 1)
    glass_finish(cv, rng, pieces, leads, gris, bars=((0.585, 0.593),), lead_area=grow(win, -0.026) * (1 - figure))
    # stone mullion around the opening
    stone = sub(rect(XL, -0.1, XR, 1.1), win)
    cv.over('#000000', blur(edge(win, 0.004), 0.004) * 0.5)
    cv.mul(stone * 0.0, 0)
    return fin(cv)


def eagle_parts(cx, cy, w):
    """Polish White Eagle, crowned, head to the picture LEFT, wings raised with fingered feathers, legs spread;
    w = wingspan.  Returns dict of polygon lists: body (with wings, legs, tail), crown, beak_claws, and feather cut lines."""
    def T(pts):
        return tf(pts, cx, cy, w)
    body = []
    body.append(T(cr([(-0.06, -0.24), (0.07, -0.24), (0.11, -0.10), (0.10, 0.08), (0.06, 0.20), (-0.06, 0.20), (-0.10, 0.08),
                      (-0.11, -0.10)], 4)))
    # head, facing left, on a short neck
    body.append(T(cr([(-0.05, -0.22), (-0.07, -0.30), (-0.11, -0.34), (-0.09, -0.41), (-0.01, -0.44), (0.06, -0.40),
                      (0.07, -0.30), (0.06, -0.22)], 4)))
    feather_cuts = []
    for sx in (-1, 1):
        wing = [(sx * 0.08, -0.17), (sx * 0.14, -0.28), (sx * 0.22, -0.37), (sx * 0.30, -0.44), (sx * 0.36, -0.49),
                (sx * 0.37, -0.40), (sx * 0.44, -0.45), (sx * 0.43, -0.34), (sx * 0.50, -0.36), (sx * 0.47, -0.25),
                (sx * 0.53, -0.24), (sx * 0.48, -0.13), (sx * 0.52, -0.09), (sx * 0.45, -0.02), (sx * 0.47, 0.04),
                (sx * 0.38, 0.06), (sx * 0.30, 0.10), (sx * 0.20, 0.07), (sx * 0.10, 0.04)]
        body.append(T(wing))
        for (u, v) in ((0.37, -0.40), (0.43, -0.34), (0.47, -0.25), (0.48, -0.13), (0.45, -0.02)):
            feather_cuts.append(T([(sx * (u - 0.015), v + 0.02), (sx * (u * 0.55), v * 0.5 + 0.02)]))
        leg = [(sx * 0.05, 0.12), (sx * 0.16, 0.19), (sx * 0.25, 0.29), (sx * 0.20, 0.32), (sx * 0.12, 0.25), (sx * 0.03, 0.19)]
        body.append(T(leg))
    body.append(T([(-0.065, 0.18), (0.065, 0.18), (0.15, 0.40), (0.05, 0.35), (0.0, 0.45), (-0.05, 0.35), (-0.15, 0.40)]))
    crown = [T([(-0.08, -0.46), (-0.10, -0.57), (-0.055, -0.51), (-0.02, -0.60), (0.015, -0.51), (0.06, -0.57), (0.045, -0.46)])]
    bc = [T([(-0.105, -0.355), (-0.175, -0.35), (-0.13, -0.315), (-0.085, -0.32)])]
    for sx in (-1, 1):
        bc.append(T([(sx * 0.20, 0.30), (sx * 0.31, 0.34), (sx * 0.25, 0.36), (sx * 0.28, 0.41), (sx * 0.20, 0.37),
                     (sx * 0.16, 0.39), (sx * 0.15, 0.33)]))
    return dict(body=body, crown=crown, beak_claws=bc, cuts=feather_cuts, eye=T([(-0.04, -0.37)])[0])


# ====================================================================== 12. EWUARE - Benin brass plaque
def hz_ewuare():
    cv = Canvas(3101)
    rng = cv.rng
    BR, BRD, PAT, CORAL = '#b8893c', '#7a5624', '#3e5a44', '#c8563c'
    hx, hy, s = 0.50, 0.25, 0.225

    def Lf(pts):
        return tf(pts, hx, hy, s)

    def brass(m, col=BR, h=0.008, sh=0.55, gloss=0.45, amb=0.4):
        cv.shape(m, col, bevel=h, depth=1.2, gloss=gloss, shadow=sh, sh_off=(0.005, 0.007), sh_blur=0.005, outline=0.45,
                 ow=0.003, ambient=amb, grad=0.12)

    def cut(m, d=0.5, l=0.25):
        groove(cv, m, d, l, lc='#ffe0a0', off=0.0014)
    figs = []
    # --- plaque ground: punched stipple and incised river leaves
    cv.fill('#8a6630')
    cv.img = np.clip(cv.img * (0.85 + 0.3 * noise(rng, 7, 3)[..., None]), 0, 1)
    st = []
    for y in np.arange(0.0, 1.0, 0.0085):
        for x in np.arange(VX0, VX1, 0.0085):
            st.append((x + (rng.random() - 0.5) * 0.003, y + (rng.random() - 0.5) * 0.003, 0.0016))
    cv.mul(dots(st), 0.35)
    leaves = []
    for j, y in enumerate(np.arange(0.07, 0.95, 0.105)):
        for x in np.arange(VX0 + 0.06 + (0.055 if j % 2 else 0), VX1 - 0.03, 0.11):
            for a in (0, 90, 180, 270):
                leaves.append(tf(cr([(0.0, 0.0), (0.4, -0.18), (0.95, 0.0), (0.4, 0.18)], 3), x, y, 0.03, ang=a + 45))
    lm = polys(leaves)
    cv.flat(lm, '#a8823e')
    cut(edge(lm, 0.0018), 0.5, 0.3)
    # --- leopards walking towards the king at the foot of the plaque
    for flip, cx in ((False, 0.21), (True, 0.79)):
        lp = leopard_pts()
        m = polys([tf(p, cx, 0.875, 0.16, flip=flip) for p in lp])
        brass(m, BR, h=0.008)
        figs.append(m)
        spots = [tuple(tf([(u, v)], cx, 0.875, 0.16, flip=flip)[0]) + (0.0055,) for (u, v) in
                 ((-0.3, -0.05), (-0.15, -0.08), (0.0, -0.06), (0.12, -0.08), (-0.22, 0.04), (-0.06, 0.04), (0.08, 0.02),
                  (0.38, -0.20), (-0.36, 0.06))]
        sm = dots(spots) * m
        cut(ring_dots(spots, 0.0018) * m, 0.55, 0.25)
        cv.mul(dots([(x, y, r * 0.35) for (x, y, r) in spots]) * m, 0.4)
        ex, ey = tf([(0.50, -0.30)], cx, 0.875, 0.16, flip=flip)[0]
        cut(ell(ex, ey, 0.004), 0.6, 0.2)
    # --- eben: the ceremonial sword raised in the right hand (picture left)
    eben = poly(cr([(0.205, 0.30), (0.17, 0.25), (0.15, 0.18), (0.165, 0.11), (0.205, 0.075), (0.245, 0.11), (0.26, 0.18),
                    (0.24, 0.25)], 5))
    brass(eben, '#9a8a6a', h=0.006, gloss=0.6)
    figs.append(eben)
    holes = dots([(0.205, 0.12, 0.009), (0.185, 0.17, 0.008), (0.225, 0.17, 0.008), (0.205, 0.22, 0.009)])
    cv.over('#2a2014', holes)
    cut(strokes([[(0.205, 0.09), (0.205, 0.29)]], 0.0022), 0.5, 0.3)
    hilt = rect(0.197, 0.29, 0.213, 0.36)
    brass(hilt, BRD, h=0.004)
    # --- torso, raised right arm, left arm resting
    torso = poly(cr(sym([(0.5, 0.43), (0.40, 0.44), (0.32, 0.46), (0.285, 0.50), (0.29, 0.58), (0.34, 0.66), (0.36, 0.70)]), 3))
    brass(torso, BR, h=0.03, sh=0.6)
    figs.append(torso)
    armR = union(strokes([[(0.30, 0.49), (0.235, 0.53), (0.212, 0.44), (0.208, 0.37)]], 0.062))
    brass(armR, BR, h=0.02)
    figs.append(armR)
    fistR = ell(0.208, 0.355, 0.026, 0.024)
    brass(fistR, BR, h=0.01)
    cut(strokes([[(0.188, 0.35 + k * 0.012), (0.228, 0.35 + k * 0.012)] for k in range(-1, 2)], 0.0016) * fistR)
    armL = union(strokes([[(0.70, 0.49), (0.765, 0.57), (0.725, 0.665)]], 0.062))
    brass(armL, BR, h=0.02)
    figs.append(armL)
    handL = ell(0.71, 0.675, 0.025, 0.022)
    brass(handL, BR, h=0.01)
    for (x0, y0, x1, y1) in ((0.218, 0.47, 0.262, 0.495), (0.725, 0.535, 0.77, 0.51), (0.205, 0.40, 0.235, 0.40)):
        rings = strokes([[(x0, y0 + k * 0.012), (x1, y1 + k * 0.012)] for k in range(3)], 0.008)
        cv.shape(rings, CORAL, bevel=0.003, gloss=0.5, shadow=0.3, outline=0.4, ow=0.002)
    # crossed bead bandoliers with a medallion
    for (a, b) in (((0.33, 0.46), (0.64, 0.69)), ((0.67, 0.46), (0.36, 0.69))):
        pts = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 0.0085) for t in np.linspace(0, 1, 26)]
        bm = dots(pts) * torso
        cv.shape(bm, CORAL, bevel=0.004, gloss=0.55, shadow=0.45, outline=0.4, ow=0.002, ambient=0.45)
    med = ell(0.5, 0.575, 0.024)
    brass(med, '#d0a050', h=0.006, gloss=0.7)
    cut(ring(0.5, 0.575, 0.013, 0.013, 0.002))
    # wrapped skirt with flared edge and a leopard-face hip ornament
    skirt = poly(cr([(0.355, 0.67), (0.645, 0.67), (0.68, 0.80), (0.74, 0.90), (0.70, 0.96), (0.30, 0.96), (0.26, 0.90), (0.32, 0.80)], 4))
    brass(skirt, '#a87a34', h=0.02)
    figs.append(skirt)
    hem = strokes([cr([(0.29, 0.93), (0.5, 0.945), (0.71, 0.93)], 4, closed=False)], 0.02) * skirt
    brass(hem, '#c0924a', h=0.004, sh=0.3)
    gl_ = []
    for k in range(16):
        x = 0.31 + k * 0.026
        gl_.append(arcpts(x, 0.938, 0.009, 0.006, 0, 360, 10))
    cut(strokes(gl_, 0.0014) * hem, 0.5, 0.2)
    cut(strokes([cr([(0.355, 0.67), (0.40, 0.80), (0.50, 0.93)], 4, closed=False)], 0.003), 0.55, 0.3)
    xh = []
    for k in range(-10, 12):
        xh.append([(0.30 + k * 0.03, 0.70), (0.42 + k * 0.03, 0.92)])
        xh.append([(0.42 + k * 0.03, 0.70), (0.30 + k * 0.03, 0.92)])
    cut(strokes(xh, 0.0012) * grow(skirt, -0.008) * (1 - hem), 0.3, 0.12)
    belt = poly([(0.35, 0.655), (0.65, 0.655), (0.652, 0.69), (0.348, 0.69)])
    brass(belt, '#c0924a', h=0.005)
    hm = ell(0.62, 0.725, 0.03, 0.033)
    brass(hm, '#d0a050', h=0.008, gloss=0.6)
    for sx in (-1, 1):
        cv.mul(ell(0.62 + sx * 0.011, 0.72, 0.005, 0.004), 0.6)
        brass(ell(0.62 + sx * 0.02, 0.696, 0.008), '#d0a050', h=0.003)
    cut(strokes([[(0.613, 0.738), (0.627, 0.738)]], 0.002), 0.6)
    # --- tall collar of coral beads up to the chin
    collar = poly([(0.425, 0.345), (0.575, 0.345), (0.605, 0.475), (0.395, 0.475)])
    cv.shape(collar, BRD, bevel=0.01, gloss=0.3, shadow=0.6, outline=0.5, ow=0.003)
    for r in range(10):
        y = 0.353 + r * 0.0135
        hw = 0.072 + r * 0.0032
        row = [(x, y, 0.0068) for x in np.arange(0.5 - hw + 0.004, 0.5 + hw, 0.0118)]
        cv.shape(dots(row), CORAL, bevel=0.003, gloss=0.55, shadow=0.35, outline=0.45, ow=0.0015, ambient=0.45, grad=0)
    # --- head
    face = poly(Lf(front_pts(wf=0.36, wc=0.40, wj=0.33, chin=0.15)))
    brass(face, '#d09a48', h=0.04, sh=0.55, gloss=0.55, amb=0.55)
    figs.append(face)
    ears = polys([Lf(cr([(sx * 0.37, -0.05), (sx * 0.46, -0.07), (sx * 0.48, 0.06), (sx * 0.44, 0.18), (sx * 0.38, 0.16)], 4))
                  for sx in (-1, 1)])
    brass(ears, BR, h=0.008)
    for sx in (-1, 1):
        ex, ey = Lf([(sx * 0.155, -0.03)])[0]
        lid = poly(almond(ex, ey, 0.05, 0.016, tilt=0.006 * sx))
        brass(lid, '#c49040', h=0.006, sh=0.3, gloss=0.5)
        ball = poly(almond(ex, ey + 0.001, 0.036, 0.0105, tilt=0.005 * sx))
        cv.shape(ball, '#e0b860', bevel=0.004, gloss=0.6, shadow=0, outline=0.5, ow=0.002)
        cut(ell(ex, ey + 0.001, 0.0045), 0.7, 0.2)
        marks = strokes([[(ex + k * 0.008, ey - 0.042), (ex + k * 0.008, ey - 0.02)] for k in (-1, 0, 1)], 0.004)
        brass(marks, '#c49040', h=0.002, sh=0.4)
    nose = poly(Lf(cr([(-0.04, -0.06), (0.04, -0.06), (0.06, 0.09), (0.10, 0.15), (0.06, 0.19), (-0.06, 0.19), (-0.10, 0.15),
                       (-0.06, 0.09)], 4)))
    brass(nose, '#c49040', h=0.01, sh=0.45)
    cut(dots([tuple(Lf([(sx * 0.05, 0.17)])[0]) + (0.005, 0.0035) for sx in (-1, 1)]), 0.6)
    lips = poly(Lf(cr([(-0.14, 0.29), (0.0, 0.25), (0.14, 0.29), (0.0, 0.35)], 6)))
    brass(lips, '#b88238', h=0.01, sh=0.45, gloss=0.5)
    cut(strokes([Lf(cr([(-0.13, 0.29), (0.0, 0.295), (0.13, 0.29)], 4, closed=False))], 0.0024), 0.6)
    # netted coral-bead cap, side strands and the tall tuft
    tuft = poly([(0.488, 0.15), (0.476, 0.08), (0.49, 0.035), (0.50, 0.025), (0.51, 0.035), (0.524, 0.08), (0.512, 0.15)])
    brass(tuft, BR, h=0.006)
    cut(strokes([[(0.50, 0.04), (0.50, 0.15)]] + [[(0.50, 0.05 + k * 0.012), (0.485 + 0.002 * k, 0.06 + k * 0.012)] for k in range(8)]
                + [[(0.50, 0.05 + k * 0.012), (0.515 - 0.002 * k, 0.06 + k * 0.012)] for k in range(8)], 0.0014) * tuft, 0.5, 0.2)
    cap = poly(Lf(arcpts(0, -0.24, 0.42, 0.40, 180, 360) + [(0.43, -0.20), (0.0, -0.26), (-0.43, -0.20)]))
    cv.shape(cap, BRD, bevel=0.02, gloss=0.3, shadow=0.6, outline=0.5, ow=0.003)
    figs.append(cap)
    net = []
    lines_ = []
    for i in range(-7, 8):
        lines_.append(Lf([(i * 0.075 - 0.40, -0.25), (i * 0.075 + 0.40, -0.75)]))
        lines_.append(Lf([(i * 0.075 + 0.40, -0.25), (i * 0.075 - 0.40, -0.75)]))
        for j in range(0, 8):
            u, v = i * 0.075 + (j % 2) * 0.0375, -0.62 + j * 0.05
            x, y = Lf([(u, v)])[0]
            net.append((x, y, 0.0072))
    brass(strokes(lines_, 0.003) * grow(cap, -0.004), '#c49040', h=0.002, sh=0.3)
    nm = dots(net) * grow(cap, -0.004)
    cv.shape(nm, CORAL, bevel=0.003, gloss=0.55, shadow=0.4, outline=0.4, ow=0.0015, ambient=0.45, grad=0)
    rim = strokes([Lf(cr([(-0.43, -0.22), (0.0, -0.27), (0.43, -0.22)], 4, closed=False))], 0.014)
    brass(rim, BR, h=0.004)
    for sx in (-1, 1):
        strand = [(Lf([(sx * 0.41, -0.18 + k * 0.06)])[0][0], Lf([(sx * 0.41, -0.18 + k * 0.06)])[0][1], 0.0068) for k in range(8)]
        strand += [(Lf([(sx * 0.48, -0.16 + k * 0.06)])[0][0], Lf([(sx * 0.48, -0.16 + k * 0.06)])[0][1], 0.0068) for k in range(7)]
        cv.shape(dots(strand), CORAL, bevel=0.003, gloss=0.55, shadow=0.4, outline=0.45, ow=0.0015, grad=0)
    # --- plaque flange, nail holes, patina in the hollows
    inner = rect(VX0 + 0.03, 0.022, VX1 - 0.03, 0.978)
    fl = sub(rect(XL, -0.1, XR, 1.1), inner)
    brass(fl, '#a87a34', h=0.012, sh=0.0)
    for (x, y) in ((VX0 + 0.06, 0.05), (VX1 - 0.06, 0.05), (VX0 + 0.06, 0.95), (VX1 - 0.06, 0.95)):
        cv.flat(ell(x, y, 0.011), '#1a140c')
        cv.add('#ffe0a0', ring(x + 0.002, y + 0.002, 0.012, 0.012, 0.002) * 0.25)
    fig = np.clip(union(*figs), 0, 1)
    hollow = np.clip(blur(fig, 0.012) * 1.6 - fig * 1.2, 0, 1) * inner
    cv.over('#24382a', hollow * 0.75)
    pat = np.clip((noise(rng, 10, 3) - 0.55) * 3, 0, 1)
    cv.over(PAT, pat * (1 - fig * 0.7) * 0.5)
    cv.over('#5a8a6a', np.clip((noise(rng, 40, 2) - 0.7) * 4, 0, 1) * 0.35)
    return fin(cv)


def leopard_pts():
    """Benin leopard walking to the RIGHT, local units ~1.1 long -> list of polygons."""
    body = cr([(-0.50, -0.10), (-0.30, -0.16), (0.0, -0.14), (0.20, -0.16), (0.30, -0.27), (0.40, -0.38), (0.56, -0.40), (0.69, -0.33),
               (0.73, -0.20), (0.66, -0.09), (0.50, -0.07), (0.40, -0.02), (0.38, 0.10), (0.42, 0.30), (0.44, 0.36), (0.34, 0.36),
               (0.30, 0.12), (0.18, 0.10), (0.16, 0.30), (0.20, 0.36), (0.10, 0.36), (0.06, 0.12), (-0.26, 0.10), (-0.30, 0.30),
               (-0.26, 0.36), (-0.36, 0.36), (-0.40, 0.12), (-0.48, 0.30), (-0.44, 0.36), (-0.54, 0.36), (-0.56, 0.06)], 3)
    tail = cr([(-0.50, -0.06), (-0.66, -0.02), (-0.74, -0.16), (-0.70, -0.30), (-0.64, -0.26), (-0.68, -0.14), (-0.62, -0.08),
               (-0.50, 0.0)], 3)
    ears = [cr([(0.43, -0.35), (0.43, -0.48), (0.52, -0.39)], 2)]
    return [body, tail] + ears


# ====================================================================== civilizations: flag emblem (white on black) + button
def civ_finish(cv, layers, field, field2, shapes_only=False):
    """layers: list of (mask, colour) for the button; in flag mode every layer is painted white, cuts (colour None) black."""
    if MODE == 'flag':
        cv.fill('#000000')
        for m, col in layers:
            cv.flat(m, '#000000' if col is None else '#ffffff')
        return fin(cv)
    cv.fill(rgrad(0.42, 0.38, 0.75, field2, field))
    for m, col in layers:
        if col is None:
            continue
        cv.shape(m, col, bevel=0.02, gloss=0.35, shadow=0.45, outline=0.6, ow=0.008, ambient=0.5)
    return fin(cv, 'bronze')


def hz_scythia():
    cv = Canvas(4101)
    GOLDS = '#cc9429'
    s_ = 0.535
    cx, cy = 0.45, 0.625
    stag = polys(stag_mask(cx, cy, s_))
    ll, eye = stag_lines(cx, cy, s_)
    cut = union(strokes(ll, 0.016), ell(eye[0], eye[1], 0.016))
    layers = [(stag, GOLDS), (cut * stag, None)]
    if MODE != 'flag':
        layers = [(stag, GOLDS)]
        cv.fill(rgrad(0.42, 0.38, 0.75, '#2fc4d2', '#00808e'))
        cv.shape(stag, GOLDS, bevel=0.02, gloss=0.45, shadow=0.5, outline=0.6, ow=0.008, ambient=0.45)
        groove(cv, strokes(ll, 0.008) * stag, 0.55, 0.3, lc='#ffe9a0', off=0.004)
        cv.flat(ell(eye[0], eye[1], 0.012), '#5a3a10')
        return fin(cv, 'bronze')
    return civ_finish(cv, layers, '#00a3b5', '#2fc4d2')


def hz_tibet():
    cv = Canvas(4102)
    SAFF, MAROON = '#f28c14', '#82332a'
    mount = poly([(0.10, 0.82), (0.24, 0.58), (0.31, 0.50), (0.37, 0.57), (0.43, 0.42), (0.50, 0.30), (0.57, 0.42), (0.63, 0.57),
                  (0.69, 0.50), (0.76, 0.58), (0.90, 0.82)])
    snowline = [(0.205, 0.64), (0.26, 0.60), (0.30, 0.64), (0.35, 0.58), (0.40, 0.53), (0.45, 0.57), (0.50, 0.51), (0.55, 0.57),
                (0.60, 0.53), (0.65, 0.58), (0.70, 0.64), (0.74, 0.60), (0.795, 0.64)]
    sun = ell(0.5, 0.33, 0.20)
    rays = strokes([[(0.5 + 0.235 * math.cos(a), 0.33 + 0.235 * math.sin(a)), (0.5 + 0.30 * math.cos(a), 0.33 + 0.30 * math.sin(a))]
                    for a in np.linspace(math.pi, 2 * math.pi, 9)[1:-1]], 0.035)
    gap = grow(mount, 0.035)
    sunm = sub(union(sun, rays), gap) * (YN < 0.82)
    snow = sub(mount, poly([(0.0, 1.0)] + snowline[:1] + snowline + [(1.0, 1.0)])) if False else mount
    if MODE == 'flag':
        cv.fill('#000000')
        cv.flat(sunm, '#ffffff')
        cv.flat(mount, '#ffffff')
        cv.flat(strokes([snowline], 0.03) * mount, '#000000')
        return fin(cv)
    cv.fill(rgrad(0.42, 0.38, 0.8, '#a84a3c', '#5e1e18'))
    cv.shape(sunm, SAFF, bevel=0.02, gloss=0.4, shadow=0.45, outline=0.6, ow=0.008, ambient=0.5)
    cv.shape(mount, '#f4f6fa', bevel=0.02, gloss=0.3, shadow=0.5, outline=0.6, ow=0.008, ambient=0.55)
    below = poly([(0.0, 1.0), (0.0, 0.66)] + snowline + [(1.0, 0.66), (1.0, 1.0)]) * mount
    cv.over('#9ab0cc', below * 0.85)
    cv.over('#2a2a3a', strokes([snowline], 0.008) * mount * 0.6)
    return fin(cv, 'bronze')


def hz_poland():
    cv = Canvas(4103)
    pp = eagle_parts(0.5, 0.53, 0.82)
    body = polys(pp['body'])
    gold_ = polys(pp['crown'] + pp['beak_claws'])
    fcut = strokes(pp['cuts'], 0.018) * body
    eye = pp['eye']
    if MODE == 'flag':
        cv.fill('#000000')
        cv.flat(union(body, gold_), '#ffffff')
        cv.flat(fcut, '#000000')
        cv.flat(ell(eye[0], eye[1], 0.014), '#000000')
        return fin(cv)
    cv.fill(rgrad(0.42, 0.38, 0.8, '#e83a5a', '#8a0a22'))
    cv.shape(body, '#f6f4f0', bevel=0.02, gloss=0.35, shadow=0.5, outline=0.6, ow=0.008, ambient=0.55)
    cv.over('#9a9aa4', fcut * 0.85)
    cv.shape(gold_, '#f0c040', bevel=0.01, gloss=0.5, shadow=0.3, outline=0.6, ow=0.006)
    cv.flat(ell(eye[0], eye[1], 0.01), '#2a2020')
    return fin(cv, 'bronze')


def hz_benin():
    cv = Canvas(4104)
    cx, cy, s_ = 0.52, 0.53, 0.56
    lp = leopard_pts()
    body = polys([tf(p, cx, cy, s_) for p in lp])
    spots = [tuple(tf([(u, v)], cx, cy, s_)[0]) + (0.028,) for (u, v) in
             ((-0.36, -0.03), (-0.17, -0.06), (0.02, -0.04), (0.20, -0.06), (-0.26, 0.05), (-0.07, 0.04), (0.12, 0.03))]
    sp = dots(spots) * grow(body, -0.012)
    eye = tf([(0.58, -0.28)], cx, cy, s_)[0]
    if MODE == 'flag':
        cv.fill('#000000')
        cv.flat(body, '#ffffff')
        cv.flat(sp, '#000000')
        cv.flat(ell(eye[0], eye[1], 0.014), '#000000')
        return fin(cv)
    cv.fill(rgrad(0.42, 0.38, 0.8, '#ec7a62', '#a8321e'))
    cv.shape(body, '#ffc226', bevel=0.02, gloss=0.5, shadow=0.5, outline=0.6, ow=0.008, ambient=0.45)
    cv.shape(sp, '#6a3a10', bevel=0.006, depth=-1, gloss=0.0, shadow=0, outline=0.3, ow=0.004)
    cv.flat(ell(eye[0], eye[1], 0.01), '#3a2008')
    return fin(cv, 'bronze')


TESTS = {'_test_heads': _test_heads}
ICONS = {
    'hz_scythia': hz_scythia, 'hz_tibet': hz_tibet, 'hz_poland': hz_poland, 'hz_benin': hz_benin,
    'hz_ur_nammu': hz_ur_nammu, 'hz_puduhepa': hz_puduhepa, 'hz_sundiata': hz_sundiata, 'hz_tomyris': hz_tomyris,
    'hz_akbar': hz_akbar, 'hz_abbas': hz_abbas, 'hz_lady_six_sky': hz_lady_six_sky, 'hz_songtsen_gampo': hz_songtsen_gampo,
    'hz_gustavus_adolphus': hz_gustavus_adolphus, 'hz_isabel': hz_isabel, 'hz_casimir': hz_casimir, 'hz_ewuare': hz_ewuare,
}
# 64 px leader buttons: (left, top, size) in 352 x 452 picture pixels
PORTRAIT_BUTTON_CROP = {
    'hz_sundiata': (66, 34, 220),
    'hz_ur_nammu': (40, 20, 220),
    'hz_puduhepa': (36, 22, 210),
    'hz_gustavus_adolphus': (66, 44, 220),
    'hz_akbar': (76, 30, 200),
    'hz_abbas': (66, 22, 220),
    'hz_lady_six_sky': (86, 30, 230),
    'hz_isabel': (66, 70, 220),
    'hz_tomyris': (56, 4, 240),
    'hz_songtsen_gampo': (71, 6, 210),
    'hz_casimir': (71, 46, 210),
    'hz_ewuare': (76, 22, 200),
}

