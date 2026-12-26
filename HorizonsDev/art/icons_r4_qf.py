"""Horizons round 4 "Curiosities", batch QF (follies): 12 World / National Wonders.

One scene function per wonder renders both the 64 px button (icon mode) and the 720 x 480 splash; the people,
animals and extra scenery the splash requests ask for live under `if WIDE:`.
World Wonders finish with fin(cv, 'gold', 'gold'); the two National Wonders (Ornamental Hermitage, Big Duck) with
fin(cv, 'silver', 'silver').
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


# ============================================================== mask batches (one mask for many pieces)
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


def bez(p0, p1, p2, n=24):
    out = []
    for i in range(n + 1):
        t = i / n
        out.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                    (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]))
    return out


def blade(path, w0, w1=0.0):
    """Tapering ribbon along a polyline (leaves, sleeves, jets). Width goes w0 -> w1."""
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
    return poly(left + right[::-1])


def dist(x, y):
    return np.sqrt((XN - x) ** 2 + (YN - y) ** 2)


# ============================================================== backgrounds and textures
def sky2(cv, top, bottom, horizon=0.76, cl='#ffffff', clouds=0.35, scale=5):
    cv.fill(vgrad(top, bottom, 0.0, horizon))
    if clouds:
        n = noise(cv.rng, scale, 3)
        cv.over(cl, np.clip((n - 0.55) * 2.4, 0, 1) * clouds * np.clip(1.15 - YN / max(horizon, 0.01), 0, 1))


def sky2(cv, top, bottom, horizon=0.76, cl='#ffffff', clouds=0.35, scale=5):  # noqa: F811  (December 2026: the older one above stays as reference)
    KS.free_sky(cv, top, bottom, horizon=horizon, cl=cl, clouds=clouds, ns=scale)


def masonry(col, x0, y0, bw, bh, joint=0.12, jit=0.12, jcol=None):
    """Colour image of coursed blocks (stone, brick): staggered rows, a little brightness jitter, dark joints."""
    r = np.floor((YN - y0) / bh)
    off = (r % 2) * 0.5 * bw
    c = np.floor((XN - x0 + off) / bw)
    j = np.mod(np.sin(r * 12.9898 + c * 78.233) * 43758.5453, 1.0)
    img = full3(col) * (1 - jit + 2 * jit * j)[..., None]
    fy = np.mod((YN - y0) / bh, 1.0)
    fx = np.mod((XN - x0 + off) / bw, 1.0)
    jt = ((fy < joint) | (fx < joint * bh / bw)).astype(np.float32)
    jt = ndi.gaussian_filter(jt, 0.6 * U / 384.0)[..., None]
    jc = C(jcol) if jcol else C(col) * 0.6
    return np.clip(img * (1 - jt) + jc * jt, 0, 1).astype(np.float32)


def pebbles(rng, x0, y0, x1, y1, r, cols, relief=1.0, mortar='#6a5a48', fill=1.3, jit=0.16, seam=0.5):
    """Colour image of a cobbled / pebble-dashed / mosaic surface over the box: Voronoi pebbles of radius ~r, each a
    random colour of cols, lit from the top left, with mortar between. Low relief + light mortar = mosaic."""
    n = max(4, int((x1 - x0) * (y1 - y0) / (r * r) * fill))
    px = x0 + (x1 - x0) * rng.random(n)
    py = y0 + (y1 - y0) * rng.random(n)
    ix = np.clip((X0 + px * U).astype(int), 0, W - 1)
    iy = np.clip((py * U).astype(int), 0, H - 1)
    seeds = np.ones((H, W), bool)
    seeds[iy, ix] = False
    lab = np.zeros((H, W), np.int32)
    lab[iy, ix] = np.arange(n)
    d, inds = ndi.distance_transform_edt(seeds, return_indices=True)
    idx = lab[inds[0], inds[1]]
    rp = r * U
    h = np.sqrt(np.clip(1 - (d / rp) ** 2, 0, 1)).astype(np.float32)
    pal = np.array([C(c) for c in cols], np.float32)
    pc = pal[rng.integers(0, len(cols), n)] * (1 - jit + 2 * jit * rng.random((n, 1))).astype(np.float32)
    col = pc[idx]
    gy, gx = np.gradient(h)
    k = rp * 0.9 * relief
    nx, ny = -gx * k, -gy * k
    lam = (nx * -0.5 + ny * -0.65 + 0.58) / np.sqrt(nx * nx + ny * ny + 1)
    shade = 0.5 + 0.8 * np.clip(lam, 0, 1.3)
    out = col * shade[..., None]
    edge = ((np.diff(idx, axis=0, prepend=idx[:1]) != 0) | (np.diff(idx, axis=1, prepend=idx[:, :1]) != 0)).astype(np.float32)
    edge = np.clip(ndi.gaussian_filter(edge, 0.7 * U / 384.0) * 2.0, 0, 1) * seam
    m = np.clip(np.clip(h * 4, 0, 1) - edge, 0, 1)[..., None]
    out = out * m + C(mortar) * (1 - m)
    return np.clip(out, 0, 1).astype(np.float32)


def sparkle(cv, x, y, s, col='#ffffff', a=1.0):
    m = union(poly([(x - s, y), (x, y - s * 0.13), (x + s, y), (x, y + s * 0.13)], soft=1.0),
              poly([(x, y - s), (x + s * 0.13, y), (x, y + s), (x - s * 0.13, y)], soft=1.0))
    cv.glow(ell(x, y, s * 0.3), col, s * 0.5, 0.8 * a)
    cv.add(col, m * a)


def cypress(cv, x, base, h, col='#2f5a34'):
    m = union(ell(x, base - h * 0.47, h * 0.11, h * 0.47), poly([(x - h * 0.07, base - h * 0.8), (x, base - h * 1.04), (x + h * 0.07, base - h * 0.8)]))
    cv.shape(m, col, bevel=h * 0.06, shadow=0.25, outline=0.45, gloss=0.1)


def umbrella_pine(cv, x, base, s, leaf='#3f6a3a'):
    cv.shape(line([(x, base), (x + s * 0.05, base - s * 0.55), (x + s * 0.02, base - s * 0.8)], s * 0.05), '#6a4a34', bevel=0.004, shadow=0.1, outline=0.35)
    cv.shape(union(ell(x + s * 0.02, base - s * 0.86, s * 0.42, s * 0.12), ell(x - s * 0.17, base - s * 0.8, s * 0.22, s * 0.08),
                   ell(x + s * 0.21, base - s * 0.81, s * 0.24, s * 0.08)), leaf, bevel=0.02, shadow=0.15, outline=0.4, gloss=0.1)


def leafy(cv, x, base, s, leaf='#3f8a3c', trunk='#6a4a30', rng=None, fruit=None):
    """Round deciduous / orchard tree."""
    cv.shape(line([(x, base), (x - s * 0.02, base - s * 0.5)], s * 0.09), trunk, bevel=0.004, shadow=0.15, outline=0.4)
    m = ells([(x, base - s * 0.7, s * 0.3, s * 0.26), (x - s * 0.2, base - s * 0.56, s * 0.2, s * 0.17), (x + s * 0.21, base - s * 0.58, s * 0.2, s * 0.17)])
    cv.shape(m, leaf, bevel=s * 0.12, depth=1.2, shadow=0.25, outline=0.45, gloss=0.1)
    if fruit and rng is not None:
        cv.shape(ells([(x + (rng.random() - 0.5) * s * 0.6, base - s * (0.5 + rng.random() * 0.35), s * 0.03, s * 0.03) for _ in range(7)]) * m,
                 fruit, bevel=0.003, shadow=0, outline=0.3, gloss=0.5)


# ============================================================== people
def fig(cx, base, s, d=1, arm=0, arm2=0, stride=0.0, lean=0.0, slim=1.0):
    """Mask of a person facing d (+1 right / -1 left). arm / arm2 = front / back arm angle in degrees,
    0 = hanging down, 90 = forward, 160 = raised; a tuple (upper, fore) bends the elbow; None omits it.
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


def hat_(cv, kind, col, hx, hy, hr, d=1):
    if kind in ('wig', 'hood') and d:
        KP.wear(cv, kind, hx, hy, hr, d, col, 0.4)
        return
    if kind == 'cap':          # peaked cap / kepi
        m = union(rrect(hx - hr * 0.95, hy - hr * 1.55, hx + hr * 0.95, hy - hr * 0.3, hr * 0.25),
                  poly([(hx + d * hr * 0.1, hy - hr * 0.5), (hx + d * hr * 1.7, hy - hr * 0.32), (hx + d * hr * 0.1, hy - hr * 0.22)]))
    elif kind == 'wide':       # cavalier hat (a plume is added below)
        m = union(ell(hx, hy - hr * 0.7, hr * 2.0, hr * 0.42), ell(hx, hy - hr * 1.1, hr * 0.95, hr * 0.7))
    elif kind == 'top':
        m = union(rect(hx - hr * 0.8, hy - hr * 2.5, hx + hr * 0.8, hy - hr * 0.5), ell(hx, hy - hr * 0.55, hr * 1.5, hr * 0.3))
    elif kind == 'skull':      # biretta / skull cap
        m = union(ell(hx, hy - hr * 0.55, hr * 0.92, hr * 0.62) * band(-1, hy - hr * 0.4), rect(hx - hr * 0.5, hy - hr * 1.45, hx + hr * 0.5, hy - hr * 0.9))
    elif kind == 'white':      # boat-shaped cotton cap
        m = poly([(hx - hr * 1.05, hy - hr * 0.42), (hx + hr * 1.05, hy - hr * 0.42), (hx + hr * 0.8, hy - hr * 1.25), (hx - hr * 0.8, hy - hr * 1.25)])
    elif kind == 'tricorn':
        m = poly([(hx - hr * 1.8, hy - hr * 0.45), (hx, hy - hr * 1.6), (hx + hr * 1.8, hy - hr * 0.45), (hx, hy - hr * 0.8)])
    elif kind == 'han':        # Han court crown: a flat board over a tall cap
        m = union(rect(hx - hr * 0.5, hy - hr * 1.7, hx + hr * 0.5, hy - hr * 0.4), rect(hx - hr * 1.6, hy - hr * 1.95, hx + hr * 1.6, hy - hr * 1.65))
    elif kind == 'guan':       # small official's cap
        m = union(ell(hx, hy - hr * 0.6, hr * 0.8, hr * 0.5) * band(-1, hy - hr * 0.4), rect(hx - hr * 0.25, hy - hr * 1.5, hx + hr * 0.25, hy - hr * 0.8))
    elif kind == 'bun':
        m = ell(hx - d * hr * 0.1, hy - hr * 1.12, hr * 0.42, hr * 0.38)
    elif kind == 'wig':
        m = union(ell(hx - d * hr * 0.25, hy - hr * 0.3, hr * 1.05, hr * 0.85) * band(-1, hy + hr * 0.1), ell(hx - d * hr * 0.95, hy + hr * 0.35, hr * 0.4, hr * 0.45))
    elif kind == 'hood':
        m = sub(ell(hx - d * hr * 0.1, hy - hr * 0.1, hr * 1.3, hr * 1.35), ell(hx + d * hr * 0.35, hy + hr * 0.1, hr * 0.85, hr * 0.95))
    elif kind == 'bonnet':
        m = union(ell(hx - d * hr * 0.3, hy - hr * 0.4, hr * 1.1, hr * 0.9) * band(-1, hy), ell(hx, hy - hr * 0.95, hr * 1.4, hr * 0.32))
    elif kind == 'laurel':
        m = ells([(hx + hr * 1.02 * math.cos(math.radians(190 + k * 20)), hy - hr * 0.1 + hr * 0.85 * math.sin(math.radians(190 + k * 20)), hr * 0.25, hr * 0.15) for k in range(9)])
    else:
        return
    cv.shape(m, col, bevel=0.004, shadow=0, outline=0.35, gloss=0.3)
    if kind == 'wide':
        cv.shape(blade(bez((hx - d * hr * 0.3, hy - hr * 1.3), (hx - d * hr * 1.4, hy - hr * 2.9), (hx - d * hr * 2.6, hy - hr * 1.7), 12), hr * 0.55, hr * 0.12),
                 '#f6f2ea', bevel=0.003, shadow=0, outline=0.3)
    if kind == 'han':
        cv.over('#e8d27a', lines([((hx + k * hr * 0.45, hy - hr * 1.65), (hx + k * hr * 0.45, hy - hr * 1.05)) for k in (-3, -2, 2, 3)], max(0.002, hr * 0.12)))


def face(cv, hx, hy, hr, d=1, mood='smile'):
    """Eyes and mouth, only where the head is big enough to carry them (never on 64 px icons)."""
    if MODE == 'icon' or hr * U < 9:
        return
    ex = hx + d * hr * 0.38
    cv.over('#2a1a14', ells([(ex - hr * 0.2, hy - hr * 0.12, hr * 0.09, hr * 0.12), (ex + hr * 0.24, hy - hr * 0.12, hr * 0.09, hr * 0.12)]) * 0.9)
    if mood == 'o':
        cv.over('#4a1a14', ell(ex + d * hr * 0.04, hy + hr * 0.42, hr * 0.14, hr * 0.18) * 0.9)
    elif mood == 'flat':
        cv.over('#5a2a1c', line([(ex - hr * 0.2, hy + hr * 0.42), (ex + hr * 0.25, hy + hr * 0.38)], max(0.002, hr * 0.09)) * 0.85)
    else:
        cv.over('#5a2a1c', arc(ex + d * hr * 0.03, hy + hr * 0.18, hr * 0.3, hr * 0.24, 20, 160, max(0.002, hr * 0.09)) * 0.9)


def folk(cv, cx, base, s, d=1, top='#4f7a3a', low='#4a3a2c', skin='#d8a882', hair='#3a2a1c', arm=0, arm2=0, stride=0.0,
         lean=0.0, robe=None, hat=None, tilt=0.0, sh=0.25, beard=None, slim=1.0, ol=0.5, belly=0.0, mood=None, collar=None):
    """Coloured person. robe = flare of a long garment to the feet (in `low`); tilt (deg, CCW) bends the upper body at
    the waist; hat = (kind, colour); beard = colour of a long beard. Returns (front hand, head centre, head radius)."""
    m, hand, (hx, hy), hr = fig(cx, base, s, d, arm, arm2, stride, lean, slim)
    m0 = fig(cx, base, s, d, None, None, stride, lean, slim)[0]
    arms = np.clip(m - m0, 0, 1)
    wy = base - s * 0.43
    up = union(m0 * (YN < wy), arms)
    lowm = m0 * (YN >= wy)
    if belly:
        up = union(up, ell(cx + d * s * 0.05, base - s * 0.52, s * 0.15 * belly, s * 0.17 * belly))
    if robe:
        lowm = union(lowm, poly([(cx - s * 0.13, wy - 0.002), (cx + s * 0.13, wy - 0.002), (cx + s * 0.13 * robe, base), (cx - s * 0.13 * robe, base)]))
    if tilt:
        up = rot(up, tilt, cx, wy)
        a = math.radians(tilt)

        def R(px, py):
            return (cx + (px - cx) * math.cos(a) + (py - wy) * math.sin(a), wy - (px - cx) * math.sin(a) + (py - wy) * math.cos(a))
        hx, hy = R(hx, hy)
        if hand is not None:
            hand = R(*hand)
    bv = max(0.003, s * 0.035)
    cv.shape(union(up, lowm), low, bevel=bv, gloss=0.15, shadow=sh, outline=ol)
    cv.shape(up, top, bevel=bv, gloss=0.2, shadow=0, outline=0)
    if collar:
        cv.shape(ell(hx, hy + hr * 1.15, hr * 1.25, hr * 0.42), collar, bevel=0.003, shadow=0, outline=0.3)
    cv.shape(KP.peg_m(hx, hy, hr, d), skin, bevel=bv, gloss=0.2, shadow=0, outline=0.4)
    if not mood:
        KP.peg_face(cv, hx, hy, hr, d, skin, hair)
    if hand is not None:
        cv.shape(KP.hand_at(hand[0], hand[1], s * 0.04), skin, bevel=0.003, shadow=0, outline=0.3)
        if not tilt:
            KP.far_hand_at(cv, cx, base, s, d, arm2, lean, slim, skin)
    if hair:
        cv.shape(KP.peg_hair(hx, hy, hr, d), hair, bevel=0.004, shadow=0, outline=0.3)
    if beard:
        cv.shape(poly([(hx - hr * 0.75, hy + hr * 0.15), (hx + hr * 0.85, hy + hr * 0.15), (hx + d * hr * 0.35, hy + hr * 3.0)]), beard,
                 bevel=0.004, shadow=0, outline=0.35)
    if hat:
        hat_(cv, hat[0], hat[1], hx, hy, hr, d)
    if mood:
        face(cv, hx, hy, hr, d, mood)
    return hand, (hx, hy), hr


# ============================================================== 1. Tomb of Eurysaces the Baker (World)
TRAV = '#efe3c6'


def loaf(cv, cx, cy, rx, ry, cuts=8, steam=False, sh=0.35):
    """Round Roman loaf (panis quadratus): a domed crust scored into wedges, seen a little from above."""
    m = ell(cx, cy, rx, ry) * band(-1, cy + ry * 0.62)
    cv.shape(m, rgrad(cx - rx * 0.35, cy - ry * 0.55, rx * 1.4, '#f6c878', '#a0521c'), bevel=min(rx, ry) * 0.75,
             depth=1.3, gloss=0.3, shadow=sh)
    tx, ty = cx, cy - ry * 0.3
    sc = lines([((tx, ty), (cx + rx * 0.9 * math.cos(math.radians(a)), ty + ry * 0.8 * math.sin(math.radians(a))))
                for a in np.arange(cuts) * 360.0 / cuts + 14], max(0.004, rx * 0.075))
    cv.mul(sc * m, 0.5)
    cv.add('#ffe8c0', np.clip(shift(sc, -max(0.002, rx * 0.04), -max(0.002, rx * 0.03)) - sc, 0, 1) * m * 0.5)
    cv.add('#fff6e4', ell(cx - rx * 0.3, cy - ry * 0.45, rx * 0.35, ry * 0.2, soft=3.0) * m * 0.35)
    if steam:
        for k, x in enumerate((cx - rx * 0.32, cx + rx * 0.22)):
            pts = [(x + rx * 0.12 * math.sin(i * 0.9 + k * 2), cy - ry * 0.9 - i * ry * 0.2) for i in range(10)]
            cv.add('#ffffff', blur(line(pts, max(0.004, rx * 0.07)), 0.004) * 0.4)


def eury_tomb(cv, cx, base, s):
    """Plinth, a register of standing drums, a register of round kneading-basin mouths, the bakers' frieze. -> top y"""
    w = 0.33 * s
    x0, x1 = cx - w, cx + w
    st = TRAV
    cv.shape(rect(x0 - 0.035 * s, base - 0.05 * s, x1 + 0.035 * s, base), masonry(darken(st, 0.12), x0, base, 0.12 * s, 0.05 * s), bevel=0.012, shadow=0.4)
    lo = base - 0.30 * s
    cv.shape(rect(x0, lo, x1, base - 0.05 * s), darken(st, 0.35), bevel=0.01, shadow=0.3)
    n = 5
    xs = [x0 + (x1 - x0) * (i + 0.5) / n for i in range(n)]
    cyl = union(*[rrect(x - 0.046 * s, lo + 0.012 * s, x + 0.046 * s, base - 0.052 * s, 0.02 * s) for x in xs])
    cv.shape(cyl, st, bevel=0.042 * s, depth=1.5, gloss=0.3, shadow=0.4, outline=0.45)
    cv.shape(rect(x0 - 0.022 * s, lo - 0.032 * s, x1 + 0.022 * s, lo + 0.006 * s), lighten(st, 0.14), bevel=0.01, shadow=0.4)
    up = lo - 0.25 * s
    cv.shape(rect(x0, up, x1, lo - 0.032 * s), masonry(st, x0, up, 0.16 * s, 0.072 * s, joint=0.06, jit=0.06), bevel=0.012, shadow=0.2)
    hy = (up + lo - 0.032 * s) / 2
    for i in range(4):
        x = x0 + (x1 - x0) * (i + 0.5) / 4
        cv.shape(ell(x, hy, 0.064 * s), darken(st, 0.04), bevel=0.018 * s, depth=1.2, gloss=0.25, shadow=0.3, outline=0.45)
        cv.shape(ell(x, hy, 0.046 * s), '#5e4628', bevel=0.016 * s, depth=-1.3, shadow=0, gloss=0, outline=0.5)
        cv.mul(ell(x + 0.01 * s, hy + 0.012 * s, 0.03 * s, soft=2.0), 0.55)
    fz = up - 0.085 * s
    cv.shape(rect(x0 - 0.008 * s, fz, x1 + 0.008 * s, up + 0.004), darken(st, 0.1), bevel=0.008, shadow=0.3)
    fm = Z()
    for i in range(10):
        x = x0 + 0.035 * s + i * (2 * w - 0.07 * s) / 9
        fm = union(fm, fig(x, up - 0.008 * s, 0.07 * s, 1 if i % 3 else -1, arm=(110 if i % 2 else 60), arm2=(30 if i % 2 else 95), stride=0.2)[0])
    cv.shape(fm, lighten(st, 0.25), bevel=0.003, shadow=0.5, outline=0.2, ow=0.003, sh_off=(0.003, 0.004), sh_blur=0.003)
    cv.shape(rect(x0 - 0.03 * s, fz - 0.034 * s, x1 + 0.03 * s, fz + 0.004), lighten(st, 0.12), bevel=0.012, shadow=0.35)
    return fz - 0.034 * s


def porta_maggiore(cv, hz, top=0.30):
    """The great double-arched gate behind the tomb, carrying two aqueduct channels in its attic."""
    gc = '#c7b48c'
    spring, r = 0.56, 0.135
    arches = (-0.04, 1.04)
    body = rect(XMIN - 0.05, top + 0.12, XMAX + 0.05, hz + 0.03)
    holes = union(*[union(rect(ax - r, spring, ax + r, hz + 0.1), ell(ax, spring, r, r)) for ax in arches])
    cv.shape(sub(body, holes), masonry(darken(gc, 0.1), 0.0, top, 0.10, 0.055, joint=0.07), bevel=0.02, shadow=0.3, gloss=0.1)
    vm = union(*[sub(ell(ax, spring, r + 0.04, r + 0.04), ell(ax, spring, r, r)) * band(-1, spring + 0.002) for ax in arches])
    cv.shape(vm, masonry(gc, 0.0, 0.0, 0.035, 0.6, joint=0.1), bevel=0.012, shadow=0.25)
    for ax in (0.5 - 1.08, 0.5, 0.5 + 1.08):     # engaged columns on the piers
        cv.shape(rect(ax - 0.035, top + 0.15, ax + 0.035, hz + 0.02), lighten(gc, 0.05), bevel=0.02, depth=1.4, shadow=0.3)
    cv.shape(rect(XMIN - 0.05, top, XMAX + 0.05, top + 0.125), masonry(lighten(gc, 0.06), 0.02, top, 0.15, 0.042, joint=0.08), bevel=0.012, shadow=0.4)
    cv.shape(rects([(XMIN - 0.05, top + 0.038, XMAX + 0.05, top + 0.05), (XMIN - 0.05, top + 0.084, XMAX + 0.05, top + 0.096)]),
             lighten(gc, 0.18), bevel=0.005, shadow=0.4)


def donkey(cv, cx, base, s, d=1, col='#8f847a', load=True):
    hx, hy = cx + d * s * 0.56, base - s * 0.86
    body = ell(cx, base - s * 0.56, s * 0.36, s * 0.17)
    legs = lines([((cx + k * s, base - s * 0.52), (cx + k * s + d * s * 0.02, base)) for k in (-0.27, -0.17, 0.17, 0.26)], s * 0.065)
    neck = poly([(cx + d * s * 0.2, base - s * 0.62), (cx + d * s * 0.42, base - s * 0.96), (cx + d * s * 0.53, base - s * 0.88), (cx + d * s * 0.34, base - s * 0.5)])
    head = rot(ell(hx, hy, s * 0.15, s * 0.068), -d * 42, hx, hy)
    ex, ey = cx + d * s * 0.45, base - s * 0.97
    ears = union(rot(ell(ex, ey - s * 0.1, s * 0.024, s * 0.1), d * 18, ex, ey), rot(ell(ex - d * s * 0.03, ey - s * 0.1, s * 0.022, s * 0.095), d * 34, ex, ey))
    tail = line([(cx - d * s * 0.34, base - s * 0.62), (cx - d * s * 0.42, base - s * 0.36)], s * 0.025)
    m = union(body, legs, neck, head, ears, tail)
    cv.shape(m, col, bevel=s * 0.05, gloss=0.15, shadow=0.3, outline=0.5)
    cv.flat(rot(ell(hx + d * s * 0.09, hy + s * 0.08, s * 0.06, s * 0.045), -d * 42, hx, hy) * m, '#e2d8cc', 0.9)
    cv.flat(ell(cx, base - s * 0.45, s * 0.26, s * 0.06) * m, lighten(col, 0.35), 0.6)
    cv.over('#2a2420', lines([((cx + d * s * 0.22, base - s * 0.66), (cx + d * s * 0.43, base - s * 0.97))], s * 0.03) * 0.8)
    cv.over('#1a1410', ell(hx - d * s * 0.03, hy - s * 0.035, s * 0.016, s * 0.016) * 0.9)
    cv.shape(rects([(cx + k * s - s * 0.04, base - s * 0.04, cx + k * s + s * 0.05, base) for k in (-0.27, -0.17, 0.17, 0.26)]), '#3a302a', bevel=0.002, shadow=0, outline=0.3)
    if load:
        for sx in (-0.14, 0.12):
            b = rrect(cx + sx * s - s * 0.12, base - s * 0.74, cx + sx * s + s * 0.12, base - s * 0.5, s * 0.04)
            loaf(cv, cx + sx * s, base - s * 0.75, s * 0.1, s * 0.06, sh=0.1)
            cv.shape(b, masonry('#b8904c', 0, 0, s * 0.06, s * 0.035, joint=0.25, jit=0.08), bevel=s * 0.03, shadow=0.2, outline=0.45)


def basket(cv, cx, base, s, n=3):
    for i in range(n):
        loaf(cv, cx + (i - (n - 1) / 2) * s * 0.3, base - s * 0.5 - (0.04 * s if i == 1 else 0), s * 0.2, s * 0.13, sh=0.15)
    b = poly([(cx - s * 0.5, base - s * 0.48), (cx + s * 0.5, base - s * 0.48), (cx + s * 0.38, base), (cx - s * 0.38, base)])
    cv.shape(b, masonry('#b8904c', cx, base, s * 0.12, s * 0.08, joint=0.22, jit=0.1), bevel=s * 0.06, shadow=0.35, outline=0.5)
    cv.shape(rrect(cx - s * 0.53, base - s * 0.54, cx + s * 0.53, base - s * 0.44, s * 0.04), '#c89a54', bevel=s * 0.04, shadow=0.1, outline=0.45)


def hz_tomb_of_eurysaces():
    cv = Canvas(40101)
    rng = cv.rng
    hz = 0.80
    sky2(cv, '#2a6cc4', '#d8ecf6', hz, clouds=0.22)
    cv.add('#ffdc9a', np.clip(1 - dist(1.05, 0.95) / 1.2, 0, 1) ** 2 * 0.4)
    if WIDE:
        for x in (-0.18, 0.08, 0.93, 1.19):
            umbrella_pine(cv, x, hz + 0.01, 0.2)
    K.land(cv, '#cbb68c', hz, haze_col='#eef4f2', haze=0.35, rough=0.2)
    if WIDE:
        porta_maggiore(cv, hz)
    else:
        cypress(cv, 0.10, 0.90, 0.44)
        cypress(cv, 0.90, 0.90, 0.5)
    cv.over(pebbles(rng, XMIN, 0.84, XMAX, 1.02, 0.045, ['#6c6a6e', '#7c7872', '#5e6068', '#86827a'], relief=0.6, mortar='#b8a47e'), band(0.885, 1.02))
    top = eury_tomb(cv, 0.5, 0.90, 0.9)
    loaf(cv, 0.53, top - 0.056, 0.2, 0.108, steam=True)
    if WIDE:
        # the proud baker holds up a loaf to the travellers; a donkey laden with bread baskets
        basket(cv, 0.17, 0.975, 0.12)
        hand, (hx, hy), hr = folk(cv, 0.0, 0.985, 0.36, d=1, top='#f6f2e8', low='#f6f2e8', skin='#d8a070', hair='#5a3a22',
                                  arm=168, arm2=(35, 125), robe=1.35, belly=1.25, slim=1.3, mood='smile')
        cv.shape(lines([((-0.04, 0.985 - 0.36 * 0.74), (0.06, 0.985 - 0.36 * 0.36))], 0.02), '#c8b8a0', bevel=0.004, shadow=0, outline=0.0)
        loaf(cv, hand[0], hand[1] - 0.04, 0.06, 0.04, sh=0.15)
        donkey(cv, 1.02, 0.975, 0.30, d=-1)
        folk(cv, 1.2, 0.985, 0.30, d=-1, top='#8a5a3a', low='#6a4a34', arm=(70, 20), arm2=10, stride=0.25, hat=('hood', '#7a5236'), mood='o')
        folk(cv, 0.78, 0.975, 0.20, d=-1, top='#4a6a8a', low='#3a4a5a', arm=(150, 160), arm2=0, stride=0.2, mood='o')
    return fin(cv, 'gold', 'gold')


# ============================================================== 2. The Bronze Immortal (World)
def han_hall(cv, cx, base, w, h, roof='#3c4a4a', pillar='#c63a24', wallc='#efe2c4'):
    """A red-pillared Han hall on a stone platform under a heavy hipped roof."""
    cv.shape(rect(cx - w * 0.56, base - h * 0.16, cx + w * 0.56, base), masonry('#c2b8a6', cx, base, w * 0.14, h * 0.08), bevel=0.008, shadow=0.35)
    cv.shape(rect(cx - w * 0.44, base - h * 0.64, cx + w * 0.44, base - h * 0.16), wallc, bevel=0.006, shadow=0.2)
    xs = [cx - w * 0.44 + i * w * 0.88 / 5 for i in range(6)]
    cv.shape(rects([((xs[i] + xs[i + 1]) / 2 - w * 0.05, base - h * 0.5, (xs[i] + xs[i + 1]) / 2 + w * 0.05, base - h * 0.16) for i in (1, 2, 3)]),
             '#4a2a1e', bevel=0.003, shadow=0, outline=0.3)
    cv.shape(rects([(x - w * 0.03, base - h * 0.66, x + w * 0.03, base - h * 0.16) for x in xs]), pillar, bevel=0.004, shadow=0.15, outline=0.45)
    rm = poly([(cx - w * 0.68, base - h * 0.58), (cx - w * 0.6, base - h * 0.66), (cx - w * 0.36, base - h * 0.98), (cx + w * 0.36, base - h * 0.98),
               (cx + w * 0.6, base - h * 0.66), (cx + w * 0.68, base - h * 0.58), (cx + w * 0.5, base - h * 0.64), (cx - w * 0.5, base - h * 0.64)])
    cv.shape(rm, roof, bevel=0.012, shadow=0.35, outline=0.5)
    cv.mul(rm * lines([((cx + k * w * 0.09, base - h * 0.97), (cx + k * w * 0.12, base - h * 0.64)) for k in range(-5, 6)], 0.004), 0.3)
    cv.shape(rect(cx - w * 0.42, base - h * 1.03, cx + w * 0.42, base - h * 0.96), darken(roof, 0.25), bevel=0.004, shadow=0.1)


def immortal(cx, base, s):
    """Mask of a slim robed figure seen from the front, both arms raised straight up to hold a plate overhead, a long
    robe with wide sleeves falling from the elbows and a sash fluttering to the side."""
    m = union(ell(cx, base - s * 0.79, s * 0.065, s * 0.075), ell(cx, base - s * 0.87, s * 0.04, s * 0.035),
              poly([(cx - s * 0.11, base - s * 0.70), (cx + s * 0.11, base - s * 0.70), (cx + s * 0.09, base - s * 0.45), (cx + s * 0.19, base),
                    (cx - s * 0.19, base), (cx - s * 0.09, base - s * 0.45)]),
              lines([((cx - s * 0.1, base - s * 0.68), (cx - s * 0.15, base - s * 0.86), (cx - s * 0.13, base - s * 1.0)),
                     ((cx + s * 0.1, base - s * 0.68), (cx + s * 0.15, base - s * 0.86), (cx + s * 0.13, base - s * 1.0))], s * 0.055),
              polys([[(cx - s * 0.15, base - s * 0.86), (cx - s * 0.10, base - s * 0.70), (cx - s * 0.17, base - s * 0.56), (cx - s * 0.24, base - s * 0.62)],
                     [(cx + s * 0.15, base - s * 0.86), (cx + s * 0.10, base - s * 0.70), (cx + s * 0.17, base - s * 0.56), (cx + s * 0.24, base - s * 0.62)]]))
    sash = blade(bez((cx - s * 0.02, base - s * 0.5), (cx + s * 0.06, base - s * 0.3), (cx + s * 0.02, base - s * 0.04), 14), s * 0.04, s * 0.03)
    return union(m, sash)


def hz_bronze_immortal():
    cv = Canvas(40102)
    rng = cv.rng
    hz = 0.70
    sky2(cv, '#59579a', '#f9c9bd', hz, cl='#ffe6e2', clouds=0.28)
    cv.add('#ffd6b4', np.clip(1 - dist(0.8, hz) / 0.85, 0, 1) ** 2 * 0.5)
    K.hills(cv, 0.60, '#86ab9c', amp=0.05, seed_scale=3)
    cv.over('#f6cfc6', np.clip(1 - np.abs(YN - 0.66) / 0.1, 0, 1) * 0.5)
    K.hills(cv, 0.71, '#5f9a7e', amp=0.035, seed_scale=4)
    cv.over('#f4d6cc', np.clip(1 - np.abs(YN - 0.75) / 0.06, 0, 1) * 0.4)
    K.land(cv, '#6f9a62', 0.82, haze_col='#f2d8d0', haze=0.3, rough=0.25)
    if WIDE:
        for (x, y, s) in ((0.98, 0.22, 0.035), (1.1, 0.29, 0.03)):     # two cranes, birds of long life
            bm = union(ell(x, y, s * 0.9, s * 0.25), lines([((x + s * 0.8, y - s * 0.1), (x + s * 1.3, y - s * 0.3))], s * 0.12),
                       polys([[(x - s * 0.3, y), (x - s * 0.9, y - s * 1.2), (x + s * 0.2, y - s * 0.1)], [(x - s * 0.2, y + s * 0.1), (x - s * 1.1, y + s * 0.9), (x + s * 0.3, y + s * 0.1)]]))
            cv.shape(bm, '#f6f2ec', bevel=0.004, shadow=0, outline=0.45, ow=0.004)
            cv.over('#2a2a30', ells([(x - s * 0.85, y - s * 1.05, s * 0.2, s * 0.25), (x - s * 1.0, y + s * 0.8, s * 0.2, s * 0.25)]) * 0.9)
            cv.over('#d02a2a', ell(x + s * 1.25, y - s * 0.33, s * 0.12, s * 0.1) * 0.9)
        han_hall(cv, -0.10, 0.86, 0.44, 0.27)
        han_hall(cv, 1.10, 0.86, 0.44, 0.27)
    han_hall(cv, 0.15, 0.93, 0.26, 0.12)
    han_hall(cv, 0.85, 0.93, 0.26, 0.12)
    # the column on its terrace, so tall that the mist drifts across it
    cx = 0.5
    cv.shape(rect(cx - 0.13, 0.89, cx + 0.13, 0.95), masonry('#d8cfbe', cx, 0.89, 0.07, 0.03), bevel=0.008, shadow=0.4)
    bronze = np.clip(hgrad('#e8cf7a', '#3f6048', cx - 0.035, cx + 0.035) * (0.85 + 0.3 * noise(rng, 30, 2))[..., None], 0, 1)
    cv.shape(rrect(cx - 0.06, 0.85, cx + 0.06, 0.895, 0.01), bronze, bevel=0.012, shadow=0.3)
    shaft = poly([(cx - 0.032, 0.86), (cx - 0.025, 0.57), (cx + 0.025, 0.57), (cx + 0.032, 0.86)])
    cv.shape(shaft, bronze, bevel=0.022, depth=1.5, gloss=0.4, shadow=0.35, outline=0.6)
    cv.shape(rects([(cx - 0.034, y, cx + 0.034, y + 0.01) for y in np.arange(0.62, 0.84, 0.07)]), bronze, bevel=0.005, shadow=0.2, outline=0.45)
    cv.over('#f6d8d0', np.clip(1 - np.abs(YN - 0.76) / 0.045, 0, 1) * 0.35)
    cv.shape(poly([(cx - 0.028, 0.58), (cx - 0.078, 0.54), (cx + 0.078, 0.54), (cx + 0.028, 0.58)]), bronze, bevel=0.012, gloss=0.5, shadow=0.25, outline=0.55)
    # the immortal and the dew plate
    s = 0.335
    fb = 0.545
    fm = immortal(cx, fb, s)
    cv.shape(fm, np.clip(hgrad('#f2d888', '#3a5a44', cx - 0.08, cx + 0.08), 0, 1), bevel=0.012, depth=1.2, gloss=0.45, shadow=0.3, outline=0.7)
    cv.mul(fm * lines([((cx + k * s * 0.05, fb - s * 0.42), (cx + k * s * 0.09, fb - s * 0.02)) for k in (-2, -1, 0, 1, 2)], 0.004), 0.3)
    cv.over('#2a3a2a', ells([(cx - 0.02, fb - s * 0.80, 0.006, 0.004), (cx + 0.02, fb - s * 0.80, 0.006, 0.004)]) * 0.7)
    py = fb - s * 1.02
    cv.shape(ell(cx, py + 0.008, 0.165, 0.03), '#6a7a46', bevel=0.01, gloss=0.3, shadow=0.35, outline=0.6)
    cv.shape(ell(cx, py, 0.165, 0.021), rgrad(cx - 0.05, py - 0.01, 0.17, '#fff4c0', '#b0904a'), bevel=0.008, depth=-1.0, gloss=0.7, shadow=0, outline=0.55)
    cv.add('#e8f6ff', ell(cx + 0.03, py - 0.002, 0.04, 0.007, soft=2.0) * 0.8)
    dy = py - 0.085
    cv.add('#dff2ff', lines([((cx + 0.004, dy - 0.075 - k * 0.025), (cx + 0.004, dy - 0.062 - k * 0.025)) for k in range(2)], 0.005) * 0.6)
    dm = X.drop(cx + 0.004, dy, 0.065)
    cv.glow(dm, '#bfe6ff', 0.03, 0.9)
    cv.shape(dm, rgrad(cx - 0.008, dy - 0.004, 0.04, '#ffffff', '#6fb4ec'), bevel=0.012, gloss=0.9, shadow=0, outline=0.55, ow=0.006)
    sparkle(cv, cx + 0.045, dy - 0.03, 0.03)
    if WIDE:
        # far below: the emperor sips hopefully, the magician grinds jade, two courtiers look up doubtfully
        b = 0.975
        cv.shape(rect(XMIN - 0.1, 0.93, XMAX + 0.1, 1.02), masonry('#d6ccba', 0.0, 0.93, 0.09, 0.03), bevel=0.006, shadow=0.3)
        hand, (hx, hy), hr = folk(cv, 0.31, b, 0.18, d=-1, top='#1c1a22', low='#1c1a22', robe=1.5, arm=(25, 172), arm2=(40, 100),
                                  hat=('han', '#121016'), hair='#1a1414', skin='#e0b48a')
        cv.shape(rect(0.31 - 0.028, b - 0.18 * 0.47, 0.31 + 0.028, b - 0.18 * 0.42), '#c62a22', bevel=0.002, shadow=0, outline=0.2)
        cv.over('#c62a22', lines([((0.31 - 0.18 * 0.17, b - 0.004), (0.31 + 0.18 * 0.17, b - 0.004))], 0.008))
        cv.shape(ell(hand[0] - 0.006, hand[1] - 0.006, 0.009, 0.007), '#f4f2e8', bevel=0.003, shadow=0, outline=0.4)
        folk(cv, 0.12, b, 0.17, d=1, top='#5a6a8a', low='#4a5a7a', robe=1.35, lean=0.35, arm=(120, 178), arm2=(100, 165),
             hat=('bun', '#2a2a2a'), beard='#e2e0d8', skin='#d8a882')
        mx, my = 0.195, b - 0.012
        cv.shape(line([(mx - 0.01, my - 0.09), (mx + 0.004, my - 0.03)], 0.009), '#8a7a6a', bevel=0.003, shadow=0, outline=0.4)
        cv.shape(ell(mx, my - 0.02, 0.04, 0.024) * band(my - 0.024, 2), '#8a8478', bevel=0.008, shadow=0.3, outline=0.5)
        cv.shape(ell(mx, my - 0.026, 0.032, 0.009), '#3fb07a', bevel=0.004, gloss=0.5, shadow=0, outline=0.3)
        folk(cv, 0.72, b, 0.17, d=-1, top='#8a6a3a', low='#6a5432', robe=1.35, tilt=-14, arm=(40, 150), arm2=(30, 100), hat=('guan', '#1e1e22'), mood='flat')
        folk(cv, 0.87, b, 0.175, d=-1, top='#3a6a5a', low='#2e5a4a', robe=1.35, tilt=-8, arm=165, arm2=10, hat=('guan', '#1e1e22'), mood='o')
    return fin(cv, 'gold', 'gold')


# ============================================================== 3. Nero's Revolving Dining Room (World)
def couch(cv, x, y, s, d=1, toga='#f4efe4', cover='#a8243a', skin='#d8a882', hair='#3a2a1c', dizzy=False):
    """Roman dining couch with a guest reclining on one elbow (facing d) and raising a goblet."""
    cv.shape(ell(x + d * s * 0.62, y + s * 0.02, s * 0.14, s * 0.07), '#e0b040', bevel=0.004, shadow=0.3, outline=0.45)   # low table
    cv.shape(ell(x + d * s * 0.62, y - s * 0.02, s * 0.06, s * 0.04), '#d8443a', bevel=0.004, shadow=0, outline=0.4, gloss=0.5)
    cv.shape(rects([(x - s * 0.46, y + s * 0.03, x - s * 0.40, y + s * 0.15), (x + s * 0.40, y + s * 0.03, x + s * 0.46, y + s * 0.15)]), '#e0b040',
             bevel=0.003, shadow=0.2, outline=0.4)
    cv.shape(rrect(x - s * 0.5, y - s * 0.10, x + s * 0.5, y + s * 0.06, s * 0.05), cover, bevel=s * 0.05, shadow=0.35, outline=0.5)
    cv.shape(ell(x + d * s * 0.40, y - s * 0.13, s * 0.12, s * 0.07), lighten(cover, 0.3), bevel=s * 0.04, shadow=0.15, outline=0.4)
    body = union(ell(x - d * s * 0.1, y - s * 0.15, s * 0.36, s * 0.075),
                 poly([(x + d * s * 0.10, y - s * 0.11), (x + d * s * 0.36, y - s * 0.19), (x + d * s * 0.32, y - s * 0.40), (x + d * s * 0.12, y - s * 0.37)]))
    cv.shape(body, toga, bevel=s * 0.045, shadow=0.25, outline=0.5)
    cv.flat(lines([((x + d * s * 0.33, y - s * 0.39), (x + d * s * 0.12, y - s * 0.14))], s * 0.03) * body, '#b8303a', 0.8)
    hx, hy, hr = x + d * s * 0.25, y - s * 0.48, s * 0.075
    cv.shape(ell(hx, hy, hr), '#b8d890' if dizzy else skin, bevel=s * 0.02, shadow=0, outline=0.4)
    cv.shape(KP.peg_hair(hx, hy, hr, d), hair, bevel=0.003, shadow=0, outline=0.3)
    ax, ay = x + d * s * (0.02 if not dizzy else 0.4), y - s * (0.56 if not dizzy else 0.36)
    cv.shape(line([(x + d * s * 0.17, y - s * 0.34), (ax, ay)], s * 0.05), skin, bevel=0.003, shadow=0, outline=0.35)
    cv.shape(union(poly([(ax - s * 0.045, ay - s * 0.09), (ax + s * 0.045, ay - s * 0.09), (ax, ay - s * 0.01)]), rect(ax - s * 0.007, ay - s * 0.02, ax + s * 0.007, ay + s * 0.025)),
             '#f2cc52', bevel=0.003, shadow=0, outline=0.45, gloss=0.6)
    if dizzy:
        sp = [(hx + d * hr * 0.2 + (0.2 + t * 0.5) * hr * 1.6 * math.cos(t * 13), hy - hr * 2.1 + (0.2 + t * 0.5) * hr * 0.7 * math.sin(t * 13)) for t in np.linspace(0, 1, 40)]
        cv.shape(line(sp, max(0.003, hr * 0.14)), '#f6f0d8', bevel=0, shadow=0, outline=0.4, ow=0.004)
    face(cv, hx, hy, hr, d, 'o' if dizzy else 'smile')
    return hx, hy, hr


def petals(cv, rng, n, x0, x1, y0, y1, s=0.014, sh=0.0, cols=('#c8283c', '#e04a64', '#f07a90', '#b01830')):
    groups = {c: [] for c in cols}
    for _ in range(n):
        x, y = x0 + (x1 - x0) * rng.random(), y0 + (y1 - y0) * rng.random()
        a = rng.random() * math.pi
        r = s * (0.7 + 0.6 * rng.random())
        ca, sa = math.cos(a), math.sin(a)
        groups[cols[int(rng.integers(0, len(cols)))]].append(
            [(x + ca * r, y + sa * r), (x - sa * r * 0.55, y + ca * r * 0.55), (x - ca * r * 0.8, y - sa * r * 0.8), (x + sa * r * 0.55, y - ca * r * 0.55)])
    for c, ps in groups.items():
        if ps:
            cv.shape(polys(ps), c, bevel=0.003, shadow=sh, outline=0.3, ow=0.003, gloss=0.3, sh_off=(0.006, 0.012), sh_blur=0.006)


def hz_revolving_dining_room():
    cv = Canvas(40103)
    rng = cv.rng
    cv.fill(vgrad('#070b26', '#22306a', 0.0, 0.55))
    segs = []
    for _ in range(int(80 * (XMAX - XMIN))):
        r = 0.62 + rng.random() * 1.1
        a0 = math.radians(rng.uniform(25, 155))
        da = math.radians(rng.uniform(3, 9))
        segs.append([(0.5 + r * math.cos(a0 + da * i / 6), -0.55 + r * math.sin(a0 + da * i / 6)) for i in range(7)])
    cv.add('#dfe8ff', lines(segs, 0.0035) * 0.6)
    K.stars(cv, 20)
    # the arcade of the round hall, open onto the turning sky
    ay = lambda x: 0.47 + 0.07 * ((x - 0.5) / 0.75) ** 2
    xs = [x for x in np.arange(-0.6, 1.61, 0.22) if XMIN - 0.12 < x < XMAX + 0.12]
    holes = union(*[union(rect(x - 0.075, 0.27, x + 0.075, ay(x) + 0.02), ell(x, 0.27, 0.075, 0.075)) for x in xs])
    cv.shape(sub(rect(XMIN - 0.1, 0.10, XMAX + 0.1, 0.62), holes), vgrad('#efe4c8', '#b49e74', 0.1, 0.6), bevel=0.012, shadow=0.35)
    cv.shape(rects([(x + 0.11 - 0.022, 0.24, x + 0.11 + 0.022, ay(x + 0.11) + 0.01) for x in xs]), '#f6eedc', bevel=0.016, depth=1.4, shadow=0.3)
    cv.shape(rects([(x + 0.11 - 0.032, 0.225, x + 0.11 + 0.032, 0.25) for x in xs]), '#e8b840', bevel=0.006, gloss=0.6, shadow=0.25)
    cv.shape(union(*[sub(ell(x, 0.27, 0.088, 0.088), ell(x, 0.27, 0.075, 0.075)) * band(-1, 0.272) for x in xs]), '#e2b448', bevel=0.005, gloss=0.5, shadow=0.2)
    # the fixed floor around the turning one
    cv.over(vgrad('#3a1a24', '#120a10', 0.45, 1.0), np.clip((YN - (0.47 + 0.07 * ((XN - 0.5) / 0.75) ** 2)) * 300, 0, 1))
    # ivory ceiling with coffers; two panels swung open, raining petals
    cv.shape(band(-0.1, 0.115), '#efe6d0', bevel=0.01, shadow=0.45)
    cof = rects([(x0, 0.02, x0 + 0.1, 0.095) for x0 in np.arange(-0.62, 1.6, 0.13) if XMIN - 0.15 < x0 < XMAX + 0.1])
    cv.shape(cof, '#e0d0aa', bevel=0.008, depth=-1.0, shadow=0, outline=0.25)
    cv.over('#c89a38', sub(rects([(x0 - 0.01, 0.012, x0 + 0.11, 0.103) for x0 in np.arange(-0.62, 1.6, 0.13)]), cof) * band(-1, 0.112) * 0.6)
    opens = (0.60,) if not WIDE else (0.08, 0.60, 1.12)
    for ox in opens:
        cv.over('#140c1a', rect(ox - 0.055, 0.02, ox + 0.055, 0.105))
        cv.shape(poly([(ox - 0.055, 0.105), (ox + 0.055, 0.105), (ox + 0.075, 0.2), (ox - 0.035, 0.2)]), '#f2e8d2', bevel=0.008, shadow=0.35, outline=0.5)
        cv.over('#d8a840', sub(poly([(ox - 0.055, 0.105), (ox + 0.055, 0.105), (ox + 0.075, 0.2), (ox - 0.035, 0.2)]),
                               poly([(ox - 0.04, 0.115), (ox + 0.045, 0.115), (ox + 0.06, 0.19), (ox - 0.025, 0.19)])) * 0.7)
        if WIDE:
            fan = [((ox + 0.09, 0.11), (ox + 0.09 + k * 0.06, 0.40)) for k in (-1.0, -0.5, 0.0, 0.5, 1.0)]
            cv.add('#ffe0f0', blur(lines(fan, 0.003), 0.004) * 0.5)
            cv.add('#ffd8ec', poly([(ox + 0.09, 0.11), (ox + 0.03, 0.42), (ox + 0.15, 0.42)], soft=12.0) * 0.2)
    # the turning floor: a spiral of ivory and red marble on a gold-rimmed disc
    fx, fy, frx, fry = 0.5, 0.71, (0.44 if not WIDE else 0.64), 0.21
    cv.shape(ell(fx, fy + 0.03, frx, fry), '#a07a30', bevel=0.01, shadow=0.5)
    ang = np.arctan2((YN - fy) / fry, (XN - fx) / frx)
    rr = np.sqrt(((XN - fx) / frx) ** 2 + ((YN - fy) / fry) ** 2)
    sp = (np.floor(((ang + 1.7 * rr) / (2 * math.pi)) * 14) % 2)[..., None]
    fl = full3('#f0e4c8') * (1 - sp) + C('#9a2634') * sp
    fl = np.where(((rr > 0.30) & (rr < 0.80))[..., None], fl, C('#5a1626'))
    fl = np.where((rr < 0.26)[..., None], C('#e6bc4c'), fl)
    fl = np.where(((np.abs(rr - 0.84) < 0.035) | (np.abs(rr - 0.28) < 0.022))[..., None], C('#f0c858'), fl)
    cv.shape(ell(fx, fy, frx, fry), fl, bevel=0.016, shadow=0.3, gloss=0.25, grad=0.1)
    for (k, a0, a1) in ((0.93, 200, 290), (0.93, 20, 110), (0.66, 235, 320), (0.66, 55, 140), (1.08, 115, 175), (1.08, 295, 355)):
        for kk in (k, k + 0.07):
            for i in range(6):
                t0, t1 = a0 + (a1 - a0) * i / 6, a0 + (a1 - a0) * (i + 1) / 6
                cv.add('#fff0c8', arc(fx, fy, frx * kk, fry * kk, t0, t1, 0.011) * 0.9 * (i + 1) / 6)
    petals(cv, rng, int(26 * (XMAX - XMIN)), fx - frx * 0.9, fx + frx * 0.9, fy - fry * 0.7, fy + fry * 0.8, 0.012, sh=0.4)
    # the diners on the turning floor, the emperor beaming at its centre
    seats = [205, 270, 335] if not WIDE else [190, 232, 270, 308, 350]
    front = [150, 30] if not WIDE else [160, 120, 60, 20]
    for a in seats:
        x, y = fx + frx * 0.8 * math.cos(math.radians(a)), fy + fry * 0.8 * math.sin(math.radians(a))
        couch(cv, x, y, 0.19 if not WIDE else 0.17, d=1 if x < fx else -1, cover=['#a8243a', '#2a4a8a', '#b07a1a'][a % 3],
              hair=['#3a2a1c', '#7a4a22', '#1a1410'][a % 3], dizzy=(WIDE and a == 308))
    folk(cv, fx, fy + 0.035, 0.30, d=1, top='#6a2a7a', low='#6a2a7a', robe=1.6, arm=160, arm2=155, hat=('laurel', '#f2c640'),
         hair='#c8743a', skin='#e2b088', mood='smile', collar='#e8c050')
    for a in front:
        x, y = fx + frx * 0.86 * math.cos(math.radians(a)), fy + fry * 0.86 * math.sin(math.radians(a))
        couch(cv, x, y, 0.24 if not WIDE else 0.22, d=1 if x < fx else -1, cover=['#2a4a8a', '#a8243a', '#3a7a4a'][a % 3],
              hair=['#5a3a22', '#2a1a14', '#8a5a2a'][a % 3], skin=['#d8a882', '#c08a62', '#e0b894'][a % 3])
    for ox in opens:
        petals(cv, rng, int(34 * (XMAX - XMIN) / len(opens)) + 18, ox - 0.16, ox + 0.2, 0.14, 0.92, 0.013)
    return fin(cv, 'gold', 'gold')


# ============================================================== 4. The Crooked Spire (World)
def twisted_spire(cv, cx, base, top, w0, lean, twist, faces=8, lead='#8e9aa6'):
    """Octagonal lead spire whose faces corkscrew round its axis while the whole spire leans and curls to one side."""
    n = 48
    L, Rr = [], []
    for i in range(n + 1):
        t = i / n
        y = base - (base - top) * t
        ax = cx + lean * t ** 1.8
        hw = w0 / 2 * (1 - t) ** 0.92 + 0.002
        L.append((ax - hw, y))
        Rr.append((ax + hw, y))
    sil = poly(L + Rr[::-1])
    t = np.clip((base - YN) / (base - top), 0, 1)
    ax = cx + lean * t ** 1.8
    hw = np.maximum(w0 / 2 * (1 - t) ** 0.92 + 0.002, 1e-4)
    phi = np.arcsin(np.clip((XN - ax) / hw, -1, 1))
    psi = phi + twist * t
    seg = 2 * math.pi / faces
    kf = np.floor(psi / seg)
    fr = psi / seg - kf
    alpha = (kf + 0.5) * seg - twist * t
    lam = np.cos(alpha) * 0.5 - np.sin(alpha) * 0.85
    shade = (0.30 + 0.85 * np.clip(lam, 0, 1.2)) * (0.78 + 0.22 * np.mod(kf, 2))
    hb = (np.mod(t * 30 + np.abs(fr - 0.5) * 2.4, 1.0) < 0.5).astype(np.float32)
    col = full3(lead) * (shade * (0.93 + 0.09 * hb))[..., None]
    ridge = np.clip(1 - np.minimum(fr, 1 - fr) / 0.07, 0, 1)
    col = np.clip(col * (1 - 0.45 * ridge[..., None]) + (np.clip(ridge - 0.55, 0, 1) * 0.7)[..., None], 0, 1)
    cv.shape(sil, col, bevel=0, gloss=0, shadow=0.4, outline=0.6, grad=0.06)
    cv.shape(line([(cx + lean, top + 0.004), (cx + lean + 0.006, top - 0.04)], 0.006), '#c8a040', bevel=0.002, shadow=0, outline=0.4)
    cv.shape(ell(cx + lean + 0.006, top - 0.045, 0.01, 0.01), '#e8c050', bevel=0.004, gloss=0.6, shadow=0, outline=0.4)
    return sil


def lancets(x0, x1, y0, y1, n):
    g = (x1 - x0) / n
    return union(*[union(rect(x0 + g * (i + 0.3), y0 + g * 0.2, x0 + g * (i + 0.7), y1), ell(x0 + g * (i + 0.5), y0 + g * 0.2, g * 0.2, g * 0.25)) for i in range(n)])


def devil(cv, x, y, s, col='#8a1c1c'):
    """Tiny horned imp hopping on one foot and clutching the other."""
    m = union(ell(x, y - s * 0.55, s * 0.13, s * 0.2), ell(x + s * 0.02, y - s * 0.87, s * 0.1),
              polys([[(x - s * 0.07, y - s * 0.94), (x - s * 0.14, y - s * 1.14), (x - s * 0.01, y - s * 0.97)],
                     [(x + s * 0.09, y - s * 0.94), (x + s * 0.17, y - s * 1.13), (x + s * 0.05, y - s * 0.97)]]),
              lines([((x - s * 0.03, y - s * 0.38), (x - s * 0.06, y))], s * 0.07),
              lines([((x + s * 0.06, y - s * 0.4), (x + s * 0.24, y - s * 0.32), (x + s * 0.2, y - s * 0.5))], s * 0.07),
              lines([((x - s * 0.1, y - s * 0.68), (x - s * 0.3, y - s * 0.88))], s * 0.05),
              lines([((x + s * 0.1, y - s * 0.66), (x + s * 0.2, y - s * 0.52))], s * 0.05),
              blade(bez((x - s * 0.1, y - s * 0.42), (x - s * 0.45, y - s * 0.38), (x - s * 0.38, y - s * 0.72), 10), s * 0.035, s * 0.02))
    cv.shape(m, col, bevel=s * 0.04, gloss=0.3, shadow=0.2, outline=0.5)
    for (dx, dy) in ((0.34, -0.62), (0.4, -0.42), (0.3, -0.3)):
        sparkle(cv, x + s * dx, y + s * dy, s * 0.07, '#fff6c0')


def hz_crooked_spire():
    cv = Canvas(40104)
    rng = cv.rng
    sky2(cv, '#3a7ccc', '#d2e8f4', 0.74, clouds=0.42)
    K.hills(cv, 0.70, '#79a85a', amp=0.04, seed_scale=3)
    K.hills(cv, 0.78, '#5f9446', amp=0.03, seed_scale=5)
    stone = '#d9b06a'
    if WIDE:
        devil_x, devil_y = 1.08, 0.19
        K.puff(cv, devil_x, devil_y + 0.03, 0.06, n=4, col='#ffffff', drift=(0.035, -0.01), a=0.9)
        devil(cv, devil_x, devil_y, 0.12)
        # red-brick houses of the market town on both sides
        for i, x in enumerate(np.arange(-0.26, 0.10, 0.12).tolist() + np.arange(0.92, 1.3, 0.12).tolist()):
            hb = 0.92
            hh = 0.13 + 0.05 * ((i * 7) % 3) / 2
            cv.shape(rect(x - 0.055, hb - hh, x + 0.055, hb), masonry('#b45a3c', x, hb, 0.03, 0.014, joint=0.18), bevel=0.008, shadow=0.35)
            cv.shape(poly([(x - 0.068, hb - hh + 0.006), (x, hb - hh - 0.07), (x + 0.068, hb - hh + 0.006)]), '#6a3a2e' if i % 2 else '#5a4a46', bevel=0.012, shadow=0.3)
            cv.over('#f4e6b8', rects([(x - 0.035, hb - hh + 0.03, x - 0.012, hb - hh + 0.06), (x + 0.012, hb - hh + 0.03, x + 0.035, hb - hh + 0.06)]) * 0.9)
            cv.over('#3a2a22', rect(x - 0.012, hb - 0.05, x + 0.012, hb) * 0.9)
    # the church: nave with lancet windows, chancel, tower
    nb = 0.93
    cv.shape(rect(0.10, 0.75, 0.42, nb), masonry(stone, 0.1, nb, 0.06, 0.03), bevel=0.01, shadow=0.35)
    cv.shape(poly([(0.08, 0.755), (0.16, 0.66), (0.42, 0.66), (0.42, 0.755)]), '#7f8a96', bevel=0.012, shadow=0.35)
    cv.shape(lancets(0.13, 0.39, 0.78, 0.89, 4), '#3a4a66', bevel=0.004, depth=-1, shadow=0, outline=0.4)
    cv.shape(rect(0.58, 0.78, 0.86, nb), masonry(stone, 0.58, nb, 0.06, 0.03), bevel=0.01, shadow=0.35)
    cv.shape(poly([(0.58, 0.785), (0.58, 0.70), (0.80, 0.70), (0.88, 0.785)]), '#7f8a96', bevel=0.012, shadow=0.35)
    cv.shape(lancets(0.62, 0.84, 0.81, 0.9, 3), '#3a4a66', bevel=0.004, depth=-1, shadow=0, outline=0.4)
    tx0, tx1, ttop = 0.385, 0.615, 0.60
    cv.shape(rect(tx0, ttop, tx1, nb), masonry(lighten(stone, 0.06), tx0, nb, 0.07, 0.032), bevel=0.014, shadow=0.4)
    cv.shape(lancets(0.42, 0.58, 0.64, 0.72, 2), '#2a2a36', bevel=0.004, depth=-1, shadow=0, outline=0.45)
    cv.over('#a08860', lines([((0.43, y), (0.57, y)) for y in (0.68, 0.70, 0.72)], 0.004) * lancets(0.42, 0.58, 0.64, 0.72, 2))
    cv.shape(union(rect(tx0 - 0.012, ttop - 0.012, tx1 + 0.012, ttop + 0.02), rects([(tx0 - 0.012 + i * 0.05, ttop - 0.035, tx0 + 0.016 + i * 0.05, ttop) for i in range(6)])),
             lighten(stone, 0.12), bevel=0.006, shadow=0.35)
    cv.shape(union(rect(0.49, 0.85, 0.51, nb), ell(0.5, 0.85, 0.03, 0.03), rect(0.47, 0.85, 0.53, nb)), '#4a2e22', bevel=0.004, shadow=0, outline=0.4)
    twisted_spire(cv, 0.5, ttop + 0.005, 0.10, 0.215, 0.13, 4.8, faces=6)
    if WIDE:
        # market square: stalls and townsfolk craning their necks; one woman tilts her head to straighten the view
        cv.shape(rect(XMIN - 0.1, 0.925, XMAX + 0.1, 1.05), pebbles(rng, XMIN, 0.9, XMAX, 1.05, 0.02, ['#b8a888', '#a89a80', '#c4b494'], relief=0.6, mortar='#7a6e5c'), bevel=0, shadow=0, outline=0)
        for x, c in ((-0.13, '#c0392b'), (1.12, '#2a6ab0')):
            cv.shape(rect(x - 0.09, 0.88, x + 0.09, 0.93), '#8a5a34', bevel=0.006, shadow=0.35)
            cv.shape(ells([(x - 0.05, 0.875, 0.025, 0.018), (x, 0.872, 0.025, 0.02), (x + 0.05, 0.875, 0.025, 0.018)]), '#e8a830', bevel=0.006, shadow=0.2, outline=0.4)
            aw = poly([(x - 0.11, 0.80), (x + 0.11, 0.80), (x + 0.12, 0.835), (x - 0.12, 0.835)])
            stripes = (np.mod((XN - x) / 0.04, 1.0) < 0.5).astype(np.float32)[..., None]
            cv.shape(aw, full3('#f6f2ea') * (1 - stripes) + C(c) * stripes, bevel=0.006, shadow=0.35)
            cv.shape(rects([(x - 0.1, 0.835, x - 0.092, 0.93), (x + 0.092, 0.835, x + 0.1, 0.93)]), '#6a4a30', bevel=0.002, shadow=0.2)
        b = 0.99
        folk(cv, 0.0, b, 0.21, d=1, top='#3a5a8a', low='#4a3a2c', arm=150, arm2=0, tilt=12, hat=('cap', '#3a3a3a'), mood='o')
        folk(cv, 0.14, b, 0.20, d=1, top='#8a3a5a', low='#5a2a3a', robe=1.4, arm=(40, 150), arm2=0, tilt=10, hat=('bonnet', '#f2e6c8'), mood='o')
        folk(cv, 0.27, b, 0.15, d=1, top='#5a8a3a', low='#3a3a3a', arm=0, arm2=(30, 120), tilt=0, mood='o')
        folk(cv, 0.73, b, 0.20, d=-1, top='#c8a03a', low='#7a3a2a', robe=1.4, arm=0, arm2=0, tilt=-34, hat=('bonnet', '#ffffff'), mood='smile')
        folk(cv, 0.88, b, 0.21, d=-1, top='#4a4a5a', low='#2a2a30', arm=165, arm2=20, tilt=-10, hat=('top', '#2a2a2a'), mood='o')
        folk(cv, 0.99, b, 0.14, d=-1, top='#e07a2a', low='#3a4a6a', arm=150, arm2=150, tilt=-6, mood='smile')
    return fin(cv, 'gold', 'gold')


# ============================================================== 5. Trick Fountains of Hellbrunn (World)
def jet(cv, x, y, h, w=0.008, lean=0.0, spray=1.0, col='#f2fbff', arch=False):
    """A thin water jet from (x, y): straight up into a crown of drops, or (arch) curving over by `lean` and raining down."""
    rng = cv.rng
    if arch:
        tx, ty = x + lean, y - h * 0.6
        m = blade(bez((x, y), (x + lean * 0.35, y - h * 1.45), (tx, ty), 16), w, w * 0.5)
    else:
        tx, ty = x + lean, y - h
        m = blade(bez((x, y), (x + lean * 0.3, y - h * 0.6), (tx, ty), 10), w, w * 0.55)
    drops = []
    for i in range(int(14 * spray)):
        if arch:
            drops.append((tx + (rng.random() - 0.5) * h * 0.3, ty + rng.random() ** 0.8 * h * 0.6, w * 0.38, w * 0.6))
            continue
        a = math.radians(-175 + rng.random() * 170)
        r = h * (0.06 + 0.26 * rng.random())
        drops.append((tx + r * math.cos(a) * 1.2, ty + r * math.sin(a) * 0.6 + h * 0.25 * rng.random() ** 2, w * 0.42, w * 0.55))
    dm = ells(drops)
    cv.glow(union(m, dm), '#a8dcff', 0.014, 0.55)
    cv.add(col, m * 0.95)
    cv.add(col, dm * 0.9)


def hz_hellbrunn_trick_fountains():
    cv = Canvas(40105)
    rng = cv.rng
    sky2(cv, '#3a86d0', '#d6eef8', 0.5, clouds=0.3)
    # lush garden behind the stone theatre
    trees = ells([(x, 0.2 + 0.06 * math.sin(x * 9), 0.13, 0.12) for x in np.arange(XMIN - 0.05, XMAX + 0.1, 0.12)])
    cv.shape(trees, np.clip(full3('#3f8a3c') * (0.75 + 0.5 * noise(rng, 18, 3))[..., None], 0, 1), bevel=0.04, shadow=0.2, outline=0.4)
    # the curved stone wall of the little open-air theatre, with niches and statues
    wallm = rect(XMIN - 0.1, 0.25, XMAX + 0.1, 0.56)
    cv.shape(wallm, masonry('#a49c8a', 0.0, 0.25, 0.09, 0.045, joint=0.08), bevel=0.012, shadow=0.35)
    for x in [x for x in np.arange(-0.62, 1.7, 0.27) if XMIN - 0.1 < x < XMAX + 0.1 and abs(x - 0.5) > 0.1]:
        nm = union(rect(x - 0.05, 0.33, x + 0.05, 0.52), ell(x, 0.33, 0.05, 0.05))
        cv.shape(nm, '#5a6a62', bevel=0.012, depth=-1.2, shadow=0, outline=0.4)
        cv.shape(X.figure(x, 0.515, 0.17, arm='out' if x < 0.5 else 'up'), '#e8e4da', bevel=0.008, shadow=0.35, outline=0.45)
    cv.shape(rect(XMIN - 0.1, 0.235, XMAX + 0.1, 0.262), '#e2dccc', bevel=0.006, shadow=0.35)
    cv.shape(ells([(x, 0.235, 0.05, 0.03) for x in np.arange(XMIN - 0.05, XMAX + 0.1, 0.1)]) * band(-1, 0.24), '#4f9a46', bevel=0.012, shadow=0.15, outline=0.35)
    # paving, wet and glinting
    K.land(cv, '#80827a', 0.56, haze_col=None, rough=0.22)
    wet = np.clip((noise(rng, 7, 3) - 0.5) * 3.0, 0, 1) * band(0.6, 1.02)
    cv.add('#bfe0f4', wet * 0.25)
    # the prince-archbishop at the head of the table, perfectly dry, raising his glass
    cv.shape(union(rrect(0.40, 0.27, 0.60, 0.57, 0.03), ell(0.5, 0.27, 0.10, 0.045)), '#a8a294', bevel=0.016, shadow=0.4)
    hand, (hx, hy), hr = folk(cv, 0.5, 0.615, 0.30, d=1, top='#cc1e28', low='#cc1e28', skin='#eac0a0', hair='#d8d4cc', arm=(60, 165), arm2=(30, 80),
                              hat=('skull', '#b0101c'), collar='#ffffff', mood='smile', sh=0.0)
    cv.shape(union(poly([(hand[0] - 0.018, hand[1] - 0.055), (hand[0] + 0.018, hand[1] - 0.055), (hand[0], hand[1] - 0.02)]),
                   rect(hand[0] - 0.003, hand[1] - 0.028, hand[0] + 0.003, hand[1])), '#f4d860', bevel=0.003, shadow=0, outline=0.5, gloss=0.7)
    # the long stone table in perspective, a water channel down its middle
    yf, yn, wf, wn = 0.52, 1.06, 0.095, 0.30
    top = poly([(0.5 - wf, yf), (0.5 + wf, yf), (0.5 + wn, yn), (0.5 - wn, yn)])
    cv.shape(top, vgrad('#e6e2d8', '#c2bcae', yf, yn), bevel=0.012, shadow=0.45)
    cv.shape(poly([(0.5 - 0.01, yf + 0.01), (0.5 + 0.01, yf + 0.01), (0.5 + 0.035, yn), (0.5 - 0.035, yn)]), '#4a9ad0', bevel=0.004, depth=-1, shadow=0, outline=0.35, gloss=0.6)
    # stone stools along both sides: every one but the head's spouts water, soaking whoever sits on it
    for i, t in enumerate((0.08, 0.32, 0.58, 0.84)):
        if not WIDE and i == 0:
            continue                      # on the button keep the archbishop clear of spray
        y = yf + (yn - yf) * t
        sc = 0.36 + 0.64 * t
        hw = wf + (wn - wf) * t
        for sg in (-1, 1):
            x = 0.5 + sg * (hw + 0.08 * sc)
            seat = y - 0.06 * sc
            cv.shape(union(rect(x - 0.036 * sc, seat, x + 0.036 * sc, y + 0.012 * sc), ell(x, y + 0.012 * sc, 0.036 * sc, 0.014 * sc)), '#b4ae9e', bevel=0.012 * sc, shadow=0.4)
            cv.shape(ell(x, seat, 0.036 * sc, 0.014 * sc), '#d4cec0', bevel=0.004, shadow=0, outline=0.4)
            if WIDE:
                ps = 0.44 * sc
                clr = ['#2a4a8a', '#3a7a4a', '#a07a1a', '#6a2a6a', '#8a2a2a', '#2a6a7a', '#4a4a8a', '#7a4a2a'][(i * 2 + (sg > 0)) % 8]
                folk(cv, x, seat + ps * 0.40, ps, d=-sg, top=clr, low=darken(clr, 0.35), arm=(150 + 15 * (i % 2), 170), arm2=(120, 175) if i % 2 else 165,
                     hat=('wide', ['#2a2a2e', '#5a2a1e', '#1e2e4a'][i % 3]), collar='#ffffff', mood='o' if (i + sg) % 2 else 'smile',
                     skin=['#e8c0a0', '#d8a882'][i % 2], hair=['#5a3a22', '#2a1a14', '#a07040'][(i + sg) % 3], sh=0)
                for k in (-1, 1):
                    jet(cv, x + k * 0.075 * sc, seat, 0.5 * sc, w=0.011 * sc, lean=-k * 0.06 * sc, spray=1.4, arch=True)
                jet(cv, x + sg * 0.11 * sc, seat, 0.3 * sc, w=0.009 * sc, lean=sg * 0.1 * sc, spray=0.8, arch=True)
            else:
                jet(cv, x, seat, 0.3 * sc, w=0.014 * sc, lean=sg * 0.006 * sc, spray=0.8)
                for k in (-1, 1):
                    jet(cv, x + k * 0.012 * sc, seat, 0.24 * sc, w=0.012 * sc, lean=k * 0.09 * sc, spray=0.5, arch=True)
    if WIDE:
        # fountains and grottoes at both sides, the sun sparkling on the spray
        for x in (-0.13, 1.13):
            cv.shape(union(ell(x, 0.56, 0.16, 0.2) * band(-1, 0.6), rect(x - 0.16, 0.5, x + 0.16, 0.6)), pebbles(rng, x - 0.17, 0.34, x + 0.17, 0.62, 0.03, ['#8a8270', '#9a917c', '#7a7462']), bevel=0.02, shadow=0.35)
            cv.shape(union(ell(x, 0.56, 0.09, 0.12) * band(-1, 0.6), rect(x - 0.09, 0.52, x + 0.09, 0.6)), '#2a3430', bevel=0.012, depth=-1, shadow=0, outline=0.4)
            cv.shape(ell(x, 0.74, 0.17, 0.045), '#a8a090', bevel=0.012, shadow=0.4)
            cv.shape(ell(x, 0.735, 0.145, 0.033), '#4a90c0', bevel=0.008, depth=-1, shadow=0, gloss=0.6)
            jet(cv, x, 0.735, 0.24, w=0.01, spray=1.4)
            for k in (-2, -1, 1, 2):
                jet(cv, x + k * 0.012, 0.735, 0.14 + 0.03 * abs(k), w=0.008, lean=k * 0.06, spray=0.8, arch=True)
        for (x, y) in ((0.26, 0.62), (0.78, 0.66), (0.10, 0.76), (0.92, 0.80), (0.34, 0.84)):
            sparkle(cv, x, y, 0.03)
    else:
        sparkle(cv, 0.30, 0.66, 0.03)
        sparkle(cv, 0.73, 0.73, 0.035)
    return fin(cv, 'gold', 'gold')


# ============================================================== 6. The Dunmore Pineapple (World)
def pineapple(cv, cx, cy, rx, ry, fruit='#d8b878', leaf=None, crown=1.0, sh=0.4):
    """Pineapple: an egg of carved diamond scales under a fan of sharp leaves (stone or real, by colour)."""
    leaf = leaf or darken(fruit, 0.08)
    top = cy - ry * 0.9
    back, front = [], []
    for a in np.linspace(-162, -18, 9):
        r = math.radians(a)
        ln = ry * crown * (0.75 + 0.55 * (1 - abs(a + 90) / 72))
        p0 = (cx + math.cos(r) * rx * 0.12, top + ry * 0.08)
        back.append(blade(bez(p0, (cx + math.cos(r) * ln * 0.45, top + math.sin(r) * ln * 0.75), (cx + math.cos(r) * ln * 0.8, top + math.sin(r) * ln), 10), rx * 0.22, 0.0))
    for sg in (-1, 1):
        for k, (dx, dy) in enumerate(((0.55, 0.05), (0.95, 0.35))):
            p0 = (cx + sg * rx * 0.1, top + ry * 0.1)
            front.append(blade(bez(p0, (cx + sg * rx * dx, top - ry * (0.45 - k * 0.1)), (cx + sg * rx * (dx + 0.45), top + ry * dy), 10), rx * 0.22, 0.0))
    cv.shape(union(*back), leaf, bevel=rx * 0.06, gloss=0.3, shadow=sh, outline=0.5)
    cv.shape(union(*front), lighten(leaf, 0.08), bevel=rx * 0.06, gloss=0.3, shadow=sh * 0.5, outline=0.5)
    body = ell(cx, cy, rx, ry)
    u = np.clip((XN - cx) / rx, -1, 1)
    v = np.clip((YN - cy) / ry, -1, 1)
    phi = np.arcsin(np.clip(u / np.sqrt(np.clip(1 - v * v, 0.05, 1)), -1, 1))
    p = phi / (math.pi / 8) + v * 4.2
    q = phi / (math.pi / 8) - v * 4.2
    h = 1 - 2 * np.maximum(np.abs(np.mod(p, 1.0) - 0.5), np.abs(np.mod(q, 1.0) - 0.5))
    gy, gx = np.gradient(h)
    k = 0.5 * rx * U / 4.2
    lam = (-gx * k * -0.5 + -gy * k * -0.7 + 0.6) / np.sqrt((gx * k) ** 2 + (gy * k) ** 2 + 1)
    col = full3(fruit) * (0.55 + 0.55 * np.clip(lam, 0, 1.3))[..., None] * (0.72 + 0.28 * np.clip(h * 2.5, 0, 1))[..., None]
    cv.shape(body, np.clip(col, 0, 1), bevel=rx * 0.55, depth=1.3, gloss=0.25, shadow=sh, outline=0.55)
    return body


def hz_dunmore_pineapple():
    cv = Canvas(40106)
    rng = cv.rng
    hz = 0.80
    sky2(cv, '#7896b8', '#e4ebe8', hz, cl='#f4f6f4', clouds=0.5, scale=4)
    st = '#d8b878'
    if WIDE:
        # the old brick garden wall, glasshouses leaning on it, their chimneys disguised as stone urns
        cv.shape(rect(XMIN - 0.1, 0.48, XMAX + 0.1, 0.86), masonry('#a85a3e', 0.0, 0.48, 0.045, 0.02, joint=0.16), bevel=0.01, shadow=0.3)
        cv.shape(rect(XMIN - 0.1, 0.465, XMAX + 0.1, 0.49), '#cbb48a', bevel=0.006, shadow=0.3)
        for x0, x1 in ((XMIN - 0.05, 0.13), (0.87, XMAX + 0.05)):
            house = rect(x0, 0.50, x1, 0.70)
            cv.over(vgrad('#4f7f4a', '#24482a', 0.5, 0.7), house)
            pxs = np.arange(x0 + 0.03, x1 - 0.01, 0.05)
            cv.shape(polys([[(px - 0.022, 0.70), (px - 0.012, 0.63), (px - 0.002, 0.675), (px + 0.004, 0.615), (px + 0.01, 0.675), (px + 0.02, 0.635), (px + 0.024, 0.70)] for px in pxs]),
                     '#5fa04a', bevel=0.004, shadow=0.2, outline=0.4)
            cv.shape(ells([(px + 0.002, 0.672, 0.009, 0.013) for px in pxs]), '#e8a838', bevel=0.004, shadow=0, outline=0.4)
            cv.over('#e8f6f8', house * 0.25)
            cv.add('#ffffff', house * np.clip(np.sin((XN - YN * 0.6) * 55) - 0.8, 0, 1) * 1.5)
            cv.shape(lines([((x, 0.50), (x, 0.70)) for x in np.arange(x0, x1 + 0.01, 0.035)] + [((x0, 0.60), (x1, 0.60)), ((x0, 0.502), (x1, 0.502))], 0.005),
                     '#f4f2ec', bevel=0, shadow=0.15, outline=0.35)
            cv.shape(rect(x0, 0.70, x1, 0.80), masonry('#b0644a', 0.0, 0.70, 0.045, 0.02, joint=0.16), bevel=0.008, shadow=0.3)
        for x in (-0.12, 0.20, 0.80, 1.12):
            K.puff(cv, x + 0.01, 0.36, 0.05, n=5, col='#e8e6e2', drift=(0.03, -0.05), a=0.7)
            cv.shape(union(ell(x, 0.43, 0.03, 0.03), rect(x - 0.014, 0.44, x + 0.014, 0.47), rect(x - 0.022, 0.40, x + 0.022, 0.41)), st, bevel=0.008, gloss=0.3, shadow=0.3)
    K.land(cv, '#6f9a4a', 0.84 if not WIDE else 0.86, haze_col=None, rough=0.3)
    # flanking wings with Palladian windows
    for x0, x1 in ((0.07, 0.25), (0.75, 0.93)):
        cv.shape(rect(x0, 0.70, x1, 0.92), masonry(st, x0, 0.92, 0.06, 0.03, joint=0.08), bevel=0.01, shadow=0.35)
        cv.shape(rect(x0 - 0.01, 0.68, x1 + 0.01, 0.705), lighten(st, 0.12), bevel=0.006, shadow=0.3)
        wx = (x0 + x1) / 2
        cv.shape(union(rect(wx - 0.035, 0.76, wx + 0.035, 0.86), ell(wx, 0.76, 0.035, 0.035), rect(wx - 0.065, 0.79, wx + 0.065, 0.86)), '#3a4a52', bevel=0.004, depth=-1, shadow=0, outline=0.45)
        cv.over(lighten(st, 0.1), rects([(wx - 0.04, 0.79, wx - 0.03, 0.86), (wx + 0.03, 0.79, wx + 0.04, 0.86)]))
    # the pavilion with its arched door, crowned by the stone pineapple
    cv.shape(rect(0.25, 0.64, 0.75, 0.93), masonry(lighten(st, 0.04), 0.25, 0.93, 0.07, 0.034, joint=0.07), bevel=0.012, shadow=0.4)
    cv.shape(rects([(0.27, 0.66, 0.31, 0.92), (0.69, 0.66, 0.73, 0.92), (0.37, 0.66, 0.40, 0.92), (0.60, 0.66, 0.63, 0.92)]), lighten(st, 0.14), bevel=0.012, depth=1.3, shadow=0.3)
    cv.shape(union(rect(0.44, 0.75, 0.56, 0.93), ell(0.5, 0.75, 0.06, 0.06)), '#2e2a26', bevel=0.008, depth=-1, shadow=0, outline=0.5)
    cv.shape(sub(ell(0.5, 0.75, 0.075, 0.075), ell(0.5, 0.75, 0.06, 0.06)) * band(-1, 0.752), lighten(st, 0.15), bevel=0.006, shadow=0.2)
    cv.shape(rect(0.23, 0.62, 0.77, 0.655), lighten(st, 0.12), bevel=0.008, shadow=0.4)
    cv.shape(poly([(0.33, 0.625), (0.36, 0.585), (0.64, 0.585), (0.67, 0.625)]), st, bevel=0.01, shadow=0.35)
    pineapple(cv, 0.5, 0.40, 0.155, 0.205, st, crown=1.0)
    if WIDE:
        # a footman bears a real pineapple on a silver tray; two guests bow to it
        hand, _, _ = folk(cv, 0.08, 0.985, 0.27, d=1, top='#b8202a', low='#f4f0e6', skin='#e8c0a0', hair=None, hat=('wig', '#f6f4f0'), arm=(150, 172),
                          arm2=(20, 60), stride=0.2, mood='smile', collar='#ffffff')
        tx, ty = hand[0], hand[1] - 0.008
        cv.shape(ell(tx, ty, 0.06, 0.014), '#e6eaee', bevel=0.004, gloss=0.8, shadow=0.3, outline=0.5)
        pineapple(cv, tx, ty - 0.045, 0.026, 0.038, '#e0a83a', leaf='#4a8a3a', crown=1.3, sh=0.15)
        sparkle(cv, tx + 0.04, ty - 0.1, 0.03, '#fff6c8')
        hand2, _, _ = folk(cv, 0.86, 0.985, 0.26, d=-1, top='#2a4a8a', low='#2a2a3a', skin='#e8c0a0', hair=None, hat=('wig', '#f6f4f0'), tilt=42,
                           arm=(80, 40), arm2=(20, 120), collar='#ffffff', mood='smile')
        cv.shape(poly([(hand2[0] - 0.035, hand2[1] + 0.01), (hand2[0], hand2[1] - 0.025), (hand2[0] + 0.035, hand2[1] + 0.01), (hand2[0], hand2[1] - 0.005)]), '#1e1e24', bevel=0.004, shadow=0, outline=0.4)
        folk(cv, 1.02, 0.985, 0.26, d=-1, top='#e89ab0', low='#e89ab0', skin='#f0c8b0', hair='#8a5a3a', robe=2.6, tilt=14, arm=(60, 100), arm2=(40, 110),
             hat=('bonnet', '#f6f0e4'), mood='smile')
    return fin(cv, 'gold', 'gold')


# ============================================================== 7. Ornamental Hermitage (National)
def thatch_col(rng, col='#b89050'):
    """Straw texture: fine vertical strands."""
    st = ndi.gaussian_filter(rng.random((H, W)).astype(np.float32), (5.0 * U / 384.0, 0.5 * U / 384.0))
    st = (st - st.mean()) / (st.std() + 1e-6)
    return np.clip(full3(col) * (0.85 + 0.16 * st)[..., None], 0, 1).astype(np.float32)


def window_scene(cv, mask, draw, seed=1):
    """Paint a little interior with draw(cv2) and show it only through mask (a lit window)."""
    cv2 = Canvas(seed)
    draw(cv2)
    cv.over(cv2.img, mask)


def hz_ornamental_hermitage():
    cv = Canvas(40107)
    rng = cv.rng
    sky2(cv, '#251c4a', '#e48a9a', 0.62, cl='#f0b0c0', clouds=0.3)
    cv.add('#ffc890', np.clip(1 - dist(0.2 if WIDE else 0.5, 0.66) / 0.7, 0, 1) ** 2 * 0.35)
    mx, my = (0.82, 0.14) if not WIDE else (1.08, 0.12)
    cv.over('#fff4d8', sub(ell(mx, my, 0.045), ell(mx + 0.02, my - 0.012, 0.042)))
    cv.glow(ell(mx, my, 0.04), '#ffe8c0', 0.03, 0.3)
    K.stars(cv, 12)
    # dark woods on the slope behind the hut
    for (x, y, s) in [(x, 0.66 + 0.04 * math.sin(x * 7), 0.16 + 0.04 * math.cos(x * 11)) for x in np.arange(XMIN - 0.05, XMAX + 0.1, 0.09)]:
        cv.shape(ells([(x, y - s * 0.6, s * 0.42, s * 0.6), (x + s * 0.2, y - s * 0.35, s * 0.3, s * 0.35)]), '#2a3a3a', bevel=0.02, shadow=0, outline=0.3, gloss=0.05)
    cv.over(vgrad('#3a4a4e', '#1e2e2a', 0.6, 0.9), np.clip((YN - (0.70 - 0.08 * np.cos((XN - 0.5) * 2.4))) * 200, 0, 1))
    if WIDE:
        # the lake below at the left, reflecting the dusk
        lake = ell(-0.07, 0.95, 0.36, 0.085)
        cv.shape(lake, vgrad('#d890a8', '#3a3a6a', 0.87, 1.03), bevel=0.012, depth=-1, shadow=0, gloss=0.2, outline=0.4)
        cv.add('#ffe0ec', lines([((x, y), (x + 0.07, y)) for (x, y) in ((-0.3, 0.92), (-0.12, 0.95), (0.02, 0.93), (-0.2, 0.985), (0.1, 0.975))], 0.004) * lake * 0.6)
        cv.shape(lines([((x, 0.90), (x + 0.008 * math.sin(x * 40), 0.84 + 0.02 * math.cos(x * 30))) for x in np.arange(0.18, 0.28, 0.018)], 0.004), '#1e2a22', bevel=0, shadow=0, outline=0.2)
        # the village pub down in the valley, windows aglow
        px0, px1, pt = 0.95, 1.28, 0.70
        cv.shape(rect(px0, pt, px1, 0.97), masonry('#d8c8a8', px0, 0.97, 0.06, 0.03), bevel=0.01, shadow=0.35)
        cv.over('#4a3424', lines([((px0, pt + 0.04), (px1, pt + 0.04)), ((px0 + 0.015, pt), (px0 + 0.015, 0.97))], 0.01) * 0.9)
        cv.shape(poly([(px0 - 0.03, pt + 0.01), (px0 + 0.05, pt - 0.10), (px1 + 0.05, pt - 0.10), (px1 + 0.05, pt + 0.01)]), thatch_col(rng, '#8a7048'), bevel=0.016, shadow=0.35)
        K.puff(cv, 1.21, pt - 0.2, 0.035, n=4, col='#c8b8c8', drift=(0.02, -0.04), a=0.5)
        cv.shape(rect(1.19, pt - 0.17, 1.23, pt - 0.08), '#7a5a4a', bevel=0.006, shadow=0.2)
        win = rect(0.985, 0.765, 1.175, 0.905)
        cv.glow(win, '#ffb040', 0.07, 0.9)

        def pub(c2):
            c2.fill(rgrad(1.08, 0.80, 0.22, '#ffd890', '#b8622a'))
            c2.shape(rect(0.97, 0.885, 1.19, 0.93), '#6a3a1e', bevel=0.004, shadow=0.3)
            folk(c2, 1.025, 0.975, 0.15, d=1, top='#8a6a3a', low='#6a4a2a', arm=(40, 150), arm2=0, hat=('cap', '#4a3a2a'), mood='smile', sh=0.2)
            hh, _, _ = folk(c2, 1.085, 0.98, 0.165, d=-1, top='#6a5a4a', low='#5a4a3a', hair='#e8e6e0', beard='#f2f0ea', arm=168, arm2=(40, 110),
                            hat=('hood', '#5e4e3e'), mood='smile', sh=0.2)
            c2.shape(union(rect(hh[0] - 0.011, hh[1] - 0.036, hh[0] + 0.011, hh[1]), ring(hh[0] + 0.015, hh[1] - 0.018, 0.006, 0.01, 0.004)), '#c8c0b0', bevel=0.003, shadow=0, outline=0.45)
            c2.over('#fff8e8', ell(hh[0], hh[1] - 0.04, 0.013, 0.007))
            folk(c2, 1.145, 0.975, 0.15, d=-1, top='#3a5a7a', low='#3a3a4a', arm=(40, 160), arm2=0, mood='smile', sh=0.2)
        window_scene(cv, win, pub, 41)
        cv.shape(sub(rect(0.975, 0.755, 1.185, 0.915), win), '#4a3020', bevel=0.004, shadow=0.2, outline=0.4)
        cv.add('#ffcf7a', rects([(1.215, 0.79, 1.255, 0.87)]) * 0.9)
        # the path the hermit took
        path = bez((0.56, 0.90), (0.75, 1.02), (0.97, 0.98), 20)
        cv.over('#8a7a6a', lines([path], 0.03) * 0.5)
    # the hermitage: walls of rough logs and twisted roots under a shaggy thatch
    wx0, wx1, wt, wb = 0.25, 0.75, 0.56, 0.88
    logs = Z()
    for i, y in enumerate(np.arange(wt, wb, 0.042)):
        logs = union(logs, rrect(wx0 + (0.01 if i % 2 else 0), y, wx1 - (0.0 if i % 2 else 0.01), y + 0.04, 0.02))
    cv.shape(logs, np.clip(full3('#7a5a40') * (0.8 + 0.4 * noise(rng, 22, 2))[..., None], 0, 1), bevel=0.018, depth=1.4, shadow=0.4, outline=0.5)
    cv.shape(ells([(x, y + 0.02, 0.02, 0.02) for y in np.arange(wt, wb, 0.042) for x in (wx0 + 0.005, wx1 - 0.005)]), '#c8a070', bevel=0.006, shadow=0.1, outline=0.45)
    door = union(rect(0.36, 0.67, 0.50, wb), ell(0.43, 0.67, 0.07, 0.065))
    cv.shape(door, '#1a120e', bevel=0.01, depth=-1, shadow=0, outline=0.5)
    roots = [bez((0.34, wb), (0.30, 0.70), (0.42, 0.60), 12), bez((0.52, wb), (0.56, 0.70), (0.44, 0.59), 12), bez((0.27, 0.86), (0.33, 0.74), (0.26, 0.62), 10),
             bez((0.73, 0.86), (0.66, 0.74), (0.74, 0.60), 10)]
    cv.shape(union(*[blade(p, 0.028, 0.012) for p in roots]), '#5a4030', bevel=0.008, gloss=0.2, shadow=0.35, outline=0.5)
    wn = rect(0.555, 0.60, 0.715, 0.735)
    cv.shape(wn, '#120c0a', bevel=0.006, depth=-1, shadow=0, outline=0.5)
    cv.shape(rrect(0.54, 0.73, 0.73, 0.756, 0.008), '#9a7a56', bevel=0.008, shadow=0.3)
    hgx, hgy, hs = 0.635, 0.73, 1.35
    cv.glow(ell(hgx, hgy - 0.06, 0.03, 0.05), '#ffd890', 0.02, 0.35)
    cv.shape(union(rect(hgx - 0.024 * hs, hgy - 0.009 * hs, hgx + 0.024 * hs, hgy), rect(hgx - 0.024 * hs, hgy - 0.088 * hs, hgx + 0.024 * hs, hgy - 0.079 * hs),
                   rects([(hgx - 0.022 * hs, hgy - 0.08 * hs, hgx - 0.016 * hs, hgy - 0.008 * hs), (hgx + 0.016 * hs, hgy - 0.08 * hs, hgx + 0.022 * hs, hgy - 0.008 * hs)])),
             '#e0b050', bevel=0.003, gloss=0.6, shadow=0, outline=0.5)
    glass = polys([[(hgx - 0.014 * hs, hgy - 0.078 * hs), (hgx + 0.014 * hs, hgy - 0.078 * hs), (hgx, hgy - 0.044 * hs)],
                   [(hgx, hgy - 0.044 * hs), (hgx + 0.014 * hs, hgy - 0.008 * hs), (hgx - 0.014 * hs, hgy - 0.008 * hs)]])
    cv.shape(glass, '#eef6fa', bevel=0.003, gloss=0.8, shadow=0, outline=0.4)
    cv.over('#ffcc4a', polys([[(hgx - 0.012 * hs, hgy - 0.010 * hs), (hgx + 0.012 * hs, hgy - 0.010 * hs), (hgx, hgy - 0.03 * hs)],
                              [(hgx - 0.007 * hs, hgy - 0.07 * hs), (hgx + 0.007 * hs, hgy - 0.07 * hs), (hgx, hgy - 0.05 * hs)]]))
    roof = union(poly([(0.14, 0.60), (0.44, 0.26), (0.56, 0.26), (0.86, 0.60), (0.80, 0.63), (0.20, 0.63)]), ell(0.5, 0.30, 0.09, 0.06))
    fringe = polys([[(x, 0.61), (x + 0.012, 0.66 + 0.01 * math.sin(x * 90)), (x + 0.024, 0.61)] for x in np.arange(0.17, 0.82, 0.022)])
    cv.shape(union(roof, fringe), thatch_col(rng, '#b8904a'), bevel=0.03, depth=1.2, gloss=0.1, shadow=0.45, outline=0.5)
    cv.mul(lines([((x, 0.33 + abs(x - 0.5) * 0.9), (x + 0.004, 0.36 + abs(x - 0.5) * 0.9)) for x in np.arange(0.2, 0.8, 0.03)], 0.004) * roof, 0.3)
    # the empty stool, the hermit's book and spectacles left on it
    sx, sb = 0.20, 0.935
    cv.shape(union(ell(sx, sb - 0.09, 0.075, 0.024), rect(sx - 0.065, sb - 0.09, sx + 0.065, sb - 0.012), ell(sx, sb - 0.012, 0.065, 0.02)), '#b08458', bevel=0.014, shadow=0.45, outline=0.55)
    cv.shape(ell(sx, sb - 0.09, 0.075, 0.024), '#dcae7a', bevel=0.005, shadow=0, outline=0.45)
    cv.shape(ring(sx, sb - 0.09, 0.04, 0.012, 0.004), '#a07a50', bevel=0, shadow=0, outline=0)
    cv.shape(rrect(sx - 0.05, sb - 0.125, sx + 0.03, sb - 0.095, 0.005), '#9a1e1e', bevel=0.006, shadow=0.35, outline=0.55)
    cv.shape(rect(sx - 0.046, sb - 0.103, sx + 0.026, sb - 0.097), '#f2e8cf', bevel=0, shadow=0, outline=0)
    cv.shape(union(ring(sx + 0.008, sb - 0.138, 0.015, 0.01, 0.005), ring(sx + 0.042, sb - 0.138, 0.015, 0.01, 0.005)), '#e8d8a8', bevel=0.002, shadow=0.2, outline=0.45)
    if not WIDE:
        cv.add('#ffc060', ells([(0.80, 0.905, 0.012, 0.01), (0.85, 0.9, 0.012, 0.01)]) * 0.9)
        cv.glow(ell(0.825, 0.9, 0.04, 0.02), '#ff9a30', 0.03, 0.5)
    return fin(cv, 'silver', 'silver')


# ============================================================== 8. Sarah Winchester's House (World)
def stairs(x0, y0, x1, y1, n):
    """Mask of a straight flight of n steps from (x0, y0) (bottom) to (x1, y1) (top), filled below like a stair block."""
    pts = [(x0, y0)]
    for i in range(n):
        xa = x0 + (x1 - x0) * i / n
        xb = x0 + (x1 - x0) * (i + 1) / n
        y = y0 + (y1 - y0) * (i + 1) / n
        pts += [(xa, y), (xb, y)]
    pts += [(x1, y0)]
    return poly(pts)


def hz_winchester_house():
    cv = Canvas(40108)
    rng = cv.rng
    hz = 0.84
    sky2(cv, '#5a8ad0', '#f6dcb0', hz, cl='#fff4e0', clouds=0.3)
    cv.add('#ffd890', np.clip(1 - dist(1.1, 0.5) / 1.0, 0, 1) ** 2 * 0.3)
    if WIDE:
        for x in (-0.06, 0.95, 1.2):
            leafy(cv, x, 0.62, 0.30, leaf='#5f8a3c', rng=rng, fruit='#e8a030')
    K.land(cv, '#7a9a4a', hz, haze_col='#f6e2c0', haze=0.3, rough=0.25)
    red, cream, wood, roofc = '#a8402e', '#f0e2c2', '#5a3a26', '#4e4a58'
    clap = lambda c: masonry(c, 0.0, 0.0, 0.9, 0.017, joint=0.2, jit=0.03)
    shing = lambda c: masonry(c, 0.0, 0.0, 0.025, 0.016, joint=0.2, jit=0.1)
    if WIDE:
        # left wing with a bay window and a turret; its upper floor cut away to show the staircase of tiny zig-zag steps
        cv.shape(rect(-0.21, 0.50, 0.15, 0.90), clap('#b8503a'), bevel=0.01, shadow=0.35)
        cv.shape(poly([(-0.24, 0.51), (-0.03, 0.33), (0.18, 0.51)]), shing(roofc), bevel=0.014, shadow=0.35)
        cv.shape(sub(poly([(-0.24, 0.51), (-0.03, 0.33), (0.18, 0.51)]), poly([(-0.215, 0.505), (-0.03, 0.348), (0.155, 0.505)])), cream, bevel=0.004, shadow=0)
        cv.shape(rect(-0.18, 0.53, 0.11, 0.70), '#6a5a3a', bevel=0, shadow=0, outline=0.5)
        cv.over(masonry('#c8a050', 0.0, 0.0, 0.03, 0.03, joint=0.1, jit=0.05), rect(-0.18, 0.53, 0.11, 0.70) * 0.35)
        zz = Z()
        for k in range(3):
            xa, xb = (-0.15, 0.07) if k % 2 == 0 else (0.07, -0.15)
            ya, yb = 0.695 - k * 0.052, 0.695 - (k + 1) * 0.052
            pts = [(xa, ya)]
            for i in range(18):
                yv = ya + (yb - ya) * (i + 1) / 18
                pts += [(pts[-1][0], yv), (xa + (xb - xa) * (i + 1) / 18, yv)]
            zz = union(zz, line(pts, 0.006, round_caps=False), line([(xa, ya + 0.008), (xb, yb + 0.008)], 0.007))
            zz = union(zz, rect(min(xa, xb) - 0.012, yb - 0.003, max(xa, xb) + 0.012, yb + 0.004) * (1 - rect(min(xa, xb) + 0.012, yb - 0.01, max(xa, xb) - 0.012, yb + 0.01)))
        cv.shape(zz, '#d8a868', bevel=0.002, shadow=0.35, outline=0.5, ow=0.006)
        cv.shape(sub(rect(-0.19, 0.52, 0.12, 0.71), rect(-0.18, 0.53, 0.11, 0.70)), cream, bevel=0.003, shadow=0.2)
        cv.shape(rect(-0.21, 0.70, 0.15, 0.72), wood, bevel=0.004, shadow=0.3)
        cv.shape(poly([(-0.17, 0.90), (-0.17, 0.77), (-0.13, 0.75), (-0.01, 0.75), (0.03, 0.77), (0.03, 0.90)]), clap('#c05a40'), bevel=0.01, shadow=0.35)
        cv.shape(rects([(-0.155, 0.785, -0.13, 0.86), (-0.105, 0.775, -0.045, 0.86), (-0.02, 0.785, 0.01, 0.86)]), '#3a5068', bevel=0.003, depth=-1, shadow=0, outline=0.45)
        tower_x = -0.19
        cv.shape(rect(tower_x - 0.04, 0.40, tower_x + 0.04, 0.70), clap(cream), bevel=0.01, shadow=0.35)
        cv.shape(poly([(tower_x - 0.055, 0.405), (tower_x, 0.22), (tower_x + 0.055, 0.405)]), shing('#5a4e5e'), bevel=0.01, shadow=0.35)
        # the back wing going up: timber frame, ladder, carpenters at work
        fx0, fx1 = 0.90, 1.22
        cv.shape(lines([((x, 0.90), (x, 0.52)) for x in np.arange(fx0, fx1 + 0.01, 0.04)] + [((fx0, 0.52), (fx1, 0.52)), ((fx0, 0.70), (fx1, 0.70))], 0.008), '#e0c088', bevel=0.003, shadow=0.35, outline=0.45)
        cv.shape(lines([((fx0, 0.52), (1.06, 0.38), (fx1, 0.52))], 0.008), '#e0c088', bevel=0.003, shadow=0.3, outline=0.45)
        cv.shape(union(lines([((1.08, 0.90), (1.13, 0.50)), ((1.12, 0.90), (1.17, 0.50))], 0.007), lines([((1.08 + 0.05 * t, 0.90 - 0.4 * t), (1.12 + 0.05 * t, 0.90 - 0.4 * t)) for t in np.linspace(0.05, 0.95, 9)], 0.005)),
                 '#a87a4a', bevel=0.002, shadow=0.3, outline=0.45)
        h1, _, _ = folk(cv, 1.15, 0.71, 0.16, d=-1, top='#e8e2d0', low='#3a4a6a', arm=(120, 175), arm2=(60, 100), hat=('cap', '#8a6a3a'), mood='smile')
        cv.shape(union(rect(h1[0] - 0.003, h1[1] - 0.04, h1[0] + 0.003, h1[1]), rect(h1[0] - 0.012, h1[1] - 0.05, h1[0] + 0.012, h1[1] - 0.038)), '#5a5a62', bevel=0.002, shadow=0, outline=0.4)
        h2, _, _ = folk(cv, 0.97, 0.99, 0.2, d=1, top='#c8402a', low='#3a4a6a', arm=(150, 160), arm2=(150, 160), stride=0.25, hat=('cap', '#3a3a3a'), mood='smile')
        cv.shape(rot(rect(0.88, h2[1] - 0.012, 1.10, h2[1] + 0.004), 4, 0.97, h2[1]), '#e0c088', bevel=0.004, shadow=0.3, outline=0.45)
    # the main block, its front cut away
    cv.shape(rect(0.13, 0.36, 0.69, 0.91), clap(red), bevel=0.012, shadow=0.4)
    ix0, ix1, iy0, iy1, fl = 0.18, 0.645, 0.405, 0.885, 0.64
    cv.shape(rect(ix0, iy0, ix1, fl), np.clip(full3('#4f7050') * (0.9 + 0.12 * (np.mod(XN / 0.03, 1.0) < 0.5))[..., None], 0, 1), bevel=0, shadow=0, outline=0.5)
    cv.shape(rect(ix0, fl + 0.03, ix1, iy1), np.clip(full3('#8a2e30') * (0.9 + 0.15 * ((np.mod(XN / 0.04, 1.0) < 0.25) & (np.mod(YN / 0.04, 1.0) < 0.25)))[..., None], 0, 1), bevel=0, shadow=0, outline=0.5)
    cv.mul(rect(ix0, iy0, ix1, iy1) * np.clip(1 - (XN - ix0) / 0.08, 0, 1), 0.35)
    cv.shape(rect(ix0 - 0.005, fl, ix1 + 0.005, fl + 0.03), wood, bevel=0.006, shadow=0.45)
    cv.shape(rect(ix0, iy1, ix1, iy1 + 0.02), '#8a6038', bevel=0.004, shadow=0.2)
    cv.shape(rect(ix0, iy0 + 0.0, ix1, iy0 + 0.012), wood, bevel=0.003, shadow=0.35)
    # the staircase that climbs straight into the ceiling
    st = stairs(0.205, iy1, 0.50, fl + 0.03, 9)
    cv.shape(st, vgrad('#d8a868', '#9a6a38', fl, iy1), bevel=0.004, shadow=0.45, outline=0.55)
    rail = line([(0.21, iy1 - 0.075), (0.50, fl + 0.03 - 0.075)], 0.008)
    bal = lines([((0.205 + (0.50 - 0.205) * t, iy1 - (iy1 - fl - 0.03) * t - 0.075 + 0.0), (0.205 + (0.50 - 0.205) * t, iy1 - (iy1 - fl - 0.03) * t)) for t in np.linspace(0.06, 0.94, 8)], 0.004)
    cv.shape(union(rail, bal), '#5a3218', bevel=0.003, shadow=0.3, outline=0.4)
    cv.shape(rect(0.505, fl + 0.03, 0.512, iy1), '#5a3218', bevel=0.002, shadow=0.2, outline=0.3)
    # upstairs: a lamp, a picture and (splash) a lost spy with his map upside down in a corridor ending at a wall
    cv.shape(rect(0.24, 0.45, 0.31, 0.51), '#c8a040', bevel=0.004, shadow=0.35, outline=0.4)
    cv.shape(rect(0.25, 0.46, 0.30, 0.50), '#6a9ac0', bevel=0.002, shadow=0, outline=0.2)
    dw = rect(0.545, 0.465, 0.625, fl)
    cv.shape(dw, masonry('#b8604a', 0.545, fl, 0.03, 0.014, joint=0.18), bevel=0.003, shadow=0, outline=0.4)
    cv.shape(sub(rect(0.533, 0.452, 0.637, fl), dw), '#e0c090', bevel=0.003, shadow=0.3, outline=0.5)
    if WIDE:
        sh_, (shx, shy), shr = folk(cv, 0.44, fl - 0.003, 0.20, d=1, top='#c8b080', low='#c8b080', robe=1.15, arm=(70, 110), arm2=(60, 120), hair=None, mood='o', sh=0.2)
        cv.shape(union(ell(shx, shy - shr * 0.75, shr * 2.0, shr * 0.4), ell(shx, shy - shr * 1.15, shr * 1.0, shr * 0.75) * band(-1, shy - shr * 0.7)), '#5a4a3a', bevel=0.004, shadow=0, outline=0.4)
        mpx, mpy = sh_[0] + 0.01, sh_[1] - 0.03
        mp = rect(mpx - 0.04, mpy - 0.03, mpx + 0.04, mpy + 0.03)
        cv.shape(mp, '#efe2b8', bevel=0.003, shadow=0.2, outline=0.45)
        cv.over('#4a8ac0', line([(mpx - 0.04, mpy + 0.01), (mpx - 0.01, mpy - 0.01), (mpx + 0.04, mpy + 0.012)], 0.004) * mp)
        cv.over('#6aa04a', ell(mpx + 0.015, mpy + 0.016, 0.012, 0.008) * mp)
        cv.over('#c0302a', poly([(mpx - 0.02, mpy + 0.022), (mpx - 0.012, mpy - 0.006), (mpx - 0.028, mpy - 0.006)]) * mp)
    cv.shape(sub(rect(ix0 - 0.018, iy0 - 0.018, ix1 + 0.018, iy1 + 0.02), rect(ix0, iy0, ix1, iy1 + 0.02)), cream, bevel=0.005, shadow=0.3)
    # gable roof with fish-scale shingles and lacy trim
    cv.shape(poly([(0.09, 0.375), (0.41, 0.15), (0.73, 0.375)]), shing(roofc), bevel=0.016, shadow=0.4)
    cv.shape(sub(poly([(0.09, 0.375), (0.41, 0.15), (0.73, 0.375)]), poly([(0.13, 0.37), (0.41, 0.175), (0.69, 0.37)])), cream, bevel=0.004, shadow=0.15)
    cv.shape(ell(0.41, 0.29, 0.035, 0.035), cream, bevel=0.006, shadow=0.3)
    cv.shape(ell(0.41, 0.29, 0.024, 0.024), '#3a5068', bevel=0.004, depth=-1, shadow=0, gloss=0.4)
    # the tower, with a door opening onto thin air
    tx0, tx1 = 0.69, 0.87
    cv.shape(rect(tx0, 0.27, tx1, 0.91), clap('#e6c88e'), bevel=0.014, depth=1.3, shadow=0.4)
    cv.shape(rects([(tx0 - 0.008, 0.265, tx1 + 0.008, 0.285), (tx0 - 0.008, 0.62, tx1 + 0.008, 0.635)]), cream, bevel=0.004, shadow=0.3)
    cv.shape(union(rect(0.75, 0.72, 0.81, 0.82), ell(0.78, 0.72, 0.03, 0.03)), '#3a5068', bevel=0.004, depth=-1, shadow=0, outline=0.45)
    cv.shape(rect(0.75, 0.43, 0.81, 0.565), '#1e140e', bevel=0.004, depth=-1, shadow=0, outline=0.5)
    cv.shape(poly([(0.81, 0.43), (0.86, 0.445), (0.86, 0.58), (0.81, 0.565)]), '#7a4a2a', bevel=0.004, shadow=0.35, outline=0.5)
    cv.shape(ell(0.852, 0.512, 0.004, 0.004), '#e8c050', bevel=0.002, shadow=0, outline=0.2)
    cv.shape(poly([(tx0 - 0.03, 0.27), (0.78, 0.055), (tx1 + 0.03, 0.27)]), shing('#5a4e5e'), bevel=0.014, shadow=0.4)
    cv.shape(union(line([(0.78, 0.06), (0.78, 0.03)], 0.006), ell(0.78, 0.03, 0.008, 0.008)), '#c8a040', bevel=0.002, shadow=0, outline=0.4)
    return fin(cv, 'gold', 'gold')


# ============================================================== 9. Cheval's Ideal Palace (World)
STONES = ['#c9a46a', '#b08a58', '#d8c08a', '#9a9a92', '#8a7a62', '#c8b89a', '#a0703e', '#b8b0a0']


def elephant(cx, base, s, d=1):
    return union(ell(cx, base - s * 0.55, s * 0.4, s * 0.26), ell(cx + d * s * 0.42, base - s * 0.7, s * 0.2, s * 0.2),
                 ell(cx + d * s * 0.32, base - s * 0.68, s * 0.14, s * 0.22),
                 blade(bez((cx + d * s * 0.55, base - s * 0.62), (cx + d * s * 0.7, base - s * 0.3), (cx + d * s * 0.62, base - s * 0.1), 10), s * 0.12, s * 0.06),
                 lines([((cx + k * s, base - s * 0.4), (cx + k * s, base)) for k in (-0.28, -0.12, 0.12, 0.28)], s * 0.13))


def wheelbarrow(cv, rng, x0, x1, base, s, pile=True):
    """Wooden wheelbarrow heaped with knobbly stones, wheel at the right (x1) end."""
    ty = base - s * 0.30
    cv.shape(lines([((x0, ty - s * 0.06), (x1 - s * 0.08, ty + s * 0.02))], s * 0.035), '#8a5a2e', bevel=0.004, shadow=0.35, outline=0.55)
    cv.shape(lines([((x0 + (x1 - x0) * 0.35, ty + s * 0.05), (x0 + (x1 - x0) * 0.32, base))], s * 0.035), '#7a4a26', bevel=0.003, shadow=0.3, outline=0.55)
    if pile:
        heap = ells([(x0 + (x1 - x0) * (0.42 + 0.48 * rng.random()), ty - s * (0.04 + 0.22 * rng.random() ** 1.5) * (1 - abs(rng.random() - 0.5)),
                      s * (0.06 + 0.035 * rng.random()), s * (0.05 + 0.03 * rng.random())) for _ in range(16)])
        heap = union(heap, ells([(x0 + (x1 - x0) * (0.5 + 0.1 * k), ty - s * (0.22 + 0.02 * k), s * 0.075, s * 0.06) for k in range(3)]))
        cv.shape(heap, pebbles(rng, x0, ty - s * 0.5, x1, ty + 0.02, s * 0.06, ['#d8c08a', '#c9a46a', '#b8b0a0', '#e0d0b0', '#a8a090', '#c88a52'], relief=1.2,
                               mortar='#5a4a3a', seam=0.9), bevel=s * 0.03, depth=1.3, shadow=0.4, outline=0.55)
    tray = poly([(x0 + (x1 - x0) * 0.36, ty - s * 0.08), (x1 - s * 0.02, ty - s * 0.12), (x1 - s * 0.1, ty + s * 0.08), (x0 + (x1 - x0) * 0.42, ty + s * 0.06)])
    cv.shape(tray, masonry('#c48444', x0, ty, 0.9, s * 0.05, joint=0.15), bevel=s * 0.02, shadow=0.4, outline=0.6)
    wx, wy, wr = x1 - s * 0.09, base - s * 0.1, s * 0.1
    cv.shape(ring(wx, wy, wr, wr, s * 0.035), '#5a4028', bevel=0.004, shadow=0.4, outline=0.6)
    cv.shape(lines([((wx - wr, wy), (wx + wr, wy)), ((wx, wy - wr), (wx, wy + wr))], s * 0.015), '#6a4a2a', bevel=0, shadow=0, outline=0.3)
    cv.shape(ell(wx, wy, s * 0.02, s * 0.02), '#8a8a8a', bevel=0.002, shadow=0, outline=0.3)


def hz_chevals_ideal_palace():
    cv = Canvas(40109)
    rng = cv.rng
    hz = 0.80
    sky2(cv, '#2f78d0', '#cfe8f6', hz, clouds=0.25)
    K.land(cv, '#c8ae78', hz, haze_col='#eef2ea', haze=0.3, rough=0.3)
    r = 0.012 if WIDE else 0.025
    tex = pebbles(rng, XMIN, 0.0, XMAX, 1.0, r, STONES, relief=1.1, mortar='#7a6a52', seam=0.6)
    tex2 = pebbles(rng, XMIN, 0.0, XMAX, 1.0, r * 0.9, ['#e6dcc6', '#d8cdb4', '#efe6d2', '#cfc2a4'], relief=0.9, mortar='#8a7a62', seam=0.5)
    if WIDE:
        # the long palace front: grottoes, little temples, towers, giants and animals
        body = union(rect(-0.24, 0.46, 1.24, 0.90), ells([(x, 0.46, 0.06, 0.05) for x in np.arange(-0.2, 1.25, 0.09)]))
        for (x, w, h) in ((-0.14, 0.05, 0.17), (0.08, 0.04, 0.12), (0.94, 0.045, 0.14), (1.18, 0.05, 0.2)):
            body = union(body, rrect(x - w, 0.46 - h, x + w, 0.5, 0.02), ell(x, 0.46 - h, w * 1.1, w * 0.9),
                         poly([(x - w * 0.5, 0.46 - h - w * 0.5), (x, 0.46 - h - w * 2.4), (x + w * 0.5, 0.46 - h - w * 0.5)]))
        cv.shape(body, tex, bevel=0.03, depth=1.3, shadow=0.4, outline=0.5)
        grot = union(*[union(rect(x - 0.045, 0.70, x + 0.045, 0.90), ell(x, 0.70, 0.045, 0.05)) for x in (-0.18, -0.02, 1.17)])
        cv.shape(grot, '#2a2018', bevel=0.012, depth=-1.2, shadow=0, outline=0.5)
        temples = union(*[union(rect(x - 0.035, 0.38, x + 0.035, 0.46), ell(x, 0.38, 0.035, 0.04) * band(-1, 0.385)) for x in (0.20, 0.82)])
        cv.shape(temples, tex2, bevel=0.01, shadow=0.35, outline=0.5)
        for x, a in ((0.80, None), (0.915, 'up'), (1.03, None)):
            cv.shape(X.figure(x, 0.885, 0.34, arm=a), tex2, bevel=0.016, depth=1.3, shadow=0.45, outline=0.6)
        cv.shape(union(elephant(-0.08, 0.66, 0.16, 1), elephant(1.10, 0.66, 0.13, -1)), tex2, bevel=0.012, shadow=0.45, outline=0.5)
    # the fantastic tower of pebbles
    tw = union(rrect(0.40, 0.48, 0.88, 0.91, 0.03), ells([(x, 0.49, 0.045, 0.04) for x in np.arange(0.42, 0.88, 0.07)]),
               rrect(0.50, 0.28, 0.80, 0.52, 0.03), ells([(x, 0.29, 0.04, 0.035) for x in np.arange(0.52, 0.80, 0.06)]),
               rrect(0.58, 0.20, 0.72, 0.30, 0.02), ell(0.65, 0.20, 0.075, 0.06), poly([(0.62, 0.17), (0.65, 0.07), (0.68, 0.17)]),
               poly([(0.48, 0.50), (0.51, 0.36), (0.54, 0.50)]), poly([(0.82, 0.50), (0.85, 0.34), (0.88, 0.50)]),
               ell(0.51, 0.35, 0.02, 0.02), ell(0.85, 0.33, 0.02, 0.02))
    cv.shape(tw, tex, bevel=0.035, depth=1.4, shadow=0.45, outline=0.55)
    cv.shape(union(rect(0.47, 0.72, 0.57, 0.91), ell(0.52, 0.72, 0.05, 0.06), rect(0.71, 0.74, 0.79, 0.91), ell(0.75, 0.74, 0.04, 0.05)), '#241a12', bevel=0.012, depth=-1.2, shadow=0, outline=0.5)
    cv.shape(union(ell(0.65, 0.40, 0.05, 0.055), ell(0.65, 0.60, 0.04, 0.045)), '#2e241a', bevel=0.01, depth=-1.2, shadow=0, outline=0.45)
    cv.shape(union(ells([(0.645, 0.162, 0.016, 0.016)]), X.figure(0.65, 0.52, 0.14, arm='up')), tex2, bevel=0.008, shadow=0.35, outline=0.5)
    if WIDE:
        wheelbarrow(cv, rng, 0.06, 0.44, 0.95, 0.42)
        hand, (hx, hy), hr = folk(cv, -0.03, 0.975, 0.34, d=1, top='#2a4a8a', low='#26407a', skin='#e0b088', hair=None, arm=(85, 95), arm2=(80, 95),
                                  lean=0.35, stride=0.3, hat=('cap', '#1e2e5a'), mood='smile')
        cv.shape(blade([(hx + 0.012, hy + hr * 0.45), (hx + 0.026, hy + hr * 0.52), (hx + 0.04, hy + hr * 0.42)], hr * 0.35, hr * 0.12), '#3a2a1c', bevel=0.002, shadow=0, outline=0.2)
        cv.shape(line([(-0.07, 0.975 - 0.34 * 0.76), (0.0, 0.975 - 0.34 * 0.45)], 0.01), '#6a3a1a', bevel=0.002, shadow=0, outline=0.3)
        cv.shape(rrect(-0.025, 0.975 - 0.34 * 0.5, 0.055, 0.975 - 0.34 * 0.32, 0.01), '#8a4a22', bevel=0.008, shadow=0.3, outline=0.5)
        cv.shape(rot(rect(0.0, 0.975 - 0.34 * 0.66, 0.03, 0.975 - 0.34 * 0.6), -20, 0.015, 0.975 - 0.34 * 0.63), '#f8f6ee', bevel=0.003, shadow=0, outline=0.45)
    else:
        wheelbarrow(cv, rng, 0.05, 0.52, 0.955, 0.6)
    return fin(cv, 'gold', 'gold')


# ============================================================== 10. The Big Duck (National)
def duck_mask(cx, cy, s, d=1, tail=0.55):
    """Sitting duck facing d. Returns (mask, head centre, bill mask)."""
    body = ell(cx, cy, s * 0.5, s * 0.3)
    tl = poly([(cx - d * s * 0.28, cy - s * 0.2), (cx - d * s * tail, cy - s * 0.34), (cx - d * s * (tail - 0.08), cy - s * 0.02)])
    hx, hy = cx + d * s * 0.36, cy - s * 0.52
    neck = poly([(cx + d * s * 0.16, cy - s * 0.14), (hx - d * s * 0.12, hy + s * 0.02), (hx + d * s * 0.12, hy + s * 0.04), (cx + d * s * 0.48, cy - s * 0.04)])
    head = ell(hx, hy, s * 0.17, s * 0.155)
    bill = poly([(hx + d * s * 0.1, hy - s * 0.02), (hx + d * s * 0.4, hy + s * 0.01), (hx + d * s * 0.42, hy + s * 0.06), (hx + d * s * 0.1, hy + s * 0.09)])
    return union(body, tl, neck, head), (hx, hy), bill


def hz_big_duck():
    cv = Canvas(40110)
    rng = cv.rng
    hz = 0.72
    sky2(cv, '#3a86d8', '#d8eef8', hz, clouds=0.35)
    K.land(cv, '#78ac4a', hz, haze_col='#e8f4f0', haze=0.3, rough=0.2)
    cv.over('#5f9a3a', np.clip(np.sin((YN - hz) * 160) * 0.5, 0, 1) * band(hz + 0.02, 1.02) * 0.25)
    if WIDE:
        # farmhouse, barn and telephone poles on the flat fields
        cv.shape(rect(-0.20, 0.62, -0.06, 0.73), '#f2f0ea', bevel=0.006, shadow=0.3)
        cv.shape(poly([(-0.21, 0.625), (-0.13, 0.57), (-0.05, 0.625)]), '#5a5a62', bevel=0.008, shadow=0.3)
        cv.over('#3a5068', rects([(-0.18, 0.65, -0.16, 0.68), (-0.12, 0.65, -0.10, 0.68)]))
        cv.shape(rect(-0.03, 0.64, 0.07, 0.73), '#b03a2a', bevel=0.006, shadow=0.3)
        cv.shape(poly([(-0.04, 0.645), (0.02, 0.60), (0.08, 0.645)]), '#6a3a2a', bevel=0.008, shadow=0.3)
        cv.shape(lines([((x, 0.74), (x, 0.52)) for x in (-0.24, 0.90, 1.18)] + [((x - 0.03, 0.55), (x + 0.03, 0.55)) for x in (-0.24, 0.90, 1.18)], 0.006), '#6a5040', bevel=0, shadow=0.15, outline=0.35)
        cv.over('#3a3030', lines([[(x, 0.553 + 0.012 * ((x - 0.9) / 0.28) ** 2 * 0) for x in np.linspace(0.90, 1.18, 8)], [(-0.3, 0.556), (-0.24, 0.553)]], 0.003) * 0.6)
    # the two-lane road
    cv.shape(band(0.86, 0.97) if WIDE else band(0.88, 1.02), vgrad('#6a6a6e', '#4a4a50', 0.86, 0.97), bevel=0, shadow=0.2, outline=0.4)
    if WIDE:
        cv.over('#f2f0e0', rects([(x, 0.913, x + 0.06, 0.92) for x in np.arange(XMIN, XMAX, 0.12)]))
        cv.over('#9a8a5a', band(0.97, 1.02) * 0.9)
    # the duck
    cx, cy, s = 0.42, 0.62, 0.58
    m, (hx, hy), bill = duck_mask(cx, cy, s, 1)
    cv.shape(rect(cx - s * 0.46, cy + s * 0.22, cx + s * 0.46, cy + s * 0.34), '#b8b4a8', bevel=0.008, shadow=0.45)
    cv.shape(m, np.clip(full3('#f6f6f2') * (0.94 + 0.08 * noise(rng, 20, 2))[..., None], 0, 1), bevel=0.06, depth=1.3, gloss=0.35, shadow=0.45, outline=0.6)
    cv.mul(arc(cx - s * 0.06, cy - s * 0.04, s * 0.32, s * 0.16, 200, 340, 0.008) * m, 0.25)
    cv.mul(arc(cx - s * 0.1, cy + s * 0.02, s * 0.3, s * 0.2, 10, 90, 0.008) * m, 0.2)
    cv.shape(bill, '#f0b030', bevel=0.016, gloss=0.5, shadow=0.3, outline=0.55)
    cv.mul(line([(hx + s * 0.12, hy + s * 0.04), (hx + s * 0.4, hy + s * 0.035)], 0.005) * bill, 0.4)
    ex, ey = hx + s * 0.02, hy - s * 0.03
    cv.shape(ell(ex, ey, s * 0.055, s * 0.055), '#d8dce2', bevel=0.008, gloss=0.8, shadow=0.2, outline=0.55)
    cv.glow(ell(ex, ey, s * 0.035, s * 0.035), '#ff2a1a', 0.03, 0.9)
    cv.shape(ell(ex, ey, s * 0.036, s * 0.036), rgrad(ex - 0.006, ey - 0.006, s * 0.05, '#ff9a80', '#b80c0c'), bevel=0.008, gloss=0.9, shadow=0, outline=0.4)
    dx0, dx1, dy0 = cx + s * 0.28, cx + s * 0.40, cy - s * 0.04
    cv.shape(union(rect(dx0 - 0.01, dy0, dx1 + 0.01, cy + s * 0.27), ell((dx0 + dx1) / 2, dy0, (dx1 - dx0) / 2 + 0.01, 0.04)), '#2e5a3a', bevel=0.006, shadow=0.2, outline=0.5)
    cv.shape(union(rect(dx0, dy0 + 0.01, dx1, cy + s * 0.27), ell((dx0 + dx1) / 2, dy0 + 0.01, (dx1 - dx0) / 2, 0.035)), '#e8e0cc', bevel=0.005, shadow=0, outline=0.4)
    cv.shape(rect(dx0 + 0.012, dy0 + 0.015, dx1 - 0.012, dy0 + 0.06), '#5a86b0', bevel=0.003, depth=-1, shadow=0, outline=0.4, gloss=0.5)
    if WIDE:
        # blank sign board, a line of real ducks, an old black car and a staring family
        cv.shape(poly([(0.80, 0.86), (0.82, 0.74), (0.97, 0.745), (0.96, 0.86)]), '#f4f0e2', bevel=0.006, shadow=0.4, outline=0.55)
        cv.shape(lines([((0.82, 0.86), (0.835, 0.89)), ((0.95, 0.86), (0.94, 0.89))], 0.008), '#6a5040', bevel=0, shadow=0.2, outline=0.4)
        for i, x in enumerate(np.arange(-0.18, 0.12, 0.065)):
            dm, (dhx, dhy), db = duck_mask(x, 0.885 - 0.004 * (i % 2), 0.075, 1, tail=0.5)
            cv.shape(dm, '#fbfbf8', bevel=0.008, gloss=0.4, shadow=0.35, outline=0.55)
            cv.shape(db, '#f0a020', bevel=0.003, shadow=0, outline=0.4)
            cv.shape(lines([((x - 0.008, 0.90), (x - 0.012 + 0.008 * (i % 2), 0.915)), ((x + 0.008, 0.90), (x + 0.01 - 0.008 * (i % 2), 0.915))], 0.005), '#f0a020', bevel=0, shadow=0, outline=0.3)
            cv.over('#1a1a1a', ell(dhx + 0.004, dhy - 0.004, 0.004, 0.004))
        car = union(rrect(0.96, 0.82, 1.24, 0.89, 0.02), rrect(1.02, 0.76, 1.17, 0.83, 0.02), ells([(0.99, 0.84, 0.05, 0.035), (1.20, 0.84, 0.05, 0.035)]))
        cv.shape(car, '#1e1e24', bevel=0.012, gloss=0.6, shadow=0.45, outline=0.6)
        cv.shape(rects([(1.035, 0.77, 1.09, 0.815), (1.10, 0.77, 1.155, 0.815)]), '#9ac0d8', bevel=0.003, gloss=0.6, shadow=0, outline=0.4)
        for (x, y) in ((1.06, 0.80), (1.13, 0.80)):
            cv.shape(ell(x, y, 0.014, 0.016), '#e0b890', bevel=0.003, shadow=0, outline=0.4)
            cv.over('#2a1a14', ell(x - 0.004, y - 0.002, 0.004, 0.005) * 0.9)
        cv.shape(ells([(1.0, 0.89, 0.035, 0.035), (1.19, 0.89, 0.035, 0.035)]), '#2a2a2e', bevel=0.01, shadow=0.3, outline=0.6)
        cv.shape(ells([(1.0, 0.89, 0.016, 0.016), (1.19, 0.89, 0.016, 0.016)]), '#c8ccd0', bevel=0.004, gloss=0.7, shadow=0, outline=0.4)
        cv.shape(ells([(0.95, 0.84, 0.012, 0.01)]), '#f6f0c0', bevel=0.003, gloss=0.8, shadow=0, outline=0.4)
        folk(cv, 0.90, 0.985, 0.2, d=-1, top='#4a5a7a', low='#3a3a40', arm=150, arm2=(40, 100), tilt=-10, hat=('cap', '#3a3a40'), mood='o')
        folk(cv, 0.80, 0.99, 0.12, d=-1, top='#d84a3a', low='#3a5a8a', arm=165, arm2=20, tilt=-6, mood='o')
        folk(cv, 1.0, 0.99, 0.19, d=-1, top='#7aa0c8', low='#7aa0c8', robe=1.5, arm=(40, 130), arm2=0, tilt=-8, hat=('bonnet', '#e8d8b0'), mood='o')
    return fin(cv, 'silver', 'silver')


# ============================================================== 11. Rock Garden of Chandigarh (World)
CROCK = ['#f6f4ee', '#f6f4ee', '#2a62c8', '#e0402e', '#f2c22a', '#2fa85a', '#e870aa', '#38b8c8', '#f08a2a']


def dancer(cx, base, s, d=1):
    """Mask of a dancer: one arm curved overhead, the other flung out, one knee lifted, skirt flaring."""
    return union(ell(cx + d * s * 0.02, base - s * 0.88, s * 0.075, s * 0.085),
                 poly([(cx - s * 0.09, base - s * 0.79), (cx + s * 0.1, base - s * 0.79), (cx + s * 0.07, base - s * 0.55), (cx - s * 0.06, base - s * 0.55)]),
                 poly([(cx - s * 0.07, base - s * 0.58), (cx + s * 0.08, base - s * 0.58), (cx + d * s * 0.27, base - s * 0.32), (cx + d * s * 0.04, base - s * 0.37),
                       (cx - d * s * 0.25, base - s * 0.30)]),
                 lines([((cx - d * s * 0.04, base - s * 0.36), (cx - d * s * 0.06, base)), ((cx + d * s * 0.04, base - s * 0.36), (cx + d * s * 0.21, base - s * 0.22), (cx + d * s * 0.12, base - s * 0.05))], s * 0.065),
                 lines([((cx + d * s * 0.08, base - s * 0.77), (cx + d * s * 0.21, base - s * 0.92), (cx + d * s * 0.12, base - s * 1.06)),
                        ((cx - d * s * 0.08, base - s * 0.77), (cx - d * s * 0.24, base - s * 0.69), (cx - d * s * 0.36, base - s * 0.78))], s * 0.058))


def bangles(cv, cx, base, s, d=1):
    rs = [(cx + d * s * (0.21 - 0.09 * t), base - s * (0.92 + 0.14 * t), s * 0.048, s * 0.02, c) for t, c in zip((0.35, 0.55, 0.75), ('#e02a3a', '#2a8ae0', '#2ab84a'))]
    rs += [(cx - d * s * (0.24 + 0.12 * t), base - s * (0.69 + 0.09 * t), s * 0.02, s * 0.046, c) for t, c in zip((0.35, 0.55, 0.75), ('#f0c020', '#e02a8a', '#2ac8c8'))]
    for (x, y, rx, ry, c) in rs:
        cv.shape(ring(x, y, rx, ry, max(0.004, s * 0.016)), c, bevel=0.003, gloss=0.9, shadow=0.15, outline=0.45, ow=0.004)


def hz_rock_garden_chandigarh():
    cv = Canvas(40111)
    rng = cv.rng
    r = 0.011 if WIDE else 0.022
    # a shady gorge: leaves overhead, sun flecks, a wall of rubble, a floor of beaten earth
    cv.fill(vgrad('#24401f', '#4a6034', 0.0, 0.45))
    cv.over('#3f6e2e', np.clip((noise(rng, 9, 3) - 0.38) * 3, 0, 1) * 0.85)
    cv.add('#e8f6a8', np.clip((noise(rng, 16, 2) - 0.64) * 5, 0, 1) * 0.45)
    rocks = pebbles(rng, XMIN, 0.0, XMAX, 1.0, 0.04 if WIDE else 0.06, ['#8a7a68', '#9a8a74', '#7a6e60', '#a8987e', '#6e6458'], relief=0.9, mortar='#4e463c', seam=0.6)
    wtop = 0.27 + (0.04 * np.sin(XN * 4.0) if WIDE else 0.0)
    cv.shape(np.clip((YN - wtop) * 300, 0, 1), rocks, bevel=0.02, shadow=0.45, outline=0.5)
    if not WIDE:
        cv.mul(np.clip((YN - wtop) * 300, 0, 1) * np.clip(1 - dist(0.55, 0.55) / 0.75, 0.0, 1) ** 0.5, 0.35)
    cv.over(vgrad('#9a8862', '#5e4e38', 0.84, 1.0), np.clip((YN - (0.84 if WIDE else 0.9)) * 300, 0, 1))
    mosaic = pebbles(rng, XMIN, 0.0, XMAX, 1.0, r, CROCK, relief=0.35, mortar='#e6e0d2', seam=0.9, jit=0.1)
    if WIDE:
        # a winding wall of rubble with rows of crockery figures, a waterfall at the left, the sink-and-bicycle man at the right
        wall = np.clip((YN - (0.54 + 0.05 * np.sin(XN * 5.0))) * 300, 0, 1) * np.clip(((0.64 + 0.05 * np.sin(XN * 5.0)) - YN) * 300, 0, 1)
        cv.shape(wall, rocks, bevel=0.015, shadow=0.4, outline=0.45)
        back = Z()
        for i, x in enumerate(np.arange(-0.22, 1.25, 0.075)):
            if 0.28 < x < 0.72:
                continue
            yb = 0.545 + 0.05 * math.sin(x * 5.0)
            back = union(back, dancer(x, yb, 0.13, 1 if i % 2 else -1) if i % 3 else union(ell(x, yb - 0.08, 0.035, 0.08), ell(x, yb - 0.17, 0.02, 0.022), ell(x, yb - 0.2, 0.03, 0.012)))
        cv.shape(back, mosaic, bevel=0.008, depth=1.2, shadow=0.45, outline=0.5)
        cv.shape(np.clip((YN - (0.80 + 0.012 * np.sin(XN * 9.0))) * 300, 0, 1), vgrad('#9a8862', '#5e4e38', 0.80, 1.0), bevel=0.006, shadow=0.3, outline=0.4)
        fx = -0.12
        cv.shape(poly([(-0.27, 0.80), (-0.24, 0.30), (-0.16, 0.26), (-0.06, 0.34), (-0.02, 0.80)]), rocks, bevel=0.03, shadow=0.4, outline=0.5)
        fall = poly([(fx - 0.03, 0.34), (fx + 0.03, 0.34), (fx + 0.05, 0.80), (fx - 0.05, 0.80)], soft=2.0)
        cv.over(np.clip(full3('#dff4ff') * (0.8 + 0.3 * (np.sin(XN * 300 + YN * 20) > 0))[..., None], 0, 1), fall * 0.9)
        cv.shape(ell(fx, 0.82, 0.14, 0.04), '#5aa8c8', bevel=0.006, depth=-1, shadow=0, gloss=0.6)
        cv.add('#ffffff', ell(fx, 0.80, 0.08, 0.02, soft=4.0) * 0.6)
        sx = 1.07
        cv.shape(union(ring(sx - 0.06, 0.86, 0.035, 0.035, 0.006), ring(sx + 0.06, 0.86, 0.035, 0.035, 0.006),
                       lines([((sx - 0.06, 0.86), (sx - 0.01, 0.74), (sx + 0.06, 0.86)), ((sx - 0.01, 0.74), (sx + 0.03, 0.74)),
                              ((sx - 0.05, 0.62), (sx - 0.12, 0.54)), ((sx + 0.05, 0.62), (sx + 0.13, 0.55))], 0.009)), '#d0d6dc', bevel=0.003, gloss=0.6, shadow=0.35, outline=0.6)
        cv.shape(union(rrect(sx - 0.06, 0.58, sx + 0.06, 0.70, 0.03), ell(sx, 0.58, 0.06, 0.015)), '#f2f4f6', bevel=0.02, gloss=0.8, shadow=0.4, outline=0.55)
        cv.shape(ell(sx, 0.582, 0.045, 0.01), '#8a9aa8', bevel=0.003, depth=-1, shadow=0, outline=0.3)
        cv.shape(union(ell(sx, 0.50, 0.035, 0.04), rect(sx - 0.006, 0.535, sx + 0.006, 0.58)), '#d8dde2', bevel=0.01, gloss=0.8, shadow=0.3, outline=0.5)
        cv.shape(rects([(sx - 0.03, 0.555, sx - 0.022, 0.585), (sx + 0.022, 0.555, sx + 0.03, 0.585)]), '#c8a040', bevel=0.002, shadow=0, outline=0.3)
        # Nek Chand sets down a new figure; visitors in bright clothes stroll by
        hand, _, _ = folk(cv, 0.86, 0.985, 0.30, d=-1, top='#f4f2ea', low='#f4f2ea', skin='#a8744c', hair=None, lean=0.55, arm=(110, 100), arm2=(100, 90),
                          hat=('white', '#fbfaf6'), mood='smile')
        cv.shape(dancer(hand[0] - 0.03, hand[1] + 0.02, 0.10, -1), mosaic, bevel=0.006, shadow=0.35, outline=0.5)
        folk(cv, 0.02, 0.985, 0.29, d=1, top='#e83a7a', low='#e83a7a', skin='#a8744c', hair='#1a1414', robe=1.6, arm=(30, 120), arm2=0, stride=0.15, mood='smile')
        cv.shape(blade(bez((0.0, 0.985 - 0.29 * 0.78), (0.06, 0.985 - 0.29 * 0.6), (0.04, 0.985 - 0.29 * 0.2), 10), 0.03, 0.02), '#f6c030', bevel=0.004, shadow=0, outline=0.3)
        folk(cv, 0.15, 0.985, 0.27, d=1, top='#f08a2a', low='#f4f0e6', skin='#b07a52', hair='#1a1414', arm=(60, 150), arm2=0, stride=0.25, mood='smile')
        folk(cv, -0.12, 0.985, 0.20, d=1, top='#3aa0c8', low='#3aa0c8', skin='#a8744c', hair='#1a1414', robe=1.5, arm=10, arm2=0, stride=0.15)
    # the dancer of broken china and glass bangles on her rock
    cv.shape(union(ell(0.52, 0.92, 0.2, 0.05), rect(0.32, 0.92, 0.72, 1.05)), rocks, bevel=0.02, shadow=0.45, outline=0.5)
    s = 0.80
    cv.shape(dancer(0.55, 0.92, s, 1), mosaic, bevel=0.03, depth=1.3, gloss=0.35, shadow=0.5, outline=0.6)
    bangles(cv, 0.55, 0.92, s, 1)
    hx, hy = 0.55 + s * 0.02, 0.92 - s * 0.88
    cv.shape(ells([(hx - 0.012, hy - 0.008, 0.007, 0.009), (hx + 0.026, hy - 0.008, 0.007, 0.009)]), '#1a1a2a', bevel=0.002, shadow=0, outline=0.2)
    # dappled shade from the trees above
    leafsh = np.clip((noise(rng, 7, 3) - 0.48) * 4, 0, 1)
    cv.mul(leafsh, 0.35)
    cv.add('#fff2c8', np.clip((noise(rng, 9, 3) - 0.62) * 5, 0, 1) * 0.25)
    return fin(cv, 'gold', 'gold')


# ============================================================== 12. Russell's Teapot (World)
def teapot(cv, cx, cy, s, col='#fbfaf6', deco='#2f62d8'):
    """Dainty china teapot with a curved spout, ring handle, lid and knob, and little blue flowers."""
    body = ell(cx, cy, s * 0.5, s * 0.36)
    m = union(body, ell(cx, cy - s * 0.33, s * 0.27, s * 0.1), ell(cx, cy - s * 0.45, s * 0.075, s * 0.065), ell(cx, cy + s * 0.31, s * 0.3, s * 0.07),
              blade(bez((cx + s * 0.36, cy + s * 0.06), (cx + s * 0.66, cy + s * 0.04), (cx + s * 0.8, cy - s * 0.3), 10), s * 0.17, s * 0.07),
              ring(cx - s * 0.52, cy - s * 0.02, s * 0.17, s * 0.2, s * 0.075))
    cv.glow(m, '#cfe0ff', max(0.004, s * 0.25), 0.45)
    cv.shape(m, col, bevel=s * 0.14, depth=1.3, gloss=0.8, shadow=0, outline=0.5, ow=max(0.004, s * 0.05))
    fl = Z()
    for (fx, fy) in ((-0.2, -0.05), (0.12, 0.08), (0.3, -0.12), (-0.05, 0.16)):
        for k in range(5):
            a = k * 2 * math.pi / 5
            fl = union(fl, ell(cx + s * (fx + 0.06 * math.cos(a)), cy + s * (fy + 0.06 * math.sin(a)), s * 0.045, s * 0.045))
    cv.over(deco, fl * body * 0.9)
    cv.over('#f2c84a', ells([(cx + s * fx, cy + s * fy, s * 0.03, s * 0.03) for (fx, fy) in ((-0.2, -0.05), (0.12, 0.08), (0.3, -0.12), (-0.05, 0.16))]) * body)
    cv.over(deco, ring(cx, cy - s * 0.33, s * 0.27, s * 0.1, max(0.003, s * 0.03)) * 0.8)


def hz_russells_teapot():
    cv = Canvas(40112)
    rng = cv.rng
    cv.fill(vgrad('#020308', '#06081a'))
    nn = noise(rng, 3, 4)
    cv.add('#6a5a9a', np.clip((nn - 0.45) * 1.6, 0, 1) * np.clip(1 - np.abs((YN - 0.4) + (XN - 0.5) * 0.3) / 0.25, 0, 1) * 0.15)
    K.stars(cv, 140 if WIDE else 60)
    sx, sy = (0.14, 0.13) if WIDE else (0.86, 0.12)
    d = dist(sx, sy)
    cv.add('#ffd890', np.clip(1 - d / 0.5, 0, 1) ** 2.5 * 0.5)
    cv.add('#fff8e0', np.clip(1 - d / 0.06, 0, 1) ** 1.5)
    cv.over('#fffdf2', ell(sx, sy, 0.012, soft=1.5))
    # the faint dotted orbit; Earth (blue) and Mars (red) are mere dots
    ox, orx, ory = 0.5, (0.80 if WIDE else 0.42), (0.20 if WIDE else 0.15)
    ty = 0.50 if WIDE else 0.585
    oy = ty - ory
    pts = [(ox + orx * math.cos(math.radians(k)), oy + ory * math.sin(math.radians(k)), 0.003 if WIDE else 0.006, 0.003 if WIDE else 0.006)
           for k in range(0, 360, 3 if WIDE else 7)]
    cv.add('#b8c4e0', ells(pts, soft=1.0) * (0.45 if WIDE else 0.55))
    ex, mx = (-0.13, 1.13) if WIDE else (0.12, 0.88)
    for (x, y, rr, c) in ((ex, 0.60, 0.016 if WIDE else 0.03, '#3a8ae8'), (mx, 0.50, 0.012 if WIDE else 0.024, '#e0502a')):
        cv.glow(ell(x, y, rr), c, rr * 2.5, 0.7)
        cv.shape(ell(x, y, rr), rgrad(x - rr * 0.4, y - rr * 0.4, rr * 1.5, lighten(c, 0.5), c), bevel=rr * 0.6, gloss=0.4, shadow=0, outline=0.3)
    # the teapot, exactly on its orbit at the centre: tiny
    ts = 0.045 if WIDE else 0.20
    teapot(cv, ox, ty - ts * 0.12, ts)
    if WIDE:
        sparkle(cv, ox + 0.032, ty - 0.035, 0.014, '#ffffff', 0.8)
        # bottom right: philosophers in a habitat window, their great telescope aimed the wrong way
        win = rrect(0.80, 0.64, 1.32, 1.08, 0.08)
        cv.glow(win, '#ffb860', 0.03, 0.5)

        def room(c2):
            c2.fill(rgrad(1.0, 0.85, 0.4, '#f0c890', '#7a4a2a'))
            c2.shape(rect(0.78, 0.94, 1.3, 1.1), '#5a3a22', bevel=0.004, shadow=0.2)
            px, py = 0.98, 0.86
            c2.shape(lines([((px, py), (px - 0.05, 0.96)), ((px, py), (px + 0.05, 0.96)), ((px, py), (px, 0.96))], 0.008), '#5a4a3a', bevel=0.003, shadow=0.3, outline=0.4)
            a = math.radians(32)
            tube = rot(union(rrect(px - 0.08, py - 0.032, px + 0.26, py + 0.032, 0.01), rrect(px + 0.24, py - 0.042, px + 0.30, py + 0.042, 0.01)), 32, px, py)
            c2.shape(tube, hgrad('#f0d080', '#9a6a2a', px - 0.1, px + 0.3), bevel=0.02, depth=1.4, gloss=0.7, shadow=0.35, outline=0.55)
            folk(c2, 0.88, 0.99, 0.2, d=1, top='#e8e2d4', low='#e8e2d4', robe=1.5, hair=None, beard='#d8d4cc', lean=0.3, arm=(80, 120), arm2=(60, 120), mood='smile', sh=0.2)
            folk(c2, 1.12, 0.99, 0.21, d=-1, top='#9a6a8a', low='#9a6a8a', robe=1.5, hair='#8a8a8a', beard='#9a9a9a', arm=(40, 150), arm2=10, mood='flat', sh=0.2)
            h3, _, _ = folk(c2, 1.22, 0.99, 0.2, d=-1, top='#6a8aa8', low='#6a8aa8', robe=1.5, hair='#4a3a2a', beard='#4a3a2a', arm=150, arm2=0, mood='o', sh=0.2)
        window_scene(cv, win, room, 42)
        cv.add('#ffffff', inter(win, poly([(0.86, 0.64), (0.92, 0.64), (0.82, 1.0), (0.80, 1.0)], soft=3.0)) * 0.12)
        cv.shape(sub(rrect(0.77, 0.61, 1.35, 1.12, 0.1), win), hgrad('#9aa4b0', '#4a5260', 0.77, 1.3), bevel=0.014, gloss=0.5, shadow=0.4, outline=0.6)
        cv.shape(ells([(0.80 + k * 0.07, 0.625, 0.006, 0.006) for k in range(7)]), '#c8ced6', bevel=0.002, shadow=0, outline=0.3)
    return fin(cv, 'gold', 'gold')


# ============================================================== scenes are inserted above this line
_IDS = ('hz_tomb_of_eurysaces', 'hz_bronze_immortal', 'hz_revolving_dining_room', 'hz_crooked_spire',
        'hz_hellbrunn_trick_fountains', 'hz_dunmore_pineapple', 'hz_ornamental_hermitage', 'hz_winchester_house',
        'hz_chevals_ideal_palace', 'hz_big_duck', 'hz_rock_garden_chandigarh', 'hz_russells_teapot')
ICONS = {k: globals()[k] for k in _IDS if k in globals()}
