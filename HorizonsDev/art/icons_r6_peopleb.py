"""Horizons round 6 "Atlas", batch AQ - Peoples II: eight leader portraits and eight civilization emblems.

Each leader is painted in the art of his or her own people and age, as the twelve leaders of round 2 were:
Tamar as a Georgian fresco (Vardzia), Matthias Corvinus as a white marble profile relief in a Corvina border,
Enrico Dandolo as a San Marco gold mosaic, Attila inside a Hunnic garnet-and-gold frame drawn like a late Roman
silver plate, Lautaro in Mapuche weaving and silverwork, Tecumseh in Woodlands ribbonwork and quillwork,
Toussaint Louverture as a Haitian painting of the Centre d'Art, Bolivar after the portraits of Jose Gil de Castro.

Portraits render in PAINT_MODE=portrait (352 x 452, visible x 0.11 .. 0.89); the civilizations render in
PAINT_MODE=flag (white emblem on black) and PAINT_MODE=icon (the 64 px civilization button, bronze frame).

Layout: helpers -> heads -> eight portraits -> eight civilizations -> ICONS, PORTRAIT_BUTTON_CROP.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paint import *            # Canvas, masks, gradients, fin, WIDE, XMIN, XMAX, MODE ...
from paint import _p           # normalised -> pixel point list
import kit_people as KP
import kit_scenery as KS

XL, XR = XMIN - 0.06, XMAX + 0.06
VX0, VX1 = XMIN, XMAX


# ====================================================================== generic helpers (after round 2's icons_r2_ld)
def _img():
    im = Image.new('L', (W, H), 0)
    return im, ImageDraw.Draw(im)


def _mask(im, soft=0.6):
    a = np.asarray(im, np.float32) / 255.0
    return ndi.gaussian_filter(a, soft * U / 384.0) if soft else a


def polys(pp, soft=0.6):
    im, d = _img()
    for pts in pp:
        if len(pts) >= 3:
            d.polygon(_p(pts), fill=255)
    return _mask(im, soft)


def dots(dd, soft=0.6):
    """(x, y, r) or (x, y, rx, ry) items -> one mask."""
    im, d = _img()
    for it in dd:
        x, y, rx = it[0], it[1], it[2]
        ry = it[3] if len(it) > 3 else rx
        d.ellipse([X0 + (x - rx) * U, (y - ry) * U, X0 + (x + rx) * U, (y + ry) * U], fill=255)
    return _mask(im, soft)


def strokes(ss, w, closed=False, soft=0.6):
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
    """Tapered stroke: full width in the middle, w*w_end at both ends."""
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


def taper(pts, w, w_end=0.2):
    """Stroke tapering from full width at the start to w*w_end at the end (leaf, feather, lock of hair)."""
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
        ww = w * (w_end + (1 - w_end) * (1 - t) ** 0.7) / 2
        left.append((pts[i][0] + nx * ww, pts[i][1] + ny * ww))
        right.append((pts[i][0] - nx * ww, pts[i][1] - ny * ww))
    return left + right[::-1]


def cr(pts, n=6, closed=True):
    """Catmull-Rom spline through the points."""
    P = list(pts)
    m = len(P)
    out = []
    rng_ = range(m) if closed else range(m - 1)
    for i in rng_:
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


def tf(pts, cx, cy, s, flip=False, ang=0.0, sy=None):
    """Local (u, v) -> picture: scale s (sy for v if given), mirror, rotation (deg CCW on screen)."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    syy = s if sy is None else sy
    out = []
    for u, v in pts:
        if flip:
            u = -u
        u, v = u * s, v * syy
        x, y = u * ca + v * sa, -u * sa + v * ca
        out.append((cx + x, cy + y))
    return out


def mirror(pts, cx=0.5):
    return [(2 * cx - x, y) for x, y in pts]


def sym(half, cx=0.5):
    """Left half-outline (top to bottom) -> symmetric polygon about x = cx."""
    return list(half) + mirror(half[::-1], cx)


def arcpts(cx, cy, rx, ry, a0, a1, n=24):
    """Ellipse arc points, degrees clockwise on screen from +x."""
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def sdist(m):
    inside = m > 0.5
    return ndi.distance_transform_edt(inside) - ndi.distance_transform_edt(~inside)


def edge(m, w):
    sd = sdist(m)
    return np.clip(w * U / 2.0 - np.abs(sd) + 0.5, 0, 1).astype(np.float32)


def inner_edge(m, w):
    sd = sdist(m)
    return (np.clip(w * U - sd + 0.5, 0, 1) * np.clip(sd + 0.5, 0, 1)).astype(np.float32)


def grow(m, w):
    sd = sdist(m)
    return np.clip(sd + w * U + 0.5, 0, 1).astype(np.float32)


def lum(img):
    return img[..., 0] * 0.3 + img[..., 1] * 0.55 + img[..., 2] * 0.15


def frame_rect(x0, y0, x1, y1, w):
    return sub(rect(x0, y0, x1, y1), rect(x0 + w, y0 + w, x1 - w, y1 - w))


def pf(cv, m, col, w=0.0022, oc='#2a1810', a=1.0):
    """Flat colour with a fine outline."""
    cv.flat(m, col, a)
    if w:
        cv.over(oc, edge(m, w) * a)


def soft_model(cv, m, col='#000000', w=0.02, a=0.25):
    """Tonal modelling just inside a shape's edge."""
    sd = sdist(m)
    t = np.clip(1.0 - sd / (w * U), 0, 1) * (m > 0.5)
    cv.over(col, t * a)


def edge_side(m, w, dx, dy):
    """Band inside m along the side facing (dx, dy) (e.g. (1, 0.3) = right / lower-right): for shading one side."""
    return np.clip(m - shift(m, -dx * w, -dy * w), 0, 1)


def almond(cx, cy, w, h, tilt=0.0, inner_drop=0.0, n=14):
    """Almond eye outline points (frontal convention)."""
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


def front_pts(wf=0.36, wc=0.40, wj=0.30, chin=0.12, sy=1.0):
    """Frontal face outline, local units (top v=-0.46*sy .. chin v=0.47*sy)."""
    half = [(0.0, -0.46), (-wf * 0.62, -0.42), (-wf, -0.25), (-wc, -0.02), (-wc * 0.96, 0.12), (-wj, 0.30),
            (-chin, 0.44), (0.0, 0.47)]
    pts = half + [(-x, y) for x, y in half[::-1][1:-1]]
    return [(x, y * sy) for x, y in cr(pts, 6, closed=True)]


def profile_pts(nose=1.0, slope=0.0, chin=0.0, lip=1.0, brow=0.0, jaw=0.0, back=0.0):
    """Head + neck outline in profile facing LEFT (crown v=-0.5 .. chin v~0.45, face front u~-0.38)."""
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


def threeq_pts(jaw=0.0, chin=0.0, cheek=0.0, sy=1.0):
    """Three-quarter face outline turned towards the picture LEFT (flip for right), local units."""
    P = [(0.02, -0.50), (-0.24, -0.45), (-0.36, -0.28), (-0.385 - cheek * 0.3, -0.12), (-0.355, -0.05),
         (-0.375 - cheek, 0.04), (-0.35 - cheek * 0.5, 0.18), (-0.29 - jaw * 0.3, 0.31), (-0.20 - chin * 0.3, 0.41 + chin * 0.2),
         (-0.10, 0.45 + chin * 0.4), (0.02, 0.43 + chin * 0.3), (0.18 + jaw * 0.5, 0.34 + jaw * 0.2),
         (0.32 + jaw * 0.6, 0.18), (0.39, 0.0), (0.41, -0.18), (0.34, -0.38), (0.20, -0.48)]
    return [(x, y * sy) for x, y in cr(P, 6, closed=True)]


def hatch_lines(angle, period, phase=0.0):
    a = math.radians(angle)
    t = (-XN * math.sin(a) + YN * math.cos(a)) / period + phase
    return np.abs((t % 1.0) - 0.5) * 2.0


def lines_mask(angle, period, width, phase=0.0):
    """Parallel lines (0 = horizontal) of the given width as a mask."""
    r = hatch_lines(angle, period, phase)
    px = 1.0 / U
    return np.clip((width / period - r) / (2.0 * px / period) + 0.5, 0, 1).astype(np.float32)


def plaster(cv, rng, amt=0.08, cracks=8, col='#3a2a1a', area=None, pits=260):
    """Fresco / stone wear: mottled tone, pits and fine cracks."""
    n = noise(rng, 6, 4) - 0.5
    cv.img = np.clip(cv.img * (1 + n[..., None] * amt * 2), 0, 1)
    pts_ = [(VX0 + rng.random() * (VX1 - VX0), rng.random(), 0.0012 + rng.random() * 0.0022) for _ in range(pits)]
    pm = dots(pts_) * (noise(rng, 4, 2) > 0.4)
    if area is not None:
        pm = pm * area
    cv.mul(pm, 0.30)
    cv.add('#fff6e6', np.clip(shift(pm, 0.0015, 0.0015) - pm, 0, 1) * 0.15)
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


def groove(cv, m, dark=0.5, light=0.3, lc='#fff2dc', off=0.0018):
    """Incised line: dark floor plus a lit lower-right wall."""
    cv.mul(m, dark)
    cv.add(lc, np.clip(shift(m, off, off * 1.3) - m, 0, 1) * light)


def relief(cv, m, col, h=0.007, sh=0.5, gloss=0.06, amb=0.55, depth=1.2, grad=0.06):
    cv.shape(m, col, bevel=h, depth=depth, gloss=gloss, shadow=sh, sh_off=(h * 0.6, h * 0.9), sh_blur=h * 0.6,
             outline=0, ambient=amb, grad=grad)


def ring_dots(dd, w):
    return strokes([arcpts(x, y, r, r, 0, 360, 16) for (x, y, r) in dd], w)


def path_points(pts, step):
    """Evenly spaced points (x, y, angle) along a polyline."""
    out = []
    acc = 0.0
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        L = math.hypot(x1 - x0, y1 - y0)
        if L <= 0:
            continue
        a = math.atan2(y1 - y0, x1 - x0)
        t = (step - acc) if out else 0.0
        while t <= L:
            out.append((x0 + (x1 - x0) * t / L, y0 + (y1 - y0) * t / L, a))
            t += step
        acc = L - (t - step)
    return out


def leaf_pts(x, y, L, w, ang, n=4):
    """Pointed leaf from its base (x, y), length L, width w, direction ang (radians, screen)."""
    ca, sa = math.cos(ang), math.sin(ang)
    loc = [(0, 0), (0.3, -0.5), (0.7, -0.35), (1.0, 0.0), (0.7, 0.35), (0.3, 0.5)]
    return cr([(x + L * u * ca - w * v * sa, y + L * u * sa + w * v * ca) for u, v in loc], n)


def diaper_pts(x0, y0, x1, y1, step, rowk=0.8):
    out = []
    j = 0
    y = y0
    while y < y1:
        x = x0 + (step / 2 if j % 2 else 0)
        while x < x1:
            out.append((x, y))
            x += step
        y += step * rowk
        j += 1
    return out


def eyes_front(cv, Lf, s, pos, ew, eh, white='#f4ecd8', iris='#3a2414', pupil='#120a06', lid='#1e120a', lw=0.0026,
               tilt=0.0, look=(0.0, 0.0), iris_r=0.34, lower=0.6, crease=True, outline=True):
    """Draw a pair of frontal eyes at local positions pos = [(u, v), (u, v)] (picture left eye first)."""
    out = []
    for k, (u, v) in enumerate(pos):
        ex, ey = Lf([(u, v)])[0]
        t = tilt if k == 1 else -tilt
        ep = almond(ex, ey, ew * s, eh * s, tilt=t * s)
        em = poly(ep)
        cv.flat(em, white)
        ix, iy = ex + look[0] * s, ey + look[1] * s + 0.004 * s
        cv.flat(ell(ix, iy, ew * s * iris_r) * em, iris)
        cv.flat(ell(ix, iy, ew * s * iris_r * 0.45) * em, pupil)
        cv.add('#ffffff', ell(ix - ew * s * 0.12, iy - ew * s * 0.12, ew * s * 0.07) * em * 0.7)
        if outline:
            up = ep[:15]
            lo = ep[14:] + [ep[0]]
            cv.over(lid, strokes([up], lw * 1.3))
            cv.over(lid, strokes([lo], lw * 0.7) * lower)
        if crease:
            cv.over(lid, strokes([arcpts(ex, ey + 0.004 * s, ew * s * 0.55, eh * s * 1.9, 205, 335, 10)], lw * 0.6) * 0.55)
        out.append((ex, ey, ep))
    return out


# ====================================================================== Asomtavruli-like glyphs (Tamar)
_GLYPHS = [
    [arcpts(0.45, 0.42, 0.32, 0.32, 0, 360, 18), [(0.77, 0.42), (0.77, 1.0)]],                      # circle + stem
    [arcpts(0.5, 0.58, 0.32, 0.32, 0, 360, 18), [(0.18, 0.58), (0.18, 0.0)]],                       # stem up
    [arcpts(0.5, 0.36, 0.30, 0.30, 0, 360, 18), [(0.5, 0.66), (0.5, 1.0)]],                          # circle on a stem
    [arcpts(0.5, 0.5, 0.36, 0.42, 0, 360, 18), [(0.14, 0.5), (0.86, 0.5)]],                          # theta
    [arcpts(0.5, 0.55, 0.34, 0.42, 180, 360, 12), [(0.16, 0.55), (0.16, 1.0)], [(0.84, 0.55), (0.84, 1.0)]],  # arch
    [[(0.15, 0.0), (0.85, 0.0)], [(0.5, 0.0), (0.5, 1.0)], arcpts(0.5, 0.72, 0.3, 0.28, 0, 180, 8)],
    [arcpts(0.5, 0.52, 0.34, 0.40, 180, 360, 12), [(0.5, 0.0), (0.5, 1.0)], [(0.16, 0.52), (0.16, 0.8)]],
    [arcpts(0.5, 0.3, 0.3, 0.28, 90, 360, 12), arcpts(0.5, 0.72, 0.32, 0.28, -90, 180, 12)],        # S-like
]


def glyph_strokes(rng, x, y, w, h):
    g = _GLYPHS[int(rng.integers(len(_GLYPHS)))]
    return [[(x + u * w, y + v * h) for (u, v) in s] for s in g]


# ====================================================================== 1. TAMAR - Georgian fresco, after Vardzia
def hz_tamar():
    cv = Canvas(6101)
    rng = cv.rng
    hx, hy, s = 0.50, 0.262, 0.165
    SY = 1.13

    def Lf(pts):
        return tf(pts, hx, hy, s, sy=s * SY)
    LAPIS, RED, OCHRE, GOLD = '#21407c', '#9a2e22', '#c89a48', '#d8a640'
    TUNIC, FLESH, GREENSH = '#86241e', '#c69f72', '#6c7048'
    PEARL, GEM_R, GEM_G = '#f2ece0', '#b8202a', '#2a8a5a'
    LINE = '#3a1a10'
    # --- wall: ochre plaster edge, red border band, white rule, lapis field
    cv.fill('#d2bc8e')
    inset = 0.022
    cv.flat(rect(VX0 + inset, inset, VX1 - inset, 1 - inset), RED)
    field = rect(VX0 + inset + 0.026, inset + 0.026, VX1 - inset - 0.026, 1 - inset - 0.026)
    cv.flat(grow(field, 0.005), '#efe6d2')
    cv.flat(field, vgrad('#244584', '#1c3770', 0, 1))
    # --- inscription columns beside the head (white on blue, as the fresco name labels)
    gl = []
    for colx in (0.205, 0.735):
        y = 0.075
        while y < 0.40:
            gl += glyph_strokes(rng, colx, y, 0.042, 0.034)
            y += 0.052
        gl.append([(colx - 0.004, 0.058), (colx + 0.046, 0.058)])       # abbreviation bar (titlo)
    cv.flat(strokes(gl, 0.0055), '#ece2c8')
    # --- figure outline helpers
    figs = []

    def F(m, col, ol=0.0026, oc=LINE):
        cv.flat(m, col)
        if ol:
            cv.over(oc, edge(m, ol))
        figs.append(m)
    # --- tunic body
    body = poly(cr([(0.415, 0.375), (0.358, 0.405), (0.332, 0.47), (0.322, 0.62), (0.312, 0.80), (0.305, 1.03), (0.695, 1.03),
                    (0.688, 0.80), (0.678, 0.62), (0.668, 0.47), (0.642, 0.405), (0.585, 0.375)], 5))
    F(body, TUNIC)
    # brocade: gold roundels with a dot (quincunx)
    pts = diaper_pts(0.29, 0.43, 0.72, 1.02, 0.042)
    cv.flat(ring_dots([(x, y, 0.010) for x, y in pts], 0.0032) * grow(body, -0.006), GOLD)
    cv.flat(dots([(x, y, 0.0035) for x, y in pts]) * grow(body, -0.006), GOLD)
    cv.flat(dots([(x + 0.021, y + 0.017, 0.0025) for x, y in pts]) * grow(body, -0.006), '#e8c070')
    # drapery folds: dark red lines and white highlights
    folds = [cr([(0.36, 0.62), (0.35, 0.80), (0.34, 1.0)], 4, False), cr([(0.64, 0.62), (0.655, 0.80), (0.665, 1.0)], 4, False),
             cr([(0.42, 0.70), (0.415, 0.86), (0.41, 1.0)], 4, False), cr([(0.58, 0.70), (0.585, 0.86), (0.59, 1.0)], 4, False)]
    cv.over('#4a0e0a', strokes(folds, 0.004) * body * 0.8)
    cv.over('#f0d8c0', strokes([[(x + 0.01, y) for x, y in f] for f in folds], 0.0022) * body * 0.45)
    # loros-like jewelled stole down the front, and the hem of the robe
    stole = poly([(0.468, 0.42), (0.532, 0.42), (0.538, 1.03), (0.462, 1.03)])
    F(stole, GOLD, 0.002)
    for j, y in enumerate(np.arange(0.445, 1.02, 0.046)):
        c = GEM_R if j % 2 == 0 else GEM_G
        cv.shape(rect(0.484, y - 0.013, 0.516, y + 0.013), c, bevel=0.005, gloss=0.5, shadow=0.2, outline=0.4, ow=0.003, ambient=0.6)
        cv.flat(dots([(0.474, y - 0.016, 0.0035), (0.526, y - 0.016, 0.0035), (0.474, y + 0.008, 0.0035),
                      (0.526, y + 0.008, 0.0035)]), PEARL)
    # --- arms: right (picture left) raised before the chest, open; left holds a small scroll
    slv_r = poly(cr([(0.355, 0.405), (0.325, 0.47), (0.315, 0.56), (0.33, 0.625), (0.37, 0.64), (0.405, 0.60), (0.415, 0.545),
                     (0.395, 0.535), (0.375, 0.57), (0.37, 0.50), (0.385, 0.43)], 4))
    F(slv_r, TUNIC)
    cuff_r = poly([(0.388, 0.525), (0.424, 0.534), (0.414, 0.575), (0.378, 0.566)])
    slv_l = poly(cr([(0.645, 0.405), (0.675, 0.47), (0.69, 0.56), (0.685, 0.63), (0.655, 0.655), (0.61, 0.655), (0.605, 0.62),
                     (0.64, 0.605), (0.635, 0.50), (0.615, 0.43)], 4))
    F(slv_l, TUNIC)
    cv.flat(dots([(x, y, 0.0035) for x, y in diaper_pts(0.31, 0.43, 0.70, 0.66, 0.042)]) * union(slv_r, slv_l) * 0.9, GOLD)
    cv.over('#4a0e0a', strokes([cr([(0.335, 0.47), (0.33, 0.56), (0.35, 0.62)], 4, False),
                                 cr([(0.665, 0.47), (0.672, 0.56), (0.66, 0.63)], 4, False)], 0.0035) * 0.8)
    # scroll in the left hand
    scroll = rrect(0.585, 0.565, 0.612, 0.70, 0.008)
    F(scroll, '#ece4cc')
    cv.over('#8a7a5a', strokes([[(0.588, 0.585), (0.609, 0.585)], [(0.588, 0.68), (0.609, 0.68)]], 0.0018))
    cuff_l = poly([(0.602, 0.60), (0.638, 0.598), (0.64, 0.655), (0.604, 0.66)])
    hand_l = poly(cr([(0.60, 0.605), (0.578, 0.612), (0.572, 0.625), (0.578, 0.64), (0.574, 0.652), (0.585, 0.66), (0.604, 0.655)], 4))
    F(hand_l, FLESH, 0.0022)
    cv.over(LINE, strokes([[(0.578, 0.626), (0.596, 0.626)], [(0.578, 0.64), (0.596, 0.64)]], 0.0016) * 0.8)
    # open right hand, palm out, fingers up
    palm = poly(cr([(0.392, 0.533), (0.385, 0.505), (0.388, 0.48), (0.425, 0.478), (0.432, 0.50), (0.428, 0.53)], 4))
    fingers = [taper([(0.391 + 0.0105 * k, 0.483), (0.389 + 0.011 * k, 0.462 - 0.005 * (k in (1, 2))),
                      (0.388 + 0.012 * k, 0.446 - 0.006 * (k in (1, 2)) + 0.004 * (k == 3))], 0.0105, 0.75) for k in range(4)]
    thumb = taper([(0.425, 0.522), (0.44, 0.505), (0.446, 0.488)], 0.011, 0.75)
    hand_r = union(palm, polys(fingers + [thumb]))
    F(hand_r, FLESH, 0.0024)
    cv.over(LINE, strokes([cr([(0.395, 0.505), (0.41, 0.515), (0.424, 0.508)], 3, False)], 0.0014) * 0.7)
    for cf in (cuff_r, cuff_l):
        F(cf, GOLD, 0.002)
    cv.flat(dots([(0.393, 0.545, 0.004), (0.415, 0.55, 0.004), (0.62, 0.62, 0.004), (0.62, 0.64, 0.004)]), GEM_R)
    # --- neck, hair, face
    hair = poly(Lf(cr([(-0.40, -0.30), (-0.44, -0.05), (-0.42, 0.20), (-0.30, 0.22), (-0.32, -0.20), (0.0, -0.44), (0.32, -0.20),
                       (0.30, 0.22), (0.42, 0.20), (0.44, -0.05), (0.40, -0.30), (0.0, -0.56)], 5)))
    F(hair, '#2a1a12', 0.002)
    neck = poly([(0.478, 0.318), (0.522, 0.318), (0.525, 0.385), (0.475, 0.385)])
    F(neck, FLESH, 0)
    cv.over(GREENSH, blur(edge_side(neck, 0.012, 1, 0), 0.006) * 0.6)
    face_pts = Lf(front_pts(wf=0.31, wc=0.335, wj=0.255, chin=0.11))
    face = poly(face_pts)
    F(face, FLESH, 0.0026)
    # proplasmos: olive-green shadow along the sides of the face, warm cheeks, white highlights
    sd = sdist(face) / U
    cv.over(GREENSH, np.clip(1 - sd / 0.016, 0, 1) * (face > 0.5) * 0.42)
    cv.over('#c86a50', blur(dots([tuple(Lf([(-0.20, 0.13)])[0]) + (0.012,), tuple(Lf([(0.20, 0.13)])[0]) + (0.012,)]), 0.008) * 0.45)
    eyes = eyes_front(cv, Lf, s, [(-0.155, -0.05), (0.155, -0.05)], 0.20, 0.065, white='#efe6d0', iris='#2e1c10',
                      lid=LINE, lw=0.0028, tilt=0.006, iris_r=0.30)
    for k, sx in enumerate((-1, 1)):
        bpts = Lf([(sx * 0.06, -0.15), (sx * 0.15, -0.22), (sx * 0.27, -0.17)])
        cv.over(LINE, brush(cr(bpts, 4, False), 0.0042, 0.35))
        cv.over(GREENSH, blur(poly(almond(eyes[k][0], eyes[k][1] - 0.006, 0.20 * s, 0.07 * s)), 0.004) * 0.25)
    # long thin nose drawn from the left brow, small nostrils, small red mouth
    nose = Lf(cr([(-0.06, -0.15), (-0.045, 0.0), (-0.05, 0.14), (-0.075, 0.19), (-0.03, 0.215), (0.0, 0.205)], 4, False))
    cv.over(LINE, strokes([nose], 0.0024))
    cv.over(LINE, strokes([Lf(cr([(0.03, 0.205), (0.065, 0.19), (0.07, 0.17)], 3, False))], 0.002) * 0.8)
    cv.over('#fff4e0', strokes([Lf([(0.025, -0.10), (0.03, 0.12)])], 0.0028) * 0.55)
    lips = poly(Lf(cr([(-0.085, 0.315), (-0.03, 0.295), (0.0, 0.30), (0.03, 0.295), (0.085, 0.315), (0.03, 0.34), (-0.03, 0.34)], 4)))
    cv.flat(lips, '#a8382c')
    cv.over(LINE, strokes([Lf(cr([(-0.085, 0.315), (0.0, 0.318), (0.085, 0.315)], 3, False))], 0.0018))
    hl = [Lf([(-0.12, -0.30), (0.12, -0.30)]), Lf([(-0.20, 0.03), (-0.12, 0.06)]), Lf([(0.12, 0.06), (0.20, 0.03)]),
          Lf([(-0.04, 0.40), (0.04, 0.40)])]
    cv.over('#fff4e0', strokes(hl, 0.0024) * face * 0.5)
    # --- jewelled collar (maniakion)
    col_o = poly(cr([(0.395, 0.385), (0.40, 0.42), (0.44, 0.45), (0.5, 0.46), (0.56, 0.45), (0.60, 0.42), (0.605, 0.385),
                     (0.56, 0.37), (0.5, 0.372), (0.44, 0.37)], 5))
    collar = sub(col_o, ell(0.5, 0.372, 0.03, 0.016))
    F(collar, GOLD, 0.0024)
    cv.over('#9a6a20', edge(grow(collar, -0.012), 0.0018) * 0.8)
    for k in range(9):
        a = math.radians(200 - k * 27.5)
        x, y = 0.5 + 0.072 * math.cos(a) * 1.05, 0.40 - 0.040 * math.sin(a)
        c = GEM_R if k % 2 == 0 else GEM_G
        cv.shape(ell(x, y, 0.0085, 0.008), c, bevel=0.004, gloss=0.6, shadow=0.2, outline=0.4, ow=0.003, ambient=0.6)
    cv.flat(dots([(0.5 + 0.096 * math.cos(math.radians(a)), 0.392 + 0.058 * math.sin(math.radians(a)), 0.0032)
                  for a in np.linspace(5, 175, 19)]), PEARL)
    # --- tall jewelled crown with pinnacles and pearl pendants beside the cheeks
    cb_y0, cb_y1 = Lf([(0, -0.40)])[0][1], 0.098
    crown = poly([(0.436, cb_y0 + 0.004), (0.43, cb_y1), (0.57, cb_y1), (0.564, cb_y0 + 0.004)])
    pins = polys([cr([(x - 0.017, cb_y1 + 0.002), (x - 0.016, cb_y1 - 0.022), (x, cb_y1 - 0.040), (x + 0.016, cb_y1 - 0.022),
                      (x + 0.017, cb_y1 + 0.002)], 3) for x in (0.452, 0.5, 0.548)])
    F(union(crown, pins), GOLD, 0.0026)
    cv.over('#9a6a20', strokes([[(0.433, cb_y1 + 0.012), (0.567, cb_y1 + 0.012)], [(0.435, cb_y0 - 0.012), (0.565, cb_y0 - 0.012)]],
                               0.0018))
    for x in (0.452, 0.5, 0.548):
        cv.shape(ell(x, cb_y1 - 0.016, 0.007, 0.009), GEM_R if x == 0.5 else GEM_G, bevel=0.004, gloss=0.6, shadow=0.2,
                 outline=0.4, ow=0.003, ambient=0.6)
    midy = (cb_y0 + cb_y1) / 2 + 0.004
    cv.shape(rect(0.484, midy - 0.016, 0.516, midy + 0.016), GEM_R, bevel=0.005, gloss=0.6, shadow=0.2, outline=0.45, ow=0.003,
             ambient=0.6)
    for x in (0.448, 0.552):
        cv.shape(ell(x, midy, 0.009, 0.012), GEM_G, bevel=0.004, gloss=0.6, shadow=0.2, outline=0.4, ow=0.003, ambient=0.6)
    cv.flat(dots([(x, cb_y1 + 0.006, 0.0034) for x in np.linspace(0.437, 0.563, 12)] +
                 [(x, cb_y0 - 0.005, 0.0034) for x in np.linspace(0.439, 0.561, 12)]), PEARL)
    pend = []
    gems = []
    for sx in (-1, 1):
        for j, dx in enumerate((0.0, 0.011)):
            x = 0.5 + sx * (0.064 + dx)
            for k in range(7 - j):
                pend.append((x, cb_y0 + 0.012 + k * 0.0125, 0.0042))
            gems.append((x, cb_y0 + 0.012 + (7 - j) * 0.0125 + 0.004, 0.0055, 0.0085))
    cv.over(LINE, dots([(x, y, r + 0.0016) for x, y, r in pend]) * 0.7)
    cv.flat(dots(pend), PEARL)
    cv.shape(dots(gems), GEM_R, bevel=0.004, gloss=0.6, shadow=0.2, outline=0.4, ow=0.003, ambient=0.6)
    # --- fresco surface: worn plaster, losses, fine cracks
    loss = np.clip((noise(rng, 5, 3) - 0.72) * 6, 0, 1) * (1 - np.clip(union(*figs), 0, 1)) * field
    cv.over('#7a8aa8', loss * 0.35)
    plaster(cv, rng, amt=0.07, cracks=9, col='#2a1a10', pits=320)
    cv.img = np.clip(cv.img * 0.94 + 0.03, 0, 1)
    return fin(cv)


# ====================================================================== 2. MATTHIAS CORVINUS - marble profile relief in a Corvina border
def spiral_pts(cx, cy, r0, turns=1.6, k=0.55, a0=0.0, flip=False, n=60):
    """Logarithmic spiral from radius r0 inwards (rinceau stem)."""
    out = []
    for i in range(n + 1):
        t = turns * 2 * math.pi * i / n
        r = r0 * math.exp(-k * t / math.pi)
        a = a0 + (t if not flip else -t)
        out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out


def rinceau(cx, cy, r0, a0, flip, leaf=0.016, turns=1.45):
    """Acanthus scroll: stem points, leaf polygons along its outer side, the end rosette (x, y, r)."""
    sp = spiral_pts(cx, cy, r0, turns, 0.62, a0, flip)
    stem = sp
    leaves = []
    for i in range(3, len(sp) - 6, 5):
        (x0, y0), (x1, y1) = sp[i], sp[i + 1]
        a = math.atan2(y1 - y0, x1 - x0)
        out_ = a + (-math.pi / 2 if not flip else math.pi / 2)
        sz = leaf * (1.0 - 0.5 * i / len(sp))
        leaves.append(leaf_pts(x0, y0, sz * 1.9, sz * 0.9, out_ + (0.5 if not flip else -0.5)))
    ex, ey = sp[-1]
    return stem, leaves, (ex, ey, leaf * 0.55)


def putto(cx, cy, s, flip=False):
    """Small standing putto facing right (flip: left), reaching forward with one arm. Local units ~0.2 tall.
    Returns dict of polygon lists: body (head, torso, limbs), wing, hair dots, eye point."""
    def T(pts):
        return tf(pts, cx, cy, s, flip=flip)
    head = T(arcpts(0.0, -0.36, 0.13, 0.135, 0, 360, 20))
    torso = T(cr([(-0.10, -0.22), (0.09, -0.22), (0.15, -0.08), (0.14, 0.08), (0.08, 0.18), (-0.08, 0.18), (-0.14, 0.06),
                  (-0.14, -0.10)], 4))
    arm_f = T(taper([(0.06, -0.17), (0.25, -0.20), (0.42, -0.24)], 0.085, 0.75))
    arm_b = T(taper([(-0.08, -0.16), (-0.17, -0.02), (-0.16, 0.10)], 0.08, 0.7))
    leg1 = T(taper([(-0.06, 0.12), (-0.09, 0.30), (-0.08, 0.48)], 0.11, 0.6))
    leg2 = T(taper([(0.06, 0.12), (0.12, 0.30), (0.14, 0.48)], 0.11, 0.6))
    wing = T(cr([(-0.08, -0.20), (-0.22, -0.32), (-0.36, -0.48), (-0.30, -0.30), (-0.34, -0.20), (-0.24, -0.14), (-0.26, -0.06),
                 (-0.12, -0.10)], 4))
    hair = [(x, y, 0.035 * s) for (x, y) in T([(-0.10, -0.44), (-0.02, -0.49), (0.07, -0.47), (-0.12, -0.36), (0.12, -0.41)])]
    eye = T([(0.07, -0.37)])[0]
    return dict(body=[head, torso, arm_f, arm_b, leg1, leg2], wing=[wing], hair=hair, eye=eye)


def raven_pts(cx, cy, s, flip=False):
    """Heraldic raven standing, facing LEFT, wings closed; returns (body polygon, beak polygon, legs, eye, beak tip)."""
    def T(pts):
        return tf(pts, cx, cy, s, flip=flip)
    body = T(cr([(-0.42, -0.30), (-0.30, -0.40), (-0.16, -0.36), (-0.08, -0.20), (0.10, -0.12), (0.34, -0.06), (0.56, 0.06),
                 (0.66, 0.16), (0.48, 0.16), (0.30, 0.18), (0.10, 0.20), (-0.10, 0.12), (-0.24, -0.06), (-0.34, -0.20)], 4))
    beak = T([(-0.40, -0.34), (-0.60, -0.28), (-0.40, -0.24)])
    legs = [T([(0.02, 0.18), (-0.02, 0.36)]), T([(0.14, 0.19), (0.12, 0.36)])]
    eye = T([(-0.30, -0.31)])[0]
    tip = T([(-0.60, -0.28)])[0]
    return body, beak, legs, eye, tip


def hz_matthias():
    cv = Canvas(6102)
    rng = cv.rng
    VELLUM, GOLDL, LAPIS, CRIMSON = '#efe2c2', '#d6a434', '#1d3b94', '#a3182a'
    GREEN, MARBLE, SERP, WHITE = '#2c7a3a', '#efe5d2', '#2a4434', '#f6f0e2'
    LINE = '#2a1a0c'

    def gold(m, bev=0.004, gl=0.55, sh=0.25):
        cv.shape(m, agrad('#f2cf62', '#b07c1c', 55), bevel=bev, depth=1.0, gloss=gl, shadow=sh, outline=0.35, ow=0.004,
                 ambient=0.55, grad=0.1)
    cv.fill(VELLUM)
    cv.img = np.clip(cv.img * (0.95 + 0.07 * noise(rng, 8, 3)[..., None]), 0, 1)
    inner = rect(0.142, 0.032, 0.858, 0.968)
    top = inner * (YN < 0.705)
    bot = inner * (YN > 0.72)
    cv.flat(top, LAPIS)
    cv.flat(bot, CRIMSON)
    # --- gold rinceaux in the four corners of the lapis field and in the crimson panel
    stems, leaves, roses = [], [], []
    for (x, y, r0, a0, fl) in ((0.20, 0.12, 0.075, 3.6, False), (0.80, 0.12, 0.075, -0.46, True),
                               (0.195, 0.615, 0.07, 2.4, True), (0.805, 0.615, 0.07, 0.74, False),
                               (0.205, 0.86, 0.068, 3.3, False), (0.795, 0.86, 0.068, -0.16, True)):
        st, lv, ro = rinceau(x, y, r0, a0, fl)
        stems.append(st)
        leaves += lv
        roses.append(ro)
    orn = union(strokes(stems, 0.0055), polys(leaves))
    gold(orn, bev=0.003, gl=0.5, sh=0.35)
    cv.over('#fff6d8', strokes([[(x, y) for x, y in st[2:-8:2]] for st in stems], 0.0012) * 0.6)
    for (x, y, r) in roses:
        cv.shape(ell(x, y, r * 1.4), CRIMSON, bevel=0.003, gloss=0.3, shadow=0.3, outline=0.4, ow=0.003, ambient=0.6)
        cv.flat(dots([(x + r * 0.8 * math.cos(a), y + r * 0.8 * math.sin(a), r * 0.38) for a in np.linspace(0, 6.28, 7)[:-1]]), WHITE)
    # candelabra stems with leaf pairs at the sides of the medallion
    cand = []
    for x in (0.165, 0.835):
        cand.append([(x, 0.27), (x, 0.48)])
    cl = []
    for x in (0.165, 0.835):
        for y in np.arange(0.29, 0.48, 0.045):
            cl.append(leaf_pts(x, y, 0.026, 0.011, math.radians(-125)))
            cl.append(leaf_pts(x, y, 0.026, 0.011, math.radians(-55)))
    gold(union(strokes(cand, 0.005), polys(cl)), bev=0.003, gl=0.5, sh=0.35)
    # --- pearl garlands hanging from the top corners
    fest = []
    for (xa, xb) in ((0.15, 0.40), (0.60, 0.85)):
        pts = [(xa + (xb - xa) * t, 0.045 + 0.045 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 15)]
        fest += [(x, y, 0.0052) for (x, y) in pts]
    cv.mul(blur(shift(dots(fest), 0.003, 0.004), 0.003), 0.4)
    cv.shape(dots(fest), WHITE, bevel=0.004, gloss=0.6, shadow=0, outline=0.3, ow=0.002, ambient=0.6)
    for x in (0.40, 0.60):
        cv.shape(ell(x, 0.050, 0.009, 0.012), CRIMSON, bevel=0.004, gloss=0.6, shadow=0.3, outline=0.4, ow=0.003)
    # --- medallion: pearl ring, laurel ring of green leaves on gold, dark serpentine field
    mx, my, mr = 0.5, 0.375, 0.262
    cv.mul(blur(shift(ell(mx, my, mr + 0.04), 0.008, 0.012), 0.012), 0.45)
    gold(ell(mx, my, mr + 0.034), bev=0.008, gl=0.5, sh=0.0)
    lv = []
    berries = []
    for k in range(40):
        a = 2 * math.pi * k / 40
        for side in (-1, 1):
            x0, y0 = mx + (mr + 0.017) * math.cos(a), my + (mr + 0.017) * math.sin(a)
            lv.append(leaf_pts(x0, y0, 0.024, 0.0095, a + math.pi / 2 + side * 0.55))
        if k % 4 == 2:
            berries.append((mx + (mr + 0.017) * math.cos(a + 0.07), my + (mr + 0.017) * math.sin(a + 0.07), 0.0042))
    cv.shape(polys(lv) * ell(mx, my, mr + 0.032), GREEN, bevel=0.003, gloss=0.35, shadow=0.3, outline=0.35, ow=0.003, ambient=0.55)
    cv.shape(dots(berries), '#c8202a', bevel=0.002, gloss=0.6, shadow=0.2, outline=0.3, ow=0.002)
    field = ell(mx, my, mr)
    cv.flat(field, rgrad(0.44, 0.30, 0.34, '#3c5a46', SERP))
    vein = np.clip(1 - np.abs(noise(rng, 5, 4) - 0.5) * 22, 0, 1)
    cv.over('#6a8a70', vein * field * 0.14)
    cv.over('#141c16', edge(field, 0.004))
    cv.mul(inner_edge(field, 0.02) * (YN < my) , 0.35)
    pr = [(mx + (mr + 0.040) * math.cos(a), my + (mr + 0.040) * math.sin(a), 0.0058) for a in np.linspace(0, 6.283, 73)[:-1]]
    cv.shape(dots(pr), WHITE, bevel=0.004, gloss=0.6, shadow=0.3, outline=0.3, ow=0.002, ambient=0.6)
    # --- the relief: bust in cuirass with a cloak knotted on the shoulder, laurelled head in profile facing left
    hx, hy, s = 0.515, 0.30, 0.27

    def Lf(pts):
        return tf(pts, hx, hy, s)
    clipf = grow(field, -0.004)
    bust = poly(cr([(0.445, 0.455), (0.40, 0.50), (0.345, 0.535), (0.30, 0.58), (0.29, 0.62), (0.33, 0.632), (0.50, 0.625),
                    (0.68, 0.632), (0.72, 0.60), (0.70, 0.55), (0.665, 0.505), (0.62, 0.47), (0.58, 0.46)], 5)) * clipf
    cloak = poly(cr([(0.535, 0.49), (0.585, 0.475), (0.65, 0.495), (0.70, 0.54), (0.725, 0.60), (0.70, 0.632), (0.62, 0.632),
                     (0.60, 0.58), (0.565, 0.54)], 5)) * clipf
    head = poly(Lf(profile_pts(nose=0.95, slope=0.06, chin=0.06, lip=0.8, brow=0.012, jaw=-0.02)))
    hair_curls = [(0.44, -0.26, 0.08), (0.50, -0.04, 0.085), (0.52, 0.18, 0.085), (0.50, 0.40, 0.085), (0.42, 0.57, 0.08),
                  (0.30, 0.63, 0.075)]
    hair = union(poly(Lf(cr([(-0.30, -0.36), (-0.18, -0.50), (0.05, -0.56), (0.30, -0.47), (0.46, -0.24), (0.52, 0.05), (0.52, 0.32),
                             (0.46, 0.55), (0.34, 0.64), (0.22, 0.58), (0.18, 0.40), (0.20, 0.22), (0.13, 0.05), (0.02, -0.06),
                             (-0.12, -0.20), (-0.28, -0.26)], 5))),
                 dots([tuple(Lf([(u, v)])[0]) + (r * s,) for (u, v, r) in hair_curls]))
    whole = union(bust, cloak, head, hair)
    cv.mul(blur(shift(whole, 0.007, 0.011), 0.008) * field, 0.55)
    relief(cv, bust, MARBLE, h=0.016, sh=0, amb=0.55, gloss=0.08)
    # cuirass: neckline rim, a raised shoulder strap, a small gorgon boss, lappets at the bottom edge
    groove(cv, strokes([cr([(0.40, 0.505), (0.47, 0.49), (0.535, 0.495)], 4, False)], 0.003) * bust, 0.55, 0.4)
    strap = strokes([cr([(0.46, 0.475), (0.50, 0.53), (0.53, 0.60)], 4, False)], 0.016) * bust
    relief(cv, strap, '#f2eadb', h=0.006, sh=0.4, amb=0.55)
    relief(cv, ell(0.395, 0.575, 0.022), '#f4ecdf', h=0.008, sh=0.4, amb=0.55)
    groove(cv, ring_dots([(0.395, 0.575, 0.013)], 0.002), 0.5, 0.3)
    lap = [[(x, 0.605), (x + 0.004, 0.632)] for x in np.arange(0.34, 0.56, 0.026)]
    groove(cv, strokes(lap, 0.0025) * bust, 0.5, 0.35)
    relief(cv, cloak, '#ece2ce', h=0.014, sh=0.3, amb=0.5)
    groove(cv, strokes([cr([(0.575, 0.50), (0.63, 0.55), (0.66, 0.632)], 4, False), cr([(0.585, 0.495), (0.68, 0.54), (0.71, 0.60)], 4, False),
                        cr([(0.57, 0.51), (0.60, 0.58), (0.615, 0.632)], 4, False)], 0.003) * cloak, 0.5, 0.35)
    knot = union(ell(0.552, 0.49, 0.020, 0.016), poly(cr([(0.54, 0.50), (0.525, 0.53), (0.515, 0.565), (0.535, 0.56), (0.55, 0.52)], 3)))
    relief(cv, knot, '#f2eadb', h=0.008, sh=0.45, amb=0.55)
    groove(cv, strokes([arcpts(0.552, 0.49, 0.011, 0.008, 200, 520, 14)], 0.002), 0.5, 0.3)
    # neck and face
    relief(cv, head, MARBLE, h=0.02, sh=0.3, amb=0.58, gloss=0.07)
    f = dict(eye=(-0.235, -0.025))
    ex, ey = Lf([f['eye']])[0]
    cv.mul(blur(ell(ex + 0.006, ey - 0.006, 0.024, 0.014), 0.008) * head, 0.25)          # eye socket under the brow
    groove(cv, strokes([Lf(cr([(-0.30, -0.06), (-0.24, -0.072), (-0.17, -0.05)], 3, False))], 0.0028), 0.45, 0.35)    # upper lid
    groove(cv, strokes([Lf(cr([(-0.29, -0.015), (-0.24, 0.0), (-0.18, -0.02)], 3, False))], 0.002), 0.6, 0.25)       # lower lid
    groove(cv, strokes([Lf(arcpts(-0.255, -0.035, 0.022, 0.025, 60, 300, 10))], 0.0018), 0.55, 0.2)                # iris
    groove(cv, strokes([Lf(cr([(-0.36, -0.13), (-0.27, -0.145), (-0.17, -0.12)], 3, False))], 0.0024), 0.6, 0.35)    # brow
    groove(cv, strokes([Lf(cr([(-0.405, 0.145), (-0.37, 0.155), (-0.36, 0.13)], 3, False))], 0.0026), 0.5, 0.3)     # nostril
    groove(cv, strokes([Lf(cr([(-0.385, 0.237), (-0.33, 0.245), (-0.30, 0.235)], 3, False))], 0.0026), 0.45, 0.3)   # mouth
    groove(cv, strokes([Lf(cr([(-0.37, 0.305), (-0.33, 0.31), (-0.30, 0.30)], 3, False))], 0.002), 0.6, 0.25)       # under the lip
    cv.mul(blur(poly(Lf([(-0.20, 0.10), (0.02, 0.05), (0.08, 0.30), (-0.12, 0.40), (-0.26, 0.32)])), 0.02) * head, 0.12)   # cheek
    groove(cv, strokes([Lf(cr([(0.05, 0.30), (-0.08, 0.40), (-0.24, 0.45)], 4, False))], 0.002), 0.75, 0.2)         # jaw
    groove(cv, strokes([Lf(cr([(-0.30, 0.04), (-0.27, 0.12), (-0.33, 0.17)], 3, False))], 0.0018), 0.75, 0.25)      # nose wing
    # hair: wavy shoulder-length locks
    relief(cv, hair, '#ebe0cb', h=0.016, sh=0.4, amb=0.52, gloss=0.06)
    locks, ridges = [], []
    for k in range(10):
        u0 = -0.20 + k * 0.072
        pts = []
        for v in np.linspace(-0.46, 0.62, 16):
            pts.append((u0 + 0.14 * (v + 0.46) * (0.3 + 0.07 * k) + 0.035 * math.sin(v * 9.0 + k * 0.9), v))
        locks.append(Lf(pts))
        ridges.append(Lf([(u - 0.022, v) for (u, v) in pts]))
    hm = grow(hair, -0.006)
    cv.add('#fffaf0', strokes(ridges, 0.006) * hm * 0.18)
    groove(cv, strokes(locks, 0.0028) * hm, 0.4, 0.45)
    curls = [Lf(arcpts(u - 0.01, v - 0.01, r * 0.75, r * 0.7, 160, 330, 10)) for (u, v, r) in hair_curls]
    groove(cv, strokes(curls, 0.0022) * hair, 0.45, 0.35)
    # laurel wreath across the head, its ribbons at the nape
    wpath = Lf(cr([(-0.32, -0.33), (-0.12, -0.36), (0.10, -0.33), (0.30, -0.22), (0.44, -0.06)], 4, False))
    wl = []
    for i, (x, y, a) in enumerate(path_points(wpath, 0.017)):
        for side in (-1, 1):
            wl.append(leaf_pts(x, y, 0.036, 0.013, a + math.pi + side * 0.55))
    rib = union(brush(Lf(cr([(0.44, -0.06), (0.56, 0.04), (0.60, 0.16), (0.66, 0.24)], 4, False)), 0.016, 0.6),
                brush(Lf(cr([(0.44, -0.06), (0.52, 0.10), (0.52, 0.24), (0.56, 0.32)], 4, False)), 0.016, 0.6))
    relief(cv, rib, '#efe6d4', h=0.006, sh=0.4, amb=0.55)
    for p in wl:
        relief(cv, poly(p), '#f2ead8', h=0.005, sh=0.35, amb=0.55, gloss=0.08)
    groove(cv, strokes([[(x, y), (x - 0.02 * math.cos(a), y - 0.02 * math.sin(a))] for x, y, a in path_points(wpath, 0.017)], 0.0012),
           0.7, 0.15)
    # marble tone: warm, slightly translucent; soft grey in the hollows
    marble_all = np.clip(whole + rib, 0, 1) * field
    cv.img = np.clip(cv.img * (1 - marble_all[..., None] * 0.04 * (noise(rng, 30, 2)[..., None] - 0.5)), 0, 1)
    # --- gold-leaf rule between the panels and the outer frame
    gold(rect(0.142, 0.704, 0.858, 0.722), bev=0.004)
    cv.flat(dots([(x, 0.713, 0.0032) for x in np.arange(0.155, 0.85, 0.016)]), WHITE)
    fr = frame_rect(0.128, 0.018, 0.872, 0.982, 0.014)
    gold(fr, bev=0.006, sh=0.0)
    cv.over('#7a4e10', edge(rect(0.142, 0.032, 0.858, 0.968), 0.0025))
    # --- lower panel: the Hunyadi arms (raven with a gold ring on blue), held by two putti
    shp = cr([(0.435, 0.745), (0.565, 0.745), (0.565, 0.84), (0.55, 0.885), (0.50, 0.925), (0.45, 0.885), (0.435, 0.84)], 3)
    shield = poly(shp)
    cv.mul(blur(shift(shield, 0.006, 0.009), 0.008), 0.5)
    gold(grow(shield, 0.008), bev=0.004, sh=0)
    cv.shape(shield, vgrad('#3060c8', '#1a3a90', 0.745, 0.925), bevel=0.01, gloss=0.25, shadow=0, outline=0.4, ow=0.003, ambient=0.6)
    bd, bk, legs, eye, tip = raven_pts(0.505, 0.815, 0.088)
    cv.shape(union(poly(bd), strokes(legs, 0.004)), '#121214', bevel=0.004, gloss=0.35, shadow=0.3, outline=0.2, ow=0.002, ambient=0.6)
    cv.shape(poly(bk), '#f0c040', bevel=0.002, gloss=0.5, shadow=0, outline=0.3, ow=0.002)
    branch = strokes([[(0.465, 0.848), (0.545, 0.846)]], 0.006)
    cv.shape(branch, '#4a8a3a', bevel=0.002, gloss=0.2, shadow=0.2, outline=0.3, ow=0.002)
    cv.shape(ring_dots([(tip[0] - 0.009, tip[1] + 0.010, 0.0085)], 0.0045), '#f6cc40', bevel=0.002, gloss=0.6, shadow=0.2,
             outline=0.3, ow=0.002)
    cv.flat(ell(eye[0], eye[1], 0.0028), '#f0e0c0')
    for fl, x in ((False, 0.345), (True, 0.655)):
        pp = putto(x, 0.86, 0.22, flip=fl)
        bodym = polys(pp['body'])
        cv.shape(polys(pp['wing']), '#cfe0ea', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.4, ow=0.003, ambient=0.6)
        cv.shape(bodym, '#f2c8a6', bevel=0.012, gloss=0.15, shadow=0.35, outline=0.45, ow=0.003, ambient=0.62)
        cv.shape(dots(pp['hair']), '#e0b048', bevel=0.003, gloss=0.4, shadow=0, outline=0.3, ow=0.002)
        cv.flat(ell(pp['eye'][0], pp['eye'][1], 0.0028), LINE)
        sash = brush(tf(cr([(-0.15, 0.02), (0.0, 0.08), (0.15, 0.0)], 4, False), x, 0.86, 0.22, flip=fl), 0.012, 0.6)
        cv.shape(sash, '#2c8a4a', bevel=0.003, gloss=0.3, shadow=0.2, outline=0.3, ow=0.002)
    # lumeggiature: fine white highlights on the gold of the frame, a breath of wear on the vellum
    cv.img = np.clip(cv.img * (0.97 + 0.05 * noise(rng, 40, 2)[..., None]), 0, 1)
    return fin(cv)


# ====================================================================== 3. ENRICO DANDOLO - gold mosaic of San Marco
def lion_parts(cx, cy, s, flip=False):
    """Winged lion of Saint Mark walking to the LEFT, right forepaw raised on an open book, wings raised, halo.
    Local units: about 1.25 wide (book -0.66 .. tail 0.58) and 1.0 tall (wing tips -0.55 .. paws 0.42).
    Returns dict: body (list of polygons), wing (polygons), book (polygon), halo (cx, cy, r), cuts (polylines), eye."""
    def T(pts):
        return tf(pts, cx, cy, s, flip=flip)
    body = cr([(-0.30, -0.02), (-0.10, -0.06), (0.10, -0.05), (0.28, -0.07), (0.38, -0.02), (0.40, 0.10), (0.36, 0.20),
               (0.40, 0.30), (0.42, 0.42), (0.33, 0.42), (0.30, 0.30), (0.24, 0.22), (0.20, 0.30), (0.22, 0.42), (0.13, 0.42),
               (0.10, 0.26), (0.0, 0.18), (-0.14, 0.19), (-0.16, 0.30), (-0.14, 0.42), (-0.23, 0.42), (-0.25, 0.28), (-0.30, 0.20)], 3)
    mane = cr([(-0.20, -0.32), (-0.10, -0.26), (-0.12, -0.18), (-0.04, -0.12), (-0.10, -0.04), (-0.04, 0.04), (-0.12, 0.08),
               (-0.16, 0.18), (-0.24, 0.14), (-0.32, 0.20), (-0.36, 0.10), (-0.42, 0.04), (-0.52, 0.03), (-0.56, -0.06),
               (-0.51, -0.13), (-0.48, -0.24), (-0.40, -0.30), (-0.30, -0.36)], 3)
    paw = taper([(-0.30, 0.08), (-0.42, 0.10), (-0.52, 0.06), (-0.58, 0.04)], 0.10, 0.75)
    tail = taper([(0.37, 0.02), (0.48, -0.04), (0.50, -0.16), (0.46, -0.24)], 0.045, 0.7)
    tuft = cr([(0.46, -0.24), (0.42, -0.33), (0.50, -0.38), (0.55, -0.30), (0.52, -0.22)], 3)
    wing = cr([(-0.16, -0.06), (-0.12, -0.24), (-0.04, -0.42), (0.08, -0.55), (0.12, -0.46), (0.24, -0.52), (0.26, -0.40),
               (0.34, -0.42), (0.32, -0.28), (0.24, -0.16), (0.12, -0.06)], 3)
    book = [(-0.70, -0.02), (-0.48, -0.02), (-0.48, 0.42), (-0.70, 0.42)]
    cuts = [T([(-0.04, -0.12), (0.08, -0.44)]), T([(0.06, -0.10), (0.20, -0.42)]), T([(0.16, -0.08), (0.28, -0.32)]),
            T(cr([(-0.20, -0.30), (-0.12, -0.16), (-0.10, 0.0), (-0.17, 0.13)], 3, False)),
            T([(-0.59, 0.02), (-0.59, 0.40)])]
    hx, hy = T([(-0.32, -0.12)])[0]
    return dict(body=[T(body), T(mane), T(paw), T(tail), T(tuft)], wing=[T(wing)], book=T(book), halo=(hx, hy, 0.29 * s),
                cuts=cuts, eye=T([(-0.42, -0.10)])[0], muzzle=T([(-0.52, -0.04)])[0])


def mosaicize(cv, rng, zones, grout='#3a2e22', gap=0.17, warp=0.010, gold_var=0.35):
    """Turn the composition into tesserae: zones = [(mask, size, keep)] (later zones win); keep = 0 samples one colour per
    stone, keep > 0 keeps that much of the underlying drawing (fine features in faces)."""
    src = cv.img.copy()
    out = src.copy()
    wx = (noise(rng, 5, 2) - 0.5) * warp
    wy = (noise(rng, 5, 2) - 0.5) * warp
    L = lum(src)
    goldness = np.clip((src[..., 0] - src[..., 2]) * 2.2 - 0.3, 0, 1) * np.clip((L - 0.35) * 3, 0, 1)
    for m, size, keep in zones:
        gy = (YN + wy) / size
        row = np.floor(gy)
        odd = row % 2
        gx = (XN + wx) / size + 0.5 * odd
        col = np.floor(gx)
        fx, fy = gx - col, gy - row
        cxn = (col + 0.5 - 0.5 * odd) * size - wx
        cyn = (row + 0.5) * size - wy
        px = np.clip((X0 + cxn * U).astype(np.int32), 0, W - 1)
        py = np.clip((cyn * U).astype(np.int32), 0, H - 1)
        samp = src[py, px]
        h1 = np.sin(col * 12.9898 + row * 78.233) * 43758.5453
        h1 = h1 - np.floor(h1)
        h2 = np.sin(col * 39.346 + row * 11.135) * 23421.631
        h2 = h2 - np.floor(h2)
        gv = goldness[py, px]
        var = (h1 - 0.5) * (0.12 + gold_var * gv)
        tile = samp * (1 - keep) + src * keep
        tile = tile * (1 + var[..., None])
        tile = tile + (gv * np.clip(h2 - 0.82, 0, 1) * 2.2)[..., None] * np.array([0.35, 0.28, 0.12], np.float32)
        bev = ((0.5 - fx) + (0.5 - fy)) * 0.07
        tile = tile * (1 + bev[..., None])
        g = gap / 2
        jit = (h2 - 0.5) * 0.06
        dd = np.minimum(np.minimum(fx - jit, 1 - fx - jit), np.minimum(fy + jit, 1 - fy + jit))
        gm = np.clip((g - dd) * size * U / 1.2 + 0.5, 0, 1)
        res = tile * (1 - gm[..., None]) + C(grout)[None, None, :] * gm[..., None]
        mm = np.clip(m, 0, 1)[..., None]
        out = out * (1 - mm) + res * mm
    cv.img = np.clip(out, 0, 1).astype(np.float32)


def hz_dandolo():
    cv = Canvas(6103)
    rng = cv.rng
    GOLDG, CRIM, BLUE, WHITE = '#d8a838', '#a81c24', '#203c9a', '#f4f0e6'
    FLESH, LINE = '#e2ae92', '#3a1c12'
    hx, hy, s = 0.445, 0.262, 0.185

    def Lf(pts):
        return tf(pts, hx, hy, s, sy=s * 1.08)

    def P(m, col, ol=0.006, oc=LINE):
        cv.flat(m, col)
        if ol:
            cv.over(oc, edge(m, ol))
    cv.fill(GOLDG)
    # border band of red and white stones round the picture
    brd = sub(rect(XL, -0.1, XR, 1.1), rect(VX0 + 0.024, 0.024, VX1 - 0.024, 0.976))
    cv.flat(brd, '#7a1a1c')
    cv.flat(edge(rect(VX0 + 0.024, 0.024, VX1 - 0.024, 0.976), 0.008), WHITE)
    # --- gonfalon of Saint Mark on its staff (held in the doge's left hand, picture right)
    stx = 0.705
    staff = strokes([[(stx, 0.055), (stx, 0.90)]], 0.011)
    P(staff, '#8a5a2a', 0.004)
    P(strokes([[(0.585, 0.082), (0.825, 0.082)]], 0.010), '#c88a1a', 0.004)
    P(union(ell(stx, 0.045, 0.012), poly([(stx - 0.006, 0.035), (stx, 0.012), (stx + 0.006, 0.035)])), '#f0c850', 0.004)
    ban = poly([(0.592, 0.088), (0.818, 0.088), (0.818, 0.31), (0.795, 0.41), (0.77, 0.31), (0.745, 0.41), (0.72, 0.31), (0.69, 0.41),
                (0.665, 0.31), (0.64, 0.41), (0.615, 0.31), (0.592, 0.40)])
    P(ban, CRIM, 0.006)
    streamers = [[(x, 0.40), (x - 0.006, 0.44), (x + 0.004, 0.47)] for x in (0.592, 0.64, 0.69, 0.745, 0.795)]
    cv.over('#e8c040', strokes(streamers, 0.006))
    lp = lion_parts(0.71, 0.205, 0.165)
    halo = lp['halo']
    cv.flat(ell(halo[0], halo[1], halo[2]), '#f2d060')
    cv.over(LINE, edge(ell(halo[0], halo[1], halo[2]), 0.004))
    lion = union(polys(lp['body']), polys(lp['wing']))
    P(lion, '#f2c440', 0.0055, '#5a1a10')
    P(poly(lp['book']), WHITE, 0.005)
    cv.over('#5a1a10', strokes(lp['cuts'], 0.004))
    cv.flat(ell(lp['eye'][0], lp['eye'][1], 0.004), LINE)
    # --- lagoon and the galley's prow
    lag = band(0.875, 1.2)
    cv.flat(lag, vgrad('#2a7a8a', '#14425a', 0.875, 1.0))
    waves = []
    for j, y in enumerate(np.arange(0.895, 1.0, 0.024)):
        waves.append([(x, y + 0.008 * ((k + j) % 2)) for k, x in enumerate(np.arange(XL, XR, 0.03))])
    cv.over('#e6f0ee', strokes(waves, 0.0045) * lag)
    oars = [[(0.60 + k * 0.045, 0.905), (0.57 + k * 0.045, 0.985)] for k in range(5)]
    cv.over('#e8c080', strokes(oars, 0.0065))
    hull = poly(cr([(0.55, 0.875), (0.66, 0.888), (0.76, 0.885), (0.815, 0.865), (0.838, 0.83), (0.842, 0.79), (0.855, 0.775),
                    (0.862, 0.80), (0.856, 0.85), (0.835, 0.895), (0.79, 0.93), (0.68, 0.945), (0.57, 0.94), (0.54, 0.91)], 3))
    P(hull, '#8a4220', 0.007)
    cv.flat(strokes([cr([(0.55, 0.893), (0.70, 0.905), (0.80, 0.89), (0.845, 0.84)], 3, False)], 0.010), CRIM)
    cv.flat(strokes([cr([(0.56, 0.918), (0.70, 0.928), (0.80, 0.91)], 3, False)], 0.007), '#2a1410')
    cv.flat(ell(0.857, 0.772, 0.010), '#f2c440')
    # --- the doge: crimson-gold brocade mantle with an ermine collar and gold buttons
    mantle = poly(cr([(0.385, 0.38), (0.31, 0.41), (0.252, 0.47), (0.228, 0.58), (0.218, 0.72), (0.212, 0.90), (0.69, 0.90),
                      (0.685, 0.72), (0.672, 0.58), (0.65, 0.47), (0.59, 0.41), (0.505, 0.38)], 4))
    P(mantle, CRIM, 0.007)
    br = diaper_pts(0.19, 0.48, 0.70, 0.90, 0.052)
    cv.flat(ring_dots([(x, y, 0.014) for x, y in br], 0.0055) * grow(mantle, -0.01), '#e8b838')
    cv.flat(dots([(x, y, 0.005) for x, y in br]) * grow(mantle, -0.01), '#e8b838')
    folds = [cr([(0.27, 0.55), (0.25, 0.72), (0.245, 0.90)], 4, False), cr([(0.63, 0.55), (0.645, 0.72), (0.65, 0.90)], 4, False)]
    cv.over('#5a0a10', strokes(folds, 0.007))
    buttons = [(0.445, y, 0.010) for y in np.arange(0.50, 0.89, 0.042)]
    cv.flat(strokes([[(0.445, 0.47), (0.445, 0.90)]], 0.006), '#5a0a10')
    P(dots(buttons), '#f2c440', 0.004)
    # right hand (picture left) holds the scroll of the ducal oath; left hand grips the staff
    scroll = rrect(0.285, 0.555, 0.33, 0.73, 0.012)
    P(scroll, WHITE, 0.006)
    cv.over('#9a8a6a', strokes([[(0.29, 0.585), (0.325, 0.585)], [(0.29, 0.70), (0.325, 0.70)]], 0.005))
    hand_l = poly(cr([(0.30, 0.615), (0.345, 0.605), (0.36, 0.63), (0.355, 0.67), (0.31, 0.675), (0.30, 0.65)], 4))
    P(hand_l, FLESH, 0.006)
    cv.over(LINE, strokes([[(0.31, 0.632), (0.35, 0.628)], [(0.31, 0.652), (0.35, 0.648)]], 0.004))
    hand_r = poly(cr([(0.67, 0.555), (0.725, 0.55), (0.735, 0.575), (0.73, 0.61), (0.69, 0.615), (0.665, 0.59)], 4))
    sleeve_r = poly(cr([(0.60, 0.50), (0.66, 0.55), (0.69, 0.60), (0.64, 0.64), (0.58, 0.60)], 4))
    P(sleeve_r, CRIM, 0.006)
    P(hand_r, FLESH, 0.006)
    cv.over(LINE, strokes([[(0.68, 0.57), (0.728, 0.567)], [(0.68, 0.59), (0.728, 0.588)]], 0.004))
    # ermine collar (broad white cape with black tails)
    erm = poly(cr([(0.36, 0.37), (0.28, 0.40), (0.242, 0.45), (0.255, 0.50), (0.32, 0.525), (0.445, 0.535), (0.57, 0.525),
                   (0.65, 0.50), (0.665, 0.45), (0.62, 0.40), (0.53, 0.37)], 4))
    P(erm, WHITE, 0.007)
    tails = []
    for (x, y) in diaper_pts(0.25, 0.41, 0.66, 0.52, 0.045, 0.9):
        tails.append([(x, y - 0.010), (x - 0.006, y + 0.008), (x + 0.006, y + 0.008)])
    cv.flat(polys(tails) * grow(erm, -0.008), '#1a1410')
    # --- head: old, long white beard, eyes closed, soft conical cap of gold brocade over a white coif
    face = poly(Lf(front_pts(wf=0.33, wc=0.37, wj=0.29, chin=0.13)))
    P(face, FLESH, 0.006)
    cv.over('#a87a5a', np.clip(1 - sdist(face) / U / 0.014, 0, 1) * (face > 0.5) * 0.55)
    beard = poly(Lf(cr([(-0.37, 0.02), (-0.36, 0.25), (-0.30, 0.55), (-0.20, 0.85), (-0.06, 1.12), (0.04, 1.16), (0.16, 0.95),
                        (0.30, 0.62), (0.37, 0.30), (0.37, 0.02), (0.30, 0.22), (0.17, 0.27), (0.10, 0.35), (0.0, 0.37),
                        (-0.10, 0.35), (-0.17, 0.27), (-0.30, 0.22)], 4)))
    P(beard, WHITE, 0.006)
    bl = [Lf(cr([(u, 0.30 + abs(u) * 0.3), (u * 0.9, 0.60), (u * 0.6 + 0.02, 0.90), (u * 0.3 + 0.0, 1.08)], 4, False))
          for u in (-0.30, -0.20, -0.10, 0.0, 0.10, 0.20, 0.30)]
    cv.over('#a8b4c4', strokes(bl, 0.0038) * beard)
    must = union(brush(Lf(cr([(0.0, 0.25), (-0.12, 0.25), (-0.24, 0.32), (-0.30, 0.42)], 4, False)), 0.022, 0.4),
                 brush(Lf(cr([(0.0, 0.25), (0.12, 0.25), (0.24, 0.32), (0.30, 0.42)], 4, False)), 0.022, 0.4))
    P(must, '#e8e6e0', 0.004)
    cv.over('#6a3a2a', strokes([Lf([(-0.07, 0.355), (0.07, 0.355)])], 0.005))
    for sx in (-1, 1):
        ex, ey = Lf([(sx * 0.15, -0.05)])[0]
        cv.over('#b0846a', blur(ell(ex, ey - 0.003, 0.022, 0.010), 0.004) * 0.7)
        cv.over(LINE, strokes([arcpts(ex, ey - 0.006, 0.019, 0.008, 20, 160, 10)], 0.005))            # closed lid
        cv.over(LINE, strokes([arcpts(ex, ey - 0.012, 0.018, 0.010, 200, 340, 10)], 0.0035) * 0.7)   # lid fold
        cv.over('#d8d6d0', brush([(ex - sx * 0.022, ey - 0.020), (ex, ey - 0.030), (ex + sx * 0.024, ey - 0.024)], 0.008, 0.4))
    cv.over(LINE, strokes([Lf(cr([(-0.06, -0.12), (-0.05, 0.05), (-0.07, 0.16), (-0.03, 0.20), (0.03, 0.20), (0.07, 0.16)], 3, False))],
                          0.0045))
    cv.over(LINE, strokes([Lf([(-0.20, -0.30), (0.20, -0.30)]), Lf([(-0.16, -0.24), (0.16, -0.24)])], 0.0035) * 0.6)
    cv.over('#c87060', blur(dots([tuple(Lf([(-0.2, 0.12)])[0]) + (0.016,), tuple(Lf([(0.2, 0.12)])[0]) + (0.016,)]), 0.006) * 0.4)
    coif = poly(Lf(cr([(-0.40, -0.18), (-0.42, -0.36), (0.0, -0.46), (0.42, -0.36), (0.40, -0.18), (0.30, -0.31), (0.0, -0.36),
                       (-0.30, -0.31)], 4)))
    P(coif, WHITE, 0.006)
    cap = poly(Lf(cr([(-0.42, -0.34), (-0.46, -0.55), (-0.38, -0.82), (-0.18, -1.04), (0.04, -1.10), (0.22, -0.98),
                      (0.38, -0.78), (0.46, -0.55), (0.42, -0.34), (0.0, -0.40)], 4)))
    P(cap, '#f0b828', 0.007, '#4a1a0c')
    cpat = diaper_pts(hx - 0.09, hy - 0.205, hx + 0.09, hy - 0.08, 0.034)
    cv.flat(dots([(x, y, 0.0065) for x, y in cpat]) * grow(cap, -0.012), CRIM)
    cv.flat(dots([(x + 0.017, y + 0.014, 0.004) for x, y in cpat]) * grow(cap, -0.012), BLUE)
    cband = poly(Lf([(-0.43, -0.33), (-0.45, -0.46), (0.0, -0.52), (0.45, -0.46), (0.43, -0.33), (0.0, -0.40)]))
    P(cband, CRIM, 0.006, '#4a1a0c')
    cv.flat(dots([tuple(Lf([(u, -0.43 - 0.05 * (1 - abs(u) / 0.4))])[0]) + (0.0065,) for u in np.linspace(-0.34, 0.34, 7)]), WHITE)
    # --- tesserae: big stones in the gold ground, smaller in the figure, smallest in the face and hands
    figure = np.clip(union(mantle, erm, beard, face, cap, coif, hand_l, hand_r, scroll, sleeve_r), 0, 1)
    fine = np.clip(union(face, must, hand_l, hand_r), 0, 1)
    mid = np.clip(union(figure, ban, grow(lion, 0.01), staff), 0, 1)
    mosaicize(cv, rng, [(np.ones_like(fine), 0.0125, 0.0), (grow(mid, 0.006), 0.0092, 0.15), (grow(fine, 0.002), 0.0062, 0.45)])
    return fin(cv)


# ====================================================================== 4. ATTILA - Hunnic garnet-and-gold frame, figure drawn as on late Roman silver
def oval_pts(x, y, rx, ry, ang, n=18):
    ca, sa = math.cos(ang), math.sin(ang)
    return [(x + rx * math.cos(t) * ca - ry * math.sin(t) * sa, y + rx * math.cos(t) * sa + ry * math.sin(t) * ca)
            for t in np.linspace(0, 2 * math.pi, n + 1)[:-1]]


def bow_parts(gx, gy, up, down, depth, ear, w=0.016, vertical=True):
    """Hunnic composite bow, strung, archer on the LEFT (vertical) or BELOW (vertical=False, arrow pointing up).
    gx, gy = grip; up / down = limb lengths (upper longer); depth = how far the grip stands out from the string;
    ear = length of the stiff bone ears.  Returns (limb polygons, ear polygons, string polyline, grip polygon)."""
    def V(pts):
        if vertical:
            return pts
        return [(gx + (y - gy), gy - (x - gx)) for (x, y) in pts]      # rotate 90 deg: up -> left, right -> up
    bt = (gx - depth, gy - up)                     # upper string bridge
    bb = (gx - depth * 0.9, gy + down)             # lower string bridge
    limb_u = cr([(gx, gy), (gx - depth * 0.15, gy - up * 0.45), (gx - depth * 0.55, gy - up * 0.82), bt], 5, False)
    limb_d = cr([(gx, gy), (gx - depth * 0.15, gy + down * 0.45), (gx - depth * 0.5, gy + down * 0.82), bb], 5, False)
    tip_u = (bt[0] + ear * 0.42, bt[1] - ear * 0.9)
    tip_d = (bb[0] + ear * 0.42, bb[1] + ear * 0.9)
    limbs = [taper(V(limb_u), w, 0.62), taper(V(limb_d), w, 0.62)]
    ears = [taper(V([bt, ((bt[0] + tip_u[0]) / 2, (bt[1] + tip_u[1]) / 2), tip_u]), w * 0.78, 0.55),
            taper(V([bb, ((bb[0] + tip_d[0]) / 2, (bb[1] + tip_d[1]) / 2), tip_d]), w * 0.78, 0.55)]
    string = V([tip_u, bt, bb, tip_d])
    grip = V([(gx - w * 0.75, gy - up * 0.10), (gx + w * 0.55, gy - up * 0.10), (gx + w * 0.55, gy + down * 0.10),
              (gx - w * 0.75, gy + down * 0.10)])
    return limbs, ears, string, grip


def hz_attila():
    cv = Canvas(6104)
    rng = cv.rng
    GOLD, GARNET, GLASS = '#d8a032', '#9a0c1c', '#2f8a5a'
    WOOL, SKIN, LINE = '#4a3426', '#86583a', '#1a120c'
    cv.fill('#2a1c14')
    acx, acy = 0.5, 0.40
    outer = union(rect(0.125, acy, 0.875, 0.985), ell(acx, acy, 0.375) * (YN <= acy + 0.01))
    inner = union(rect(0.182, acy, 0.818, 0.928), ell(acx, acy, 0.318) * (YN <= acy + 0.01))
    # --- spandrels: gold sheet set with small garnet cells
    spand = sub(rect(XL, -0.1, XR, 1.1), outer)
    cv.shape(spand, agrad('#e8b84a', '#9a6a18', 55), bevel=0.004, gloss=0.4, shadow=0, outline=0, ambient=0.6)
    cells = []
    for j in range(0, 14):
        for i in range(-2, 22):
            x, y = 0.08 + i * 0.042 + (j % 2) * 0.021, -0.01 + j * 0.03
            cells.append([(x, y - 0.012), (x + 0.017, y + 0.012), (x - 0.017, y + 0.012)] if (i + j) % 2 else
                         [(x - 0.017, y - 0.012), (x + 0.017, y - 0.012), (x, y + 0.012)])
    cm = polys(cells) * grow(spand, -0.006)
    cv.shape(cm, '#8a0a18', bevel=0.003, depth=-0.6, gloss=0.5, shadow=0, outline=0.3, ow=0.002, ambient=0.55)
    cv.add('#ff8a8a', shift(cm, -0.002, -0.002) * cm * 0.12)
    # --- silver plate: lathe-turned rings, an engraved double rule and a ring of engraved leaves
    cv.flat(inner, rgrad(0.42, 0.32, 0.65, '#d4d6d8', '#8a8e92'))
    rr = np.sqrt((XN - 0.5) ** 2 + (YN - 0.46) ** 2)
    cv.mul((0.5 + 0.5 * np.cos(rr * 2 * math.pi / 0.006)) * inner * 0.07)
    cv.add('#ffffff', np.clip(noise(rng, 3, 2) - 0.45, 0, 1) * inner * 0.25)
    rule = edge(grow(inner, -0.014), 0.002)
    cv.over('#3a3c40', union(rule, edge(grow(inner, -0.022), 0.0015)) * 0.75)
    lv = []
    for (x, y, a) in path_points([(0.20, 0.92)] + arcpts(acx, acy, 0.30, 0.30, 180, 360, 40)[0:1] +
                                 arcpts(acx, acy, 0.30, 0.30, 180, 360, 40) + [(0.80, 0.92)], 0.026):
        lv.append(leaf_pts(x, y, 0.016, 0.006, a - 0.5))
    pass_m = polys(lv) * inner
    cv.over('#4a4c50', edge(pass_m, 0.0016) * 0.7)
    # --- figure (drawn flat in colour with an engraver's line and hatching)
    hx, hy, s = 0.5, 0.298, 0.238

    def Lf(pts):
        return tf(pts, hx, hy, s)
    figs = []

    def P(m, col, ol=0.0028):
        cv.flat(m, col)
        if ol:
            cv.over(LINE, edge(m, ol))
        figs.append(m)

    def hatch(m, ang=40.0, period=0.007, a=0.45, side=(1, 0.4), w=0.03):
        sh = blur(edge_side(m, w, side[0], side[1]), 0.006) * (m > 0.5)
        cv.over(LINE, lines_mask(ang, period, period * 0.32) * sh * a)
    caftan = poly(cr([(0.445, 0.43), (0.34, 0.46), (0.255, 0.50), (0.222, 0.58), (0.212, 0.74), (0.21, 0.93), (0.79, 0.93),
                      (0.79, 0.74), (0.78, 0.58), (0.748, 0.50), (0.66, 0.46), (0.555, 0.43)], 4)) * inner
    weave = 1 + (noise(rng, 60, 2)[..., None] - 0.5) * 0.16
    wool = np.clip(vgrad('#8a6c4e', '#402c1d', 0.44, 0.95) * weave, 0, 1)
    cv.shape(caftan, wool, bevel=0.060, depth=1.1, gloss=0.05, shadow=0.35, outline=0.5, ow=0.003)
    flap = poly(cr([(0.440, 0.42), (0.34, 0.46), (0.24, 0.53), (0.21, 0.75), (0.20, 0.96), (0.605, 0.96), (0.592, 0.80), (0.560, 0.655), (0.505, 0.525)], 4)) * caftan
    cv.shape(flap, np.clip(wool * 1.06, 0, 1), bevel=0.050, depth=1.1, gloss=0.05, shadow=0.45, outline=0.30, ow=0.003)                    # the front laid over from his right
    KP.folds(cv, caftan, [cr(q, 5, False) for q in ([(0.435, 0.868), (0.415, 0.75), (0.365, 0.60)], [(0.478, 0.868), (0.468, 0.77), (0.430, 0.63)], [(0.535, 0.868), (0.528, 0.79), (0.500, 0.69)],
                                                    [(0.625, 0.868), (0.640, 0.75), (0.668, 0.61)], [(0.668, 0.868), (0.686, 0.77), (0.705, 0.66)], [(0.385, 0.868), (0.360, 0.79), (0.335, 0.69)])], 0.017, 0.42)
    KP.folds(cv, caftan, [[(x, 0.905), (x + 0.004 * (1 if x > 0.5 else -1), 0.945)] for x in np.arange(0.24, 0.78, 0.036)], 0.012, 0.40)
    belt = rect(0.19, 0.872, 0.81, 0.902) * caftan
    cv.shape(belt, '#4a2c1a', bevel=0.007, gloss=0.30, shadow=0.45, outline=0.5, ow=0.003)
    cv.mul(strokes([[(0.19, 0.8765), (0.81, 0.8765)], [(0.19, 0.8975), (0.81, 0.8975)]], 0.0014) * belt, 0.35)

    def sable(path, widths, seed, n, more=0.0):
        """fur: a dark roll and short hairs that stand away from it"""
        m = KP.tube(path, widths) * inner
        cv.shape(m, '#3c2a1d', bevel=0.014, depth=1.0, gloss=0.08, shadow=0.40, outline=0.30, ow=0.003)
        r = np.random.default_rng(seed)
        pp = np.array(path, float)
        sg = np.hypot(*np.diff(pp, axis=0).T)
        t = np.sort(r.random(n)) * sg.sum()
        cum = np.concatenate([[0], np.cumsum(sg)])
        xx, yy, ww = (np.interp(t, cum, c) for c in (pp[:, 0], pp[:, 1], np.array(widths, float)))
        i = np.clip(np.searchsorted(cum, t) - 1, 0, len(sg) - 1)
        tx, ty = np.diff(pp, axis=0)[i].T / sg[i]
        side = r.uniform(-1, 1, n)
        px, py = xx - ty * side * ww * 0.50, yy + tx * side * ww * 0.50
        an = np.arctan2(ty, tx) + side * 0.95 + r.normal(0, 0.22, n)
        lit = np.clip(0.55 + more - 0.45 * (side * (-ty - tx)) + r.normal(0, 0.20, n), 0, 1)[:, None]
        ok = inner[np.clip((py * U).astype(int), 0, H - 1), np.clip((X0 + px * U).astype(int), 0, W - 1)] > 0.95
        col = C('#1a110b') + (C('#a07c58') - C('#1a110b')) * lit ** 1.7
        KS.dabs(cv, px[ok], py[ok], 0.0062, 0.0011, an[ok], col[ok], 0.80)

    for up, seg, cuff, bends in (
            ([(0.292, 0.520), (0.250, 0.640), (0.254, 0.755)], [(0.254, 0.755), (0.276, 0.800), (0.306, 0.842)], [(0.262, 0.864), (0.300, 0.840), (0.338, 0.806)],
             ([(0.200, 0.700), (0.250, 0.722), (0.305, 0.708)], [(0.205, 0.738), (0.250, 0.764), (0.306, 0.752)], [(0.226, 0.800), (0.272, 0.808), (0.316, 0.788)], [(0.226, 0.585), (0.272, 0.612), (0.325, 0.602)], [(0.216, 0.640), (0.262, 0.668), (0.312, 0.655)])),
            ([(0.708, 0.520), (0.748, 0.640), (0.738, 0.752)], [(0.738, 0.752), (0.756, 0.732), (0.774, 0.704)], [(0.736, 0.690), (0.770, 0.708), (0.806, 0.736)],
             ([(0.800, 0.690), (0.750, 0.715), (0.696, 0.700)], [(0.790, 0.750), (0.742, 0.770), (0.694, 0.742)], [(0.775, 0.585), (0.728, 0.612), (0.676, 0.602)], [(0.784, 0.640), (0.738, 0.664), (0.688, 0.652)]))):
        sl = union(KP.tube(up, [0.118, 0.126, 0.108]), KP.tube(seg, [0.104, 0.086, 0.062])) * inner
        cv.shape(sl, np.clip(vgrad('#96775a', '#6a4d36', 0.50, 0.88) * weave, 0, 1), bevel=0.044, depth=1.15, gloss=0.05, shadow=0.55, sh_blur=0.012, outline=0.55, ow=0.003)
        KP.folds(cv, sl, [cr(list(q), 5, False) for q in bends], 0.012, 0.36)
        sable(cuff, [0.036, 0.044, 0.036], int(1000 * up[0][0]), 900, 0.12)
    buckle = ring_dots([(0.50, 0.887, 0.016)], 0.005)
    cv.shape(union(buckle, strokes([[(0.50, 0.873), (0.50, 0.90)]], 0.004)), '#8a8a86', bevel=0.003, gloss=0.5, shadow=0.3,
             outline=0.4, ow=0.002)
    hand_l = poly(cr([(0.315, 0.86), (0.36, 0.85), (0.39, 0.865), (0.385, 0.895), (0.34, 0.905), (0.31, 0.89)], 4))
    cv.shape(hand_l, SKIN, bevel=0.012, gloss=0.12, shadow=0.35, outline=0.5, ow=0.0025)
    figs.append(hand_l)
    cv.over(LINE, strokes([[(0.33, 0.872), (0.375, 0.866)], [(0.33, 0.886), (0.377, 0.881)]], 0.0016))
    # the bow, held in his left hand (picture right): bone ears, gold-sheathed grip, upper limb longer
    limbs, ears, string, grip = bow_parts(0.79, 0.66, 0.33, 0.25, 0.078, 0.07, 0.019)
    cv.over('#e8e2d0', strokes([string], 0.0022))
    P(polys(limbs), '#6a3a1e', 0.0024)
    cv.over('#a86a3a', strokes([cr([(0.786, 0.62), (0.776, 0.49), (0.745, 0.38)], 4, False)], 0.003) * 0.7)
    P(polys(ears), '#ece2c8', 0.0024)
    cv.over('#8a7a5a', strokes([[ (e[0][0], e[0][1]), (e[len(e) // 2 - 1][0], e[len(e) // 2 - 1][1])] for e in ears], 0.0014) * 0.6)
    cv.shape(poly(grip), agrad('#f6d26a', '#a8761a', 60), bevel=0.004, gloss=0.6, shadow=0.2, outline=0.4, ow=0.002)
    hand_r = poly(cr([(0.765, 0.645), (0.805, 0.64), (0.82, 0.66), (0.815, 0.69), (0.775, 0.695), (0.76, 0.675)], 4))
    cv.shape(hand_r, SKIN, bevel=0.012, gloss=0.12, shadow=0.35, outline=0.5, ow=0.0025)
    figs.append(hand_r)
    cv.over(LINE, strokes([[(0.772, 0.658), (0.81, 0.655)], [(0.772, 0.674), (0.812, 0.672)]], 0.0016))
    # --- head: large, broad face, small deep-set eyes, flat nose, thin greying beard; dark hair parted in the middle
    neck = union(rect(0.45, 0.36, 0.55, 0.45), poly([(0.450, 0.445), (0.550, 0.445), (0.508, 0.520)]))
    cv.shape(neck, darken(SKIN, 0.10), bevel=0.040, gloss=0.08, shadow=0.15, outline=0.45, ow=0.0025)
    cv.mul(blur(ell(0.5, 0.392, 0.075, 0.030), 0.014) * neck, 0.50)
    sable([(0.553, 0.414), (0.556, 0.442), (0.541, 0.485), (0.516, 0.528)], [0.026, 0.038, 0.040, 0.036], 51, 700)
    sable([(0.449, 0.414), (0.449, 0.444), (0.472, 0.490), (0.512, 0.546), (0.553, 0.650), (0.583, 0.780), (0.594, 0.868)], [0.026, 0.038, 0.042, 0.042, 0.038, 0.034, 0.032], 52, 2100)
    hair = poly(Lf(cr([(-0.45, 0.20), (-0.47, -0.10), (-0.42, -0.42), (-0.24, -0.58), (0.0, -0.62), (0.24, -0.58), (0.42, -0.42),
                       (0.47, -0.10), (0.45, 0.20), (0.36, 0.22), (0.37, -0.20), (0.22, -0.38), (0.0, -0.42), (-0.22, -0.38),
                       (-0.37, -0.20), (-0.36, 0.22)], 5)))
    cv.shape(hair, '#2c1e15', bevel=0.022, gloss=0.30, shadow=0.20, outline=0.5, ow=0.003)
    figs.append(hair)
    hl = []
    for k in range(-7, 8):
        if k == 0:
            continue
        u = k * 0.058
        hl.append(Lf(cr([(u * 0.12, -0.60), (u * 0.75, -0.50), (u, -0.30), (u * 1.06, 0.0), (u * 1.05 + 0.002, 0.18)], 4, False)))
    cv.over('#8a8a8a', strokes(hl, 0.0018) * hair * 0.55)
    for sx in (-1, 1):
        ear_ = ell(*Lf([(sx * 0.415, 0.03)])[0], 0.016, 0.03)
        P(ear_, SKIN, 0.0022)
        cv.over(LINE, strokes([arcpts(*Lf([(sx * 0.42, 0.03)])[0], 0.008, 0.018, 90 - 80 * sx, 90 + 80 * sx, 8)], 0.0014))
    face = poly(Lf(front_pts(wf=0.37, wc=0.43, wj=0.37, chin=0.17)))
    cv.shape(face, SKIN, bevel=0.055, depth=0.95, gloss=0.10, shadow=0.15, outline=0.5, ow=0.003)
    figs.append(face)
    for sx in (-1, 1):                                                          # broad cheekbones
        qx, qy = Lf([(sx * 0.235, 0.09)])[0]
        cv.over('#b8805a', blur(ell(qx, qy, 0.022, 0.012), 0.010) * face * (0.55 if sx < 0 else 0.25))
    cv.over('#5a3420', blur(edge_side(face, 0.04, 0, 1), 0.01) * face * 0.25)
    # deep-set eyes under a heavy brow
    for sx in (-1, 1):
        ex, ey = Lf([(sx * 0.16, -0.04)])[0]
        cv.over('#3a2010', blur(ell(ex, ey - 0.004, 0.026, 0.013), 0.006) * 0.55)
    eyes_front(cv, Lf, s, [(-0.16, -0.035), (0.16, -0.035)], 0.15, 0.042, white='#e2d8c4', iris='#24160c', lid=LINE, lw=0.0026,
               tilt=0.003, iris_r=0.33, lower=0.7)
    for sx in (-1, 1):
        bp = Lf([(sx * 0.06, -0.14), (sx * 0.16, -0.17), (sx * 0.28, -0.135)])
        cv.over('#1a120c', brush(cr(bp, 4, False), 0.0075, 0.4))
    # broad flat nose
    cv.over(LINE, strokes([Lf(cr([(-0.05, -0.08), (-0.06, 0.06), (-0.11, 0.15), (-0.08, 0.20), (-0.03, 0.195)], 4, False)),
                           Lf(cr([(0.11, 0.15), (0.08, 0.20), (0.03, 0.195)], 3, False))], 0.0024))
    cv.over('#4a2a18', blur(dots([tuple(Lf([(-0.045, 0.19)])[0]) + (0.006,), tuple(Lf([(0.045, 0.19)])[0]) + (0.006,)]), 0.002) * 0.8)
    cv.over('#b07a52', strokes([Lf([(0.02, -0.04), (0.03, 0.12)])], 0.004) * 0.4)
    # mouth, thin moustache and a sparse beard with grey in it
    cv.over('#4a2014', strokes([Lf(cr([(-0.11, 0.315), (0.0, 0.325), (0.11, 0.315)], 3, False))], 0.0028))
    cv.over('#6a3a28', blur(poly(Lf([(-0.08, 0.33), (0.08, 0.33), (0.0, 0.37)])), 0.004) * 0.5)
    must = [Lf(cr([(-0.01, 0.255), (-0.10, 0.26), (-0.17, 0.30), (-0.20, 0.38)], 3, False)),
            Lf(cr([(0.01, 0.255), (0.10, 0.26), (0.17, 0.30), (0.20, 0.38)], 3, False))]
    cv.over('#1a120c', strokes(must, 0.0038))
    bstr = []
    greys = []
    for k in range(27):
        u = -0.32 + k * 0.0246
        v0 = 0.335 + 0.10 * (1 - abs(u) / 0.34)
        st = Lf([(u, v0), (u * 0.95, v0 + 0.05 + 0.06 * (1 - abs(u) / 0.32))])
        (greys if k % 5 == 2 else bstr).append(st)
    cv.over('#1a120c', strokes(bstr, 0.0022) * 0.85)
    cv.over('#a8a6a0', strokes(greys, 0.0018) * 0.8)
    # --- the gold frame with rows of flat garnet cabochons and small green stones, beaded edges
    band_m = sub(outer, inner)
    cv.mul(blur(shift(band_m, 0.006, 0.009), 0.008) * inner, 0.5)
    cv.shape(band_m, agrad('#f2c860', '#a8741c', 55), bevel=0.008, gloss=0.55, shadow=0, outline=0.5, ow=0.004, ambient=0.55)
    mid = [(0.1535, 0.957)] + [(0.1535, acy)] + arcpts(acx, acy, 0.3465, 0.3465, 180, 360, 60) + [(0.8465, acy), (0.8465, 0.957),
                                                                                                (0.1535, 0.957)]
    gem_r, gem_g = [], []
    for i, (x, y, a) in enumerate(path_points(mid, 0.031)):
        if i % 2 == 0:
            gem_r.append(oval_pts(x, y, 0.0175, 0.0115, a))
        else:
            gem_g.append((x, y, 0.0072))
    collets = polys([oval_pts(x, y, 0.021, 0.015, a) for (x, y, a) in path_points(mid, 0.031)[::2]])
    cv.shape(collets, '#f6d470', bevel=0.003, gloss=0.6, shadow=0.3, outline=0.4, ow=0.002, ambient=0.6)
    cv.shape(polys(gem_r), rgrad(0.5, 0.5, 0.9, '#c8283a', GARNET), bevel=0.008, gloss=0.85, shadow=0, outline=0.5, ow=0.002,
             ambient=0.45)
    cv.shape(dots(gem_g), GLASS, bevel=0.005, gloss=0.8, shadow=0.2, outline=0.4, ow=0.002, ambient=0.5)
    bo = path_points([(0.133, 0.977), (0.133, acy)] + arcpts(acx, acy, 0.367, 0.367, 180, 360, 60) + [(0.867, acy), (0.867, 0.977),
                     (0.133, 0.977)], 0.0105)
    bi = path_points([(0.174, 0.936), (0.174, acy)] + arcpts(acx, acy, 0.326, 0.326, 180, 360, 60) + [(0.826, acy), (0.826, 0.936),
                     (0.174, 0.936)], 0.0105)
    cv.shape(dots([(x, y, 0.0042) for x, y, a in bo + bi]), '#f8dc80', bevel=0.003, gloss=0.7, shadow=0.25, outline=0.4, ow=0.0015,
             ambient=0.55)
    return fin(cv)


# ====================================================================== 5. LAUTARO - Mapuche weaving and silverwork
def step_lozenge(x, y, r, n=3):
    """Stepped lozenge (diamond with stair-stepped edges) of half-diagonal r, n steps per edge."""
    st = r / n
    out = []
    for k in range(n + 1):
        out.append((x + k * st, y - r + k * st))
        if k < n:
            out.append((x + (k + 1) * st, y - r + k * st))
    for k in range(n + 1):
        out.append((x + r - k * st, y + k * st))
        if k < n:
            out.append((x + r - k * st, y + (k + 1) * st))
    for k in range(n + 1):
        out.append((x - k * st, y + r - k * st))
        if k < n:
            out.append((x - (k + 1) * st, y + r - k * st))
    for k in range(n + 1):
        out.append((x - r + k * st, y - k * st))
        if k < n:
            out.append((x - r + k * st, y - (k + 1) * st))
    return out


def plus_pts(x, y, r, w):
    return [(x - w, y - r), (x + w, y - r), (x + w, y - w), (x + r, y - w), (x + r, y + w), (x + w, y + w), (x + w, y + r),
            (x - w, y + r), (x - w, y + w), (x - r, y + w), (x - r, y - w), (x - w, y - w)]


def kultrun_lines(cx, cy, r, fork=0.18):
    """Cross of the kultrun with forked (stepped) tips: polylines."""
    L = []
    for a in (0, 90, 180, 270):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        L.append([(cx, cy), (cx + ca * r, cy + sa * r)])
        bx, by = cx + ca * r * (1 - fork), cy + sa * r * (1 - fork)
        for side in (-1, 1):
            px, py = -sa * side, ca * side
            L.append([(bx, by), (bx + px * r * fork * 0.7, by + py * r * fork * 0.7),
                      (bx + px * r * fork * 0.7 + ca * r * fork, by + py * r * fork * 0.7 + sa * r * fork)])
    return L


def hz_lautaro():
    cv = Canvas(6105)
    rng = cv.rng
    INDIGO, RED, BLACK, WOOL = '#1d2658', '#b0262a', '#18161c', '#efe6d2'
    SKIN, LINE, SILVER = '#a66c46', '#160e0a', '#c8ccd2'
    cv.fill(INDIGO)
    fx0, fy0, fx1, fy1 = 0.158, 0.05, 0.842, 0.895
    # --- kultrun sign behind the head, faint
    kc = (0.5, 0.25, 0.205)
    km = union(ring(kc[0], kc[1], kc[2], kc[2], 0.012), strokes(kultrun_lines(kc[0], kc[1], kc[2] * 0.98, 0.2), 0.011),
               dots([(kc[0] + 0.1 * math.cos(math.radians(a)), kc[1] + 0.1 * math.sin(math.radians(a)), 0.014) for a in (45, 135, 225, 315)]))
    cv.flat(km, '#33408a')
    # --- volcano (lower left) and araucarias (lower right)
    vol = poly([(0.10, 0.90), (0.17, 0.79), (0.215, 0.715), (0.235, 0.705), (0.255, 0.712), (0.30, 0.78), (0.38, 0.90)])
    cv.flat(vol, '#3c3a78')
    snow = vol * poly([(0.10, 0.70), (0.40, 0.70), (0.40, 0.75), (0.29, 0.762), (0.27, 0.745), (0.25, 0.765), (0.23, 0.745),
                       (0.21, 0.768), (0.19, 0.75), (0.10, 0.76)])
    cv.flat(snow, WOOL)
    cv.flat(strokes([cr([(0.235, 0.70), (0.24, 0.67), (0.225, 0.64), (0.235, 0.61)], 4, False)], 0.007), '#8a90b8')
    for (tx, ty, ts) in ((0.808, 0.90, 0.17), (0.742, 0.90, 0.12)):
        trunk = rect(tx - 0.004, ty - ts * 0.85, tx + 0.004, ty)
        br = []
        for k, (yy, ww) in enumerate(((0.95, 0.045), (0.85, 0.06), (0.75, 0.07))):
            y = ty - ts * yy
            for sd in (-1, 1):
                br.append([(tx, y + 0.008), (tx + sd * ww * ts / 0.17 * 0.6, y + 0.004), (tx + sd * ww * ts / 0.17, y - 0.012)])
        cv.flat(union(trunk, strokes(br, 0.008)), '#2e7a52')
    cv.flat(band(0.885, 0.90), '#141a3a')
    # --- horse's head behind him (upper left), facing left
    hshift = (-0.008, -0.03)
    horse = poly(cr([(0.30, 0.55), (0.315, 0.44), (0.30, 0.37), (0.275, 0.31), (0.262, 0.275), (0.268, 0.245), (0.252, 0.262),
                     (0.24, 0.27), (0.225, 0.26), (0.226, 0.29), (0.205, 0.32), (0.18, 0.37), (0.165, 0.405), (0.172, 0.425),
                     (0.195, 0.43), (0.225, 0.415), (0.25, 0.43), (0.26, 0.48), (0.25, 0.55)], 4))
    horse = shift(horse, *hshift)
    cv.flat(horse, '#0e0c12')
    mane = poly(cr([(0.268, 0.25), (0.30, 0.30), (0.325, 0.38), (0.335, 0.47), (0.33, 0.55), (0.315, 0.55), (0.315, 0.44),
                    (0.30, 0.37), (0.275, 0.30)], 3))
    cv.flat(shift(mane, *hshift), '#2a1a14')
    bridle = [cr([(0.262, 0.28), (0.235, 0.33), (0.21, 0.385)], 3, False), [(0.20, 0.36), (0.235, 0.375)],
              [(0.18, 0.39), (0.205, 0.39), (0.235, 0.37)]]
    cv.flat(shift(strokes(bridle, 0.005), *hshift), RED)              # woven wool and hide: no silver in the 1550s
    cv.flat(shift(ell(0.237, 0.31, 0.006), *hshift), '#d8d2c0')
    # --- lance of colihue cane with an iron head, held upright in his left hand (picture right)
    lx0, lx1 = 0.772, 0.762
    lance = strokes([[(lx0, 0.99), (lx1, 0.10)]], 0.011)
    cv.flat(lance, '#d8c88a')
    cv.over('#7a6a3a', strokes([[(lx0 + (lx1 - lx0) * t - 0.006, 0.99 - 0.89 * t), (lx0 + (lx1 - lx0) * t + 0.006, 0.99 - 0.89 * t)]
                                 for t in np.arange(0.03, 1.0, 0.065)], 0.003))
    head_ = poly(cr([(0.762, 0.105), (0.774, 0.075), (0.770, 0.04), (0.761, 0.012), (0.752, 0.04), (0.749, 0.075)], 3))
    cv.shape(head_, '#9aa0a8', bevel=0.004, gloss=0.6, shadow=0.3, outline=0.5, ow=0.003)
    cv.flat(dots([(0.763, 0.118, 0.009, 0.012)]), RED)
    # --- the figure: black and red poncho with nimin bands, long black hair, red woven headband
    hx, hy, s = 0.5, 0.268, 0.19

    def Lf(pts):
        return tf(pts, hx, hy, s)
    hair = poly(Lf(cr([(-0.44, -0.20), (-0.30, -0.52), (0.0, -0.60), (0.30, -0.52), (0.44, -0.20), (0.50, 0.30), (0.54, 0.95),
                       (0.36, 1.05), (0.30, 0.50), (-0.30, 0.50), (-0.36, 1.05), (-0.54, 0.95), (-0.50, 0.30)], 5)))
    cv.flat(hair, '#0c0a10')
    cv.over('#3a3a4a', strokes([Lf(cr([(u, -0.4), (u * 1.15, 0.2), (u * 1.2, 0.95)], 4, False)) for u in (-0.40, -0.36, 0.36, 0.40)],
                               0.0016) * hair * 0.6)
    neck = rect(0.462, 0.33, 0.538, 0.43)
    cv.flat(neck, SKIN)
    cv.over('#6a3e24', edge_side(neck, 0.012, 1, 0) * 0.5)
    pon = poly(cr([(0.44, 0.415), (0.37, 0.43), (0.31, 0.47), (0.288, 0.53), (0.282, 0.70), (0.278, 0.90), (0.722, 0.90),
                   (0.718, 0.70), (0.712, 0.53), (0.69, 0.47), (0.63, 0.43), (0.56, 0.415)], 4))
    cv.flat(pon, BLACK)
    # vertical stripes: red pinstripes and two broad nimin bands
    for x in (0.318, 0.345, 0.655, 0.682):
        cv.flat(rect(x - 0.004, 0.40, x + 0.004, 0.92) * pon, RED)
    for bx in (0.40, 0.60):
        bandm = rect(bx - 0.035, 0.40, bx + 0.035, 0.92) * pon
        cv.flat(bandm, RED)
        cv.flat(rect(bx - 0.035, 0.40, bx - 0.029, 0.92) * pon, WOOL)
        cv.flat(rect(bx + 0.029, 0.40, bx + 0.035, 0.92) * pon, WOOL)
        loz, crs = [], []
        for j, y in enumerate(np.arange(0.47, 0.90, 0.07)):
            loz.append(step_lozenge(bx, y, 0.026, 3))
            crs.append(plus_pts(bx, y, 0.011, 0.0042))
        cv.flat(polys(loz, 0) * bandm, WOOL)
        cv.flat(polys(crs, 0) * bandm, INDIGO)
        zz = [(bx - 0.026 + (k % 2) * 0.052, 0.435 + k * 0.035) for k in range(14)]
        cv.flat(strokes([zz], 0.0035) * bandm * (YN < 0.45), BLACK)
    cv.flat(rect(0.494, 0.415, 0.506, 0.47), '#0a080c')
    cv.over('#000000', edge(pon, 0.003))
    # hand on the lance (picture right), coming from under the poncho
    arm = poly([(0.705, 0.60), (0.765, 0.585), (0.772, 0.615), (0.71, 0.637)])
    fist = poly(cr([(0.755, 0.575), (0.785, 0.572), (0.792, 0.60), (0.785, 0.63), (0.757, 0.632), (0.748, 0.60)], 4))
    cv.flat(union(arm, fist), SKIN)
    cv.over(LINE, edge(fist, 0.0022))
    cv.over(LINE, strokes([[(0.758, 0.592), (0.789, 0.59)], [(0.758, 0.607), (0.789, 0.606)], [(0.758, 0.621), (0.787, 0.62)]], 0.0016))
    # face: broad, young, calm
    face = poly(Lf(front_pts(wf=0.37, wc=0.43, wj=0.36, chin=0.17)))
    cv.flat(face, SKIN)
    cv.over('#6a3e24', blur(edge_side(face, 0.03, 1, 0.3), 0.008) * face * 0.45)
    cv.over(LINE, edge(face, 0.0024))
    eyes_front(cv, Lf, s, [(-0.16, -0.04), (0.16, -0.04)], 0.17, 0.05, white='#ece4d4', iris='#1e120a', lid=LINE, lw=0.0026,
               tilt=0.004, iris_r=0.34, crease=False)
    for sx in (-1, 1):
        cv.over(LINE, brush(cr(Lf([(sx * 0.06, -0.15), (sx * 0.16, -0.18), (sx * 0.28, -0.15)]), 4, False), 0.0055, 0.35))
    cv.over(LINE, strokes([Lf(cr([(-0.05, -0.10), (-0.055, 0.07), (-0.10, 0.16), (-0.07, 0.205), (-0.025, 0.20)], 4, False)),
                           Lf(cr([(0.10, 0.16), (0.07, 0.205), (0.025, 0.20)], 3, False))], 0.0024))
    cv.over('#7a3a2a', poly(Lf(cr([(-0.12, 0.31), (-0.04, 0.295), (0.0, 0.30), (0.04, 0.295), (0.12, 0.31), (0.05, 0.345),
                                   (-0.05, 0.345)], 4))) * 0.9)
    cv.over(LINE, strokes([Lf(cr([(-0.12, 0.31), (0.0, 0.315), (0.12, 0.31)], 3, False))], 0.002))
    # trarilonko: red woven band across the forehead with white stepped motifs
    tb = poly(Lf(cr([(-0.47, -0.36), (0.0, -0.40), (0.47, -0.36), (0.47, -0.24), (0.0, -0.28), (-0.47, -0.24)], 3)))
    cv.flat(tb, RED)
    cv.over(LINE, edge(tb, 0.002))
    mot = [step_lozenge(*Lf([(u, -0.32 + 0.0003 * u * u)])[0], 0.009, 2) for u in np.linspace(-0.36, 0.36, 7)]
    cv.flat(polys(mot, 0) * tb, WOOL)
    # --- trapelacucha silver border: stepped inner edge, pierced crosses, headpiece with bird heads, pendants
    fld = rect(fx0, fy0, fx1, fy1, 0)
    teeth = []
    for y in np.arange(fy0 + 0.04, fy1 - 0.02, 0.07):
        for (x, d) in ((fx0, 1), (fx1, -1)):
            teeth.append([(x, y - 0.022), (x + d * 0.008, y - 0.022), (x + d * 0.008, y - 0.012), (x + d * 0.016, y - 0.012),
                          (x + d * 0.016, y + 0.012), (x + d * 0.008, y + 0.012), (x + d * 0.008, y + 0.022), (x, y + 0.022)])
    frame = union(sub(rect(XL, -0.1, XR, 1.1), fld), polys(teeth, 0.3))
    head_p = poly([(0.36, 0.0), (0.64, 0.0), (0.64, 0.06), (0.60, 0.06), (0.60, 0.075), (0.40, 0.075), (0.40, 0.06), (0.36, 0.06)])
    birds = polys([cr([(0.36, 0.02), (0.33, 0.012), (0.315, 0.03), (0.33, 0.045), (0.35, 0.06), (0.36, 0.06)], 3),
                   cr([(0.64, 0.02), (0.67, 0.012), (0.685, 0.03), (0.67, 0.045), (0.65, 0.06), (0.64, 0.06)], 3)])
    beaks = polys([[(0.318, 0.022), (0.30, 0.03), (0.318, 0.036)], [(0.682, 0.022), (0.70, 0.03), (0.682, 0.036)]])
    plaques = []
    for x in np.arange(0.17, 0.84, 0.0765):
        plaques.append([(x - 0.026, 0.91), (x + 0.026, 0.91), (x + 0.026, 0.925), (x + 0.036, 0.925), (x + 0.036, 0.94), (x + 0.026, 0.94),
                        (x + 0.02, 0.955), (x - 0.02, 0.955), (x - 0.026, 0.94), (x - 0.036, 0.94), (x - 0.036, 0.925), (x - 0.026, 0.925)])
    pend = [(x, 0.972, 0.010) for x in np.arange(0.17, 0.84, 0.0765)]
    silver = union(frame, head_p, birds, beaks)
    cv.mul(blur(shift(silver, 0.004, 0.006), 0.006), 0.5)
    sil = agrad('#eef0f4', '#8a9098', 60)
    cv.shape(silver, sil, bevel=0.006, gloss=0.55, shadow=0, outline=0.4, ow=0.003, ambient=0.55)
    cv.over('#5a606a', edge(fld, 0.003) * (1 - polys(teeth, 0.3)))
    cv.shape(polys(plaques), sil, bevel=0.004, gloss=0.6, shadow=0.4, outline=0.45, ow=0.003, ambient=0.6)
    cv.shape(dots(pend), sil, bevel=0.004, gloss=0.6, shadow=0.4, outline=0.45, ow=0.003, ambient=0.6)
    holes = [plus_pts(x, 0.932, 0.008, 0.003) for x in np.arange(0.17, 0.84, 0.0765)]
    holes += [step_lozenge(x, y, 0.007, 2) for y in np.arange(fy0 + 0.075, fy1 - 0.02, 0.07) for x in (0.134, 0.866)]
    holes += [step_lozenge(x, 0.03, 0.009, 2) for x in (0.44, 0.50, 0.56)]
    cv.flat(polys(holes, 0.3), '#141a3a')
    cv.flat(dots([(0.315 + 0.008, 0.026, 0.0035), (0.685 - 0.008, 0.026, 0.0035)]), '#141a3a')
    # weave: weft lines over the whole cloth, a faint warp
    cloth = 1 - silver
    cv.mul(lines_mask(0, 0.0055, 0.0018) * cloth, 0.10)
    cv.mul(lines_mask(90, 0.011, 0.0012) * cloth, 0.05)
    cv.img = np.clip(cv.img * (1 + (noise(rng, 50, 2)[..., None] - 0.5) * 0.08), 0, 1)
    return fin(cv)


# ====================================================================== 6. TECUMSEH - Woodlands ribbonwork and quillwork
def double_curve(cx, cy, s, flip_v=False):
    """Woodlands double-curve motif: a short stem whose top divides into two curls turning outward and down.
    Returns polylines (stroke them)."""
    d = -1 if flip_v else 1
    stem = [(cx, cy + 0.45 * s * d), (cx, cy)]
    L = []
    for sx in (-1, 1):
        pts = [(cx, cy), (cx + sx * 0.10 * s, cy - 0.22 * s * d), (cx + sx * 0.30 * s, cy - 0.32 * s * d),
               (cx + sx * 0.46 * s, cy - 0.22 * s * d), (cx + sx * 0.46 * s, cy - 0.02 * s * d), (cx + sx * 0.34 * s, cy + 0.06 * s * d),
               (cx + sx * 0.25 * s, cy - 0.04 * s * d), (cx + sx * 0.30 * s, cy - 0.13 * s * d)]
        L.append(cr(pts, 5, False))
    return [stem] + L


def hz_tecumseh():
    cv = Canvas(6106)
    rng = cv.rng
    NAVY, RED, GREEN, YEL, WHITE = '#182040', '#b8202a', '#1f7a3e', '#e8c030', '#f2ede0'
    BUCK, SKIN, LINE = '#b88a58', '#9a6040', '#1a100a'
    SILVER = agrad('#f4f6f8', '#8a929c', 60)
    cv.fill(NAVY)
    cv.img = np.clip(cv.img * (1 + (noise(rng, 70, 2)[..., None] - 0.5) * 0.18), 0, 1)
    fx0, fy0, fx1, fy1 = 0.178, 0.058, 0.822, 0.835
    field = rect(fx0, fy0, fx1, fy1, 0)
    # --- shooting star above his head, worked as quillwork stripes
    sx_, sy_ = 0.70, 0.115
    tail = []
    for k, (dx, dy, w) in enumerate(((0.0, 0.0, 0.030), (0.004, 0.026, 0.020), (-0.004, -0.024, 0.020))):
        tail.append(taper([(sx_ - 0.02, sy_ + dy * 0.4), (sx_ - 0.16, sy_ - 0.02 + dy), (sx_ - 0.34, sy_ - 0.04 + dy * 1.4)], w, 0.12))
    tm = polys(tail)
    cv.flat(tm, WHITE)
    cv.over(RED, lines_mask(-8, 0.012, 0.003) * tm * 0.85)
    st = star(sx_, sy_, 0.042, 5, 0.45)
    cv.shape(st, '#f8e8a0', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.5, ow=0.003, ambient=0.6)
    # --- the figure
    hx, hy, s = 0.49, 0.285, 0.185

    def Lf(pts):
        return tf(pts, hx, hy, s, sy=s * 1.06)

    def P(m, col, ol=0.0026, oc=LINE):
        cv.flat(m, col)
        if ol:
            cv.over(oc, edge(m, ol))
    coat = poly(cr([(0.42, 0.425), (0.33, 0.45), (0.255, 0.49), (0.225, 0.56), (0.21, 0.70), (0.20, 0.86), (0.79, 0.86),
                    (0.775, 0.70), (0.76, 0.56), (0.73, 0.49), (0.65, 0.45), (0.56, 0.425)], 4))
    P(coat, BUCK)
    cv.over('#7a5430', blur(edge_side(coat, 0.05, 1, 0.2), 0.012) * coat * 0.4)
    cv.img = np.clip(cv.img * (1 + (noise(rng, 30, 2)[..., None] - 0.5) * 0.10 * coat[..., None]), 0, 1)
    shirt = poly([(0.43, 0.43), (0.555, 0.43), (0.545, 0.86), (0.445, 0.86)])
    P(shirt, '#efe6d2')
    sp = diaper_pts(0.43, 0.44, 0.56, 0.86, 0.022)
    cv.flat(dots([(x, y, 0.0035) for x, y in sp]) * shirt, '#b8202a')
    cv.flat(dots([(x + 0.011, y + 0.009, 0.0022) for x, y in sp]) * shirt, '#2a6a3a')
    trim = strokes([[(0.43, 0.432), (0.445, 0.86)], [(0.555, 0.432), (0.545, 0.86)]], 0.014)
    P(trim, RED, 0.002)
    qd = [(0.4375 + (0.0075 * (y - 0.43) / 0.43), y, 0.0022) for y in np.arange(0.44, 0.86, 0.012)]
    qd += [(0.555 - (0.0100 * (y - 0.43) / 0.43), y, 0.0022) for y in np.arange(0.446, 0.86, 0.012)]
    cv.flat(dots(qd), WHITE)
    fringe = [[(0.255 + k * 0.006, 0.49 + k * 0.012), (0.243 + k * 0.006, 0.50 + k * 0.012)] for k in range(8)]
    fringe += [[(0.73 - k * 0.006, 0.49 + k * 0.012), (0.742 - k * 0.006, 0.50 + k * 0.012)] for k in range(8)]
    cv.over('#7a5430', strokes(fringe, 0.0024))
    cv.over(LINE, strokes([cr([(0.27, 0.55), (0.265, 0.70), (0.27, 0.86)], 4, False), cr([(0.715, 0.55), (0.72, 0.70), (0.715, 0.86)], 4, False)],
                          0.0024) * 0.8)
    # sleeves and silver armbands
    for pts in ([(0.258, 0.49), (0.224, 0.58), (0.215, 0.70), (0.235, 0.775), (0.31, 0.765), (0.305, 0.64), (0.29, 0.53)],
                [(0.722, 0.49), (0.758, 0.58), (0.77, 0.70), (0.775, 0.86), (0.705, 0.86), (0.698, 0.70), (0.69, 0.55)]):
        slv = poly(cr(pts, 4))
        P(slv, BUCK)
        cv.over('#7a5430', blur(edge_side(slv, 0.03, 1, 0.1), 0.01) * slv * 0.35)
    for (x0, x1, y) in ((0.222, 0.30, 0.60), (0.70, 0.765, 0.60)):
        ab = poly([(x0, y - 0.014), (x1, y - 0.018), (x1 + 0.002, y + 0.012), (x0 - 0.002, y + 0.016)])
        cv.shape(ab, SILVER, bevel=0.005, gloss=0.6, shadow=0.3, outline=0.5, ow=0.003, ambient=0.55)
        cv.over('#3a3a40', strokes([[(x0 + 0.004, y), (x1 - 0.004, y - 0.003)]], 0.0016) * 0.7)
    # finger-woven sash across the body
    sash_path = [(0.68, 0.47), (0.58, 0.57), (0.46, 0.68), (0.37, 0.77), (0.33, 0.86)]
    sash = strokes([cr(sash_path, 4, False)], 0.05)
    P(sash, '#a81822')
    chev = []
    for (x, y, a) in path_points(cr(sash_path, 4, False), 0.028):
        ca, sa = math.cos(a), math.sin(a)
        px, py = -sa, ca
        chev.append([(x + px * 0.016 - ca * 0.008, y + py * 0.016 - sa * 0.008), (x + ca * 0.008, y + sa * 0.008),
                     (x - px * 0.016 - ca * 0.008, y - py * 0.016 - sa * 0.008)])
    cv.flat(strokes(chev, 0.0042) * sash, WHITE)
    cv.flat(strokes(chev, 0.0016) * sash, '#1e5a8a')
    # crescent gorget on ribbons
    cv.over(LINE, strokes([[(0.44, 0.43), (0.425, 0.48)], [(0.54, 0.43), (0.555, 0.48)]], 0.004))
    gor = sub(ell(0.49, 0.495, 0.098, 0.062), ell(0.49, 0.462, 0.080, 0.046))
    cv.shape(gor, SILVER, bevel=0.012, gloss=0.75, shadow=0.45, outline=0.5, ow=0.003, ambient=0.5)
    cv.over('#4a4e56', edge(grow(gor, -0.008), 0.0018) * 0.7)
    cv.over('#4a4e56', strokes([[(0.49 + 0.06 * math.cos(math.radians(a)), 0.495 + 0.040 * math.sin(math.radians(a))),
                                  (0.49 + 0.07 * math.cos(math.radians(a)), 0.495 + 0.048 * math.sin(math.radians(a)))]
                                 for a in np.linspace(30, 150, 9)], 0.0016) * gor * 0.8)
    # pipe tomahawk held upright in his right hand (picture left)
    haft = strokes([[(0.285, 0.865), (0.30, 0.37)]], 0.016)
    P(haft, '#7a4a24', 0.0024)
    cv.flat(dots([(0.287 + 0.015 * t, 0.83 - 0.46 * t, 0.0028) for t in np.linspace(0.05, 0.92, 12)]), '#e8c050')
    blade = poly(cr([(0.305, 0.365), (0.27, 0.358), (0.235, 0.345), (0.222, 0.36), (0.222, 0.40), (0.235, 0.41), (0.27, 0.392),
                     (0.305, 0.39)], 3))
    cv.shape(blade, SILVER, bevel=0.006, gloss=0.7, shadow=0.35, outline=0.5, ow=0.003, ambient=0.5)
    bowl = poly([(0.300, 0.37), (0.318, 0.37), (0.322, 0.335), (0.302, 0.335)])
    cv.shape(bowl, SILVER, bevel=0.004, gloss=0.6, shadow=0.3, outline=0.5, ow=0.003, ambient=0.5)
    cv.over(RED, strokes([[(0.293, 0.43), (0.272, 0.47), (0.278, 0.52)], [(0.293, 0.43), (0.282, 0.48), (0.29, 0.53)]], 0.006))
    fist = poly(cr([(0.268, 0.715), (0.305, 0.708), (0.318, 0.73), (0.312, 0.765), (0.275, 0.77), (0.262, 0.745)], 4))
    P(fist, SKIN, 0.0024)
    cv.over(LINE, strokes([[(0.275, 0.728), (0.31, 0.725)], [(0.275, 0.743), (0.312, 0.741)], [(0.276, 0.757), (0.31, 0.756)]], 0.0016))
    # --- head: lean, three-quarter to the left; cloth headwrap with one eagle feather, silver ear ornaments
    neck = poly([(0.455, 0.36), (0.54, 0.36), (0.55, 0.44), (0.445, 0.44)])
    P(neck, SKIN, 0.0024)
    cv.over('#5a3420', edge_side(neck, 0.02, 1, 0) * 0.5)
    face = poly(Lf(threeq_pts(jaw=-0.03, cheek=0.015)))
    P(face, SKIN, 0.0026)
    cv.over('#5a3420', blur(edge_side(face, 0.035, 1, 0.1), 0.01) * face * 0.45)
    cv.over('#5a3420', blur(poly(Lf([(-0.30, 0.10), (-0.10, 0.16), (0.05, 0.22), (-0.20, 0.30)])), 0.012) * face * 0.25)
    ear_ = poly(Lf(cr([(0.34, -0.08), (0.43, -0.10), (0.46, 0.04), (0.41, 0.15), (0.35, 0.12)], 4)))
    P(ear_, SKIN, 0.0022)
    hoop = ring_dots([tuple(Lf([(0.41, 0.22)])[0]) + (0.012,)], 0.0035)
    cv.shape(hoop, SILVER, bevel=0.002, gloss=0.6, shadow=0.3, outline=0.4, ow=0.002)
    cv.shape(ell(*Lf([(0.41, 0.31)])[0], 0.006, 0.010), SILVER, bevel=0.003, gloss=0.6, shadow=0.3, outline=0.4, ow=0.002)
    for (u, v, w_, sc) in ((0.085, -0.06, 0.19, 1.0), (-0.235, -0.06, 0.14, 0.95)):
        ex, ey = Lf([(u, v)])[0]
        ep = poly(almond(ex, ey, w_ * s, 0.045 * s * sc, tilt=0.004))
        cv.flat(ep, '#e6dccb')
        cv.flat(ell(ex - 0.016 * s, ey + 0.004 * s, 0.032 * s * sc) * ep, '#20140c')
        cv.add('#ffffff', ell(ex - 0.024 * s, ey - 0.004 * s, 0.008 * s) * ep * 0.7)
        cv.over(LINE, edge(ep, 0.0022))
        cv.over(LINE, strokes([arcpts(ex, ey - 0.002, w_ * s * 0.52, 0.03 * s, 200, 340, 10)], 0.0028))
        cv.over('#140c08', brush([(ex - w_ * s * 0.6, ey - 0.085 * s), (ex, ey - 0.12 * s), (ex + w_ * s * 0.62, ey - 0.10 * s)], 0.0055, 0.35))
    cv.over(LINE, strokes([Lf(cr([(-0.10, -0.06), (-0.15, 0.07), (-0.22, 0.165), (-0.18, 0.205), (-0.10, 0.205), (-0.05, 0.18)], 4,
                                False))], 0.0024))
    cv.over('#5a3420', blur(poly(Lf([(-0.08, -0.04), (-0.02, 0.17), (-0.09, 0.19)])), 0.004) * 0.35)
    cv.over('#5a2418', strokes([Lf(cr([(-0.22, 0.33), (-0.12, 0.335), (0.03, 0.32)], 4, False))], 0.0028))
    cv.over('#7a4030', blur(poly(Lf([(-0.18, 0.345), (-0.02, 0.345), (-0.10, 0.38)])), 0.003) * 0.4)
    wrap = poly(Lf(cr([(-0.39, -0.22), (-0.44, -0.40), (-0.32, -0.60), (0.0, -0.70), (0.30, -0.66), (0.48, -0.50), (0.52, -0.28),
                       (0.46, -0.10), (0.36, -0.12), (0.30, -0.27), (0.0, -0.31), (-0.25, -0.28)], 5)))
    P(wrap, '#8a1a24', 0.0028)
    wl = [Lf(cr([(-0.40, -0.30 - k * 0.08), (0.0, -0.36 - k * 0.09), (0.46, -0.26 - k * 0.09)], 4, False)) for k in range(4)]
    cv.over('#4a0a10', strokes(wl, 0.0025) * wrap * 0.8)
    cv.flat(dots([(x, y, 0.0028) for x, y in diaper_pts(hx - 0.09, hy - 0.15, hx + 0.10, hy - 0.04, 0.018)]) * grow(wrap, -0.005),
            '#f0e0c0')
    cv.flat(strokes([Lf(cr([(-0.41, -0.25), (0.0, -0.30), (0.40, -0.21)], 4, False))], 0.007) * wrap, '#e8c030')
    fpts = [(0.36, -0.52), (0.52, -0.40), (0.66, -0.16), (0.74, 0.08), (0.77, 0.20)]
    feather = poly(taper(Lf(fpts), 0.034, 0.3))
    P(feather, '#f4f0e6', 0.0022)
    cv.flat(feather * (YN > Lf([(0, 0.0)])[0][1]), '#2a1a12')
    cv.over('#8a7a6a', strokes([Lf(cr(fpts, 4, False))], 0.0014))
    # --- ribbonwork border: red ground, green cut ribbon with stepped diamonds, yellow edging, double curves below
    bord = sub(rect(XL, -0.1, XR, 1.1), field)
    cv.flat(bord, RED)
    inner_g = sub(rect(VX0 + 0.012, 0.012, VX1 - 0.012, 0.988), grow(field, 0.012))
    cv.flat(inner_g, GREEN)
    diam = []
    for y in np.arange(0.07, 0.83, 0.058):
        for x in (0.145, 0.855):
            diam.append(step_lozenge(x, y, 0.018, 3))
    for x in np.arange(0.20, 0.82, 0.058):
        diam.append(step_lozenge(x, 0.031, 0.013, 2))
    dm = polys(diam, 0.3) * inner_g
    cv.flat(dm, RED)
    cv.flat(polys([step_lozenge(x, y, 0.007, 1) for (x, y) in
                   [(x, y) for y in np.arange(0.07, 0.83, 0.058) for x in (0.145, 0.855)]], 0.3), YEL)
    lowb = rect(0.13, 0.86, 0.87, 0.975, 0)
    cv.flat(lowb, RED)
    dcs = []
    for k, x in enumerate(np.arange(0.18, 0.85, 0.091)):
        dcs += double_curve(x, 0.925, 0.085)
    cv.flat(strokes(dcs, 0.008), YEL)
    cv.flat(strokes([[(0.135, 0.868), (0.865, 0.868)], [(0.135, 0.968), (0.865, 0.968)]], 0.006), GREEN)
    cv.flat(edge(field, 0.007), YEL)
    beadl = [(x, fy0 - 0.009, 0.0026) for x in np.arange(fx0, fx1, 0.009)] + [(x, fy1 + 0.009, 0.0026) for x in np.arange(fx0, fx1, 0.009)]
    beadl += [(fx0 - 0.009, y, 0.0026) for y in np.arange(fy0, fy1, 0.009)] + [(fx1 + 0.009, y, 0.0026) for y in np.arange(fy0, fy1, 0.009)]
    cv.flat(dots(beadl), WHITE)
    cv.mul(blur(edge_side(field, 0.02, -1, -1), 0.01) * field, 0.4)
    stitch = lines_mask(90, 0.006, 0.002) * edge(bord, 0.003)
    cv.over('#000000', stitch * 0.2)
    return fin(cv)


# ====================================================================== 7. TOUSSAINT LOUVERTURE - Haitian painting (Centre d'Art)
def banana_leaf(bx, by, L, w, ang, tears=4):
    """Banana leaf from its base: returns (leaf polygon, midrib polyline, vein polylines, tear polylines)."""
    ca, sa = math.cos(ang), math.sin(ang)

    def T(u, v):
        return (bx + L * u * ca - w * v * sa, by + L * u * sa + w * v * ca)
    out = [T(u, v) for u, v in ((0.0, 0.0), (0.12, -0.42), (0.40, -0.50), (0.75, -0.42), (1.0, 0.0), (0.75, 0.40), (0.40, 0.50),
                                (0.12, 0.42))]
    rib = [T(u, 0.0) for u in np.linspace(0.0, 1.0, 8)]
    veins = []
    for u in np.linspace(0.12, 0.85, 9):
        veins.append([T(u, 0.0), T(u + 0.08, -0.42)])
        veins.append([T(u, 0.0), T(u + 0.08, 0.42)])
    tear = [[T(u, 0.0 + 0.05), T(u + 0.10, 0.55)] for u in np.linspace(0.25, 0.8, tears)]
    return cr(out, 4), rib, veins, tear


def palm_crown(cx, cy, s, n=7):
    """Royal palm fronds radiating from (cx, cy): list of tapered frond polygons."""
    fr = []
    for k in range(n):
        a = math.radians(-170 + k * (160.0 / (n - 1)))
        tip = (cx + math.cos(a) * s, cy + math.sin(a) * s * 0.55 + s * 0.35 * (abs(math.cos(a)) ** 1.5))
        mid = (cx + math.cos(a) * s * 0.55, cy + math.sin(a) * s * 0.55 - s * 0.05)
        fr.append(taper([(cx, cy), mid, tip], s * 0.13, 0.15))
    return fr


def hz_toussaint():
    cv = Canvas(6107)
    rng = cv.rng
    LINE = '#14100c'
    BLUE, SCAR, GOLD, WHITE = '#1c2c78', '#d01c24', '#f0c028', '#f8f6ee'
    SKIN = '#5c3826'
    G = ['#1e6a32', '#2e8a3e', '#46a848', '#6cc04a', '#145a2a', '#3a9a6a']

    def P(m, col, ol=0.0028):
        cv.flat(m, col)
        if ol:
            cv.over(LINE, edge(m, ol))
    cv.fill(vgrad('#56aee6', '#cfeef0', 0.0, 0.45))
    # mountains of the north
    for k, (y0, amp, col) in enumerate(((0.36, 0.06, '#5a9a7a'), (0.42, 0.05, G[4]), (0.48, 0.045, G[0]))):
        pts = [(XL, 1.0)]
        for x in np.linspace(XL, XR, 14):
            pts.append((x, y0 + amp * (0.5 + 0.5 * math.sin(x * (9 + k * 3) + k * 1.7))))
        pts.append((XR, 1.0))
        P(poly(cr(pts, 4)), col, 0.0022)
    P(band(0.56, 1.1), G[2], 0.0)
    # royal palms (left and right), with drooping fronds
    for (px_, top, sc) in ((0.19, 0.12, 0.16), (0.82, 0.16, 0.15), (0.70, 0.33, 0.08), (0.30, 0.36, 0.07)):
        trunk = poly(cr([(px_ - 0.012, top + 0.04), (px_ + 0.012, top + 0.04), (px_ + 0.016, 0.45), (px_ + 0.022, 0.62),
                         (px_ - 0.022, 0.62), (px_ - 0.016, 0.45)], 3))
        P(trunk, '#c8c4b8')
        cv.over('#8a867a', strokes([[(px_ - 0.016, y), (px_ + 0.018, y)] for y in np.arange(top + 0.08, 0.62, 0.03)], 0.0018) * trunk)
        shaft = rect(px_ - 0.013, top, px_ + 0.013, top + 0.05)
        P(shaft, '#4aa04a')
        fr = palm_crown(px_, top, sc, 9)
        for i, f in enumerate(fr):
            P(poly(f), G[i % 3 + 1], 0.0022)
    # flamboyant blossoms in the top corners
    for (cx_, cy_) in ((0.14, 0.03), (0.86, 0.03)):
        can = dots([(cx_ + (rng.random() - 0.5) * 0.18, cy_ + rng.random() * 0.08, 0.03 + rng.random() * 0.02) for _ in range(9)])
        P(can, G[1], 0.0022)
        cv.over(G[4], lines_mask(60, 0.008, 0.0025) * can * 0.5)
        fl = [(cx_ + (rng.random() - 0.5) * 0.20, cy_ + rng.random() * 0.10, 0.008 + rng.random() * 0.006) for _ in range(26)]
        P(dots(fl), '#e8281c', 0.0016)
        cv.flat(dots([(x - 0.002, y - 0.002, r * 0.35) for x, y, r in fl]), '#ffd040')
    # --- the figure: general's coat, tricolour sash, folded constitution, sabre
    hx, hy, s = 0.50, 0.268, 0.172

    def Lf(pts):
        return tf(pts, hx, hy, s, flip=True, sy=s * 1.13)
    coat = poly(cr([(0.42, 0.40), (0.33, 0.43), (0.265, 0.47), (0.24, 0.56), (0.23, 0.72), (0.225, 1.02), (0.775, 1.02),
                    (0.77, 0.72), (0.76, 0.56), (0.735, 0.47), (0.67, 0.43), (0.58, 0.40)], 4))
    P(coat, BLUE)
    vest = poly([(0.44, 0.42), (0.56, 0.42), (0.545, 0.62), (0.50, 0.66), (0.455, 0.62)])
    P(vest, WHITE)
    cv.flat(dots([(0.50, y, 0.0045) for y in np.arange(0.47, 0.64, 0.035)]), GOLD)
    lap = [poly([(0.44, 0.42), (0.415, 0.44), (0.44, 0.60), (0.465, 0.64)]), poly([(0.56, 0.42), (0.585, 0.44), (0.56, 0.60), (0.535, 0.64)])]
    for m in lap:
        P(m, BLUE)
    emb = []
    for (x, y, a) in path_points([(0.415, 0.44), (0.44, 0.60), (0.465, 0.64)], 0.02) + path_points([(0.585, 0.44), (0.56, 0.60), (0.535, 0.64)], 0.02):
        emb.append(leaf_pts(x, y, 0.016, 0.008, a + 0.9))
        emb.append(leaf_pts(x, y, 0.016, 0.008, a - 0.9 + math.pi))
    cv.flat(polys(emb), GOLD)
    folds = [cr([(0.30, 0.55), (0.29, 0.75), (0.30, 1.0)], 4, False), cr([(0.70, 0.55), (0.71, 0.75), (0.70, 1.0)], 4, False)]
    cv.over('#0c1440', strokes(folds, 0.0035))
    # sash: blue, white, red bands round the waist, knot and fringed ends at the left hip
    sash = rect(0.235, 0.75, 0.765, 0.81) * coat
    for k, col in enumerate(('#2840a8', WHITE, SCAR)):
        cv.flat(rect(0.2, 0.75 + k * 0.02, 0.8, 0.77 + k * 0.02) * coat, col)
    cv.over(LINE, edge(sash, 0.0026))
    ends = [poly([(0.29, 0.79), (0.33, 0.80), (0.335, 0.93), (0.30, 0.925)]), poly([(0.26, 0.79), (0.295, 0.79), (0.285, 0.91), (0.25, 0.90)])]
    for m in ends:
        cv.flat(m, '#2840a8')
        cv.flat(m * lines_mask(90, 0.03, 0.01, 0.33), WHITE)
        cv.flat(m * lines_mask(90, 0.03, 0.01, 0.0), SCAR)
        cv.over(LINE, edge(m, 0.0024))
    cv.flat(strokes([[(0.255 + k * 0.01, 0.93), (0.255 + k * 0.01, 0.955)] for k in range(8)], 0.003), GOLD)
    P(ell(0.29, 0.785, 0.022, 0.018), SCAR)
    # sabre at the left side (picture right)
    scab = strokes([[(0.735, 0.80), (0.79, 1.03)]], 0.02)
    P(scab, '#1a1a1a')
    cv.flat(strokes([[(0.752, 0.87), (0.762, 0.91)], [(0.775, 0.96), (0.782, 0.99)]], 0.02), GOLD)
    hilt = union(strokes([[(0.735, 0.80), (0.72, 0.745)]], 0.016), strokes([cr([(0.745, 0.81), (0.77, 0.77), (0.735, 0.735)], 3, False)], 0.006))
    P(hilt, GOLD, 0.002)
    # epaulettes and the embroidered standing collar
    for (ex_, sgn) in ((0.32, -1), (0.68, 1)):
        board = poly(cr([(ex_ - 0.05, 0.445), (ex_ + 0.05, 0.435), (ex_ + 0.055, 0.465), (ex_ - 0.05, 0.475)], 3))
        fr_ = [[(ex_ - 0.05 + k * 0.009, 0.47), (ex_ - 0.052 + k * 0.009, 0.505)] for k in range(12)]
        cv.shape(strokes(fr_, 0.006), GOLD, bevel=0.002, gloss=0.5, shadow=0.3, outline=0.5, ow=0.002)
        cv.shape(board, GOLD, bevel=0.005, gloss=0.5, shadow=0.3, outline=0.6, ow=0.003)
    # right hand (picture left) holds the folded constitution
    sleeve = poly(cr([(0.265, 0.48), (0.24, 0.56), (0.27, 0.65), (0.33, 0.67), (0.40, 0.655), (0.40, 0.62), (0.33, 0.61), (0.30, 0.55)], 4))
    P(sleeve, BLUE)
    cuff = poly([(0.37, 0.615), (0.405, 0.612), (0.408, 0.662), (0.372, 0.668)])
    P(cuff, SCAR)
    cv.flat(polys([leaf_pts(0.388, y, 0.012, 0.006, -1.2) for y in (0.625, 0.645)]), GOLD)
    paper = poly([(0.395, 0.585), (0.475, 0.565), (0.49, 0.66), (0.41, 0.68)])
    P(paper, '#fbf8ee')
    cv.over('#8a8270', strokes([[(0.402, 0.62), (0.48, 0.605)], [(0.405, 0.635), (0.482, 0.62)]], 0.002))
    cv.flat(ell(0.46, 0.65, 0.009), SCAR)
    hand = poly(cr([(0.405, 0.615), (0.44, 0.61), (0.455, 0.63), (0.445, 0.66), (0.41, 0.665)], 4))
    P(hand, SKIN, 0.0024)
    cv.over(LINE, strokes([[(0.415, 0.628), (0.448, 0.625)], [(0.415, 0.644), (0.447, 0.643)]], 0.0016))
    # --- head: long face, strong jaw, attentive eyes; madras kerchief under a bicorne worn crosswise
    neck = poly([(0.465, 0.34), (0.535, 0.34), (0.545, 0.42), (0.455, 0.42)])
    P(neck, SKIN)
    stock = poly(cr([(0.445, 0.39), (0.555, 0.39), (0.56, 0.425), (0.50, 0.44), (0.44, 0.425)], 3))
    P(stock, WHITE)
    for xs in (False, True):
        cpts = [(0.425, 0.40), (0.455, 0.37), (0.462, 0.415), (0.43, 0.432)]
        cm = poly(mirror(cpts) if xs else cpts)
        P(cm, BLUE)
        cv.flat(polys([leaf_pts(x, y, 0.011, 0.005, 0.5) for (x, y) in (mirror([(0.44, 0.39), (0.447, 0.41)]) if xs else [(0.44, 0.39), (0.447, 0.41)])]),
                GOLD)
    kerch_back = poly(Lf(cr([(0.20, -0.40), (0.48, -0.30), (0.56, -0.05), (0.50, 0.15), (0.40, 0.10), (0.38, -0.20)], 4)))
    P(kerch_back, '#e8b830')
    face = poly(Lf(threeq_pts(jaw=0.05, chin=0.04, cheek=0.0)))
    P(face, SKIN, 0.0028)
    cv.over('#3a2014', blur(edge_side(face, 0.03, 1, 0.1), 0.01) * face * 0.45)
    cv.over('#8a5a40', blur(strokes([Lf([(-0.02, -0.25), (-0.06, 0.10)])], 0.012), 0.006) * face * 0.35)
    ear_ = poly(Lf(cr([(0.34, -0.08), (0.43, -0.10), (0.46, 0.04), (0.41, 0.15), (0.35, 0.12)], 4)))
    P(ear_, SKIN, 0.0022)
    for (u, v, w_, sc) in ((0.085, -0.06, 0.20, 1.0), (-0.235, -0.06, 0.15, 0.95)):
        ex, ey = Lf([(u, v)])[0]
        ep = poly(almond(ex, ey, w_ * s, 0.05 * s * sc, tilt=0.004))
        cv.flat(ep, '#f0eadc')
        cv.flat(ell(ex - 0.022 * s, ey + 0.004 * s, 0.034 * s * sc) * ep, '#1c120a')
        cv.add('#ffffff', ell(ex - 0.03 * s, ey - 0.006 * s, 0.009 * s) * ep * 0.8)
        cv.over(LINE, edge(ep, 0.0022))
        cv.over(LINE, strokes([arcpts(ex, ey - 0.002, w_ * s * 0.52, 0.03 * s, 200, 340, 10)], 0.003))
        cv.over('#0c0806', brush([(ex - w_ * s * 0.6, ey - 0.09 * s), (ex, ey - 0.125 * s), (ex + w_ * s * 0.62, ey - 0.10 * s)], 0.006, 0.35))
    cv.over(LINE, strokes([Lf(cr([(-0.10, -0.06), (-0.15, 0.07), (-0.23, 0.17), (-0.19, 0.215), (-0.10, 0.21), (-0.04, 0.18)], 4, False))],
                          0.0026))
    lips = poly(Lf(cr([(-0.25, 0.325), (-0.12, 0.31), (0.04, 0.32), (-0.04, 0.36), (-0.18, 0.36)], 4)))
    P(lips, '#4a2418', 0.0)
    cv.over(LINE, strokes([Lf(cr([(-0.25, 0.325), (-0.12, 0.333), (0.04, 0.32)], 4, False))], 0.0024))
    cv.over('#2a160c', strokes([Lf(cr([(0.18, 0.30), (0.10, 0.42), (-0.06, 0.47)], 4, False))], 0.002) * 0.7)
    kerch = poly(Lf(cr([(-0.42, -0.24), (-0.40, -0.44), (0.0, -0.52), (0.42, -0.44), (0.47, -0.24), (0.30, -0.32), (0.0, -0.36),
                        (-0.30, -0.33)], 4)))
    P(kerch, '#e8b830')
    chk = union(lines_mask(0, 0.012, 0.004), lines_mask(90, 0.012, 0.004))
    cv.over(SCAR, chk * union(kerch, kerch_back) * 0.85)
    cv.over('#1e7a3a', lines_mask(0, 0.024, 0.0018) * union(kerch, kerch_back) * 0.8)
    knot = poly(Lf(cr([(0.50, 0.10), (0.62, 0.20), (0.60, 0.42), (0.52, 0.36), (0.46, 0.18)], 3)))
    P(knot, '#e8b830')
    cv.over(SCAR, chk * knot * 0.85)
    # bicorne en bataille, gold-laced, cockade and a red-white-blue plume
    hat = poly(cr([(0.325, 0.172), (0.35, 0.14), (0.41, 0.103), (0.50, 0.088), (0.59, 0.10), (0.65, 0.135), (0.68, 0.172), (0.60, 0.168),
                   (0.50, 0.172), (0.40, 0.168)], 4))
    P(hat, '#141418', 0.0026)
    cv.over(GOLD, inner_edge(hat, 0.007))
    for k, col in enumerate(('#e8e4dc', '#2840a8', SCAR)):
        fe = poly(taper(mirror([(0.405 + k * 0.012, 0.115), (0.40 + k * 0.016, 0.07), (0.39 + k * 0.022, 0.025)]), 0.024, 0.3))
        P(fe, col, 0.0022)
    for r_, col in ((0.020, '#2840a8'), (0.014, WHITE), (0.008, SCAR)):
        cv.flat(ell(0.575, 0.125, r_), col)
    cv.over(LINE, edge(ell(0.575, 0.125, 0.020), 0.0022))
    # --- banana leaves in the foreground corners, flowers at the foot
    for (bx, by, L, w, a) in ((0.10, 1.02, 0.30, 0.12, -1.25), (0.08, 0.86, 0.22, 0.09, -0.55), (0.90, 1.02, 0.30, 0.12, -1.9),
                              (0.93, 0.85, 0.22, 0.09, -2.6)):
        lf, rib, veins, tear = banana_leaf(bx, by, L, w, a)
        lm = poly(lf)
        P(lm, G[2] if a < -1.0 and bx < 0.5 else G[3], 0.0026)
        cv.over(G[0], strokes(veins, 0.0016) * lm * 0.8)
        cv.over('#d8e8a0', strokes([rib], 0.004) * lm)
        cv.over(LINE, strokes(tear, 0.002) * lm * 0.9)
    for (bx, by, L, w, a) in ((0.11, 0.70, 0.20, 0.08, -0.35), (0.89, 0.68, 0.20, 0.08, -2.75), (0.16, 0.62, 0.15, 0.06, -1.0),
                              (0.85, 0.60, 0.15, 0.06, -2.1)):
        lf, rib, veins, tear = banana_leaf(bx, by, L, w, a, 3)
        lm = poly(lf)
        P(lm, G[5] if bx < 0.5 else G[1], 0.0026)
        cv.over(G[4], strokes(veins, 0.0016) * lm * 0.8)
        cv.over('#d8e8a0', strokes([rib], 0.0035) * lm)
    fl = [(0.12 + rng.random() * 0.12, 0.62 + rng.random() * 0.26, 0.011) for _ in range(9)] + \
         [(0.76 + rng.random() * 0.12, 0.62 + rng.random() * 0.26, 0.011) for _ in range(9)]
    P(dots(fl), '#f0402a', 0.0016)
    cv.flat(dots([(x, y, 0.004) for x, y, r in fl]), '#ffe060')
    return fin(cv)


# ====================================================================== 8. BOLIVAR - after Jose Gil de Castro
def hz_bolivar():
    cv = Canvas(6108)
    rng = cv.rng
    NAVY, RED, GOLD, WHITE = '#18223e', '#a81c1e', '#e0b040', '#f4f0e6'
    SKIN, LINE = '#c89068', '#1c120c'

    def S(m, col, bev=0.03, amb=0.62, gl=0.06, sh=0.3, ol=0.0022, depth=0.7):
        cv.shape(m, col, bevel=bev, depth=depth, gloss=gl, shadow=sh, outline=0, ambient=amb, grad=0.1)
        if ol:
            cv.over(LINE, edge(m, ol))
    cv.fill(vgrad('#4e4632', '#2c2618', 0.0, 1.0))
    cv.img = np.clip(cv.img * (0.92 + 0.12 * noise(rng, 6, 3)[..., None]), 0, 1)
    # curtain swag in the upper left with a gold cord and tassel
    cur = poly(cr([(XL, -0.05), (0.42, -0.05), (0.38, 0.03), (0.30, 0.08), (0.22, 0.16), (0.18, 0.30), (0.17, 0.48), (0.15, 0.62),
                   (XL, 0.66)], 4))
    S(cur, '#7a1a1c', bev=0.05, amb=0.5, gl=0.12, sh=0.4)
    cfold = [cr([(0.36, -0.02), (0.26, 0.08), (0.20, 0.24), (0.165, 0.45)], 4, False), cr([(0.30, -0.02), (0.20, 0.10), (0.15, 0.30)], 4, False)]
    cv.mul(blur(strokes(cfold, 0.012), 0.008) * cur, 0.45)
    cv.add('#ff9a8a', blur(strokes([[(x + 0.02, y) for x, y in cfold[0]]], 0.006), 0.006) * cur * 0.18)
    cord = strokes([cr([(0.12, 0.33), (0.17, 0.35), (0.20, 0.33)], 3, False)], 0.008)
    S(cord, GOLD, bev=0.004, gl=0.5, sh=0.3)
    tas = poly([(0.185, 0.335), (0.20, 0.335), (0.21, 0.40), (0.175, 0.40)])
    S(tas, GOLD, bev=0.004, gl=0.4, sh=0.3)
    cv.over('#7a5410', strokes([[(0.18 + k * 0.006, 0.36), (0.178 + k * 0.006, 0.40)] for k in range(5)], 0.0016))
    # inscription cartouche in the lower left
    cart = rrect(0.615, 0.04, 0.862, 0.145, 0.012)
    S(cart, '#e6dcc0', bev=0.008, amb=0.7, sh=0.4)
    cv.over('#6a5a3a', edge(grow(cart, -0.008), 0.0016))
    for j, y in enumerate((0.065, 0.092, 0.119)):
        xs = np.arange(0.64 + (j == 2) * 0.03, 0.84 - (j == 2) * 0.03, 0.0095)
        cv.over('#3a2a18', strokes([[(x, y - 0.007), (x, y + 0.007)] for i, x in enumerate(xs) if i % 6 != 5], 0.0024) * 0.85)
    # --- the figure: dark blue coat, red collar embroidered in gold, white waistcoat, epaulettes, sash, sabre
    hx, hy, s = 0.50, 0.255, 0.178

    def Lf(pts):
        return tf(pts, hx, hy, s, sy=s * 1.12)
    coat = poly(cr([(0.42, 0.40), (0.33, 0.425), (0.265, 0.465), (0.245, 0.55), (0.235, 0.72), (0.23, 1.02), (0.77, 1.02), (0.765, 0.72),
                    (0.755, 0.55), (0.735, 0.465), (0.67, 0.425), (0.58, 0.40)], 4))
    S(coat, NAVY, bev=0.05, amb=0.55, gl=0.08)
    vest = poly([(0.462, 0.42), (0.538, 0.42), (0.532, 0.76), (0.468, 0.76)])
    S(vest, WHITE, bev=0.02, amb=0.7, sh=0.25)
    cv.flat(dots([(0.50, y, 0.005) for y in np.arange(0.47, 0.75, 0.04)]), GOLD)
    cv.over(LINE, edge(dots([(0.50, y, 0.005) for y in np.arange(0.47, 0.75, 0.04)]), 0.0014))
    for xs in (False, True):
        lp = [(0.462, 0.42), (0.43, 0.44), (0.452, 0.76), (0.47, 0.76)]
        S(poly(mirror(lp) if xs else lp), NAVY, bev=0.012, amb=0.55, sh=0.25)
        btn = [(0.444, y, 0.0045) for y in np.arange(0.48, 0.74, 0.045)]
        cv.flat(dots([(1 - x, y, r) for x, y, r in btn] if xs else btn), GOLD)
    # sash of red, gold and blue round the waist
    for k, col in enumerate((RED, GOLD, '#2a48a8')):
        m = rect(0.2, 0.76 + k * 0.018, 0.8, 0.778 + k * 0.018) * coat
        S(m, col, bev=0.006, amb=0.6, gl=0.15, sh=0.2, ol=0.0014)
    # hand on the sabre hilt (picture right), the scabbard below
    scab = strokes([[(0.665, 0.83), (0.705, 1.03)]], 0.022)
    S(scab, '#2a2420', bev=0.008, gl=0.3)
    cv.flat(strokes([[(0.678, 0.90), (0.686, 0.94)]], 0.022), GOLD)
    sleeve = poly(cr([(0.735, 0.47), (0.765, 0.56), (0.76, 0.70), (0.72, 0.79), (0.67, 0.80), (0.655, 0.76), (0.69, 0.70), (0.71, 0.58)], 4))
    S(sleeve, '#222c50', bev=0.03, amb=0.6, sh=0.4)
    cuff = poly([(0.655, 0.745), (0.705, 0.73), (0.722, 0.775), (0.67, 0.795)])
    S(cuff, RED, bev=0.008, amb=0.6, sh=0.2)
    cv.flat(polys([leaf_pts(0.675 + k * 0.012, 0.77 - k * 0.004, 0.012, 0.005, -0.4) for k in range(3)]), GOLD)
    hilt = union(strokes([[(0.655, 0.83), (0.645, 0.79)]], 0.016), strokes([cr([(0.668, 0.84), (0.69, 0.81), (0.658, 0.78)], 3, False)], 0.006))
    S(hilt, GOLD, bev=0.004, gl=0.6, sh=0.3)
    hand = poly(cr([(0.62, 0.79), (0.66, 0.78), (0.675, 0.80), (0.668, 0.83), (0.632, 0.84), (0.615, 0.82)], 4))
    S(hand, SKIN, bev=0.012, amb=0.65, sh=0.3)
    cv.over(LINE, strokes([[(0.628, 0.80), (0.665, 0.797)], [(0.628, 0.815), (0.666, 0.813)]], 0.0014))
    sleeve_l = poly(cr([(0.265, 0.47), (0.24, 0.56), (0.235, 0.72), (0.245, 0.88), (0.31, 0.88), (0.30, 0.72), (0.29, 0.56)], 4))
    S(sleeve_l, '#222c50', bev=0.03, amb=0.6, sh=0.4)
    cuff_l = poly([(0.243, 0.85), (0.312, 0.85), (0.315, 0.895), (0.24, 0.895)])
    S(cuff_l, RED, bev=0.008, amb=0.6, sh=0.2)
    cv.flat(polys([leaf_pts(0.255 + k * 0.016, 0.872, 0.012, 0.005, -0.5) for k in range(4)]), GOLD)
    # epaulettes with bullion fringe
    for ex_ in (0.315, 0.685):
        fr_ = [[(ex_ - 0.05 + k * 0.0085, 0.47), (ex_ - 0.052 + k * 0.0085, 0.52)] for k in range(13)]
        S(strokes(fr_, 0.0065), GOLD, bev=0.003, gl=0.5, sh=0.3, ol=0.0012)
        board = poly(cr([(ex_ - 0.052, 0.445), (ex_ + 0.052, 0.437), (ex_ + 0.058, 0.468), (ex_ - 0.052, 0.478)], 3))
        S(board, GOLD, bev=0.008, gl=0.5, sh=0.35)
        cv.flat(strokes([[(ex_ - 0.04, 0.458), (ex_ + 0.045, 0.452)]], 0.004), '#b07a18')
    # --- head: lean long oval, high forehead, dark curls, long sideburns
    neck = poly([(0.462, 0.33), (0.538, 0.33), (0.545, 0.40), (0.455, 0.40)])
    S(neck, SKIN, bev=0.02, amb=0.6)
    hair_b = poly(Lf(cr([(-0.30, -0.42), (-0.10, -0.62), (0.20, -0.64), (0.44, -0.48), (0.54, -0.22), (0.52, 0.10), (0.44, 0.28), (0.36, 0.10),
                         (0.34, -0.20), (0.10, -0.40), (-0.20, -0.36)], 5)))
    S(hair_b, '#1e140e', bev=0.02, amb=0.5, gl=0.15)
    face = poly(Lf(threeq_pts(jaw=-0.02, chin=0.02)))
    S(face, SKIN, bev=0.04, amb=0.68, gl=0.05, sh=0.3, ol=0.0024)
    cv.mul(blur(edge_side(face, 0.03, 1, 0.1), 0.012) * face, 0.2)
    cv.over('#d87a60', blur(dots([tuple(Lf([(0.10, 0.14)])[0]) + (0.02,), tuple(Lf([(-0.26, 0.14)])[0]) + (0.012,)]), 0.008) * face * 0.3)
    ear_ = poly(Lf(cr([(0.34, -0.08), (0.43, -0.10), (0.46, 0.04), (0.41, 0.15), (0.35, 0.12)], 4)))
    S(ear_, SKIN, bev=0.008, amb=0.6, sh=0.2, ol=0.0018)
    side = poly(Lf(cr([(0.30, -0.18), (0.36, -0.12), (0.34, 0.10), (0.28, 0.32), (0.22, 0.34), (0.26, 0.10), (0.27, -0.10)], 4)))
    S(side, '#24180e', bev=0.006, amb=0.5, gl=0.1, sh=0.0, ol=0.0014)
    curls = [(u, v, 0.06) for (u, v) in ((-0.30, -0.38), (-0.20, -0.47), (-0.08, -0.53), (0.05, -0.56), (0.18, -0.55), (0.30, -0.48),
                                         (0.40, -0.38), (0.46, -0.24), (-0.18, -0.38), (-0.04, -0.44), (0.10, -0.46))]
    cm = dots([tuple(Lf([(u, v)])[0]) + (r * s,) for (u, v, r) in curls])
    S(cm, '#24180e', bev=0.006, amb=0.5, gl=0.2, sh=0.25, ol=0.0016)
    cv.over('#5a4030', strokes([arcpts(*Lf([(u, v)])[0], r * s * 0.55, r * s * 0.55, 200, 420, 10) for (u, v, r) in curls], 0.0016) * 0.8)
    for (u, v, w_, sc) in ((0.085, -0.06, 0.20, 1.0), (-0.235, -0.06, 0.15, 0.95)):
        ex, ey = Lf([(u, v)])[0]
        ep = poly(almond(ex, ey, w_ * s, 0.048 * s * sc, tilt=0.004))
        cv.flat(ep, '#f2ece0')
        cv.flat(ell(ex - 0.02 * s, ey + 0.004 * s, 0.034 * s * sc) * ep, '#2a180c')
        cv.flat(ell(ex - 0.02 * s, ey + 0.004 * s, 0.014 * s * sc) * ep, '#0c0604')
        cv.add('#ffffff', ell(ex - 0.028 * s, ey - 0.005 * s, 0.008 * s) * ep * 0.8)
        cv.over(LINE, edge(ep, 0.0018))
        cv.over(LINE, strokes([arcpts(ex, ey - 0.002, w_ * s * 0.52, 0.03 * s, 200, 340, 10)], 0.0026))
        cv.over('#7a4a34', strokes([arcpts(ex, ey + 0.001, w_ * s * 0.52, 0.075 * s, 205, 335, 10)], 0.0014) * 0.6)
        cv.over('#1c120a', brush([(ex - w_ * s * 0.62, ey - 0.095 * s), (ex, ey - 0.13 * s), (ex + w_ * s * 0.62, ey - 0.11 * s)], 0.0055, 0.3))
    cv.over(LINE, strokes([Lf(cr([(-0.10, -0.06), (-0.15, 0.07), (-0.22, 0.17), (-0.18, 0.21), (-0.10, 0.21), (-0.05, 0.18)], 4, False))], 0.0022))
    cv.mul(blur(poly(Lf([(-0.08, -0.04), (-0.02, 0.17), (-0.09, 0.19)])), 0.004), 0.18)
    lips = poly(Lf(cr([(-0.23, 0.33), (-0.12, 0.315), (0.04, 0.325), (-0.04, 0.365), (-0.17, 0.36)], 4)))
    cv.flat(lips, '#a85a48')
    cv.over(LINE, strokes([Lf(cr([(-0.23, 0.33), (-0.12, 0.338), (0.04, 0.325)], 4, False))], 0.0022))
    # high red collar, densely embroidered with gold oak and laurel leaves
    collar = poly([(0.432, 0.335), (0.452, 0.328), (0.478, 0.35), (0.50, 0.372), (0.522, 0.35), (0.548, 0.328), (0.568, 0.335),
                   (0.578, 0.43), (0.50, 0.448), (0.422, 0.43)])
    S(collar, RED, bev=0.012, amb=0.6, gl=0.1, sh=0.35)
    lv = []
    for xs in (False, True):
        for path in (cr([(0.438, 0.345), (0.455, 0.338), (0.48, 0.36), (0.495, 0.38)], 3, False),
                     cr([(0.43, 0.42), (0.46, 0.43), (0.495, 0.435)], 3, False)):
            for (x, y, a) in path_points(path, 0.011):
                for sgn in (-1, 1):
                    p = leaf_pts(x, y, 0.013, 0.0055, a + sgn * 0.75 + (math.pi if sgn < 0 else 0))
                    lv.append(mirror(p) if xs else p)
        sprig = [(0.448, 0.395), (0.468, 0.39)]
        for (x, y) in sprig:
            p = leaf_pts(x, y, 0.016, 0.007, -0.6)
            lv.append(mirror(p) if xs else p)
    S(polys(lv) * collar, GOLD, bev=0.002, amb=0.7, gl=0.5, sh=0.2, ol=0.0)
    cv.over(LINE, strokes([[(0.50, 0.372), (0.50, 0.445)]], 0.0022))
    stock = poly([(0.48, 0.345), (0.52, 0.345), (0.50, 0.37)])
    S(stock, WHITE, bev=0.004, amb=0.75, sh=0.2, ol=0.0016)
    hand_l = poly(cr([(0.25, 0.895), (0.30, 0.895), (0.305, 0.93), (0.28, 0.955), (0.255, 0.94)], 4))
    S(hand_l, SKIN, bev=0.01, amb=0.65, sh=0.3)
    # varnish: warm glaze and fine craquelure
    cv.img = np.clip(cv.img * np.array([1.02, 0.99, 0.92], np.float32), 0, 1)
    plaster(cv, rng, amt=0.03, cracks=14, col='#1a120a', pits=40)
    return fin(cv)


# ====================================================================== civilizations: flag emblem (white on black) + button
def civ_finish(cv, layers, field, field2, cuts=(), cut_col='#2a1a10'):
    """layers: [(mask, colour)] painted white in flag mode; cuts: masks painted black (flag) or as dark lines (button)."""
    if MODE == 'flag':
        cv.fill('#000000')
        for m, col in layers:
            cv.flat(m, '#ffffff')
        for m in cuts:
            cv.flat(m, '#000000')
        return fin(cv)
    cv.fill(rgrad(0.42, 0.38, 0.8, field2, field))
    allm = np.clip(union(*[m for m, c in layers]), 0, 1)
    cv.mul(blur(shift(allm, 0.012, 0.02), 0.02), 0.45)
    for m, col in layers:
        cv.shape(m, col, bevel=0.02, gloss=0.4, shadow=0, outline=0.6, ow=0.008, ambient=0.5)
    for m in cuts:
        cv.over(cut_col, m * allm * 0.85)
    return fin(cv, 'bronze')


def bolnisi_cross(cx, cy, r, w0, w1):
    arms = []
    for a in (0, 90, 180, 270):
        half = []
        half.append((-w0 * 0.5, w0))
        for t in np.linspace(0, 1, 12):
            rr = w0 + (r - w0) * t
            ww = w0 + (w1 - w0) * t ** 2.4
            half.append((rr, ww))
        pts = [(rr, -ww) for rr, ww in half] + [(r * 0.94, 0)] + [(rr, ww) for rr, ww in half[::-1]]     # slightly hollow end
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        arms.append([(cx + u * ca - v * sa, cy + u * sa + v * ca) for u, v in pts])
    return union(polys(arms), rect(cx - w0 * 1.02, cy - w0 * 1.02, cx + w0 * 1.02, cy + w0 * 1.02))


def hz_georgia():
    cv = Canvas(6201)
    cross = bolnisi_cross(0.5, 0.5, 0.38, 0.075, 0.20)
    return civ_finish(cv, [(cross, '#f6f2ec')], '#994d59', '#bd6e7a')


def hz_hungary():
    cv = Canvas(6202)
    bar = rect(0.462, 0.11, 0.538, 0.70)
    top = rect(0.36, 0.215, 0.64, 0.285)
    low = rect(0.285, 0.37, 0.715, 0.44)
    hill_c = ell(0.5, 0.80, 0.12, 0.115) * (YN < 0.89)
    hills_s = union(ell(0.325, 0.85, 0.105, 0.085), ell(0.675, 0.85, 0.105, 0.085)) * (YN < 0.89)
    mound = union(hill_c, hills_s)
    cross = union(bar, top, low)
    cuts = [sub(grow(hill_c, 0.018), hill_c) * hills_s]
    return civ_finish(cv, [(mound, '#f6f2ec'), (cross, '#f6f2ec')], '#5bb373', '#7fcc94', cuts, '#2a5a3a')


def hz_venice():
    cv = Canvas(6203)
    s_ = 0.58
    lp = lion_parts(0.5435, 0.535, s_)
    lion = union(polys(lp['body']), polys(lp['wing']))
    book = poly(lp['book'])
    hx_, hy_, hr = lp['halo']
    halo = sub(ring(hx_, hy_, hr, hr, 0.032), grow(lion, 0.022))
    cuts = [strokes(lp['cuts'][:4], 0.016) * lion, sub(grow(book, 0.014), book) * lion, strokes(lp['cuts'][4:], 0.016) * book,
            ell(lp['eye'][0], lp['eye'][1], 0.016)]
    return civ_finish(cv, [(halo, '#f2c440'), (book, '#f8f2e4'), (lion, '#f2c440')], '#d94d73', '#ee7a98', cuts, '#7a1a2a')


def hz_huns():
    cv = Canvas(6204)
    gx, gy = 0.54, 0.555
    limbs, ears, string, grip = bow_parts(gx, gy, 0.36, 0.28, 0.13, 0.065, 0.062, vertical=False)
    bow = union(polys(limbs), polys(ears))
    strm = strokes([string[1:3]], 0.022)
    shaft = strokes([[(gx, gy + 0.20), (gx, gy - 0.30)]], 0.026)
    head = poly([(gx - 0.045, gy - 0.27), (gx, gy - 0.40), (gx + 0.045, gy - 0.27), (gx, gy - 0.29)])
    fl = polys([[(gx - 0.012, gy + 0.10), (gx - 0.05, gy + 0.14), (gx - 0.05, gy + 0.24), (gx - 0.012, gy + 0.20)],
                [(gx + 0.012, gy + 0.10), (gx + 0.05, gy + 0.14), (gx + 0.05, gy + 0.24), (gx + 0.012, gy + 0.20)]])
    arrow = union(shaft, head, fl)
    cuts = [sub(grow(arrow, 0.016), arrow) * bow]
    return civ_finish(cv, [(bow, '#1a1612'), (strm, '#1a1612'), (arrow, '#1a1612')], '#a69966', '#c4b884', cuts, '#a69966')


def hz_mapuche():
    cv = Canvas(6205)
    rg = ring(0.5, 0.5, 0.345, 0.345, 0.06)
    crs = strokes(kultrun_lines(0.5, 0.5, 0.33, 0.24), 0.048)
    dd = [(0.5 + 0.17 * math.cos(math.radians(a)), 0.5 + 0.17 * math.sin(math.radians(a)), 0.042) for a in (45, 135, 225, 315)]
    em = union(rg, crs, dots(dd))
    return civ_finish(cv, [(em, '#f6f6f8')], '#0073cc', '#2a96e8')


def hz_shawnee():
    cv = Canvas(6206)
    st = star(0.64, 0.355, 0.20, 5, 0.46, rot=-math.pi / 2 - 0.25)
    tails = polys([taper([(0.57, 0.46), (0.42, 0.62), (0.20, 0.82)], 0.10, 0.10),
                   taper([(0.66, 0.52), (0.55, 0.70), (0.38, 0.88)], 0.07, 0.12),
                   taper([(0.50, 0.38), (0.32, 0.47), (0.13, 0.62)], 0.07, 0.12)])
    em = union(st, tails)
    cuts = [sub(grow(st, 0.018), st) * tails]
    return civ_finish(cv, [(tails, '#f8b878'), (st, '#f8b878')], '#4d734d', '#6a926a', cuts, '#2a4a2a')


def hz_haiti():
    cv = Canvas(6207)
    top = 0.43
    trunk = poly(cr([(0.468, 0.82), (0.532, 0.82), (0.522, 0.62), (0.516, top), (0.484, top), (0.478, 0.62)], 3))
    fr = []
    for dx in (-1, 1):
        for (mx, my, tx, ty, w) in ((0.10, -0.20, 0.17, -0.25, 0.058), (0.15, -0.10, 0.31, -0.03, 0.064), (0.12, 0.0, 0.25, 0.17, 0.06)):
            fr.append(brush(cr([(0.5 + dx * 0.012, top + 0.01), (0.5 + dx * mx, top + my), (0.5 + dx * tx, top + ty)], 6, False), w, 0.18))
    fronds = Z()
    fcuts = Z()
    for m in fr:
        fcuts = np.maximum(fcuts, sub(grow(m, 0.014), m) * fronds * (YN < top - 0.005))
        fronds = np.maximum(fronds, m)
    fronds = np.clip(fronds - fcuts, 0, 1)
    cx, by, k = 0.5, top - 0.085, 1.22
    cap = poly(cr([(cx + k * u, by + k * v) for (u, v) in ((-0.052, 0.0), (-0.056, -0.05), (-0.035, -0.105), (0.01, -0.13), (0.05, -0.12),
                                                         (0.066, -0.085), (0.05, -0.075), (0.038, -0.095), (0.015, -0.09), (0.045, -0.045),
                                                         (0.05, 0.0))], 3))
    ground = union(rect(0.27, 0.82, 0.73, 0.87), ell(0.5, 0.82, 0.23, 0.022))
    palm = union(trunk, fronds)
    cuts = [sub(grow(cap, 0.02), cap) * palm, strokes([[(0.46, y), (0.54, y)] for y in (0.56, 0.69)], 0.012) * trunk,
            strokes([[(cx - 0.065, by - 0.027), (cx + 0.06, by - 0.027)]], 0.012) * cap]
    return civ_finish(cv, [(ground, '#e02828'), (palm, '#e02828'), (cap, '#e02828')], '#7340bf', '#9566d8', cuts, '#3a1a6a')


def hz_gran_colombia():
    cv = Canvas(6208)
    xs = (0.42, 0.46, 0.50, 0.54, 0.58)
    bundle = rect(0.405, 0.30, 0.595, 0.80)
    heads = polys([[(x - 0.022, 0.30), (x, 0.17 - 0.03 * (x == 0.5) - 0.015 * (abs(x - 0.5) < 0.05)), (x + 0.022, 0.30)] for x in xs])
    axe = poly(cr([(0.595, 0.33), (0.66, 0.30), (0.72, 0.27), (0.735, 0.36), (0.72, 0.45), (0.66, 0.42), (0.595, 0.40)], 3))
    horns = union(polys([taper([(0.205, 0.62), (0.23, 0.72), (0.31, 0.79), (0.40, 0.80)], 0.11, 0.15),
                         taper([(0.795, 0.62), (0.77, 0.72), (0.69, 0.79), (0.60, 0.80)], 0.11, 0.15)]),
                  Z())
    em = union(bundle, heads, axe, horns)
    cuts = [strokes([[(x, 0.30), (x, 0.80)] for x in (0.44, 0.48, 0.52, 0.56)], 0.010) * bundle,
            sub(grow(bundle, 0.014), bundle) * union(horns, axe)]
    bands = rect(0.39, 0.665, 0.61, 0.735)                  # the ribbon tying the bundle at its foot
    cuts.append(edge(bands, 0.012) * em)
    return civ_finish(cv, [(em, '#1a2a80'), (bands, '#1a2a80')], '#e0cc70', '#f0e090', cuts, '#e0cc70')


# ====================================================================== registry
PORTRAITS = ['hz_tamar', 'hz_matthias', 'hz_dandolo', 'hz_attila', 'hz_lautaro', 'hz_tecumseh', 'hz_toussaint', 'hz_bolivar']
CIVS = ['hz_georgia', 'hz_hungary', 'hz_venice', 'hz_huns', 'hz_mapuche', 'hz_shawnee', 'hz_haiti', 'hz_gran_colombia']
ICONS = {k: globals()[k] for k in PORTRAITS + CIVS if k in globals()}
# 64 px leader buttons: (left, top, size) in 352 x 452 picture pixels
PORTRAIT_BUTTON_CROP = {
    'hz_tamar': (95, 18, 163),
    'hz_matthias': (95, 55, 181),
    'hz_dandolo': (51, 22, 199),
    'hz_attila': (74, 59, 203),
    'hz_lautaro': (90, 54, 172),
    'hz_tecumseh': (77, 59, 199),
    'hz_toussaint': (81, 23, 190),
    'hz_bolivar': (92, 50, 172),
}
