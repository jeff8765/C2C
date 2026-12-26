"""The light and the finish of the scene painter (used by paint.py, December 2026).

shape()   one solid piece: rounded form + bevel, warm key light from the upper left, cool sky light and a little bounce from
          below, highlight, contour in the colour of the piece, soft cast shadow.  Works only inside the window it covers.
finish()  the last step of a picture.  Icons: light and colour.  Splash, event and portrait pictures: bright things glow, the
          picture is smoothed ALONG its shapes and sharpened across them, and is then painted with brush strokes in three
          sizes; a stroke has one colour, bristle marks and ragged ends, follows the shapes and never leaves the patch of
          colour it belongs to, so outlines, faces and letters stay sharp.  A gentle colour grade ends it.
over(), add(), mul()   the compositing of paint.Canvas as compiled loops.
"""
import math
import numpy as np
import cv2
from paint_loops import over, add, mul, _window, _under, _flat, _lit, _along, _strokes, _rim, _dist          # noqa: F401

cv2.setNumThreads(1)


# ------------------------------------------------------------------------------------------------------- compositing
def gauss(a, s):
    """Gaussian blur with sigma s (pixels); large sigmas on a smaller copy."""
    if s < 0.25:
        return a
    if s > 9:
        k = int(min(16, s / 4))
        h, w = a.shape[:2]
        if min(h, w) > 4 * k:
            t = cv2.resize(a, (max(2, w // k), max(2, h // k)), interpolation=cv2.INTER_AREA)
            t = gauss(t, s / k)
            return cv2.resize(t, (w, h), interpolation=cv2.INTER_LINEAR)
    n = int(2 * round(3.2 * s) + 1)
    return cv2.GaussianBlur(a, (n, n), s, borderType=cv2.BORDER_REPLICATE)


# -------------------------------------------------------------------------------------------------------- one solid piece
def blocky(m):
    """0 for a round, grown form (head, hill, tree), 1 for a built one with straight sides (wall, box, roof): the share of
    the outline that runs in its four commonest directions."""
    gx = cv2.Sobel(m, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(m, cv2.CV_32F, 0, 1, ksize=3)
    g = np.sqrt(gx * gx + gy * gy)
    k = g > 0.8
    if int(k.sum()) < 12:
        return 1.0
    a = (np.arctan2(gy[k], gx[k]) / (2 * math.pi) * 36 + 36).astype(np.int32) % 36
    h = np.bincount(a, weights=g[k], minlength=36)
    h = h + 0.5 * (np.roll(h, 1) + np.roll(h, -1))
    t = 0.0
    for _ in range(4):
        i = int(h.argmax())
        t += h[i]
        h[[(i - 1) % 36, i, (i + 1) % 36]] = 0
    q = t / g[k].sum()                               # 0.22 for a circle, 0.75 to 1 for a polygon
    return float(np.clip((q - 0.40) / 0.32, 0, 1))


def oval(m):
    """is the mask a plain ellipse? (its area against that of the ellipse with the same moments)"""
    q = cv2.moments(m)
    if q['m00'] < 20:
        return False
    d = (q['mu20'] * q['mu02'] - q['mu11'] ** 2) / q['m00'] ** 2
    return d > 0 and abs(q['m00'] / (4 * math.pi * math.sqrt(d)) - 1) < 0.012


def distance(m):
    """(distance from the edge in fractions of a pixel, its largest value) for the inside of a mask with soft edges.  Whole-pixel distances
    show as ripples in the light along every edge that is not exactly straight up or across."""
    e = np.empty(m.shape, np.float32)
    if _rim(m, e) == 0:                              # no edge inside the window
        d = cv2.distanceTransform((m > 0.5).astype(np.uint8), cv2.DIST_L2, cv2.DIST_MASK_PRECISE)
        return d, float(d.max())
    ys, xs = np.nonzero(e >= 0)
    lab = np.full(m.shape, -1, np.int32)
    lab[ys, xs] = np.arange(len(ys), dtype=np.int32)
    top = _dist(m, lab, ys.astype(np.int32), xs.astype(np.int32), e[ys, xs], e)
    return e, float(top)


def shape(img, m, col, U, mode, bevel, depth, gloss, shadow, outline, sh_off, sh_blur, ambient, grad, ow, LIGHT):
    H, W = m.shape
    # plain numbers: a numpy scalar from a scene would turn the 32-bit pictures into 64-bit ones
    bevel, depth, gloss, shadow, outline, sh_blur, ambient, grad, ow = [float(q or 0) for q in (bevel, depth, gloss, shadow, outline, sh_blur, ambient, grad, ow)]
    sh_off = (float(sh_off[0]), float(sh_off[1]))
    ya, yb, xa, xb, mx = _window(m, 0.004)
    if yb < 0 or mx <= 0.01:
        return
    big = mode in ('splash', 'event', 'portrait')
    pad = int(U * max(3.4 * sh_blur + 1.6 * max(abs(sh_off[0]), abs(sh_off[1])) if shadow else 0, 3 * ow if outline else 0, 0.004)) + 3
    y0, y1 = max(0, ya - pad), min(H, yb + 1 + pad)
    x0, x1 = max(0, xa - pad), min(W, xb + 1 + pad)
    m = np.ascontiguousarray(m[y0:y1, x0:x1], np.float32)
    v = img[y0:y1, x0:x1]
    h, w = m.shape
    whole = col.ndim == 3
    base = np.ascontiguousarray(col[y0:y1, x0:x1], np.float32) if whole else np.asarray(col, np.float32).reshape(1, 1, 3)
    mean = (cv2.mean(base, (m > 0.5).astype(np.uint8))[:3] if whole else base[0, 0])

    if shadow or outline:
        sm = om = m
        if shadow:                                   # tight and dark at the contact, wide and soft further out
            dx, dy = sh_off[0] * U, sh_off[1] * U
            M = lambda f: cv2.warpAffine(m, np.float32([[1, 0, dx * f], [0, 1, dy * f]]), (w, h), flags=cv2.INTER_LINEAR)
            sm = 0.55 * gauss(M(0.6), 0.45 * sh_blur * U) + 0.55 * gauss(M(1.35), 1.15 * sh_blur * U)
        if outline:
            om = gauss(m, ow * 0.6 * U)
        oc = [min(1.0, 0.20 * float(mean[i]) + (0.015, 0.012, 0.03)[i]) for i in range(3)]
        _under(v, sm, om, float(shadow), float(outline) * (0.62 if big else 0.95), oc[0], oc[1], oc[2])
    top, bot = float(ya - y0), float(yb - y0)
    g0, g1 = 1.0 + grad, 1.0 - grad
    if not bevel:
        _flat(v, m, base, not whole, g0, g1, top, bot)
        return
    d, thick = distance(m)
    wb = max(1.0, abs(bevel) * U)
    # the bevel: steeper at the very edge than a sine, flat sooner
    q = np.minimum(d / wb, 1)
    hb = (wb * 0.9 * depth) * (0.72 * np.sin(q * (math.pi / 2)) + 0.28 * (1 - (1 - q) ** 4))
    hb = gauss(hb.astype(np.float32), max(0.8, U * 0.0032))
    # the form: rounded pieces swell towards their middle
    if thick > 1.35 * wb and thick > 0.012 * U:
        form = 0.62 * (1 - blocky(m))
        if form > 0.03 and wb < 0.40 * thick and oval(m):
            form *= max(0.0, (wb / thick - 0.15) / 0.25)                             # a disc with a narrow bevel is a plate or a clock face, not a ball
        if form > 0.03:
            q = np.minimum(d / thick, 1)
            hb = hb + (form if depth >= 0 else -form) * gauss((thick * (1 - (1 - q) ** 2)).astype(np.float32), 0.20 * thick)
    gx = cv2.Sobel(hb, cv2.CV_32F, 1, 0, ksize=3, scale=0.125)
    gy = cv2.Sobel(hb, cv2.CV_32F, 0, 1, ksize=3, scale=0.125)
    lx, ly = LIGHT
    ln = math.sqrt(lx * lx + ly * ly + 0.75 * 0.75)
    _lit(v, m, base, not whole, g0, g1, top, bot, gx, gy, lx / ln, ly / ln, 0.75 / ln, float(ambient), float(gloss))


# ------------------------------------------------------------------------------------------------------------ finish
def lum(a):
    return a[..., 0] * 0.30 + a[..., 1] * 0.59 + a[..., 2] * 0.11


def flow(img, s_in, s_out, seed=5):
    """Direction field that runs along the shapes; where the picture is empty it follows calm, slightly curved strokes."""
    H, W = img.shape[:2]
    g = gauss(lum(img), s_in)
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3, scale=0.125)
    gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3, scale=0.125)
    E, F, G = gauss(gx * gx, s_out), gauss(gx * gy, s_out), gauss(gy * gy, s_out)
    rng = np.random.default_rng(seed)
    n = cv2.resize(rng.random((5, 7)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    th = -0.22 + 0.9 * (n - 0.5)                     # radians from the horizontal
    e0 = 6e-5
    cx, cy = np.cos(th), np.sin(th)
    E = E + e0 * cy * cy
    F = F - e0 * cx * cy
    G = G + e0 * cx * cx
    phi = 0.5 * np.arctan2(2 * F, E - G)             # direction of the gradient
    an = np.sqrt((E - G) ** 2 + 4 * F * F) / (E + G + 1e-9)
    return (-np.sin(phi)).astype(np.float32), np.cos(phi).astype(np.float32), an.astype(np.float32)


def shock(img, tx, ty, s):
    """Sharpens across the edges: every pixel takes the lighter or the darker side of the nearest edge."""
    g = gauss(lum(img), s)
    S = lambda a, x, y: cv2.Sobel(a, cv2.CV_32F, x, y, ksize=3, scale=0.125)
    d1 = S(g, 1, 0) * ty - S(g, 0, 1) * tx
    d2 = S(d1, 1, 0) * ty - S(d1, 0, 1) * tx
    k = np.clip(d2 * 260.0, -1, 1)
    e3 = np.ones((3, 3), np.uint8)
    a = np.abs(k)[..., None] * 0.55
    return img * (1 - a) + np.where((k < 0)[..., None], cv2.dilate(img, e3), cv2.erode(img, e3)) * a


def curve(img, con=0.12, warm=0.5, sat=1.10):
    """Gentle S-curve and split toning: lights a little warmer, shadows a little cooler."""
    l = lum(img)[..., None]
    s = l + con * (l - 0.5) * (1 - np.abs(2 * l - 1)) * 2
    img = img * (s + 0.02) / (l + 0.02)
    img = img + warm * l * (1 - l) * (l - 0.45) * np.float32([0.16, 0.05, -0.14])
    g = lum(img)[..., None]
    return np.clip(g + (img - g) * sat, 0, 1).astype(np.float32)


_TEX = []


def bristles():
    """The marks that the hairs of a brush leave: streaks along the stroke (columns), different across it (rows)."""
    if not _TEX:
        rng = np.random.default_rng(3)
        a = cv2.GaussianBlur(rng.random((256, 512)).astype(np.float32), (0, 0), sigmaX=60, sigmaY=1.1, borderType=cv2.BORDER_REFLECT)
        b = cv2.GaussianBlur(rng.random((256, 512)).astype(np.float32), (0, 0), sigmaX=26, sigmaY=4.0, borderType=cv2.BORDER_REFLECT)
        t = (a - a.mean()) / a.std() + 0.8 * (b - b.mean()) / b.std()
        _TEX.append(np.clip(0.5 + 0.24 * t, 0, 1).astype(np.float32))
    return _TEX[0]


LAYERS = ((30, 104, 15, 0.80, 0.034), (15, 58, 8.5, 0.62, 0.030), (7.5, 30, 5.2, 0.42, 0.026))    # width, length, distance, cover, variation


def broken(img, U, busy, rng):
    """Broken colour: a painter never fills a wall, a field or a floor with one tone.  Large quiet areas get slow changes of light and
    a little warmth or coolness; places with much to see (busy) stay as they are."""
    H, W = img.shape[:2]

    def slow(*cells):
        t, amp, tot = np.zeros((H, W), np.float32), 1.0, 0.0
        for c in cells:
            g = rng.normal(0, 1, (int(H / U * c) + 3, int(W / U * c) + 3)).astype(np.float32)
            t += amp * cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC)
            tot += amp * amp
            amp *= 0.62
        return t / math.sqrt(tot)
    q = np.clip(1.15 - 1.5 * gauss(busy, 0.012 * U), 0, 1)
    l = lum(img)
    a = q * (0.042 + 0.050 * np.clip(1 - 1.6 * l, 0, 1))
    v = slow(2.2, 5.0, 11.0, 23.0) * a
    w = slow(1.7, 4.0, 9.0) * a * 0.55
    return img * (1 + v[..., None] + w[..., None] * np.float32([1.0, 0.1, -1.1]))


def finish(img, U, mode, layers=LAYERS, sig=0.060, relief=0.055):
    img = np.clip(img, 0, 1).astype(np.float32)
    H, W = img.shape[:2]
    rng = np.random.default_rng(77)
    if mode == 'icon':
        n = cv2.resize(rng.random((H // 3, W // 3)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) - 0.5
        img = np.clip(img + 0.022 * n[..., None], 0, 1)
        b = np.clip(img - 0.72, 0, 1)
        img = 1 - (1 - img) * (1 - 0.45 * np.clip(gauss(b, 0.03 * U), 0, 1))
        return curve(img, 0.14, 0.45)
    k = U / 960.0
    # -- light first: bright things glow
    b = np.clip(img - 0.70, 0, 1)
    glow = 0.55 * gauss(b, 0.012 * U) + 0.65 * gauss(b, 0.05 * U)
    img = 1 - (1 - img) * (1 - np.clip(0.55 * glow, 0, 1))
    # -- smooth along the shapes, sharpen across them
    for it in range(2):
        tx, ty, an = flow(img, 1.0 * k, 3.2 * k)
        img = _along(img, tx, ty, int(round(5 * k)) + 1, 0.10)
        img = np.clip(shock(img, tx, ty, 1.1 * k), 0, 1).astype(np.float32)
    # -- brush strokes: broad ones first, finer ones over them
    ref = img
    out, hgt = ref.copy(), np.full((H, W), 0.5, np.float32)
    tx, ty, an = flow(ref, 1.6 * k, 5.0 * k)
    tex = bristles()
    # how much there is to see at each place: calm skies and walls get few, broad and quiet strokes, small forms the fine brush
    q = lum(ref)
    q = np.abs(cv2.Sobel(q, cv2.CV_32F, 1, 0, ksize=3, scale=0.25)) + np.abs(cv2.Sobel(q, cv2.CV_32F, 0, 1, ksize=3, scale=0.25))
    busy = np.clip(gauss(q, 9.0 * k) * 26.0 * k, 0, 1) ** 0.7
    ref = np.clip(broken(ref, U, busy, np.random.default_rng(78)), 0, 1).astype(np.float32)
    out = ref.copy()
    calm = gauss(rng.random((H // 40 + 2, W // 40 + 2)).astype(np.float32), 2.0)
    calm = cv2.resize((calm - calm.mean()) / (calm.std() + 1e-6), (W, H), interpolation=cv2.INTER_CUBIC) * 0.30              # their direction wanders a little round the horizontal
    for il, (width, length, gap, op, jit) in enumerate(layers):
        g = gap * k
        nx, ny = int(W / g) + 1, int(H / g) + 1
        n = nx * ny
        X = ((np.arange(n) % nx + rng.random(n)) * g).astype(np.float32)
        Y = ((np.arange(n) // nx + rng.random(n)) * g).astype(np.float32)
        ix, iy = np.clip(X, 0, W - 1).astype(int), np.clip(Y, 0, H - 1).astype(int)
        bz = busy[iy, ix]
        th = np.arctan2(ty[iy, ix], tx[iy, ix]) + rng.normal(0, 0.20, n) * (1.2 - an[iy, ix])
        w1 = np.clip(1 - 2.5 * bz, 0, 1)                                              # calm places: the wandering direction
        t2 = calm[iy, ix] + rng.normal(0, 0.14, n)
        th = np.arctan2(np.sin(2 * th) * (1 - w1) + np.sin(2 * t2) * w1, np.cos(2 * th) * (1 - w1) + np.cos(2 * t2) * w1) / 2
        jt = jit * (0.40 + 0.60 * bz)[:, None]
        col = ref[iy, ix] * (1 + rng.normal(0, 1, (n, 1)) * jt + rng.normal(0, 0.45, (n, 1)) * jt * np.float32([1.0, 0.1, -1.0]))
        sz = (0.75 + 0.5 * rng.random(n)) * ((1.7 - 0.7 * bz) if il == 0 else 1.0)
        o = rng.permutation(n)
        if il:                                                                        # the finer brushes only where they have something to do
            o = o[rng.random(n) < np.clip((0.22, 0.04)[il - 1] + 1.15 * bz[o], 0, 1)]
        _strokes(out, hgt, ref, X[o], Y[o], th[o].astype(np.float32), (0.5 * length * k * sz[o]).astype(np.float32),
                 (0.5 * width * k * sz[o]).astype(np.float32), col[o].astype(np.float32), rng.integers(0, tex.size, len(o)), tex, op, sig,
                 rng.normal(0, 0.22, len(o)).astype(np.float32))
    gx = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, ksize=3, scale=0.125)
    gy = cv2.Sobel(hgt, cv2.CV_32F, 0, 1, ksize=3, scale=0.125)
    rel = np.clip(-(gx * 0.62 + gy * 0.78) * 9.0 * k, -1, 1)
    out = out * (1 + relief * rel * (0.30 + 0.70 * busy) * (0.35 + 0.65 * np.clip(lum(out) * 2.2, 0, 1)))[..., None]
    return curve(np.clip(out, 0, 1), 0.16, 0.6)
