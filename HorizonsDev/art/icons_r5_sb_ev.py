"""Horizons round 5 "Epics" - saga event pictures (256 px, `event` mode) for batch SB: the Silk Road, the Map, Healing.

Three sagas, seven pictures each (an opening and six chapters), running from the first ages to the Sol era.  Each saga
keeps one thread through its series so that the seven read as one story:

  * The Silk Road - a gate or arch opening onto the road, warm gold light against lapis blue (the workshop gate, the
    city gate, the oasis, the caravanserai arcade, the fleet under red sails, the crane's portal, the station's gate).
  * The Map - a great disc or circle at the centre of attention (the clay world map, the sundial bowl and the well,
    the silver disc, the globe, the theodolite circle, the Earth from orbit, the atlas of worlds round the clay tablet).
  * Healing - a healer bent over a patient, and green healing herbs in every picture (rafters of herbs, temple jars,
    a pot of herbs in the colonnade, the courtyard garden, the cottage garden, the mould dish, the habitat herb wall).

Epic house style for this round: dramatic low light (dawn, dusk, lamplight, noon glare, the glow of Earth), big settings,
small respectful figures, no text or numerals, no national flags.

Render:   PAINT_MODE=event python build_art.py render <ids>
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import kit as K
import kit_people as KP

ICONS = {}


def reg(f):
    ICONS[f.__name__] = f
    return f


# ============================================================== geometry
def rp(p, c, deg):
    """Rotate point p about c by deg degrees CLOCKWISE on screen."""
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    dx, dy = p[0] - c[0], p[1] - c[1]
    return (c[0] + dx * ca - dy * sa, c[1] + dx * sa + dy * ca)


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
    return poly(cr(pts, n, True), soft)


def sline(pts, w, n=6, soft=0.6):
    return line(cr(pts, n) if len(pts) > 2 else list(pts), w, soft)


def bez(p0, p1, p2, n=24):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in np.linspace(0, 1, n + 1)]


def arcpts(cx, cy, rx, ry, a0, a1, n=24):
    """Points on an ellipse arc; degrees clockwise on screen from +x (270 = top)."""
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / float(n))),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / float(n)))) for i in range(n + 1)]


def ellr(cx, cy, rx, ry, ang=0.0, n=40, soft=0.6):
    """Ellipse mask rotated ang degrees clockwise."""
    return poly([rp((cx + rx * math.cos(t), cy + ry * math.sin(t)), (cx, cy), ang)
                 for t in np.linspace(0, 2 * math.pi, n, endpoint=False)], soft)


def hmask(x0, x1):
    return np.clip((XN - x0) / (x1 - x0), 0, 1)


def vmask(y0, y1):
    return np.clip((YN - y0) / (y1 - y0), 0, 1)


def rmask(cx, cy, r):
    return np.clip(1 - np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2) / r, 0, 1)


def U_(*ms):
    out = Z()
    for m in ms:
        out = np.maximum(out, m)
    return out


def lines(ls, w, soft=0.6):
    return U_(*[line(list(l), w, soft) for l in ls]) if ls else Z()


def profile(pts):
    """Ridge line through points -> y per picture column."""
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return np.interp(XN[0, :], xs, ys).astype(np.float32)


def below(prof, soft=1.0):
    return ndi.gaussian_filter((YN >= prof[None, :]).astype(np.float32), soft)


# ============================================================== fast compositing (bounding box only)
def _bb(m, pad):
    r = np.where(m.max(axis=1) > 0.002)[0]
    if not len(r):
        return None
    c = np.where(m.max(axis=0) > 0.002)[0]
    return max(0, r[0] - pad), min(H, r[-1] + pad + 1), max(0, c[0] - pad), min(W, c[-1] + pad + 1)


def S(cv, m, col, bevel=0.035, depth=1.0, gloss=0.25, shadow=0.35, outline=0.55, sh_off=(0.012, 0.02), sh_blur=0.02,
      ambient=0.5, grad=0.18, ow=0.012):
    """Canvas.shape() computed on the mask's bounding box: the same picture, much faster for small parts."""
    cv.shape(m, col, bevel, depth, gloss, shadow, outline, sh_off, sh_blur, ambient, grad, ow)              # December 2026: shape() itself is fast now


def P_(cv, m, col, bv=0.008, gloss=0.15, sh=0.0, ol=0.35, ow=0.005, depth=1.0, grad=0.12):
    """Small part sitting on another shape (no drop shadow, light outline)."""
    S(cv, m, col, bevel=bv, depth=depth, gloss=gloss, shadow=sh, outline=ol, ow=ow, grad=grad, sh_off=(0.006, 0.01), sh_blur=0.01)


def G(cv, m, col, size=0.04, strength=0.8):
    """cv.glow on the bounding box."""
    bb = _bb(m, int(U * size * 4.2) + 4)
    if bb is None:
        return
    y0, y1, x0, x1 = bb
    g = np.clip(ndi.gaussian_filter(m[y0:y1, x0:x1], size * U) * strength, 0, 1)[..., None]
    c = col[y0:y1, x0:x1] if (isinstance(col, np.ndarray) and col.ndim == 3) else C(col)
    cv.img[y0:y1, x0:x1] = 1 - (1 - cv.img[y0:y1, x0:x1]) * (1 - c * g)


def rim(cv, m, col, lx, ly, a=0.6, w=0.006):
    """Light the edge of mask m that faces direction (lx, ly)."""
    cv.add(col, np.clip(m * (1 - shift(m, -lx * w, -ly * w)), 0, 1) * a)


def shaft(cv, pts, col, a=0.3, soft=0.03):
    cv.add(col, blur(poly(pts), soft) * a)


def motes(cv, m, n, col='#fff0c0', a=0.8):
    """Dust specks glinting inside mask m."""
    es = Z()
    k = 0
    while k < n:
        x, y = cv.rng.random(), cv.rng.random()
        if m[min(H - 1, int(y * U)), min(W - 1, int(X0 + x * U))] < 0.3:
            k += 0.25
            continue
        es = np.maximum(es, ell(x, y, 0.0025 + 0.003 * cv.rng.random() ** 2, soft=1.0))
        k += 1
    cv.add(col, es * a)


def starfield(cv, n, region=None, rmax=0.0045):
    m = Z()
    for _ in range(n):
        x, y = cv.rng.random(), cv.rng.random()
        if region is not None and not region(x, y):
            continue
        r = 0.0018 + rmax * cv.rng.random() ** 4
        m = np.maximum(m, ell(x, y, r, soft=0.9) * (0.35 + 0.65 * cv.rng.random()))
    cv.add('#f4f0ff', m)


def tex(cv, m, scale, amt, seed_off=0):
    """Modulate the colours under mask m with value noise (stone, cloth, earth)."""
    n = noise(cv.rng, scale, 3)
    cv.img = np.clip(cv.img * (1 + (n[..., None] - 0.5) * 2 * amt * m[..., None]), 0, 1)


# ============================================================== people
POSES = {
    #          hip            neck           head            legs: (back knee, foot), (front knee, foot)
    'stand': ((0.0, 0.47), (0.0, 0.835), (0.012, 0.92), ([(-0.03, 0.24), (-0.045, 0.0)], [(0.03, 0.24), (0.05, 0.0)])),
    'walk': ((0.0, 0.47), (0.035, 0.835), (0.055, 0.915), ([(-0.06, 0.24), (-0.13, 0.0)], [(0.08, 0.25), (0.13, 0.0)])),
    'bend': ((0.0, 0.47), (0.15, 0.76), (0.215, 0.815), ([(-0.02, 0.24), (-0.04, 0.0)], [(0.04, 0.24), (0.06, 0.0)])),
    'bow': ((0.0, 0.47), (0.2, 0.71), (0.28, 0.745), ([(-0.03, 0.24), (-0.05, 0.0)], [(0.03, 0.24), (0.05, 0.0)])),
    'kneel': ((-0.03, 0.27), (0.015, 0.61), (0.035, 0.695), ([(0.0, 0.035), (-0.2, 0.02)], [(0.15, 0.24), (0.16, 0.0)])),
    'sit': ((0.0, 0.3), (0.02, 0.66), (0.035, 0.745), ([(0.2, 0.3), (0.21, 0.0)], [(0.22, 0.29), (0.24, 0.0)])),
    'cross': ((0.0, 0.09), (0.0, 0.445), (0.012, 0.53), None),
}


def person(cv, x, base, h, d=1, pose='stand', robe='#8a6a4a', skin='#b07850', arms=None, hat=None, hatc='#2a2018',
           hair='#2a1a10', beard=None, beardc='#d8d2c8', hem=0.03, legc=None, sash=None, lit=None, sh=0.3, ol=0.5,
           shoe='#2a1a12', hr=0.064, sw=0.25, hw=0.19, aw=0.07, lw=0.085, gloss=0.15, sleeve=1.0, back=0.14, skirt=True,
           robe2=None, face=True, neck_=None, hip_=None, head_=None, legs_=None, bv=None, lap=None):
    """A respectful small figure: robe / tunic, jointed arms and legs, head with headwear.
    Units of h (the standing height); (u, v) = (forward along d, up).  arms = (back arm, front arm), each a list of
    joint points relative to its shoulder (u, v up) or None.  hem = height of the robe's hem (0.03 = full length,
    0.3 = knee tunic).  hat: bun, hair, long, turban, cap, felt, crown, han, scarf, wig, bonnet, flatcap, tophat,
    widehat, kerchief, bald, coif.  Returns dict(mask, hands, head, neck, hip)."""
    hip0, neck0, head0, legs0 = POSES[pose]
    hip0 = hip_ or hip0
    neck0 = neck_ or neck0
    head0 = head_ or head0
    legs0 = legs_ if legs_ is not None else legs0
    T = lambda u, v: (x + d * u * h, base - v * h)
    hip, neck, hc = T(*hip0), T(*neck0), T(*head0)
    bvv = bv if bv is not None else max(0.003, h * 0.03)
    legc = robe if legc is None else legc
    dk = lambda c: darken(c, back)
    parts = []
    # frame along the torso
    dx, dy = hip[0] - neck[0], hip[1] - neck[1]
    L = math.hypot(dx, dy) or 1e-6
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    SW, HW = sw * h, hw * h
    sho = (neck[0] + ux * h * 0.035, neck[1] + uy * h * 0.035)
    shb = (sho[0] - d * h * 0.03, sho[1] + h * 0.005)
    shf = (sho[0] + d * h * 0.035, sho[1] + h * 0.01)

    def leg(i, dark):
        if not legs0 or not legs0[i]:
            return
        sgn = -1 if i == 0 else 1
        j = (hip[0] + d * sgn * h * 0.03, hip[1])
        pts = [j] + [T(*p) for p in legs0[i]]
        lm = KP.limb_m(pts, lw * h, 1.20, 0.98, 0.76)
        c = dk(legc) if dark else legc
        S(cv, lm, c, bevel=bvv, gloss=gloss, shadow=sh * 0.6, outline=ol, ow=0.005)
        fx, fy = pts[-1]
        fm = KP.shoe_m(fx, fy - lw * h * 0.08, lw * h * 0.92, d)
        S(cv, fm, dk(shoe) if dark else shoe, bevel=bvv * 0.6, gloss=0.2, shadow=0, outline=ol, ow=0.004)
        parts.extend([lm, fm])

    def arm(i, dark):
        if not arms or not arms[i]:
            return None
        s0 = shb if i == 0 else shf
        pts = [s0] + [(s0[0] + d * u * h, s0[1] - v * h) for (u, v) in arms[i]]
        am = KP.limb_m(pts, aw * h, 1.16, 0.94, 0.74)
        cs = dk(skin) if dark else skin
        S(cv, am, cs, bevel=bvv, gloss=gloss, shadow=sh * 0.5, outline=ol, ow=0.005)
        m = am
        if sleeve > 0:
            seg = pts if sleeve >= 1 else pts[:max(2, int(round(len(pts) * sleeve)))]
            if sleeve >= 1:
                # sleeve to the wrist: shorten the last segment a little so the hand shows
                a_, b_ = pts[-2], pts[-1]
                seg = pts[:-1] + [(a_[0] + (b_[0] - a_[0]) * 0.78, a_[1] + (b_[1] - a_[1]) * 0.78)]
            smk = KP.tube(seg, [aw * h * 1.36] + [aw * h * 1.20] * (len(seg) - 2) + [aw * h * 1.30])
            S(cv, smk, dk(robe) if dark else robe, bevel=bvv, gloss=gloss, shadow=0, outline=ol, ow=0.005)
            m = union(m, smk)
        hx, hy = pts[-1]
        hm = KP.palm_m(pts, aw * h * 1.10, d)
        S(cv, hm, cs, bevel=aw * h * 0.3, gloss=gloss, shadow=0, outline=ol * 0.8, ow=0.004)
        parts.append(union(m, hm))
        return (hx, hy)

    hands = [None, None]
    leg(0, True)
    hands[0] = arm(0, True)
    if pose not in ('kneel', 'sit'):
        leg(1, False)
    # torso + skirt
    tor = spoly([(sho[0] + nx * SW / 2, sho[1] + ny * SW / 2 - h * 0.01), (hip[0] + nx * HW / 2, hip[1] + ny * HW / 2),
                 (hip[0] - nx * HW / 2, hip[1] - ny * HW / 2), (sho[0] - nx * SW / 2, sho[1] - ny * SW / 2 - h * 0.01),
                 (neck[0], neck[1] - h * 0.01)], 5)
    if pose == 'cross':
        lp = lap or (0.04, 0.07, 0.24, 0.075)
        tor = union(tor, ellr(*T(lp[0], lp[1]), lp[2] * h, lp[3] * h))
    elif skirt and hem < 0.45 and pose not in ('kneel', 'sit'):
        fb = T(*legs0[0][-1]) if legs0 else T(-0.05, 0)
        ff = T(*legs0[1][-1]) if legs0 else T(0.05, 0)
        wb = max(0.12, abs(legs0[0][-1][0]) + 0.05) if legs0 else 0.13
        wf = max(0.12, abs(legs0[1][-1][0]) + 0.05) if legs0 else 0.13
        yh = base - hem * h
        sk = spoly([(hip[0] - d * HW * 0.55, hip[1] - h * 0.02), (hip[0] + d * HW * 0.55, hip[1] - h * 0.02),
                    (x + d * wf * h, yh), (x + d * (wf * 0.2 - wb * 0.2) * h, yh + h * 0.012), (x - d * wb * h, yh)], 4)
        tor = union(tor, sk)
    elif pose == 'kneel' and skirt:
        k = T(*legs0[1][0])
        sk = spoly([(hip[0] - d * h * 0.1, hip[1] - h * 0.03), (hip[0] + d * h * 0.06, hip[1] - h * 0.05),
                    (k[0] + d * h * 0.035, k[1] - h * 0.015), (k[0] + d * h * 0.05, base - h * max(hem, 0.0)),
                    (x - d * h * 0.24, base - h * max(hem, 0.0)), (x - d * h * 0.16, base - h * 0.1)], 4)
        tor = union(tor, sk)
    elif pose == 'sit' and skirt:
        k = T(*legs0[1][0])
        sk = spoly([(hip[0] - d * h * 0.1, hip[1] - h * 0.05), (k[0] + d * h * 0.03, k[1] - h * 0.04),
                    (k[0] + d * h * 0.05, k[1] + h * 0.03), (k[0] + d * h * 0.06, base - h * max(hem, 0.04)),
                    (k[0] - d * h * 0.1, base - h * max(hem, 0.04)), (hip[0] - d * h * 0.08, hip[1] + h * 0.06)], 4)
        tor = union(tor, sk)
    S(cv, tor, robe, bevel=bvv * 1.3, gloss=gloss, shadow=sh, outline=ol, ow=0.006)
    if skirt and hem < 0.45 and pose not in ('kneel', 'sit', 'cross'):
        KP.drape(cv, tor, [(hip[0] - HW * 0.6, hip[1] - h * 0.10), (hip[0] + HW * 0.6, hip[1] - h * 0.10), (x + 0.15 * h, base - hem * h), (x - 0.15 * h, base - hem * h)])
    parts.append(tor)
    if robe2 is not None:
        # contrasting trim: a crossed collar from the neck to the front of the waist, and a band at the hem
        c0 = (neck[0] - d * h * 0.035, neck[1] + h * 0.005)
        c1 = (hip[0] + d * h * 0.07, hip[1] - h * 0.07)
        tm = sline([c0, ((c0[0] + c1[0]) / 2 + d * h * 0.035, (c0[1] + c1[1]) / 2), c1], h * 0.032)
        if pose not in ('kneel', 'sit', 'cross') and hem < 0.45:
            yh = base - hem * h
            tm = union(tm, band(yh - h * 0.045, yh + h * 0.02))
        P_(cv, tm * tor, robe2, bv=h * 0.01, ol=0.25, gloss=0.25)
    if sash:
        sm = line([(hip[0] - nx * HW * 0.62 - ux * h * 0.07, hip[1] - ny * HW * 0.62 - uy * h * 0.07),
                   (hip[0] + nx * HW * 0.62 - ux * h * 0.07, hip[1] + ny * HW * 0.62 - uy * h * 0.07)], h * 0.035, round_caps=False)
        P_(cv, sm * tor, sash, bv=h * 0.01, ol=0.3)
    if pose in ('kneel', 'sit'):
        leg(1, False)
    hands[1] = arm(1, False)
    # neck + head
    hrr = hr * h
    nkm = KP.tube([(neck[0] + ux * h * 0.002, neck[1] + uy * h * 0.002), (hc[0] - d * hrr * 0.2, hc[1] + hrr * 0.45)], [h * 0.068, h * 0.058])
    S(cv, nkm, skin, bevel=bvv * 0.6, gloss=gloss, shadow=0, outline=ol * 0.8, ow=0.004)
    hm = head(cv, hc[0], hc[1], hrr, skin, d, hat, hatc, hair, beard, beardc, ol, face)
    parts.extend([nkm, hm])
    mask = U_(*parts)
    if lit is not None:
        rim(cv, mask, lit[0], lit[1], lit[2], lit[3], lit[4] if len(lit) > 4 else max(0.003, h * 0.02))
    return dict(mask=mask, hands=hands, head=(hc[0], hc[1], hrr), neck=neck, hip=hip, sho=(shb, shf))


def head(cv, hx, hy, r, skin, d=1, hat=None, hatc='#2a2018', hair='#2a1a10', beard=None, beardc='#d8d2c8', ol=0.5, face=True):
    """Head (radius r) facing d with headwear; returns its mask."""
    bv = max(0.002, r * 0.45)
    if hat == 'long' or (hat in ('wig', 'scarf') and not d):
        if hat == 'scarf':
            bm = spoly([(hx - d * r * 0.2, hy - r * 1.25), (hx + d * r * 1.05, hy - r * 0.55), (hx + d * r * 0.55, hy + r * 0.4),
                        (hx - d * r * 0.4, hy + r * 1.7), (hx - d * r * 1.25, hy + r * 1.5), (hx - d * r * 1.2, hy - r * 0.4)], 4)
            S(cv, bm, hatc, bevel=bv, gloss=0.15, shadow=0, outline=ol, ow=0.004)
        else:
            c = hair if hat == 'long' else hatc
            bm = spoly([(hx - d * r * 0.1, hy - r * 1.18), (hx + d * r * 0.85, hy - r * 0.7), (hx + d * r * 0.4, hy + r * 0.3),
                        (hx - d * r * 0.25, hy + r * 1.45), (hx - d * r * 1.1, hy + r * 1.4), (hx - d * r * 1.15, hy - r * 0.5)], 4)
            S(cv, bm, c, bevel=bv, gloss=0.25, shadow=0, outline=ol, ow=0.004)
    hm = KP.head_m(hx, hy, r / 0.0805, d) if d else ellr(hx, hy, r * 0.9, r, 0, n=28)
    S(cv, hm, skin, bevel=bv, gloss=0.2, shadow=0, outline=ol, ow=0.004)
    if face and d and r > 0.009:
        KP.face(cv, hx, hy, r / 0.0805, d, skin, hair=hair)
    if beard:
        if beard == 'long':
            bm = spoly([(hx - d * r * 0.55, hy + r * 0.1), (hx + d * r * 0.85, hy + r * 0.2), (hx + d * r * 0.65, hy + r * 1.1),
                        (hx + d * r * 0.2, hy + r * 1.9), (hx - d * r * 0.3, hy + r * 1.1)], 4)
        else:
            bm = spoly([(hx - d * r * 0.55, hy + r * 0.05), (hx + d * r * 0.85, hy + r * 0.25), (hx + d * r * 0.6, hy + r * 0.95),
                        (hx + d * r * 0.05, hy + r * 1.15), (hx - d * r * 0.5, hy + r * 0.7)], 4)
        S(cv, bm, beardc, bevel=r * 0.3, gloss=0.2, shadow=0, outline=ol * 0.8, ow=0.003)
    top = None
    KP.under(cv, hx, hy, r * 0.975, d, skin, hat, hair)
    if d and hat in ('wig', 'scarf', 'turban'):
        top = KP.wear(cv, hat, hx, hy, r * 0.975, d, hatc)
    elif hat in ('bun', 'hair', 'long', 'bald', 'coif'):
        if hat == 'bald':
            top = spoly([(hx - d * r * 0.95, hy - r * 0.2), (hx - d * r * 0.45, hy - r * 0.3), (hx - d * r * 0.4, hy + r * 0.4),
                         (hx - d * r * 0.9, hy + r * 0.45)], 4)
            S(cv, top, hair, bevel=r * 0.2, gloss=0.2, shadow=0, outline=ol * 0.7, ow=0.003)
        else:
            top = spoly([(hx - d * r * 1.0, hy + r * 0.25), (hx - d * r * 0.95, hy - r * 0.6), (hx - d * r * 0.2, hy - r * 1.1),
                         (hx + d * r * 0.6, hy - r * 0.85), (hx + d * r * 0.85, hy - r * 0.35), (hx + d * r * 0.3, hy - r * 0.5),
                         (hx - d * r * 0.35, hy - r * 0.15), (hx - d * r * 0.5, hy + r * 0.3)], 4)
            if hat == 'bun':
                top = union(top, ell(hx - d * r * 0.75, hy - r * 0.75, r * 0.5))
            if hat == 'coif':
                top = union(top, ell(hx - d * r * 0.2, hy - r * 1.1, r * 0.42, r * 0.36))
            S(cv, top, hair, bevel=r * 0.35, gloss=0.3, shadow=0, outline=ol * 0.8, ow=0.003)
    elif hat == 'turban':
        top = union(ellr(hx - d * r * 0.08, hy - r * 0.62, r * 1.08, r * 0.78), ell(hx - d * r * 0.15, hy - r * 1.05, r * 0.6, r * 0.42))
        top = top * band(-1, hy - r * 0.05)
        S(cv, top, hatc, bevel=r * 0.4, gloss=0.25, shadow=0, outline=ol, ow=0.004)
        cv.mul(arc(hx - d * r * 0.08, hy - r * 0.15, r * 1.0, r * 0.75, 200, 330, max(0.002, r * 0.12)) * top, 0.25)
    elif hat == 'cap':
        top = ellr(hx - d * r * 0.05, hy - r * 0.55, r * 0.98, r * 0.62) * band(-1, hy - r * 0.2)
        S(cv, top, hatc, bevel=r * 0.35, gloss=0.3, shadow=0, outline=ol, ow=0.004)
    elif hat == 'flatcap':
        top = union(ellr(hx - d * r * 0.05, hy - r * 0.55, r * 1.0, r * 0.55) * band(-1, hy - r * 0.3),
                    ellr(hx + d * r * 0.7, hy - r * 0.4, r * 0.5, r * 0.15))
        S(cv, top, hatc, bevel=r * 0.3, gloss=0.2, shadow=0, outline=ol, ow=0.004)
    elif hat == 'felt':
        top = spoly([(hx - d * r * 0.95, hy - r * 0.35), (hx - d * r * 0.6, hy - r * 1.5), (hx - d * r * 0.05, hy - r * 2.45),
                     (hx + d * r * 0.55, hy - r * 1.45), (hx + d * r * 0.95, hy - r * 0.35)], 4)
        S(cv, top, hatc, bevel=r * 0.35, gloss=0.2, shadow=0, outline=ol, ow=0.004)
        P_(cv, ellr(hx, hy - r * 0.38, r * 1.1, r * 0.22), darken(hatc, 0.25), bv=r * 0.1)
    elif hat == 'crown':
        cm = U_(rect(hx - r * 0.85, hy - r * 1.05, hx + r * 0.85, hy - r * 0.55),
                *[poly([(hx + o * r - r * 0.2, hy - r * 1.0), (hx + o * r, hy - r * 1.55), (hx + o * r + r * 0.2, hy - r * 1.0)]) for o in (-0.62, 0.0, 0.62)])
        top = cm
        S(cv, cm, '#f2c84a', bevel=r * 0.15, gloss=0.6, shadow=0, outline=ol, ow=0.004)
    elif hat == 'han':
        top = union(ellr(hx - d * r * 0.1, hy - r * 0.55, r * 0.95, r * 0.6) * band(-1, hy - r * 0.25),
                    poly([(hx - d * r * 0.55, hy - r * 0.95), (hx - d * r * 0.1, hy - r * 1.75), (hx + d * r * 0.45, hy - r * 1.6), (hx + d * r * 0.3, hy - r * 0.9)]))
        S(cv, top, hatc, bevel=r * 0.25, gloss=0.35, shadow=0, outline=ol, ow=0.004)
    elif hat == 'bonnet':
        top = union(ellr(hx - d * r * 0.25, hy - r * 0.35, r * 1.12, r * 0.95) * band(-1, hy + r * 0.25),
                    ellr(hx + d * r * 0.55, hy - r * 0.6, r * 0.62, r * 0.55))
        top = sub(top, ellr(hx + d * r * 0.42, hy + r * 0.12, r * 0.62, r * 0.62))
        S(cv, top, hatc, bevel=r * 0.3, gloss=0.2, shadow=0, outline=ol, ow=0.004)
    elif hat == 'kerchief':
        top = ellr(hx - d * r * 0.2, hy - r * 0.35, r * 1.02, r * 0.85) * band(-1, hy - r * 0.1)
        top = union(top, poly([(hx - d * r * 0.8, hy - r * 0.2), (hx - d * r * 1.35, hy + r * 0.5), (hx - d * r * 0.6, hy + r * 0.1)]))
        S(cv, top, hatc, bevel=r * 0.3, gloss=0.2, shadow=0, outline=ol, ow=0.004)
    elif hat == 'tophat':
        top = union(rect(hx - r * 0.7, hy - r * 2.0, hx + r * 0.7, hy - r * 0.6), ellr(hx, hy - r * 0.6, r * 1.15, r * 0.2))
        S(cv, top, hatc, bevel=r * 0.2, gloss=0.35, shadow=0, outline=ol, ow=0.004)
    elif hat == 'widehat':
        top = union(ellr(hx, hy - r * 0.75, r * 0.75, r * 0.6) * band(-1, hy - r * 0.5), ellr(hx, hy - r * 0.55, r * 1.6, r * 0.24))
        S(cv, top, hatc, bevel=r * 0.2, gloss=0.25, shadow=0, outline=ol, ow=0.004)
    elif hat == 'skull':
        top = ellr(hx - d * r * 0.05, hy - r * 0.45, r * 0.95, r * 0.6) * band(-1, hy - r * 0.35)
        S(cv, top, hatc, bevel=r * 0.25, gloss=0.25, shadow=0, outline=ol * 0.8, ow=0.003)
    elif hat == 'beret':
        top = union(ellr(hx - d * r * 0.1, hy - r * 0.62, r * 1.15, r * 0.52), rect(hx - r * 0.85, hy - r * 0.6, hx + r * 0.85, hy - r * 0.38))
        S(cv, top, hatc, bevel=r * 0.3, gloss=0.25, shadow=0, outline=ol, ow=0.004)
    return union(hm, top) if top is not None else hm


# ============================================================== animals
def donkey(cv, x, base, s, d=1, col='#5a4232', pack='#8a6a48', lit=None, sh=0.2, ol=0.5):
    f = lambda u, v: (x + d * u * s, base - v * s)
    m = U_(ellr(*f(0, 0.58), 0.3 * s, 0.15 * s), sline([f(0.2, 0.62), f(0.33, 0.8)], 0.13 * s),
           ellr(*f(0.42, 0.74), 0.12 * s, 0.065 * s, 35 * d),
           line([f(0.3, 0.88), f(0.26, 1.03)], 0.045 * s), line([f(0.35, 0.88), f(0.36, 1.04)], 0.045 * s),
           line([f(-0.28, 0.62), f(-0.34, 0.38)], 0.035 * s),
           *[line([f(u, 0.5), f(u + 0.012, 0.0)], 0.06 * s) for u in (-0.21, -0.13, 0.13, 0.21)])
    S(cv, m, col, bevel=0.15 * s, gloss=0.15, shadow=sh, outline=ol, ow=0.004)
    xa, xb = sorted((f(-0.2, 0)[0], f(0.12, 0)[0]))
    pk = U_(rrect(xa, base - 0.86 * s, xb, base - 0.6 * s, 0.04 * s), ellr(*f(-0.04, 0.88), 0.14 * s, 0.07 * s))
    if pack:
        S(cv, pk, pack, bevel=0.06 * s, gloss=0.2, shadow=0.15, outline=ol, ow=0.004)
        m = union(m, pk)
    if lit is not None:
        rim(cv, m, *lit)
    return m


def camel(cv, x, base, s, d=1, col='#a87a4c', load='#e6d4a8', load2=None, lit=None, sh=0.25, ol=0.5, stride=0.0):
    """Bactrian camel, side view; s = height at the humps."""
    f = lambda u, v: (x + d * u * s, base - v * s)
    legs = []
    for i, u in enumerate((-0.22, -0.13, 0.15, 0.24)):
        sp = stride * (1 if i in (0, 2) else -1)
        legs.append(sline([f(u, 0.52), f(u + sp * 0.5, 0.27), f(u + sp, 0.0)], 0.06 * s))
    body = U_(ellr(*f(0, 0.6), 0.34 * s, 0.155 * s), ell(*f(-0.14, 0.75), 0.105 * s, 0.11 * s), ell(*f(0.11, 0.76), 0.1 * s, 0.11 * s),
              sline([f(0.27, 0.6), f(0.4, 0.52), f(0.5, 0.6), f(0.53, 0.74)], 0.105 * s),
              ellr(*f(0.585, 0.765), 0.085 * s, 0.045 * s, -8 * d), line([f(0.53, 0.8), f(0.52, 0.85)], 0.03 * s),
              line([f(-0.33, 0.62), f(-0.38, 0.44)], 0.03 * s), *legs)
    S(cv, body, col, bevel=0.12 * s, gloss=0.15, shadow=sh, outline=ol, ow=0.004)
    fur = U_(ell(*f(-0.14, 0.8), 0.08 * s, 0.07 * s), ell(*f(0.11, 0.81), 0.075 * s, 0.07 * s),
             sline([f(0.38, 0.5), f(0.46, 0.5), f(0.5, 0.58)], 0.07 * s))
    cv.over(darken(col, 0.3), fur * body * 0.6)
    m = body
    if load:
        lm = U_(rrect(*f(-0.1, 0.9), *f(0.07, 0.62), 0.03 * s)) if d > 0 else rrect(f(0.07, 0.9)[0], f(0.07, 0.9)[1], f(-0.1, 0.62)[0], f(-0.1, 0.62)[1], 0.03 * s)
        S(cv, lm, load, bevel=0.06 * s, gloss=0.35, shadow=0.15, outline=ol, ow=0.004)
        if load2:
            cv.over(load2, lm * U_(*[band(f(0, 0.86 - k * 0.09)[1], f(0, 0.86 - k * 0.09)[1] + 0.025 * s) for k in range(3)]) * 0.8)
        m = union(m, lm)
    if lit is not None:
        rim(cv, m, *lit)
    return m


def camel_rest(cv, x, base, s, d=1, col='#9a6e44', lit=None, sh=0.25, ol=0.5):
    """Camel lying down with its legs folded; s = height at the humps."""
    f = lambda u, v: (x + d * u * s, base - v * s)
    m = U_(ellr(*f(0, 0.22), 0.36 * s, 0.17 * s), ell(*f(-0.14, 0.4), 0.11 * s, 0.11 * s), ell(*f(0.1, 0.41), 0.1 * s, 0.11 * s),
           ellr(*f(-0.22, 0.05), 0.14 * s, 0.05 * s), ellr(*f(0.22, 0.05), 0.14 * s, 0.05 * s),
           sline([f(0.3, 0.25), f(0.42, 0.36), f(0.47, 0.55)], 0.1 * s), ellr(*f(0.53, 0.58), 0.08 * s, 0.045 * s, -10 * d))
    S(cv, m, col, bevel=0.12 * s, gloss=0.15, shadow=sh, outline=ol, ow=0.004)
    if lit is not None:
        rim(cv, m, *lit)
    return m


def horse(cv, x, base, s, d=1, col='#6a4428', mane='#2a1a10', lit=None, sh=0.25, ol=0.5, stride=0.0, saddle=None):
    f = lambda u, v: (x + d * u * s, base - v * s)
    legs = []
    for i, u in enumerate((-0.27, -0.18, 0.17, 0.26)):
        sp = stride * (1 if i in (0, 2) else -1)
        legs.append(sline([f(u, 0.5), f(u + sp * 0.4, 0.25), f(u + sp, 0.0)], 0.055 * s))
    m = U_(ellr(*f(0, 0.58), 0.34 * s, 0.14 * s), sline([f(0.24, 0.62), f(0.36, 0.82)], 0.13 * s),
           ellr(*f(0.44, 0.8), 0.13 * s, 0.055 * s, 38 * d), line([f(0.34, 0.9), f(0.33, 0.97)], 0.03 * s), *legs)
    S(cv, m, col, bevel=0.1 * s, gloss=0.25, shadow=sh, outline=ol, ow=0.004)
    mn = U_(sline([f(0.22, 0.72), f(0.31, 0.88), f(0.36, 0.9)], 0.05 * s),
            sline([f(-0.33, 0.64), f(-0.44, 0.52), f(-0.46, 0.3)], 0.07 * s))
    S(cv, mn, mane, bevel=0.03 * s, gloss=0.2, shadow=0, outline=ol, ow=0.004)
    if saddle:
        P_(cv, ellr(*f(-0.02, 0.7), 0.13 * s, 0.05 * s), saddle, bv=0.03 * s)
    m = union(m, mn)
    if lit is not None:
        rim(cv, m, *lit)
    return m


def cow(cv, x, base, s, d=1, col='#8a5232', patch='#f2ece0', horn='#efe4cc', graze=True, lit=None, sh=0.25, ol=0.5):
    f = lambda u, v: (x + d * u * s, base - v * s)
    hy = 0.18 if graze else 0.62
    m = U_(rrect(*(f(-0.36, 0.78) if d > 0 else f(0.36, 0.78)), *(f(0.3, 0.38) if d > 0 else f(-0.3, 0.38)), 0.12 * s),
           sline([f(0.24, 0.65), f(0.38, hy + 0.2)], 0.15 * s), ellr(*f(0.43, hy + 0.08), 0.08 * s, 0.11 * s, -20 * d),
           *[line([f(u, 0.45), f(u + 0.01, 0.0)], 0.07 * s) for u in (-0.29, -0.2, 0.17, 0.25)],
           line([f(-0.35, 0.7), f(-0.4, 0.35)], 0.03 * s))
    S(cv, m, col, bevel=0.1 * s, gloss=0.15, shadow=sh, outline=ol, ow=0.004)
    pm = U_(ellr(*f(-0.12, 0.62), 0.12 * s, 0.09 * s, 20), ellr(*f(0.12, 0.52), 0.09 * s, 0.07 * s, -15))
    cv.over(patch, pm * m * 0.92)
    P_(cv, U_(line([f(0.38, hy + 0.17), f(0.33, hy + 0.27)], 0.025 * s), line([f(0.44, hy + 0.17), f(0.48, hy + 0.27)], 0.025 * s)), horn, bv=0.01 * s)
    if lit is not None:
        rim(cv, m, *lit)
    return m


# ============================================================== shared scenery
def peaks(cv, specs, col, dark=0.32, snow='#f2f6fc', snow_k=0.3, ol=0.25, sh=0.0, flip=False):
    """Mountain peaks: specs = [(x, base, height, half width)], drawn in order (back first).  flip shades the left face
    (light from the right)."""
    for (x, b, hgt, w) in specs:
        lit = poly([(x - w, b), (x, b - hgt), (x + w, b)])
        S(cv, lit, col, bevel=0.008, gloss=0.05, shadow=sh, outline=ol, ow=0.004, grad=0.1)
        shade = poly([(x, b - hgt), (x - w, b), (x - w * 0.15, b)]) if flip else poly([(x, b - hgt), (x + w, b), (x + w * 0.15, b)])
        cv.over(darken(col, dark), shade * 0.85)
        if snow:
            cap = poly([(x - w * snow_k, b - hgt * (1 - snow_k)), (x, b - hgt), (x + w * snow_k, b - hgt * (1 - snow_k)),
                        (x + w * snow_k * 0.4, b - hgt * (1 - snow_k * 0.7)), (x, b - hgt * (1 - snow_k * 0.5)),
                        (x - w * snow_k * 0.5, b - hgt * (1 - snow_k * 0.8))])
            cv.over(snow, cap * 0.95)
            cv.over(darken(snow, 0.25), cap * shade * 0.6)


def palm(cv, x, base, s, col='#2a3a2a', trunk='#3a3020', lean=0.1, flat=False):
    pts = [(x, base), (x + lean * s * 0.5, base - s * 0.5), (x + lean * s, base - s)]
    tm = sline(pts, s * 0.05)
    tx, ty = pts[-1]
    fr = Z()
    for a in (-170, -140, -110, -70, -40, -10, 200):
        r_ = math.radians(a)
        ex, ey = tx + s * 0.42 * math.cos(r_), ty + s * 0.42 * math.sin(r_) + s * 0.16
        mx, my = tx + s * 0.25 * math.cos(r_), ty + s * 0.25 * math.sin(r_) - s * 0.04
        fr = union(fr, sline([(tx, ty), (mx, my), (ex, ey)], s * 0.06))
    if flat:
        cv.over(trunk, tm)
        cv.over(col, fr)
    else:
        S(cv, tm, trunk, bevel=s * 0.02, gloss=0.1, shadow=0.1, outline=0.3, ow=0.003)
        S(cv, fr, col, bevel=s * 0.02, gloss=0.15, shadow=0.1, outline=0.35, ow=0.003)
    return union(tm, fr)


def lantern(cv, x, y, s, col='#ffb848', body='#5a3a1c', chain=0.06):
    if chain:
        cv.over(darken(body, 0.3), line([(x, y - s * 0.5 - chain), (x, y - s * 0.45)], max(0.002, s * 0.08)) * 0.9)
    G(cv, ell(x, y, s * 0.5), col, s * 0.9, 0.9)
    lm = union(ellr(x, y, s * 0.32, s * 0.45), poly([(x - s * 0.22, y - s * 0.38), (x, y - s * 0.62), (x + s * 0.22, y - s * 0.38)]))
    S(cv, lm, lighten(col, 0.35), bevel=s * 0.15, gloss=0.6, shadow=0, outline=0.5, ow=0.003)
    cv.mul(lm * U_(*[rect(x + o * s - s * 0.025, y - s * 0.4, x + o * s + s * 0.025, y + s * 0.42) for o in (-0.14, 0.0, 0.14)]), 0.45)
    P_(cv, rect(x - s * 0.18, y + s * 0.38, x + s * 0.18, y + s * 0.5), body, bv=s * 0.05)


def fire(cv, x, base, s, glow=1.0):
    G(cv, ell(x, base - s * 0.35, s * 0.6), '#ff8a2a', s * 0.9, 0.9 * glow)
    G(cv, ell(x, base - s * 0.3, s * 0.3), '#ffd27a', s * 0.35, 0.8 * glow)
    K.flame(cv, x, base, s, glow=False)


def logs(cv, x, base, s):
    m = U_(line([(x - s * 0.5, base - s * 0.02), (x + s * 0.35, base - s * 0.14)], s * 0.12),
           line([(x + s * 0.5, base - s * 0.02), (x - s * 0.35, base - s * 0.14)], s * 0.12))
    S(cv, m, '#4a2c18', bevel=s * 0.05, gloss=0.1, shadow=0.2, outline=0.5, ow=0.004)




# ============================================================== THE SILK ROAD
SILK = '#f6ead0'
LAPIS = '#1d3a9e'
JADE = '#9fd6b2'


def drape(cv, x0, x1, top, h, col, rng, sheen=0.5):
    """A length of silk hanging over a pole: a panel with a wavy hem and vertical sheen."""
    pts = [(x0, top), (x1, top)]
    for i in range(7):
        t = i / 6.0
        pts.append((x1 - (x1 - x0) * t, top + h + 0.008 * math.sin(t * 9 + rng.random() * 3)))
    m = poly(pts, 0.8)
    S(cv, m, col, bevel=0.008, gloss=0.5, shadow=0.3, outline=0.45, ow=0.003)
    fold = U_(*[line([(x0 + (x1 - x0) * k / 5.0, top + 0.005), (x0 + (x1 - x0) * k / 5.0 + 0.003, top + h)], 0.004) for k in range(1, 5)])
    cv.mul(blur(fold, 0.003) * m, 0.28)
    shine = U_(*[line([(x0 + (x1 - x0) * (k + 0.5) / 5.0, top + 0.01), (x0 + (x1 - x0) * (k + 0.5) / 5.0, top + h - 0.012)], 0.004) for k in range(5)])
    cv.add('#ffffff', blur(shine, 0.003) * m * sheen * 0.5)
    return m


def road_poly(cl, wd, soft=1.5):
    return poly([(x - w, y) for (x, y), w in zip(cl, wd)] + [(x + w, y) for (x, y), w in reversed(list(zip(cl, wd)))], soft)


@reg
def hz_sb_silk_start():
    """Silk and lapis: the reeling basin in the courtyard, lapis and jade on a cloth, pack donkeys leaving through the
    gate toward the sun rising in a pass of the blue mountains."""
    cv = Canvas(5101)
    cv.LIGHT = (0.2, -0.95)
    sun = (0.665, 0.452)
    cv.fill(vgrad('#1a3a98', '#76a6e0', 0.0, 0.28))
    cv.over(vgrad('#76a6e0', '#f8c070', 0.28, 0.47), band(0.28, 1.1))
    cv.add('#ffb860', rmask(sun[0], sun[1], 0.9) ** 2.2 * 0.7)
    n = noise(cv.rng, 7, 3)
    streak = np.clip((n - 0.56) * 3.5, 0, 1) * vmask(0.17, 0.24) * (1 - vmask(0.3, 0.37))
    cv.over('#d8946a', streak * 0.35)
    cv.add('#ffd8a0', streak * rmask(sun[0], sun[1], 0.55) * 0.6)
    K.rays(cv, sun[0], sun[1], '#fff0c0', n=16, strength=0.1, length=0.75)
    far = profile([(-0.1, 0.36), (0.08, 0.31), (0.2, 0.37), (0.34, 0.3), (0.48, 0.385), (0.6, 0.43), (0.665, 0.445),
                   (0.73, 0.425), (0.84, 0.33), (0.97, 0.38), (1.1, 0.34)])
    fm = below(far)
    cv.over(vgrad('#6a72b0', '#b08a98', 0.3, 0.5), fm)
    cv.add('#fff2d0', np.clip(fm * (1 - shift(fm, 0, 0.004)), 0, 1) * 0.6)
    cv.over('#eef0fa', fm * np.clip(1 - (YN - far[None, :]) / 0.03, 0, 1) * (far[None, :] < 0.35) * 0.7)
    near = profile([(-0.1, 0.43), (0.1, 0.4), (0.28, 0.44), (0.44, 0.42), (0.58, 0.465), (0.665, 0.476), (0.75, 0.46),
                    (0.88, 0.415), (1.1, 0.44)])
    nm = below(near)
    G(cv, ell(sun[0], sun[1], 0.04), '#fff2c8', 0.045, 1.0)
    cv.over('#fffbe8', ell(sun[0], sun[1], 0.032, soft=1.5))
    cv.over(vgrad('#3e4886', '#7a6080', 0.4, 0.5), nm)
    cv.add('#ffe6b0', np.clip(nm * (1 - shift(nm, 0, 0.004)), 0, 1) * 0.8)
    # golden plain and the winding road to the pass
    cv.over(vgrad('#f8c880', '#b07a48', 0.47, 0.67), band(0.476, 1.01))
    cv.add('#ffd890', rmask(sun[0], 0.48, 0.3) * band(0.44, 0.62) * 0.4)
    cl = [(0.655, 0.676), (0.705, 0.625), (0.69, 0.57), (0.668, 0.515), (0.665, 0.478)]
    road = road_poly(cl, [0.11, 0.07, 0.04, 0.02, 0.004])
    cv.over(vgrad('#fff0c8', '#e8b878', 0.48, 0.67), road * 0.9)
    # the courtyard wall, backlit, with its open gate
    gate = rect(0.535, 0.37, 0.785, 0.672)
    wall = sub(rect(-0.2, 0.405, 1.2, 0.675), gate)
    S(cv, wall, vgrad('#8a5c3a', '#5a3820', 0.4, 0.68), bevel=0.01, gloss=0.05, shadow=0.0, outline=0.4, ow=0.004, grad=0.0)
    bl = U_(*[band(0.405 + 0.0275 * k, 0.408 + 0.0275 * k) for k in range(1, 10)])
    jt = U_(*[rect(xx + (0.025 if k % 2 else 0.0), 0.405 + 0.0275 * k, xx + (0.025 if k % 2 else 0.0) + 0.003, 0.405 + 0.0275 * (k + 1))
              for k in range(10) for xx in np.arange(-0.04, 1.04, 0.05)])
    cv.mul(U_(bl, jt) * wall, 0.25)
    tex(cv, wall, 30, 0.12)
    cv.add('#ffd890', np.clip(wall * (1 - shift(wall, 0, 0.006)), 0, 1) * 0.8)
    cv.add('#ffc070', blur(gate, 0.035) * wall * 0.85)
    posts = U_(rect(0.505, 0.33, 0.54, 0.68), rect(0.78, 0.33, 0.815, 0.68))
    S(cv, posts, '#4a2e1c', bevel=0.008, gloss=0.1, shadow=0.0, outline=0.5, ow=0.004)
    S(cv, rect(0.48, 0.31, 0.84, 0.345), '#3e2616', bevel=0.008, gloss=0.1, shadow=0.0, outline=0.5, ow=0.004)
    roof = poly([(0.455, 0.315), (0.865, 0.315), (0.835, 0.272), (0.485, 0.272)])
    S(cv, roof, '#2e2420', bevel=0.01, gloss=0.2, shadow=0.0, outline=0.5, ow=0.004)
    cv.add('#ffe0a0', np.clip(U_(roof, posts) * (1 - shift(U_(roof, posts), -0.004, 0.004)), 0, 1) * 0.7)
    # pack donkeys and their driver on the road, crisp against the light
    lit = ('#ffd890', 0.2, -1.0, 0.5, 0.0025)
    sil = '#221610'
    for (dx, by, s, dd) in ((0.667, 0.512, 0.036, -1), (0.676, 0.546, 0.048, -1), (0.69, 0.588, 0.064, 1), (0.708, 0.64, 0.084, 1)):
        donkey(cv, dx, by, s, d=dd, col=sil, pack='#5a3c28', lit=lit, sh=0.0, ol=0.35)
    drv = person(cv, 0.622, 0.672, 0.125, d=1, pose='walk', robe='#2a1c16', skin='#2a1c16', hat='kerchief', hatc='#3a2a20',
                 arms=([(0.02, -0.18), (0.06, -0.33)], [(0.1, -0.1), (0.2, -0.02)]), sh=0.0, ol=0.35, face=False, lit=lit)
    hx, hy = drv['hands'][1]
    cv.over('#20140e', line([(hx + 0.014, hy - 0.045), (hx - 0.008, 0.672)], 0.004))
    # silk drying over a pole along the wall
    S(cv, line([(0.05, 0.445), (0.34, 0.445)], 0.008), '#5a3a22', bevel=0.004, shadow=0.2, outline=0.45, ow=0.003)
    for k, (x0, x1, c) in enumerate(((0.065, 0.135, SILK), (0.145, 0.215, '#f0c860'), (0.225, 0.295, '#8ccaa6'))):
        drape(cv, x0, x1, 0.448, 0.1 - 0.012 * k, c, cv.rng)
    # courtyard floor in the wall's shadow, the gate's light lying across it
    cv.over(vgrad('#7a5232', '#5a3a22', 0.67, 1.0), band(0.675, 1.02))
    beam = poly([(0.536, 0.674), (0.784, 0.674), (1.0, 1.03), (0.31, 1.03)], 4.0)
    cv.over(vgrad('#f8d494', '#d8a464', 0.68, 1.0), blur(beam, 0.012) * 0.95)
    tex(cv, band(0.675, 1.02), 24, 0.08)
    cv.add('#ffe8b0', blur(poly([(0.536, 0.37), (0.784, 0.37), (1.05, 1.03), (0.29, 1.03)]), 0.03) * vmask(1.0, 0.6) * 0.1)
    # the clay stove and the bronze basin of cocoons
    S(cv, rrect(0.255, 0.8, 0.43, 0.895, 0.012), '#8a5a38', bevel=0.012, gloss=0.1, shadow=0.35)
    mouth = union(ell(0.342, 0.86, 0.03, 0.026), rect(0.312, 0.86, 0.372, 0.896))
    S(cv, mouth, '#2a0e06', bevel=0.004, shadow=0, gloss=0, outline=0.3)
    cv.over('#ff7a2a', blur(mouth, 0.006) * mouth * 0.9)
    G(cv, mouth, '#ff9a3a', 0.03, 0.6)
    bowl = ell(0.342, 0.775, 0.092, 0.06) * band(0.755, 1.0)
    S(cv, bowl, '#b0743a', bevel=0.02, gloss=0.55, shadow=0.3, outline=0.55)
    S(cv, sub(ellr(0.342, 0.757, 0.094, 0.022), ellr(0.342, 0.758, 0.08, 0.016)), '#d09048', bevel=0.006, gloss=0.6, shadow=0, outline=0.5)
    water = ellr(0.342, 0.758, 0.08, 0.016)
    cv.over('#6a4a30', water)
    cv.add('#ffe0a0', water * hmask(0.27, 0.42) * 0.25)
    for (cx, cy) in ((0.31, 0.757), (0.33, 0.762), (0.352, 0.754), (0.372, 0.761), (0.392, 0.756), (0.29, 0.761)):
        P_(cv, ellr(cx, cy, 0.009, 0.0055), '#fbf6ea', bv=0.003, ol=0.25, gloss=0.4)
    for k in range(3):
        cv.add('#fff4e0', blur(sline([(0.3 + k * 0.035, 0.745), (0.31 + k * 0.035 + 0.01 * math.sin(k * 2.0), 0.7),
                                      (0.29 + k * 0.035, 0.66), (0.305 + k * 0.035, 0.62)], 0.012), 0.008) * 0.35)
    # the reel on its stand, wound with glossy thread
    rx_, ry_ = 0.465, 0.575
    S(cv, U_(line([(0.44, 0.88), (rx_, ry_)], 0.009), line([(0.495, 0.88), (rx_, ry_)], 0.009)), '#5a3a22', bevel=0.004, shadow=0.3, outline=0.45)
    spokes = U_(*[line([(rx_ + 0.065 * math.cos(math.radians(a)), ry_ + 0.065 * math.sin(math.radians(a))),
                        (rx_ - 0.065 * math.cos(math.radians(a)), ry_ - 0.065 * math.sin(math.radians(a)))], 0.006) for a in (0, 60, 120)])
    S(cv, spokes, '#7a5030', bevel=0.003, gloss=0.2, shadow=0.25, outline=0.45, ow=0.003)
    skein = ring(rx_, ry_, 0.066, 0.066, 0.018)
    S(cv, skein, SILK, bevel=0.008, gloss=0.7, shadow=0.25, outline=0.5, ow=0.004)
    cv.add('#ffffff', skein * np.clip(((XN - rx_) * 0.4 - (YN - ry_)) / 0.07, 0, 1) * 0.35)
    S(cv, ell(rx_, ry_, 0.012), '#5a3a22', bevel=0.005, gloss=0.3, shadow=0, outline=0.4)
    thread = line([(0.37, 0.756), (0.405, 0.66), (rx_ - 0.062, ry_ - 0.018)], 0.0028, soft=0.5)
    G(cv, thread, '#ffe6a0', 0.006, 0.9)
    cv.over('#fffbe8', thread)
    w = person(cv, 0.2, 0.905, 0.43, d=1, pose='kneel', robe='#2c4a86', robe2='#d8b060', skin='#c08a5e', hat='bun', hair='#1e140e',
               arms=([(0.1, -0.12), (0.26, -0.2)], [(0.14, 0.0), (0.3, 0.07)]), sh=0.35, lit=('#ffb860', 1.0, -0.2, 0.55, 0.004))
    hx, hy = w['hands'][0]
    cv.over('#3a2414', line([(hx, hy), (hx + 0.03, hy + 0.035)], 0.0045))
    # lapis and jade on a red cloth in the light
    cloth = poly([(0.56, 0.84), (0.935, 0.835), (0.955, 0.955), (0.535, 0.96)], 1.0)
    S(cv, cloth, '#8a2620', bevel=0.006, gloss=0.1, shadow=0.35, outline=0.45, grad=0.05)
    cv.over('#d8a83a', cloth * U_(band(0.846, 0.852), band(0.942, 0.948)) * 0.8)
    for (cx, cy, r, a) in ((0.6, 0.885, 0.028, 10), (0.655, 0.872, 0.024, -20), (0.638, 0.918, 0.03, 30), (0.708, 0.9, 0.026, 5), (0.69, 0.937, 0.018, -10)):
        st = poly([rp((cx + r * math.cos(t) * (0.85 + 0.3 * cv.rng.random()), cy + r * 0.62 * math.sin(t) * (0.85 + 0.3 * cv.rng.random())), (cx, cy), a)
                   for t in np.linspace(0, 2 * math.pi, 9, endpoint=False)], 0.8)
        S(cv, st, LAPIS, bevel=0.012, gloss=0.75, shadow=0.4, outline=0.55, ow=0.004)
        for _ in range(3):
            cv.add('#ffd860', ell(cx + (cv.rng.random() - 0.5) * r, cy + (cv.rng.random() - 0.5) * r * 0.5, 0.0024, soft=0.6) * st)
    bi = sub(ellr(0.835, 0.89, 0.06, 0.029), ellr(0.835, 0.888, 0.019, 0.009))
    S(cv, bi, JADE, bevel=0.01, gloss=0.6, shadow=0.4, outline=0.5)
    cong = U_(rect(0.758, 0.83, 0.792, 0.885), ellr(0.775, 0.83, 0.017, 0.006))
    S(cv, cong, '#7cc49a', bevel=0.008, gloss=0.55, shadow=0.4, outline=0.5)
    cv.over('#4a8a68', cong * U_(band(0.846, 0.85), band(0.864, 0.868)) * 0.7)
    return fin(cv)


@reg
def hz_sb_silk_envoy():
    """The envoy returns: his tall staff hung with three tufts of yak hair, black against the dusk in the city gate; a
    companion leads a horse behind him; courtiers in black and red step out along the lantern-lit market street."""
    cv = Canvas(5102)
    cv.LIGHT = (0.0, -1.0)
    cv.fill(vgrad('#1e0e2a', '#ea6c3a', 0.0, 0.64))
    cv.add('#ffb050', rmask(0.5, 0.64, 0.65) ** 2 * 0.9)
    n = noise(cv.rng, 5, 3)
    cv.over('#6a2236', np.clip((n - 0.52) * 3, 0, 1) * (1 - vmask(0.1, 0.3)) * 0.55)
    # outside the gate: hills and the road running to the setting sun
    hl = below(profile([(0.2, 0.615), (0.4, 0.6), (0.5, 0.612), (0.62, 0.598), (0.8, 0.61)]))
    cv.over('#7a3a3a', hl)
    cv.over(vgrad('#c8703c', '#5a2c1a', 0.625, 0.8), band(0.625, 1.02))
    cv.over('#ffcf80', poly([(0.485, 0.625), (0.515, 0.625), (0.64, 0.8), (0.36, 0.8)], 2.0) * 0.6)
    G(cv, ell(0.5, 0.622, 0.05, 0.016), '#fff0c0', 0.05, 1.0)
    cv.over('#fff8e0', ell(0.5, 0.62, 0.03, 0.012, soft=1.5) * (1 - hl))
    # the companion leading a horse, further out on the road
    lit = ('#ffc070', 0.0, -1.0, 0.7, 0.003)
    horse(cv, 0.605, 0.715, 0.1, d=-1, col='#2a1612', mane='#1a0c0a', lit=lit, sh=0.0, ol=0.3)
    person(cv, 0.56, 0.72, 0.115, d=-1, pose='walk', robe='#2a1612', skin='#2a1612', hat='kerchief', hatc='#24120e',
           arms=([(0.02, -0.17), (0.04, -0.32)], [(-0.1, -0.12), (-0.2, -0.08)]), sh=0.0, ol=0.3, face=False, lit=lit)
    # the envoy and his staff of office
    ev = person(cv, 0.45, 0.785, 0.27, d=-1, pose='walk', robe='#3a2018', skin='#3a2218', hat='han', hatc='#140c0a',
                arms=([(0.02, -0.17), (0.04, -0.33)], [(0.1, -0.06), (0.12, 0.08)]), sh=0.0, ol=0.35, face=False,
                lit=('#ffc070', 0.25, -1.0, 0.8, 0.004))
    hx, hy = ev['hands'][1]
    sx = hx
    staff = line([(sx, hy + 0.13), (sx, 0.285)], 0.0065)
    S(cv, staff, '#3a2a14', bevel=0.003, gloss=0.3, shadow=0.0, outline=0.4, ow=0.003)
    cv.add('#ffd890', staff * hmask(sx + 0.004, sx - 0.004) * 0.6)
    tufts = Z()
    for ty in (0.3, 0.36, 0.42):
        tufts = union(tufts, ell(sx, ty, 0.007),
                      poly([(sx - 0.006, ty), (sx + 0.006, ty), (sx + 0.021, ty + 0.042), (sx + 0.014, ty + 0.05), (sx + 0.006, ty + 0.043),
                            (sx, ty + 0.052), (sx - 0.007, ty + 0.043), (sx - 0.015, ty + 0.05), (sx - 0.021, ty + 0.042)], 0.8))
    S(cv, tufts, '#141010', bevel=0.005, gloss=0.2, shadow=0.0, outline=0.4, ow=0.003)
    hairs = lines([((sx + o * 0.004, ty + 0.006), (sx + o * 0.02, ty + 0.05)) for ty in (0.3, 0.36, 0.42) for o in (-0.9, -0.45, 0.0, 0.45, 0.9)], 0.002)
    cv.add('#ffb070', hairs * tufts * 0.35)
    cv.add('#ffb860', np.clip(tufts * (1 - shift(tufts, 0.0, 0.004)), 0, 1) * 0.6)
    cord = sline([(sx, 0.29), (sx + 0.014, 0.31), (sx + 0.012, 0.345), (sx + 0.004, 0.35)], 0.004)
    S(cv, cord, '#d8302a', bevel=0.002, gloss=0.4, shadow=0.0, outline=0.3, ow=0.002)
    P_(cv, ell(sx, 0.283, 0.008), '#d8a840', bv=0.004, gloss=0.6)
    cv.mul(blur(poly([(0.43, 0.79), (0.47, 0.79), (0.57, 1.02), (0.39, 1.02)]), 0.01) * band(0.79, 1.02), 0.35)
    # the gate: a massive rammed-earth wall with its tall opening
    opening = rect(0.32, 0.27, 0.68, 0.795)
    gw = sub(rect(-0.2, 0.205, 1.2, 0.8), opening)
    S(cv, gw, vgrad('#7a3a26', '#3a1a12', 0.2, 0.8), bevel=0.01, gloss=0.05, shadow=0.0, outline=0.55, ow=0.006, grad=0.0)
    cv.mul(gw * U_(*[band(0.225 + 0.03 * k, 0.228 + 0.03 * k) for k in range(19)]), 0.22)
    tex(cv, gw, 26, 0.1)
    jambs = U_(rect(0.305, 0.27, 0.325, 0.8), rect(0.675, 0.27, 0.695, 0.8))
    S(cv, jambs, '#5a2a1a', bevel=0.006, gloss=0.15, shadow=0.0, outline=0.5, ow=0.004)
    S(cv, rect(0.29, 0.25, 0.71, 0.278), '#2a1410', bevel=0.008, gloss=0.2, shadow=0.0, outline=0.55)
    cv.add('#ff9a50', blur(opening, 0.035) * gw * 0.55)
    # the tower hall on top: red columns under a black roof with upturned eaves
    S(cv, rect(0.1, 0.19, 0.9, 0.215), '#3a1c14', bevel=0.008, gloss=0.1, shadow=0.0, outline=0.5)
    cv.over('#160a0a', rect(0.15, 0.14, 0.85, 0.192))
    cv.add('#ff9050', rect(0.15, 0.145, 0.85, 0.19) * vmask(0.145, 0.19) * 0.18)
    S(cv, U_(*[rect(xx - 0.012, 0.135, xx + 0.012, 0.195) for xx in np.linspace(0.17, 0.83, 6)]), '#b02a1a', bevel=0.006, gloss=0.35, shadow=0.0, outline=0.55, ow=0.004)
    roof = spoly([(0.03, 0.13), (0.1, 0.123), (0.24, 0.1), (0.38, 0.077), (0.5, 0.07), (0.62, 0.077), (0.76, 0.1), (0.9, 0.123), (0.97, 0.13),
                  (0.985, 0.112), (0.9, 0.147), (0.5, 0.143), (0.1, 0.147), (0.015, 0.112)], 5)
    S(cv, roof, '#161012', bevel=0.012, gloss=0.35, shadow=0.0, outline=0.6)
    S(cv, rect(0.3, 0.058, 0.7, 0.078), '#1e1416', bevel=0.006, gloss=0.3, shadow=0.0, outline=0.5)
    cv.add('#ff9a5a', np.clip(roof * (1 - shift(roof, 0.0, 0.006)), 0, 1) * 0.5)
    # the market street: stalls with awnings and strings of lanterns
    cv.over(vgrad('#5a2a1c', '#2a120c', 0.8, 1.0), band(0.8, 1.02))
    cv.add('#ff9a50', blur(poly([(0.33, 0.8), (0.67, 0.8), (0.88, 1.02), (0.12, 1.02)]), 0.03) * 0.4)
    tex(cv, band(0.8, 1.02), 20, 0.1)
    for sgn in (-1, 1):
        x0 = 0.5 + sgn * 0.5
        aw = poly([(x0, 0.62), (x0 - sgn * 0.17, 0.655), (x0 - sgn * 0.2, 0.715), (x0, 0.715)], 0.8)
        S(cv, aw, '#8a2a1e', bevel=0.008, gloss=0.2, shadow=0.3, outline=0.5)
        cv.mul(aw * U_(*[rect(x0 - sgn * (0.03 + 0.04 * k), 0.6, x0 - sgn * (0.03 + 0.04 * k) + 0.012, 0.72) for k in range(5)]), 0.25)
        S(cv, rect(min(x0, x0 - sgn * 0.16), 0.715, max(x0, x0 - sgn * 0.16), 0.86), '#3a1a12', bevel=0.006, gloss=0.1, shadow=0.3, outline=0.5)
        for c, xx in (('#d8b050', x0 - sgn * 0.04), ('#5fa080', x0 - sgn * 0.088), ('#e8dcc0', x0 - sgn * 0.136)):
            S(cv, rrect(xx - 0.022, 0.724, xx + 0.022, 0.748, 0.011), c, bevel=0.009, gloss=0.45, shadow=0.25, outline=0.5)
            S(cv, rrect(xx - 0.02, 0.75, xx + 0.02, 0.772, 0.01), darken(c, 0.15), bevel=0.008, gloss=0.35, shadow=0.2, outline=0.5)
        cord = sline([(x0 - sgn * 0.02, 0.58), (x0 - sgn * 0.1, 0.6), (x0 - sgn * 0.18, 0.598), (0.5 - sgn * 0.19, 0.59)], 0.003)
        cv.over('#1a0c08', cord * 0.8)
        for k, t in enumerate((0.25, 0.55, 0.85)):
            red_lantern(cv, x0 - sgn * (0.02 + 0.16 * t), 0.628 + 0.004 * k, 0.036)
    # courtiers in black robes with red trim step out to greet him, hands joined in their sleeves
    rl = ('#ffa860', 0.6, -0.5, 0.6, 0.005)
    rr = ('#ffa860', -0.6, -0.5, 0.6, 0.005)
    hands = ([(0.08, -0.1), (0.16, -0.1)], [(0.09, -0.11), (0.17, -0.1)])
    person(cv, 0.19, 0.985, 0.37, d=1, pose='bend', robe='#1a1216', robe2='#a8281c', skin='#a87050', hat='han', hatc='#0e0a0a',
           arms=hands, aw=0.1, sh=0.3, lit=rl)
    person(cv, 0.33, 0.915, 0.27, d=1, pose='bend', robe='#7a1e16', robe2='#140c0c', skin='#a87050', hat='han', hatc='#0e0a0a',
           arms=hands, aw=0.1, sh=0.3, lit=rl)
    person(cv, 0.8, 0.98, 0.36, d=-1, pose='bend', robe='#1c1216', robe2='#a8281c', skin='#a87050', hat='han', hatc='#0e0a0a',
           arms=hands, aw=0.1, sh=0.3, lit=rr)
    return fin(cv)


@reg
def hz_sb_silk_sogdians():
    """The Sogdian caravan: camels with silk bales crossing the dunes at low sun toward a walled oasis city; in the
    foreground a ruined rammed-earth watchtower with a leather bag of letters on its sill."""
    cv = Canvas(5103)
    cv.LIGHT = (0.9, -0.4)
    sun = (0.84, 0.448)
    cv.fill(vgrad('#0c5e74', '#6ab8bc', 0.0, 0.26))
    cv.over(vgrad('#6ab8bc', '#f6aa5a', 0.26, 0.48), band(0.26, 1.1))
    cv.add('#ffaa48', rmask(sun[0], sun[1], 0.9) ** 1.8 * 0.8)
    n = noise(cv.rng, 6, 3)
    streak = np.clip((n - 0.55) * 3.5, 0, 1) * vmask(0.2, 0.28) * (1 - vmask(0.36, 0.43))
    cv.over('#c87850', streak * 0.4)
    cv.add('#ffd090', streak * rmask(sun[0], sun[1], 0.5) * 0.7)
    K.rays(cv, sun[0], sun[1], '#fff0c0', n=14, strength=0.14, length=0.7)
    G(cv, ell(sun[0], sun[1], 0.045), '#fff2c8', 0.05, 1.0)
    cv.over('#fff8e4', ell(sun[0], sun[1], 0.034, soft=1.5))
    fd = below(profile([(-0.1, 0.49), (0.2, 0.476), (0.5, 0.486), (0.75, 0.472), (0.9, 0.468), (1.1, 0.478)]))
    cv.over(vgrad('#c88058', '#d89a64', 0.47, 0.56), fd)
    cv.add('#ffc070', fd * rmask(sun[0], 0.47, 0.35) * 0.5)
    # the oasis city, a silhouette against the evening sky, with poplars and a turquoise pool
    city = U_(rect(0.46, 0.43, 0.74, 0.49), *[rect(xx - 0.017, 0.405, xx + 0.017, 0.49) for xx in (0.47, 0.56, 0.65, 0.73)],
              rect(0.585, 0.385, 0.625, 0.44), ell(0.605, 0.385, 0.02))
    cv.over('#7a4a3e', city)
    cv.add('#ffc070', np.clip(city * (1 - shift(city, -0.004, 0.003)), 0, 1) * 0.7)
    cv.over('#3a2420', U_(rect(0.596, 0.455, 0.614, 0.49), ell(0.605, 0.455, 0.009)))
    trees = U_(*[ellr(xx, 0.45, 0.009, 0.04) for xx in (0.42, 0.44, 0.52, 0.77, 0.795)],
               *[ell(xx, 0.485, 0.02, 0.016) for xx in np.arange(0.39, 0.85, 0.03)])
    cv.over('#1c4a46', trees * 0.95)
    pool = ellr(0.56, 0.508, 0.13, 0.015)
    cv.over(vgrad('#4fd8d0', '#1f9aa0', 0.494, 0.522), pool)
    cv.add('#ffe0a0', pool * np.clip(1 - np.abs(XN - 0.66) / 0.05, 0, 1) * 0.6)
    # the middle dune, its crest lit; the caravan on it with long shadows reaching toward us
    p2 = profile([(-0.1, 0.66), (0.15, 0.63), (0.4, 0.605), (0.62, 0.612), (0.85, 0.635), (1.1, 0.625)])
    m2 = below(p2, 1.2)
    cv.over(hgrad('#b8683e', '#f2a65a', 0.1, 0.95), m2)
    cv.mul(m2 * np.clip((YN - p2[None, :]) / 0.08, 0, 1) * np.clip((0.6 - XN) / 0.5, 0, 1), 0.3)
    cv.add('#ffe0a0', np.clip(m2 * (1 - shift(m2, -0.003, 0.004)), 0, 1) * 0.7)
    lit = ('#ffd890', 1.0, -0.3, 0.85, 0.004)
    cara = [(0.46, 0.112, 'c'), (0.575, 0.108, 'c'), (0.685, 0.102, 'c'), (0.79, 0.096, 'c'), (0.375, 0.115, 'p'), (0.885, 0.1, 'p')]
    for (cx, s, kind) in cara:
        yb = float(np.interp(cx, XN[0], p2)) + 0.01
        cv.mul(blur(poly([(cx - s * 0.35, yb - 0.004), (cx + s * 0.3, yb - 0.004), (cx - s * 1.8, yb + 0.035), (cx - s * 3.0, yb + 0.032)]), 0.005), 0.5)
    for (cx, s, kind) in cara:
        yb = float(np.interp(cx, XN[0], p2)) + 0.01
        if kind == 'c':
            camel(cv, cx, yb, s, d=1, col='#4a2a1c', load='#e8d8b8', load2='#b84a2a', lit=lit, sh=0.0, ol=0.45, stride=0.05)
        else:
            person(cv, cx, yb, s * 1.08, d=1, pose='walk', robe='#4a2024', skin='#5a3424', hat='felt', hatc='#2a1c1a', sash='#d8a850',
                   arms=([(0.02, -0.18), (0.05, -0.33)], [(0.08, -0.15), (0.14, -0.27)]), sh=0.0, ol=0.4, face=False, lit=lit)
    # the near dune: its slip face in deep shadow under a sharp lit crest, wind ripples on the sunny side
    crest = [(-0.1, 0.93), (0.28, 0.85), (0.5, 0.785), (0.7, 0.745), (0.9, 0.73), (1.1, 0.735)]
    p3 = profile(crest)
    m3 = below(p3, 1.0)
    cv.over(vgrad('#f2a85c', '#c87a42', 0.73, 1.0), m3)
    slip = m3 * poly(crest + [(1.1, 0.75), (0.86, 0.77), (0.62, 0.84), (0.42, 0.95), (0.3, 1.05), (-0.1, 1.05)], 4.0)
    cv.over(vgrad('#7a4232', '#5a2e26', 0.75, 1.0), slip * 0.88)
    cv.add('#fff0c0', np.clip(m3 * (1 - shift(m3, 0.0, 0.006)), 0, 1) * hmask(0.0, 0.6) * 0.9)
    rip = U_(*[sline([(xx, yy), (xx + 0.05, yy - 0.008), (xx + 0.1, yy + 0.002)], 0.003) for xx in np.arange(0.56, 1.0, 0.09) for yy in np.arange(0.79, 0.99, 0.03)])
    sunny = sub(m3, slip)
    cv.mul(rip * sunny, 0.28)
    cv.add('#ffe0a0', shift(rip, -0.002, -0.004) * sunny * (1 - rip) * 0.35)
    tex(cv, band(0.47, 1.02), 40, 0.06)
    # the ruined watchtower in the foreground, its sun side glowing
    tw = poly([(0.04, 1.02), (0.06, 0.3), (0.09, 0.25), (0.12, 0.28), (0.16, 0.2), (0.2, 0.24), (0.24, 0.22), (0.27, 0.31),
               (0.29, 0.38), (0.3, 1.02)], 1.0)
    S(cv, tw, '#c4844e', bevel=0.02, gloss=0.08, shadow=0.35, outline=0.6, ow=0.006, grad=0.05)
    cv.mul(tw * hmask(0.27, 0.05), 0.58)
    strata = U_(*[sline([(0.03, 0.29 + 0.045 * k + 0.004 * math.sin(k)), (0.17, 0.292 + 0.045 * k), (0.31, 0.288 + 0.045 * k)], 0.004) for k in range(17)])
    cv.mul(strata * tw, 0.3)
    tex(cv, tw, 22, 0.14)
    cv.add('#ffc070', np.clip(tw * (1 - shift(tw, -0.01, 0.0)), 0, 1) * 0.8)
    cv.mul(U_(*[ell(xx, yy, 0.007, 0.005) for (xx, yy) in ((0.1, 0.42), (0.14, 0.42), (0.18, 0.42), (0.22, 0.42), (0.1, 0.8), (0.15, 0.8), (0.2, 0.8))]), 0.6)
    win = rect(0.17, 0.5, 0.28, 0.64)
    S(cv, win, '#2a160e', bevel=0.008, depth=-1.0, gloss=0.0, shadow=0.0, outline=0.5)
    cv.add('#ff9a50', win * hmask(0.17, 0.28) * 0.18)
    S(cv, rect(0.155, 0.635, 0.305, 0.66), '#d49a60', bevel=0.008, gloss=0.1, shadow=0.3, outline=0.55)
    letters = rot(U_(rrect(0.192, 0.565, 0.226, 0.615, 0.003), rrect(0.213, 0.56, 0.25, 0.612, 0.003)), -12, 0.22, 0.6)
    S(cv, letters, '#efe2c0', bevel=0.004, gloss=0.2, shadow=0.25, outline=0.5, ow=0.003)
    cv.mul(letters * U_(band(0.578, 0.581), band(0.59, 0.593)) * hmask(0.19, 0.2), 0.25)
    bag = spoly([(0.17, 0.638), (0.168, 0.6), (0.185, 0.585), (0.27, 0.585), (0.283, 0.6), (0.282, 0.638)], 4)
    S(cv, bag, '#7a4220', bevel=0.012, gloss=0.3, shadow=0.35, outline=0.55, ow=0.004)
    flap = spoly([(0.168, 0.592), (0.225, 0.578), (0.285, 0.594), (0.27, 0.618), (0.225, 0.625), (0.18, 0.616)], 4)
    S(cv, flap, '#8e5228', bevel=0.008, gloss=0.35, shadow=0.15, outline=0.5, ow=0.003)
    cv.over('#d8b050', ell(0.226, 0.617, 0.007) * 0.9)
    S(cv, sline([(0.172, 0.6), (0.14, 0.62), (0.13, 0.68), (0.14, 0.72)], 0.006), '#5a2e14', bevel=0.003, gloss=0.2, shadow=0.3, outline=0.45, ow=0.003)
    cv.add('#ffc070', U_(bag, letters, flap) * hmask(0.2, 0.29) * 0.3)
    return fin(cv)


def parch(cx, top, w, bot):
    """Pointed-arch opening mask: springs at top + 0.55 w, apex at top."""
    return union(rect(cx - w / 2, top + w * 0.55, cx + w / 2, bot),
                 inter(ell(cx - w * 0.28, top + w * 0.6, w * 0.78, w * 0.62), ell(cx + w * 0.28, top + w * 0.6, w * 0.78, w * 0.62)) * band(-1, top + w * 0.6))


@reg
def hz_sb_silk_travellers():
    """The travellers' inn: a caravanserai courtyard at night - lantern-lit arcades, camels resting under the arches,
    a young scholar in white writing in his book and a Venetian in a red cap telling a story across the fire."""
    cv = Canvas(5104)
    cv.LIGHT = (0.0, -0.8)
    fx, fy = 0.5, 0.875
    cv.fill(vgrad('#050a26', '#1a2a66', 0.0, 0.2))
    starfield(cv, 60, region=lambda x, y: y < 0.17)
    moon = sub(ell(0.82, 0.08, 0.035), ell(0.835, 0.07, 0.03))
    G(cv, moon, '#d8e4ff', 0.02, 0.6)
    cv.over('#f4f2e4', moon)
    # the arcaded walls: two storeys of pointed arches, lit from below by the fire
    wallm = rect(-0.2, 0.165, 1.2, 0.79)
    cv.over(vgrad('#5a4434', '#8a6446', 0.15, 0.78), wallm)
    S(cv, rect(-0.2, 0.15, 1.2, 0.18), '#4a382a', bevel=0.006, gloss=0.1, shadow=0.0, outline=0.5)
    up = U_(*[parch(xx, 0.215, 0.1, 0.415) for xx in np.arange(0.06, 1.0, 0.148)])
    low = U_(*[parch(xx, 0.455, 0.19, 0.79) for xx in (0.13, 0.385, 0.615, 0.87)])
    S(cv, up, '#120c0a', bevel=0.012, depth=-1.0, gloss=0.0, shadow=0.0, outline=0.5)
    S(cv, low, '#100a08', bevel=0.016, depth=-1.0, gloss=0.0, shadow=0.0, outline=0.55)
    S(cv, rect(-0.2, 0.425, 1.2, 0.448), '#6a5038', bevel=0.006, gloss=0.15, shadow=0.0, outline=0.45)
    cv.mul(wallm * sub(U_(*[band(0.18 + 0.032 * k, 0.183 + 0.032 * k) for k in range(19)]), U_(up, low)), 0.18)
    tex(cv, wallm, 26, 0.1)
    cv.add('#ff9a40', rmask(fx, fy, 0.75) ** 1.6 * wallm * (1 - U_(up, low)) * 0.55)
    # lanterns in the arches, bales and resting camels in the dark bays
    for xx in np.arange(0.06, 1.0, 0.148):
        lantern(cv, xx, 0.335, 0.026, col='#ffb040', body='#3a2410', chain=0.035)
    for xx in (0.13, 0.87):
        lantern(cv, xx, 0.57, 0.034, col='#ffb848', body='#3a2410', chain=0.06)
    camel_rest(cv, 0.395, 0.79, 0.14, d=1, col='#5a3a26', lit=('#ffb060', 0.3, -0.4, 0.7, 0.004), sh=0.0, ol=0.4)
    camel_rest(cv, 0.6, 0.79, 0.135, d=-1, col='#4e3222', lit=('#ffb060', -0.3, -0.4, 0.7, 0.004), sh=0.0, ol=0.4)
    bales = U_(rrect(0.07, 0.72, 0.15, 0.79, 0.01), rrect(0.12, 0.69, 0.2, 0.79, 0.01), rrect(0.82, 0.715, 0.92, 0.79, 0.01))
    S(cv, bales, '#8a6a48', bevel=0.012, gloss=0.2, shadow=0.2, outline=0.5)
    cv.add('#ff9a40', bales * 0.15)
    # the courtyard floor and the fire
    cv.over(vgrad('#4a3020', '#24160e', 0.79, 1.0), band(0.79, 1.02))
    cv.add('#ff8a30', rmask(fx, fy, 0.55) ** 1.5 * band(0.79, 1.02) * 0.6)
    tex(cv, band(0.79, 1.02), 30, 0.12)
    ring_ = U_(*[ellr(fx + 0.07 * math.cos(math.radians(a)), fy + 0.022 * math.sin(math.radians(a)), 0.016, 0.011) for a in range(0, 360, 36)])
    S(cv, ring_, '#5a4a40', bevel=0.006, gloss=0.2, shadow=0.2, outline=0.5)
    logs(cv, fx, fy + 0.012, 0.11)
    fire(cv, fx, fy + 0.005, 0.15, glow=1.0)
    for _ in range(18):
        sx_, sy_ = fx + (cv.rng.random() - 0.5) * 0.12, fy - 0.12 - cv.rng.random() * 0.3
        cv.add('#ffc060', ell(sx_, sy_, 0.0028, soft=0.8) * (0.5 + 0.5 * cv.rng.random()))
    # the young scholar in white, writing in his book
    lt = ('#ffb060', 1.0, -0.3, 0.7, 0.005)
    sc = person(cv, 0.25, 0.94, 0.42, d=1, pose='cross', robe='#ece6d8', skin='#a8724a', hat='turban', hatc='#f6f2e8', beard='short', beardc='#2a1a10',
                arms=([(0.1, -0.2), (0.2, -0.25)], [(0.12, -0.24), (0.22, -0.2)]), sh=0.3, lit=lt)
    bx, by = sc['hands'][0]
    book = poly([(bx - 0.04, by + 0.012), (bx + 0.005, by + 0.004), (bx + 0.05, by + 0.014), (bx + 0.048, by + 0.036), (bx + 0.004, by + 0.028), (bx - 0.042, by + 0.036)], 0.6)
    S(cv, book, '#f4ead0', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.55, ow=0.003)
    cv.mul(U_(*[line([(bx - 0.034 + 0.044 * j, by + 0.016 + 0.006 * k), (bx - 0.008 + 0.044 * j, by + 0.014 + 0.006 * k)], 0.0018) for j in (0, 1) for k in range(3)]) * book, 0.3)
    hx, hy = sc['hands'][1]
    cv.over('#3a2a1a', line([(hx - 0.004, hy + 0.012), (hx + 0.018, hy - 0.025)], 0.003))
    cv.add('#ff9a40', book * 0.12)
    # the Venetian merchant in a red cap, hands raised in the middle of his story
    S(cv, rrect(0.7, 0.86, 0.84, 0.94, 0.012), '#7a5a3a', bevel=0.012, gloss=0.2, shadow=0.35, outline=0.55)
    rt = ('#ffb060', -1.0, -0.3, 0.75, 0.005)
    person(cv, 0.765, 0.94, 0.44, d=-1, pose='sit', robe='#5a2418', robe2='#c8a050', skin='#d8a882', hat='beret', hatc='#c42a1c', beard='short', beardc='#5a3820',
           arms=([(0.1, 0.0), (0.16, 0.13)], [(0.14, -0.04), (0.27, 0.06)]), legc='#3a2a20', sh=0.3, lit=rt)
    # a third traveller listening, wrapped against the night
    person(cv, 0.62, 0.86, 0.22, d=-1, pose='cross', robe='#3a3248', skin='#8a5a3a', hat='scarf', hatc='#4a4058',
           arms=([(0.06, -0.2), (0.12, -0.22)], [(0.08, -0.21), (0.14, -0.22)]), sh=0.25, lit=('#ffb060', -1.0, -0.3, 0.6, 0.004))
    return fin(cv)


def junk(cv, x, base, s, d=1, hull='#4a2416', sail='#a8402a', masts=None, sh=0.25, ol=0.5, eye=True, lit=None):
    """Chinese treasure junk, side view, bow toward d; s = length.  Returns (mask, local->picture transform)."""
    f = lambda u, v: (x + d * u * s, base - v * s)
    hm = spoly([f(-0.5, 0.26), f(-0.44, 0.27), f(-0.36, 0.2), f(0.2, 0.16), f(0.44, 0.19), f(0.52, 0.23), f(0.5, 0.15),
                f(0.42, 0.04), f(0.2, 0.0), f(-0.3, 0.0), f(-0.46, 0.06)], 4)
    masts = masts or [(-0.3, 0.62), (-0.1, 0.86), (0.1, 0.95), (0.28, 0.78), (0.42, 0.55)]
    sails = []
    for (u, hgt) in masts:
        top, bot = 0.18 + hgt, 0.24
        w = 0.16 * (hgt / 0.9) + 0.04
        pts = [f(u + 0.02, top), f(u + 0.025, bot), f(u - w, bot - 0.01), f(u - w * 1.12, (top + bot) / 2), f(u - w * 0.9, top - 0.05)]
        sails.append((u, top, bot, w, spoly(pts, 3)))
    for (u, top, bot, w, sm) in sails:
        S(cv, line([f(u, 0.2), f(u, top + 0.03)], 0.012 * s), '#3a2416', bevel=0.003, gloss=0.2, shadow=0.0, outline=0.4, ow=0.003)
        S(cv, sm, sail, bevel=0.01 * s, gloss=0.2, shadow=sh * 0.5, outline=ol, ow=0.004)
        bat = U_(*[line([f(u + 0.02, bot + (top - bot) * k / 7.0), f(u - w * (1.0 + 0.08 * math.sin(k / 7.0 * math.pi)), bot + (top - bot) * k / 7.0 - 0.02)], 0.006 * s)
                   for k in range(1, 7)])
        cv.mul(bat * sm, 0.45)
        xa, xb = sorted((f(u - w, 0)[0], f(u, 0)[0]))
        cv.add('#ffffff', sm * hmask(xa, xb) * 0.06)
    S(cv, hm, hull, bevel=0.02 * s, gloss=0.25, shadow=sh, outline=ol, ow=0.005)
    cv.over('#8a2a1a', hm * band(f(0, 0.14)[1] - 0.004 * s, f(0, 0.14)[1] + 0.008 * s) * 0.9)
    cv.over('#d8a840', hm * band(f(0, 0.185)[1] - 0.003 * s, f(0, 0.185)[1] + 0.004 * s) * 0.8)
    if eye:
        ex, ey = f(0.43, 0.13)
        P_(cv, ellr(ex, ey, 0.03 * s, 0.022 * s), '#f4f0e4', bv=0.006 * s, ol=0.5)
        cv.over('#140c0a', ell(ex + d * 0.006 * s, ey, 0.012 * s))
    m = U_(hm, *[sm for (_, _, _, _, sm) in sails])
    if lit is not None:
        rim(cv, m, *lit)
    return m, f


@reg
def hz_sb_silk_fleets():
    """The treasure fleet: the flagship under red-brown batten sails on a turquoise sea, a giraffe calm among the sailors
    on her deck, the rest of the fleet behind and a palm-fringed African coast on the horizon."""
    cv = Canvas(5105)
    cv.LIGHT = (-0.5, -0.8)
    hzn = 0.56
    cv.fill(vgrad('#1f6ac8', '#bfe8f6', 0.0, hzn))
    n = noise(cv.rng, 4, 4)
    cl = np.clip((n - 0.5) * 3.2, 0, 1) * vmask(0.05, 0.2) * (1 - vmask(0.4, hzn))
    cv.over('#ffffff', cl * 0.85)
    cv.mul(np.clip(cl - shift(cl, -0.01, -0.02), 0, 1), 0.12)
    # the palm-fringed coast on the horizon at the right
    coast = poly([(0.55, hzn + 0.004), (0.62, hzn - 0.014), (0.8, hzn - 0.02), (1.1, hzn - 0.022), (1.1, hzn + 0.006)], 1.0)
    cv.over('#d8c890', coast)
    cv.over('#3f7a4a', poly([(0.6, hzn - 0.012), (0.8, hzn - 0.018), (1.1, hzn - 0.02), (1.1, hzn - 0.034), (0.8, hzn - 0.032), (0.64, hzn - 0.02)], 1.0) * 0.85)
    for k, px in enumerate(np.arange(0.64, 1.0, 0.035)):
        palm(cv, px + 0.01 * math.sin(k * 3.1), hzn - 0.018, 0.05 + 0.012 * (k % 3), col='#2f5a3a', trunk='#5a4a30', lean=0.15 * (1 if k % 2 else -1), flat=True)
    # turquoise sea
    cv.over(vgrad('#4fd2c8', '#0c6a8c', hzn, 1.0), band(hzn, 1.02))
    nn = noise(cv.rng, 30, 2)
    yy = np.clip((YN - hzn) / (1 - hzn), 0, 1)
    st = (np.sin((yy ** 0.6) * 46 + nn * 5.0) > 0.72).astype(np.float32)
    cv.add('#ffffff', ndi.gaussian_filter(st, (0.8, 5.0)) * band(hzn, 1.02) * 0.22)
    # the rest of the fleet
    for (fx_, fb, fs) in ((0.87, hzn + 0.045, 0.12), (0.76, hzn + 0.014, 0.065), (0.97, hzn + 0.012, 0.07), (0.5, hzn + 0.008, 0.08),
                          (0.68, hzn + 0.006, 0.05), (0.58, hzn + 0.004, 0.055)):
        junk(cv, fx_, fb, fs, d=1, hull='#5a3426', sail='#b8664a', sh=0.0, ol=0.3, eye=False)
        cv.over('#bfe8f6', blur(rect(fx_ - fs * 0.6, fb - fs * 1.2, fx_ + fs * 0.6, fb + 0.005), 0.004) * 0.25)
    # the flagship
    m, f = junk(cv, 0.39, 0.875, 0.76, d=1, hull='#4a2214', sail='#a83c24', sh=0.3, ol=0.55,
                masts=[(-0.36, 0.52), (-0.17, 0.74), (0.03, 0.84), (0.22, 0.7), (0.4, 0.46)])
    castle = spoly([f(-0.5, 0.26), f(-0.5, 0.36), f(-0.44, 0.37), f(-0.32, 0.33), f(-0.32, 0.24), f(-0.44, 0.27)], 3)
    S(cv, castle, '#5a2a18', bevel=0.008, gloss=0.3, shadow=0.2, outline=0.55)
    cv.over('#e8b84a', castle * U_(*[rect(f(u, 0)[0] - 0.008, f(0, 0.33)[1], f(u, 0)[0] + 0.008, f(0, 0.3)[1]) for u in (-0.46, -0.41, -0.36)]) * 0.9)
    cv.over('#d8a840', castle * band(f(0, 0.355)[1] - 0.003, f(0, 0.355)[1] + 0.003) * 0.8)
    # the giraffe standing among the sailors amidships
    gx, gy = f(-0.08, 0.2)
    neck = sline([(gx - 0.005, gy + 0.01), (gx + 0.012, gy - 0.1), (gx + 0.035, gy - 0.2)], 0.034)
    hd_ = union(ellr(gx + 0.06, gy - 0.215, 0.034, 0.016, 18), ellr(gx + 0.04, gy - 0.222, 0.02, 0.016))
    gm = union(neck, hd_)
    S(cv, gm, '#f0d29a', bevel=0.01, gloss=0.25, shadow=0.35, outline=0.6, ow=0.004)
    sp = U_(*[ellr(gx + 0.004 + 0.014 * k * 0.33 + (0.008 if k % 2 else -0.004), gy - 0.02 - 0.033 * k, 0.009, 0.007, 20) for k in range(6)])
    cv.over('#a85a24', sp * neck * 0.9)
    P_(cv, U_(line([(gx + 0.038, gy - 0.232), (gx + 0.034, gy - 0.256)], 0.005), line([(gx + 0.048, gy - 0.233), (gx + 0.048, gy - 0.257)], 0.005)), '#7a4a24', bv=0.002)
    P_(cv, ellr(gx + 0.022, gy - 0.235, 0.011, 0.006, -30), '#e0b880', bv=0.003)
    cv.over('#1a0e08', ell(gx + 0.052, gy - 0.222, 0.0045))
    cv.over('#7a4a24', sline([(gx - 0.012, gy - 0.02), (gx + 0.0, gy - 0.12), (gx + 0.022, gy - 0.2)], 0.007) * 0.8)
    # sailors at the rail, one holding the giraffe's halter rope
    for (u, hh, c) in ((-0.2, 0.085, '#3a5a8a'), (-0.13, 0.08, '#c8b890'), (0.04, 0.085, '#8a3a2a'), (0.12, 0.075, '#3a5a8a')):
        sx_, sy_ = f(u, 0.2)
        person(cv, sx_, sy_ + 0.01, hh * 1.6, d=1 if u < 0 else -1, pose='stand', robe=c, skin='#b8845a', hat='cap', hatc='#2a2a2a',
               arms=([(0.02, -0.2), (0.03, -0.35)], [(0.12, -0.08), (0.2, 0.02)]), sh=0.2, ol=0.45)
    rl = f(-0.1, 0.2)
    cv.over('#5a3a20', line([(rl[0] - 0.035, rl[1] - 0.06), (gx + 0.04, gy - 0.205)], 0.0025))
    rail = spoly([f(-0.44, 0.27), f(-0.36, 0.215), f(0.2, 0.175), f(0.44, 0.205), f(0.52, 0.24), f(0.52, 0.2), f(0.44, 0.16), f(0.2, 0.135), f(-0.36, 0.17), f(-0.46, 0.22)], 4)
    S(cv, rail, '#5a2a18', bevel=0.006, gloss=0.25, shadow=0.15, outline=0.5)
    cv.over('#d8a840', rail * band(f(0, 0.16)[1] - 0.003, f(0, 0.16)[1] + 0.003) * 0.7)
    bw = U_(ellr(f(0.48, 0.0)[0], 0.868, 0.06, 0.012), ellr(f(0.3, 0.0)[0], 0.875, 0.1, 0.01))
    cv.over('#ffffff', blur(bw, 0.004) * 0.75)
    cv.mul(blur(ellr(0.42, 0.9, 0.42, 0.03), 0.01) * band(0.865, 1.02), 0.3)
    return fin(cv)


def boxm(f, u0, v0, u1, v1, rad=0.0):
    """Rectangle given in a scene's local (u, v) coordinates (any facing)."""
    (xa, ya), (xb, yb) = f(u0, v0), f(u1, v1)
    x0, x1 = sorted((xa, xb))
    y0, y1 = sorted((ya, yb))
    return rrect(x0, y0, x1, y1, rad) if rad else rect(x0, y0, x1, y1)


def container(cv, x0, y0, x1, y1, col='#aab2ba', ribs=True, sh=0.25, ol=0.5):
    m = rect(x0, y0, x1, y1)
    S(cv, m, col, bevel=0.004, gloss=0.25, shadow=sh, outline=ol, ow=0.003)
    if ribs:
        n = max(3, int((x1 - x0) / 0.007))
        cv.mul(U_(*[rect(x0 + (x1 - x0) * k / n - 0.0012, y0 + 0.003, x0 + (x1 - x0) * k / n + 0.0012, y1 - 0.003) for k in range(1, n)]) * m, 0.22)
    return m


def truck(cv, x, base, s, d=1, cab='#4a6a7a', box='#aab2ba', lit=None):
    """1950s tractor-trailer, side view, cab toward d; s = length."""
    f = lambda u, v: (x + d * u * s, base - v * s)
    tr = boxm(f, -0.5, 0.11, 0.17, 0.42)
    S(cv, tr, box, bevel=0.004, gloss=0.25, shadow=0.3, outline=0.5, ow=0.003)
    xa, xb = sorted((f(-0.5, 0)[0], f(0.17, 0)[0]))
    n = 14
    cv.mul(U_(*[rect(xa + (xb - xa) * k / n - 0.0012, f(0, 0.4)[1], xa + (xb - xa) * k / n + 0.0012, f(0, 0.13)[1]) for k in range(1, n)]) * tr, 0.2)
    S(cv, boxm(f, -0.48, 0.06, 0.2, 0.11), '#2a2a2e', bevel=0.003, gloss=0.2, shadow=0.0, outline=0.4, ow=0.003)
    cabm = spoly([f(0.2, 0.08), f(0.2, 0.36), f(0.24, 0.39), f(0.34, 0.39), f(0.36, 0.26), f(0.47, 0.25), f(0.5, 0.2), f(0.5, 0.08)], 3)
    S(cv, cabm, cab, bevel=0.012 * s, gloss=0.45, shadow=0.3, outline=0.5, ow=0.003)
    P_(cv, spoly([f(0.24, 0.27), f(0.245, 0.36), f(0.32, 0.36), f(0.335, 0.27)], 3), '#c8dce8', bv=0.003, gloss=0.6)
    wheels = U_(*[ell(*f(u, 0.065), 0.055 * s) for u in (-0.4, -0.29, 0.26, 0.42)])
    S(cv, wheels, '#18181a', bevel=0.01 * s, gloss=0.2, shadow=0.0, outline=0.5, ow=0.003)
    cv.over('#8a8a8a', U_(*[ell(*f(u, 0.065), 0.02 * s) for u in (-0.4, -0.29, 0.26, 0.42)]))
    m = U_(tr, cabm, wheels)
    if lit is not None:
        rim(cv, m, *lit)
    return m


def lattice(cv, p0, p1, w, col, n=10, lw=0.004, sh=0.0, ol=0.45):
    """A lattice girder from p0 to p1 of width w (crane boom, crane leg)."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    nx, ny = -dy / L * w / 2, dx / L * w / 2
    a0, a1 = (p0[0] + nx, p0[1] + ny), (p1[0] + nx * 0.6, p1[1] + ny * 0.6)
    b0, b1 = (p0[0] - nx, p0[1] - ny), (p1[0] - nx * 0.6, p1[1] - ny * 0.6)
    segs = [(a0, a1), (b0, b1)]
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        pa = (a0[0] + (a1[0] - a0[0]) * t0, a0[1] + (a1[1] - a0[1]) * t0)
        pb = (b0[0] + (b1[0] - b0[0]) * t1, b0[1] + (b1[1] - b0[1]) * t1)
        segs.append((pa, pb))
        pc = (a0[0] + (a1[0] - a0[0]) * t1, a0[1] + (a1[1] - a0[1]) * t1)
        segs.append((pb, pc))
    m = lines(segs, lw)
    S(cv, m, col, bevel=0.002, gloss=0.3, shadow=sh, outline=ol, ow=0.003)
    return m


@reg
def hz_sb_silk_container():
    """The first container ship, 1956: a converted tanker with a row of identical metal boxes on a deck built over her
    tanks, a dockside crane - its legs a great portal - swinging one more box aboard, dockworkers and waiting trucks."""
    cv = Canvas(5106)
    cv.LIGHT = (-0.85, -0.45)
    sun = (0.1, 0.4)
    cv.fill(vgrad('#56769e', '#f4d2a6', 0.0, 0.52))
    cv.add('#ffc080', rmask(sun[0], sun[1], 0.75) ** 2 * 0.9)
    G(cv, ell(sun[0], sun[1], 0.035), '#fff0d0', 0.04, 0.9)
    n = noise(cv.rng, 5, 3)
    cv.over('#f6e2c8', np.clip((n - 0.55) * 3, 0, 1) * vmask(0.08, 0.2) * (1 - vmask(0.35, 0.5)) * 0.4)
    # the far shore: warehouses, a gasholder and distant cranes in the haze
    far = U_(rect(0.3, 0.505, 1.1, 0.53), *[rect(xx, 0.48 - 0.02 * ((k * 7) % 3), xx + 0.07, 0.53) for k, xx in enumerate(np.arange(0.32, 1.05, 0.09))],
             ellr(0.86, 0.49, 0.035, 0.03), *[line([(xx, 0.53), (xx + 0.03, 0.44)], 0.004) for xx in (0.42, 0.6, 0.97)])
    cv.over('#8a96a8', far * 0.9)
    cv.over('#f2d6b0', far * 0.3)
    # harbour water
    cv.over(vgrad('#4a6e90', '#24405a', 0.53, 0.76), band(0.53, 1.02))
    cv.add('#ffd8a8', blur(rect(-0.2, 0.53, 0.6, 0.76), 0.02) * hmask(0.6, 0.0) * 0.22)
    nn = noise(cv.rng, 30, 2)
    yy = np.clip((YN - 0.53) / 0.25, 0, 1)
    st = (np.sin((yy ** 0.7) * 40 + nn * 5.0) > 0.75).astype(np.float32)
    cv.add('#ffe8c8', ndi.gaussian_filter(st, (0.8, 5.0)) * band(0.53, 0.75) * 0.18)
    # the ship: low black hull with a rust-red boot top, bridge amidships, engine house and funnel aft
    hull = spoly([(0.1, 0.565), (0.5, 0.562), (0.955, 0.55), (0.975, 0.545), (0.935, 0.665), (0.5, 0.668), (0.15, 0.665), (0.105, 0.62)], 3)
    S(cv, hull, '#2a2e34', bevel=0.01, gloss=0.3, shadow=0.2, outline=0.55, ow=0.004)
    cv.over('#8a3424', hull * band(0.643, 0.67) * 0.95)
    cv.add('#ffd0a0', hull * hmask(0.5, 0.1) * vmask(0.66, 0.56) * 0.12)
    S(cv, rect(0.28, 0.536, 0.93, 0.55), '#3a3e44', bevel=0.003, gloss=0.2, shadow=0.0, outline=0.45, ow=0.003)
    cv.mul(U_(*[rect(xx, 0.549, xx + 0.004, 0.562) for xx in np.arange(0.29, 0.93, 0.03)]), 0.5)
    S(cv, U_(rect(0.12, 0.49, 0.27, 0.565), rect(0.14, 0.47, 0.25, 0.49)), '#e6e0d2', bevel=0.006, gloss=0.3, shadow=0.15, outline=0.5)
    S(cv, rect(0.175, 0.415, 0.225, 0.475), '#2a2a2e', bevel=0.008, gloss=0.35, shadow=0.15, outline=0.5)
    cv.over('#8a3424', rect(0.175, 0.432, 0.225, 0.444) * 0.9)
    S(cv, U_(rect(0.6, 0.465, 0.69, 0.555), rect(0.615, 0.44, 0.68, 0.468)), '#e8e2d4', bevel=0.006, gloss=0.3, shadow=0.15, outline=0.5)
    cv.over('#2a3a48', U_(rect(0.62, 0.448, 0.675, 0.46), rect(0.608, 0.48, 0.682, 0.49), rect(0.13, 0.5, 0.26, 0.508)) * 0.9)
    S(cv, U_(line([(0.645, 0.44), (0.645, 0.38)], 0.004), line([(0.9, 0.55), (0.9, 0.44)], 0.004)), '#3a3a40', bevel=0.002, shadow=0.0, outline=0.4, ow=0.002)
    # the boxes: identical, two rows deep, no markings
    for (x0, x1) in ((0.282, 0.592), (0.705, 0.925)):
        nb = int(round((x1 - x0) / 0.0475))
        wdt = (x1 - x0) / nb
        for k in range(nb):
            if x0 < 0.5 and k == nb - 2:
                continue
            container(cv, x0 + k * wdt + 0.006, 0.487, x0 + (k + 1) * wdt + 0.006, 0.528, col='#8a929a', ribs=False, sh=0.0, ol=0.35)
        for k in range(nb):
            if x0 < 0.5 and k == nb - 2:
                continue
            container(cv, x0 + k * wdt, 0.494, x0 + (k + 1) * wdt - 0.002, 0.537, col='#b4bcc4', sh=0.1, ol=0.5)
    # the quay
    quay = band(0.735, 1.02)
    cv.over(vgrad('#9a9284', '#5e584e', 0.735, 1.0), quay)
    tex(cv, quay, 26, 0.1)
    S(cv, band(0.728, 0.748), '#b8b0a0', bevel=0.004, gloss=0.2, shadow=0.0, outline=0.45)
    cv.mul(U_(band(0.8, 0.804), band(0.855, 0.859)), 0.45)
    cv.add('#ffd8a8', quay * hmask(0.7, 0.0) * 0.18)
    for bx in (0.45, 0.76):
        S(cv, union(rect(bx - 0.008, 0.712, bx + 0.008, 0.735), ellr(bx, 0.712, 0.013, 0.005)), '#2a2a2e', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.5)
    # trucks waiting along the quay
    tl = ('#ffd8a8', -1.0, -0.3, 0.6, 0.003)
    truck(cv, 0.95, 0.85, 0.25, d=-1, cab='#6a4a3a', lit=tl)
    truck(cv, 0.725, 0.875, 0.28, d=-1, cab='#3e6274', lit=tl)
    # the crane: splayed portal legs, machinery house, lattice boom, one more box on its hook
    cr_ = '#9a4626'
    rl = ('#ffd8a0', -1.0, -0.2, 0.75, 0.004)
    legs = U_(lattice(cv, (0.035, 0.94), (0.125, 0.52), 0.035, cr_, n=9, lw=0.0045), lattice(cv, (0.335, 0.94), (0.245, 0.52), 0.035, cr_, n=9, lw=0.0045))
    brace = lattice(cv, (0.08, 0.73), (0.29, 0.73), 0.025, cr_, n=6, lw=0.004)
    S(cv, rect(0.095, 0.5, 0.275, 0.53), cr_, bevel=0.006, gloss=0.3, shadow=0.0, outline=0.5)
    S(cv, U_(ell(0.035, 0.94, 0.02, 0.012), ell(0.335, 0.94, 0.02, 0.012)), '#2a2a2e', bevel=0.004, gloss=0.3, shadow=0.2, outline=0.5)
    boom = lattice(cv, (0.23, 0.46), (0.525, 0.12), 0.035, cr_, n=13, lw=0.004)
    S(cv, line([(0.13, 0.42), (0.525, 0.12)], 0.003), '#3a2a20', bevel=0.0, shadow=0.0, outline=0.3, ow=0.002)
    house = U_(rect(0.11, 0.415, 0.27, 0.5), poly([(0.11, 0.415), (0.14, 0.395), (0.25, 0.395), (0.27, 0.415)]))
    S(cv, house, '#a84e2a', bevel=0.008, gloss=0.3, shadow=0.0, outline=0.55)
    cv.over('#2a3440', rect(0.22, 0.43, 0.26, 0.46) * 0.9)
    crane_m = U_(legs, brace, boom, house)
    rim(cv, crane_m, *rl)
    S(cv, line([(0.525, 0.125), (0.525, 0.35)], 0.0035), '#2a2a2a', bevel=0.0, shadow=0.0, outline=0.3, ow=0.002)
    S(cv, lines([((0.525, 0.35), (0.49, 0.385)), ((0.525, 0.35), (0.56, 0.385))], 0.003), '#2a2a2a', bevel=0.0, shadow=0.0, outline=0.3, ow=0.002)
    container(cv, 0.486, 0.385, 0.564, 0.428, col='#b8c0c8', sh=0.25, ol=0.55)
    cv.add('#ffe0b0', rect(0.486, 0.385, 0.564, 0.428) * hmask(0.53, 0.486) * 0.3)
    cv.add('#ffe8c0', blur(rect(0.503, 0.49, 0.548, 0.537), 0.01) * 0.25)
    # dockworkers in caps watching the box go up
    for (x, b, h, d, c, up) in ((0.4, 0.975, 0.22, 1, '#3a5070', True), (0.485, 0.96, 0.2, 1, '#6a4a30', False), (0.56, 0.97, 0.21, -1, '#5a5e64', False)):
        arms = ([(0.02, -0.18), (0.04, -0.33)], [(0.08, 0.12), (0.16, 0.3)]) if up else ([(0.04, -0.17), (0.07, -0.32)], [(0.05, -0.18), (0.09, -0.32)])
        person(cv, x, b, h, d=d, pose='stand', robe=c, legc=darken(c, 0.2), skin='#d0a07a', hat='flatcap', hatc='#3a3a3e', hem=0.45,
               arms=arms, sh=0.35, lit=('#ffd8a8', -1.0, -0.3, 0.55, 0.004))
    return fin(cv)


def cargo_ship(cv, x, y, s, ang, pods=('#d8783a', '#5fa0a8', '#b8b8c0'), hull='#d4cec4', glowc='#9fd8ff'):
    """Interplanetary freighter: a stout hull with a row of cargo boxes, drawn nose-left and turned ang degrees
    clockwise; s = length."""
    R = lambda m: rot(m, -ang, x, y)
    G(cv, R(ell(x + s * 0.6, y, s * 0.12, s * 0.12)), glowc, s * 0.3, 0.95)
    body = R(spoly([(x - s * 0.5, y + s * 0.03), (x - s * 0.43, y - s * 0.1), (x + s * 0.4, y - s * 0.12), (x + s * 0.47, y - s * 0.08),
                    (x + s * 0.47, y + s * 0.1), (x + s * 0.4, y + s * 0.14), (x - s * 0.38, y + s * 0.13)], 3))
    S(cv, body, hull, bevel=s * 0.05, gloss=0.5, shadow=0.0, outline=0.55, ow=0.003)
    n = max(1, len(pods))
    for k, c in enumerate(pods):
        u0 = -0.3 + k * (0.66 / n)
        bm = R(rect(x + s * u0, y - s * 0.27, x + s * (u0 + 0.66 / n - 0.02), y - s * 0.11))
        S(cv, bm, c, bevel=s * 0.02, gloss=0.35, shadow=0.0, outline=0.55, ow=0.003)
    S(cv, R(U_(rect(x + s * 0.44, y - s * 0.09, x + s * 0.56, y - s * 0.01), rect(x + s * 0.44, y + s * 0.02, x + s * 0.56, y + s * 0.1))), '#4a4e58',
      bevel=s * 0.02, gloss=0.3, shadow=0.0, outline=0.5, ow=0.003)
    G(cv, R(U_(ell(x + s * 0.57, y - s * 0.05, s * 0.03), ell(x + s * 0.57, y + s * 0.06, s * 0.03))), '#e8f8ff', s * 0.06, 0.95)
    cv.add('#ffe0a0', R(rect(x - s * 0.44, y - s * 0.05, x - s * 0.34, y - s * 0.02)) * 0.9)
    cv.add('#ffd890', R(U_(*[ell(x + s * u, y + s * 0.05, s * 0.015) for u in (-0.2, -0.05, 0.1, 0.25)])) * 0.8)


def ice_block(cv, x, y, s):
    top = poly([(x - s * 0.5, y - s * 0.25), (x, y - s * 0.5), (x + s * 0.5, y - s * 0.25), (x, y)])
    lf = poly([(x - s * 0.5, y - s * 0.25), (x, y), (x, y + s * 0.55), (x - s * 0.5, y + s * 0.3)])
    rf = poly([(x, y), (x + s * 0.5, y - s * 0.25), (x + s * 0.5, y + s * 0.3), (x, y + s * 0.55)])
    G(cv, U_(top, lf, rf), '#bfefff', s * 0.4, 0.5)
    P_(cv, lf, '#9ad6ee', bv=s * 0.05, gloss=0.6, ol=0.45)
    P_(cv, rf, '#5aa6c8', bv=s * 0.05, gloss=0.4, ol=0.45)
    P_(cv, top, '#e6faff', bv=s * 0.05, gloss=0.8, ol=0.45)
    cv.add('#ffffff', ell(x - s * 0.12, y - s * 0.3, s * 0.08, soft=1.0) * 0.9)


@reg
def hz_sb_silk_sol():
    """The road between worlds: an orbital trading station built like a caravanserai - a square courtyard of docking
    bays open to space, one great gate glowing gold, cargo ships queuing for it like a caravan; the crescent Earth
    behind; work shuttles carrying containers and blocks of ice."""
    cv = Canvas(5107)
    cv.LIGHT = (-0.8, -0.45)
    cv.fill(vgrad('#020308', '#0a0e26', 0.0, 1.0))
    starfield(cv, 150)
    # the crescent Earth, huge behind the station, lit from the lower left
    ex, ey, er = 0.9, 0.06, 0.47
    disc = ell(ex, ey, er, soft=1.0)
    cv.over('#040a1c', disc)
    n = noise(cv.rng, 9, 3)
    cv.add('#ffcf70', disc * np.clip((n - 0.64) * 6, 0, 1) * 0.3)
    litm = sub(disc, ell(ex + 0.065, ey - 0.06, er * 1.0, soft=10.0))
    ocean = full3('#2f6fd0')
    land = np.clip((noise(cv.rng, 6, 3) - 0.52) * 6, 0, 1)[..., None]
    cloud = np.clip((noise(cv.rng, 10, 3) - 0.55) * 4, 0, 1)[..., None]
    col = ocean * (1 - land) + C('#5a9a4a') * land
    col = col * (1 - cloud * 0.85) + cloud * 0.85
    cv.over(np.clip(col, 0, 1), litm)
    G(cv, litm, '#6fb6ff', 0.025, 0.9)
    cv.add('#9fd0ff', np.clip(disc - ell(ex, ey, er * 0.985, soft=2.0), 0, 1) * 0.6)
    # the station, seen from in front and a little above
    wall = '#bdb6aa'
    S(cv, rect(0.3, 0.352, 0.7, 0.395), '#6a6258', bevel=0.004, gloss=0.2, shadow=0.0, outline=0.45)
    cv.add('#ffc860', rect(0.3, 0.352, 0.7, 0.395) * vmask(0.35, 0.4) * 0.5)
    S(cv, rect(0.27, 0.335, 0.73, 0.352), wall, bevel=0.004, gloss=0.3, shadow=0.0, outline=0.5)
    floor = poly([(0.3, 0.395), (0.7, 0.395), (0.78, 0.505), (0.22, 0.505)])
    S(cv, floor, '#2a2622', bevel=0.004, gloss=0.1, shadow=0.0, outline=0.4)
    pads = Z()
    for r_, (yy, x0, x1) in enumerate(((0.415, 0.33, 0.67), (0.445, 0.3, 0.7), (0.478, 0.26, 0.74))):
        nb = 5 + r_
        for k in range(nb):
            pads = union(pads, ellr(x0 + (x1 - x0) * (k + 0.5) / nb, yy, 0.018 + 0.004 * r_, 0.007 + 0.002 * r_))
    cv.over('#5a4020', pads)
    G(cv, pads, '#ffb848', 0.012, 0.8)
    cv.add('#ffd890', pads * 0.6)
    for (cx, cy, s_) in ((0.4, 0.437, 0.05), (0.56, 0.47, 0.06), (0.66, 0.44, 0.045)):
        S(cv, rrect(cx - s_ * 0.5, cy - s_ * 0.18, cx + s_ * 0.5, cy + s_ * 0.18, s_ * 0.1), '#d8d0c4', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.5)
    G(cv, floor, '#ffb040', 0.03, 0.35)
    sides = U_(poly([(0.15, 0.52), (0.27, 0.335), (0.3, 0.352), (0.22, 0.505)]), poly([(0.85, 0.52), (0.73, 0.335), (0.7, 0.352), (0.78, 0.505)]))
    S(cv, sides, wall, bevel=0.004, gloss=0.3, shadow=0.0, outline=0.5)
    # the front wall with its great gate
    front = rect(0.15, 0.505, 0.85, 0.655)
    gate = parch(0.5, 0.52, 0.13, 0.655)
    S(cv, sub(front, gate), vgrad('#d4ccbe', '#8a8276', 0.505, 0.655), bevel=0.008, gloss=0.35, shadow=0.0, outline=0.55, grad=0.0)
    cv.mul(sub(front, gate) * hmask(0.3, 0.85), 0.35)
    S(cv, rect(0.13, 0.498, 0.87, 0.515), lighten(wall, 0.15), bevel=0.004, gloss=0.4, shadow=0.0, outline=0.5)
    wins = U_(*[rect(xx - 0.006, yy, xx + 0.006, yy + 0.012) for yy in (0.54, 0.585) for xx in np.arange(0.19, 0.83, 0.032) if abs(xx - 0.5) > 0.085])
    cv.over('#3a2c18', wins)
    cv.add('#ffcf70', wins * 0.9)
    arcs = U_(*[parch(xx, 0.6, 0.04, 0.655) for xx in (0.24, 0.32, 0.68, 0.76)])
    cv.over('#2a2014', arcs)
    cv.add('#ffb850', arcs * vmask(0.6, 0.655) * 0.7)
    cv.over('#fff2c8', gate)
    G(cv, gate, '#ffc860', 0.06, 1.0)
    cv.add('#ffd880', blur(poly([(0.45, 0.62), (0.55, 0.62), (0.92, 1.05), (0.52, 1.05)]), 0.05) * 0.35)
    S(cv, rect(0.17, 0.655, 0.83, 0.672), '#4a4640', bevel=0.004, gloss=0.2, shadow=0.0, outline=0.5)
    # under-structure: radiators and a solar wing hanging below the front wall
    S(cv, U_(rect(0.24, 0.672, 0.27, 0.72), rect(0.73, 0.672, 0.76, 0.72)), '#5a5650', bevel=0.004, gloss=0.2, shadow=0.0, outline=0.5)
    rad = U_(rect(0.17, 0.72, 0.34, 0.735), rect(0.66, 0.72, 0.83, 0.735))
    S(cv, rad, '#3a4a6a', bevel=0.003, gloss=0.5, shadow=0.0, outline=0.5)
    cv.add('#8ab0e0', rad * 0.15)
    for (tx, t0, t1, tw) in ((0.27, 0.285, 0.36, 0.022), (0.73, 0.285, 0.36, 0.022), (0.15, 0.44, 0.675, 0.04), (0.85, 0.44, 0.675, 0.04)):
        tm = union(rect(tx - tw, t0, tx + tw, t1), ell(tx, t0, tw, tw * 0.8))
        S(cv, tm, hgrad('#ece4d6', '#6a6256', tx - tw, tx + tw), bevel=tw * 0.6, gloss=0.5, shadow=0.0, outline=0.55, grad=0.0)
        cv.add('#ffcf70', U_(*[rect(tx - tw * 0.3, yy, tx + tw * 0.3, yy + 0.008) for yy in np.arange(t0 + 0.03, t1 - 0.02, 0.035)]) * 0.8)
        G(cv, ell(tx, t0 - tw * 0.8, 0.006), '#ff6a4a', 0.012, 0.9)
    # the caravan of ships queuing for the gate, the nearest largest
    for (x, y, s) in ((0.545, 0.705, 0.085), (0.645, 0.79, 0.12), (0.785, 0.895, 0.17)):
        cargo_ship(cv, x, y, s, 40, pods=('#d8783a', '#5fa0a8', '#c8c0b0', '#d8a83a'))
    # work shuttles bringing ice and a container
    tug(cv, 0.15, 0.24, 0.085, d=1, cargo='ice')
    tug(cv, 0.2, 0.83, 0.08, d=1, cargo='#d8783a')
    tug(cv, 0.93, 0.6, 0.06, d=-1, cargo='ice')
    return fin(cv)


def red_lantern(cv, x, y, s, col='#d42c1a'):
    """Chinese paper lantern: red oval with gold caps and a tassel, glowing."""
    G(cv, ell(x, y, s * 0.6), '#ff7a2a', s * 0.9, 0.85)
    body = ellr(x, y, s * 0.42, s * 0.36)
    S(cv, body, col, bevel=s * 0.2, gloss=0.4, shadow=0.0, outline=0.5, ow=0.003)
    cv.add('#ffb050', body * rmask(x - s * 0.08, y - s * 0.05, s * 0.4) * 0.8)
    cv.mul(body * U_(*[arc(x, y, s * 0.42 * k, s * 0.36, 260, 460, max(0.0018, s * 0.04)) for k in (0.35, 0.75)]), 0.25)
    P_(cv, U_(rect(x - s * 0.2, y - s * 0.42, x + s * 0.2, y - s * 0.32), rect(x - s * 0.2, y + s * 0.32, x + s * 0.2, y + s * 0.42)), '#e0b040', bv=s * 0.05, gloss=0.5)
    cv.over('#c8302a', line([(x, y + s * 0.42), (x, y + s * 0.75)], max(0.002, s * 0.06)) * 0.9)


def tug(cv, x, y, s, d=1, col='#d8d2c6', cargo=None):
    """Small work shuttle with two grab arms reaching toward d; cargo = 'ice' or a box colour, held in the arms."""
    f = lambda u, v: (x + d * u * s, y - v * s)
    G(cv, ell(*f(-0.42, 0.0), s * 0.12), '#9fd8ff', s * 0.25, 0.9)
    arms = U_(sline([f(0.2, 0.12), f(0.42, 0.2), f(0.55, 0.16)], s * 0.05), sline([f(0.2, -0.12), f(0.42, -0.2), f(0.55, -0.16)], s * 0.05))
    S(cv, arms, '#8a8e96', bevel=s * 0.015, gloss=0.4, shadow=0.0, outline=0.5, ow=0.003)
    body = spoly([f(-0.35, 0.16), f(0.2, 0.18), f(0.3, 0.08), f(0.3, -0.1), f(0.2, -0.18), f(-0.35, -0.16)], 3)
    S(cv, body, col, bevel=s * 0.06, gloss=0.55, shadow=0.0, outline=0.55, ow=0.003)
    P_(cv, ellr(*f(0.15, 0.04), s * 0.08, s * 0.06), '#ffd890', bv=s * 0.02, gloss=0.7)
    if cargo == 'ice':
        ice_block(cv, f(0.68, 0)[0], f(0.68, 0)[1], s * 0.5)
    elif cargo:
        cx, cy = f(0.68, 0)
        container(cv, cx - s * 0.2, cy - s * 0.13, cx + s * 0.2, cy + s * 0.13, col=cargo, sh=0.0, ol=0.5)


# ============================================================== THE MAP
def multi(polys_=(), lines_=(), w=0.004, ells_=(), soft=0.6):
    """Many polygons, strokes and ellipses drawn into one mask in a single pass (fast)."""
    from PIL import Image as _I, ImageDraw as _D
    im = _I.new('L', (W, H), 0)
    d = _D.Draw(im)
    for pts in polys_:
        d.polygon([(X0 + x * U, y * U) for x, y in pts], fill=255)
    for pts in lines_:
        d.line([(X0 + x * U, y * U) for x, y in pts], fill=255, width=max(1, int(round(w * U))), joint='curve')
    for (cx, cy, rx, ry) in ells_:
        d.ellipse([X0 + (cx - rx) * U, (cy - ry) * U, X0 + (cx + rx) * U, (cy + ry) * U], fill=255)
    a = np.asarray(im, np.float32) / 255.0
    return ndi.gaussian_filter(a, soft * U / 384.0) if soft else a


def engrave(cv, m, dark=0.5, hl='#fff2d8', a=0.45, k=0.0025):
    """Cut mask m into the surface below: a dark groove with a lit lower-right wall."""
    cv.mul(m, dark)
    cv.add(hl, np.clip(m - shift(m, -k, -k), 0, 1) * a)


def wedges(rng, x0, x1, y0, rows, dy, s=0.008, density=1.0):
    """Polygons of rows of small wedge-shaped marks (cuneiform-like, unreadable)."""
    out = []
    for r in range(rows):
        y = y0 + r * dy
        x = x0 + rng.random() * s
        while x < x1 - s * 1.5:
            k = int(rng.integers(0, 4))
            if k == 0:
                out += [[(x, y - s * 0.45), (x + s * 0.7, y), (x, y + s * 0.45)], [(x + s * 0.5, y - s * 0.1), (x + s * 1.6, y - s * 0.1), (x + s * 1.6, y + s * 0.1), (x + s * 0.5, y + s * 0.1)]]
                x += s * 2.1
            elif k == 1:
                out += [[(x - s * 0.45, y - s * 0.55), (x + s * 0.45, y - s * 0.55), (x, y + s * 0.05)], [(x - s * 0.1, y), (x + s * 0.1, y), (x + s * 0.1, y + s * 0.7), (x - s * 0.1, y + s * 0.7)]]
                x += s * 1.3
            elif k == 2:
                out += [[(x, y - s * 0.5), (x + s * 0.85, y - s * 0.05), (x + s * 0.15, y + s * 0.45)]]
                x += s * 1.4
            else:
                x += s * (0.6 + 1.2 * rng.random()) / density
            x += s * 0.35
    return out


def tablet_map(rng, cx, cy, sc):
    """The Babylonian map of the world as incision polygons/lines in a frame centred at (cx, cy) scaled by sc.
    Returns (polygons, lines) in picture coordinates (unrotated)."""
    P = lambda u, v: (cx + u * sc, cy + v * sc)
    polys_, lines_ = [], []
    lines_ += [[P(0.15 * math.cos(t), 0.15 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 60)],
               [P(0.118 * math.cos(t), 0.118 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 60)]]
    for t in np.linspace(0, 2 * math.pi, 26, endpoint=False):
        a0 = (0.126 * math.cos(t), 0.126 * math.sin(t))
        a1 = (0.142 * math.cos(t + 0.12), 0.142 * math.sin(t + 0.12))
        lines_.append([P(*a0), P(*a1)])
    for a in (200, 248, 292, 335, 20, 115, 160):
        t = math.radians(a)
        b0 = (0.15 * math.cos(t - 0.16), 0.15 * math.sin(t - 0.16))
        b1 = (0.15 * math.cos(t + 0.16), 0.15 * math.sin(t + 0.16))
        tip = (0.255 * math.cos(t), 0.255 * math.sin(t))
        lines_ += [[P(*b0), P(*tip), P(*b1)]]
    lines_ += [[P(-0.012, -0.118), P(-0.018, -0.03), P(-0.01, 0.06), P(-0.016, 0.118)],
               [P(0.016, -0.118), P(0.012, -0.03), P(0.02, 0.06), P(0.014, 0.118)]]
    lines_ += [[P(-0.06, -0.05), P(0.06, -0.05), P(0.06, -0.015), P(-0.06, -0.015), P(-0.06, -0.05)]]
    for (u, v, r) in ((-0.07, 0.035, 0.014), (0.07, 0.05, 0.013), (-0.045, 0.085, 0.012), (0.065, -0.085, 0.012), (-0.075, -0.08, 0.011)):
        lines_.append([P(u + r * math.cos(t), v + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 16)])
    lines_ += [[P(-0.07, 0.1), P(0.0, 0.085), P(0.07, 0.1)]]
    return polys_, lines_


def clay_tablet(cv, rng, cx, cy, w, h, ang, col='#c8955a', hl='#fff0d0', scale=1.0, light=0.45):
    """A sun-baked tablet with wedge rows above and the world map below, rotated ang degrees (counter-clockwise)."""
    tm = rot(rrect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, min(w, h) * 0.16), ang, cx, cy)
    S(cv, tm, col, bevel=min(w, h) * 0.12, depth=1.3, gloss=0.18, shadow=0.45, outline=0.6, ow=0.005)
    tex(cv, tm, 60 / max(scale, 0.2), 0.12)
    sc = w / 0.42
    wp = wedges(rng, cx - w * 0.4, cx + w * 0.4, cy - h * 0.405, 3, h * 0.062, s=0.011 * sc)
    mp, ml = tablet_map(rng, cx, cy + h * 0.13, sc * 0.78)
    m = multi(wp + mp, ml + [[(cx - w * 0.42, cy - h * 0.24), (cx + w * 0.42, cy - h * 0.24)]], w=0.0058 * sc, soft=0.5)
    engrave(cv, rot(m, ang, cx, cy) * tm, dark=0.5, hl=hl, a=light, k=0.0025 * sc)
    return tm


@reg
def hz_sb_map_start():
    """The Babylonian map of the world: a small clay tablet held up in a scribe's hand at dusk - a circle crossed by a
    river, a ring of water, pointed regions radiating like a star, rows of wedge marks - before mud-brick walls and the
    Euphrates."""
    cv = Canvas(5201)
    cv.LIGHT = (-0.85, -0.35)
    cv.fill(vgrad('#1e1c44', '#ec8a52', 0.0, 0.6))
    cv.add('#ffb070', rmask(0.15, 0.6, 0.7) ** 2 * 0.7)
    n = noise(cv.rng, 5, 3)
    cv.over('#5a2a4a', np.clip((n - 0.55) * 3, 0, 1) * vmask(0.1, 0.25) * (1 - vmask(0.35, 0.5)) * 0.5)
    G(cv, ell(0.12, 0.59, 0.04, 0.02), '#fff0c8', 0.05, 0.9)
    city = U_(rect(-0.1, 0.55, 1.1, 0.6), poly([(0.58, 0.6), (0.62, 0.5), (0.66, 0.5), (0.68, 0.45), (0.76, 0.45), (0.78, 0.5), (0.82, 0.5), (0.86, 0.6)]),
              *[rect(xx, 0.535, xx + 0.03, 0.6) for xx in np.arange(-0.05, 1.05, 0.11)])
    cv.over('#3a2232', city)
    cv.add('#ff9a60', np.clip(city * (1 - shift(city, 0.004, 0.003)), 0, 1) * 0.5)
    for px_ in (0.05, 0.1, 0.92, 0.96, 0.45):
        palm(cv, px_, 0.6, 0.11, col='#24162a', trunk='#24162a', lean=0.12, flat=True)
    cv.over(vgrad('#c87050', '#3a2a50', 0.6, 0.74), band(0.6, 0.76))
    st = (np.sin(np.clip((YN - 0.6) / 0.16, 0, 1) ** 0.7 * 40 + noise(cv.rng, 30, 2) * 5) > 0.7).astype(np.float32)
    cv.add('#ffc890', ndi.gaussian_filter(st, (0.8, 5.0)) * band(0.6, 0.76) * hmask(0.7, 0.0) * 0.5)
    par = band(0.76, 1.02)
    cv.over(vgrad('#8a5a3a', '#4a2c1c', 0.76, 1.0), par)
    cv.mul(par * U_(*[band(0.79 + 0.035 * k, 0.794 + 0.035 * k) for k in range(7)]), 0.3)
    tex(cv, par, 26, 0.12)
    cv.add('#ffb070', np.clip(par * (1 - shift(par, 0, 0.006)), 0, 1) * 0.6)
    # the scribe's arm in a fringed red sleeve, the hand cupped under the tablet
    skin = '#b47a50'
    slv = sline([(1.0, 1.12), (0.86, 0.97)], 0.17)
    S(cv, slv, '#8a2a22', bevel=0.04, gloss=0.2, shadow=0.35, outline=0.55)
    cv.over('#d8a840', slv * multi(lines_=[[(0.76 + 0.025 * k, 0.9 + 0.022 * k), (0.79 + 0.025 * k, 0.93 + 0.022 * k)] for k in range(8)], w=0.004) * 0.8)
    S(cv, union(sline([(0.88, 1.0), (0.74, 0.87), (0.64, 0.8)], 0.1), ellr(0.6, 0.79, 0.15, 0.055, -6)), skin, bevel=0.035, gloss=0.25, shadow=0.35, outline=0.55)
    ang = 7
    tm = clay_tablet(cv, cv.rng, 0.5, 0.44, 0.42, 0.56, ang)
    cv.add('#ffb878', tm * hmask(0.75, 0.25) * 0.18)
    tips = []
    for t in (0.42, 0.57, 0.72, 0.87):
        ex, ey = 0.326 + 0.417 * t, 0.744 - 0.052 * t
        tips.append(rot(rrect(ex - 0.03, ey - 0.032, ex + 0.03, ey + 0.06, 0.028), ang, ex, ey))
    fm = U_(*tips)
    S(cv, fm, skin, bevel=0.016, gloss=0.3, shadow=0.4, outline=0.55, ow=0.004)
    nails = U_(*[rot(rrect(0.326 + 0.417 * t - 0.014, 0.744 - 0.052 * t - 0.026, 0.326 + 0.417 * t + 0.014, 0.744 - 0.052 * t - 0.004, 0.012), ang,
                     0.326 + 0.417 * t, 0.744 - 0.052 * t) for t in (0.42, 0.57, 0.72, 0.87)])
    P_(cv, nails, '#e0b89c', bv=0.004, gloss=0.4, ol=0.3)
    cv.add('#ffb070', fm * hmask(0.75, 0.4) * 0.15)
    return fin(cv)


@reg
def hz_sb_map_eratosthenes():
    """Measuring the Earth: noon in an Alexandrian courtyard - an old scholar kneels by the tall rod in its marked stone
    bowl and measures its short shadow, a young assistant holds a scroll; far away, between the columns, sunlight falls
    straight down into a deep well."""
    cv = Canvas(5202)
    cv.LIGHT = (-0.12, -1.0)
    cv.fill(vgrad('#1f5cc0', '#cfe6f6', 0.0, 0.5))
    # the far land beyond the parapet: desert, the green Nile, and the well with its shaft of noon light
    cv.over(vgrad('#e8cc8e', '#d8b070', 0.47, 0.56), band(0.47, 0.57))
    nile = U_(sline([(0.44, 0.5), (0.6, 0.49), (0.75, 0.505), (1.1, 0.495)], 0.012), sline([(0.44, 0.515), (1.1, 0.52)], 0.006))
    cv.over('#6a9a4a', blur(nile, 0.004) * 0.8)
    cv.over('#3a7ab8', U_(sline([(0.44, 0.5), (0.6, 0.49), (0.75, 0.505), (1.1, 0.495)], 0.005)) * 0.9)
    wx, wy = 0.745, 0.48
    shaft(cv, [(wx - 0.05, -0.05), (wx + 0.05, -0.05), (wx + 0.016, wy), (wx - 0.016, wy)], '#fff6d0', a=0.55, soft=0.012)
    cv.add('#ffffff', blur(poly([(wx - 0.012, -0.05), (wx + 0.012, -0.05), (wx + 0.006, wy), (wx - 0.006, wy)]), 0.004) * 0.6)
    well = union(rect(wx - 0.03, wy - 0.012, wx + 0.03, wy + 0.025), ellr(wx, wy - 0.012, 0.03, 0.008))
    S(cv, well, '#c8a878', bevel=0.004, gloss=0.2, shadow=0.0, outline=0.45)
    cv.over('#fff8d8', ellr(wx, wy - 0.012, 0.022, 0.0055))
    G(cv, ellr(wx, wy - 0.012, 0.022, 0.006), '#fff2b0', 0.012, 0.9)
    # the parapet and the colonnade in perspective along the left
    S(cv, rect(0.4, 0.545, 1.1, 0.585), '#e8e0cc', bevel=0.006, gloss=0.2, shadow=0.0, outline=0.45)
    cols = [(0.06, 0.66, 0.085), (0.19, 0.6, 0.068), (0.285, 0.56, 0.056), (0.355, 0.535, 0.046), (0.405, 0.52, 0.038)]
    top = lambda x: 0.07 + (x - 0.06) * 0.42
    arch_m = poly([(-0.1, 0.0), (0.45, 0.2), (0.45, 0.235), (-0.1, 0.07)])
    cv.over('#a89a84', poly([(-0.1, 0.07), (0.45, 0.235), (0.45, 0.55), (-0.1, 0.72)]))
    cv.mul(poly([(-0.1, 0.07), (0.45, 0.235), (0.45, 0.55), (-0.1, 0.72)]) * hmask(0.45, -0.1), 0.25)
    for (x, b, w) in cols:
        t = 0.07 + (0.2 - 0.07) * (x - 0.06) / 0.39 + 0.035
        cm = rect(x - w / 2, t, x + w / 2, b)
        S(cv, cm, hgrad('#fffaf0', '#c8bca4', x - w / 2, x + w / 2), bevel=w * 0.3, gloss=0.3, shadow=0.0, outline=0.5, grad=0.0)
        cv.mul(cm * U_(*[rect(x - w / 2 + w * k / 6 - 0.001, t, x - w / 2 + w * k / 6 + 0.001, b) for k in range(1, 6)]), 0.15)
        S(cv, U_(rect(x - w * 0.75, t - 0.016, x + w * 0.75, t + 0.002), ell(x - w * 0.55, t + 0.004, w * 0.2), ell(x + w * 0.55, t + 0.004, w * 0.2)), '#f4eee0', bevel=0.006, gloss=0.3, shadow=0.0, outline=0.5)
        S(cv, rect(x - w * 0.7, b - 0.004, x + w * 0.7, b + 0.014), '#e8e0cc', bevel=0.004, gloss=0.2, shadow=0.0, outline=0.5)
    S(cv, arch_m, '#f2ecdc', bevel=0.01, gloss=0.25, shadow=0.0, outline=0.5)
    cv.over('#c8a040', poly([(-0.1, 0.03), (0.45, 0.212), (0.45, 0.222), (-0.1, 0.05)]) * 0.8)
    # the sunlit pavement
    pav = band(0.585, 1.02)
    cv.over(vgrad('#f4ecd8', '#d8ccb0', 0.585, 1.0), pav)
    grid = multi(lines_=[[(0.62 + (xx - 0.62) * 0.0, 0.585), (0.62 + (xx - 0.62) * 3.0, 1.05)] for xx in np.arange(-0.4, 1.6, 0.11)] +
                 [[(-0.2, yy), (1.2, yy)] for yy in (0.62, 0.67, 0.735, 0.82, 0.93)], w=0.003)
    cv.mul(grid * pav, 0.18)
    # the marked stone bowl on its pedestal, the tall rod and its short noon shadow
    bx, by = 0.565, 0.745
    S(cv, U_(rect(bx - 0.045, by + 0.03, bx + 0.045, by + 0.135), ellr(bx, by + 0.135, 0.06, 0.014)), '#e6dcc4', bevel=0.012, gloss=0.25, shadow=0.35, outline=0.55)
    outer = ellr(bx, by, 0.125, 0.05)
    bowl = union(outer, ell(bx, by + 0.005, 0.125, 0.07) * band(by, 2))
    S(cv, bowl, '#e8dcc0', bevel=0.02, gloss=0.3, shadow=0.35, outline=0.6)
    inner = ellr(bx, by, 0.108, 0.04)
    S(cv, inner, vgrad('#b8a888', '#f8f0dc', by - 0.04, by + 0.04), bevel=0.012, depth=-1.0, gloss=0.2, shadow=0.0, outline=0.45)
    marks = multi(lines_=[arcpts(bx, by, 0.108 * k, 0.04 * k, 200, 340, 16) for k in (0.35, 0.6, 0.85)] +
                  [[(bx, by), (bx + 0.1 * math.cos(math.radians(a)), by + 0.037 * math.sin(math.radians(a)))] for a in range(195, 350, 15)], w=0.0025)
    cv.mul(marks * inner, 0.45)
    cv.mul(blur(line([(bx, by), (bx - 0.008, by - 0.03)], 0.007), 0.002) * inner, 0.6)
    rod = line([(bx, by), (bx, 0.43)], 0.007)
    S(cv, rod, '#8a6a3a', bevel=0.003, gloss=0.4, shadow=0.0, outline=0.5, ow=0.003)
    P_(cv, ell(bx, 0.43, 0.007), '#d8b050', bv=0.003, gloss=0.7)
    # the old scholar kneeling by the bowl, the young assistant with a scroll
    cv.mul(blur(ellr(0.35, 0.89, 0.09, 0.014), 0.006), 0.4)
    sch = person(cv, 0.345, 0.89, 0.46, d=1, pose='kneel', robe='#f2ead8', robe2='#3a6ab0', skin='#c08a62', hat='bald', hair='#e8e4dc',
                 beard='long', beardc='#ece8e0', arms=([(0.1, -0.16), (0.2, -0.24)], [(0.15, -0.02), (0.29, -0.0)]), sh=0.3)
    hx, hy = sch['hands'][1]
    S(cv, lines([((hx - 0.004, hy), (hx + 0.03, hy + 0.035)), ((hx - 0.004, hy), (hx + 0.012, hy + 0.045))], 0.0035), '#b08a40', bevel=0.0, shadow=0.0, outline=0.4, ow=0.002)
    cv.mul(blur(ellr(0.82, 0.915, 0.07, 0.012), 0.006), 0.4)
    asst = person(cv, 0.82, 0.915, 0.42, d=-1, pose='stand', robe='#d8b46a', robe2='#8a5a2a', skin='#c89068', hat='hair', hair='#2a1a10', hem=0.3,
                  legc='#c89068', arms=([(0.1, -0.12), (0.2, -0.1)], [(0.12, -0.13), (0.24, -0.08)]), sh=0.3)
    (ax0, ay0), (ax1, ay1) = asst['hands']
    sc_ = rect(min(ax0, ax1) - 0.008, min(ay0, ay1) - 0.035, max(ax0, ax1) + 0.008, max(ay0, ay1) + 0.035)
    S(cv, sc_, '#f2e6c4', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.5)
    cv.mul(sc_ * U_(*[band(min(ay0, ay1) - 0.02 + 0.012 * k, min(ay0, ay1) - 0.018 + 0.012 * k) for k in range(5)]) * hmask(min(ax0, ax1), min(ax0, ax1) + 0.004), 0.3)
    for xx in (min(ax0, ax1) - 0.008, max(ax0, ax1) + 0.008):
        S(cv, rrect(xx - 0.008, min(ay0, ay1) - 0.045, xx + 0.008, max(ay0, ay1) + 0.045, 0.006), '#e2d2a8', bevel=0.005, gloss=0.3, shadow=0.2, outline=0.5)
    return fin(cv)


def mosaic(cv, m, base='#c8962e', var=0.18, cell=0.014):
    """Gold mosaic: small tesserae of slightly different brightness inside mask m."""
    g = cv.rng.random((int(1 / cell) + 2, int(1 / cell) + 2)).astype(np.float32)
    yi = np.clip((YN / cell).astype(int), 0, g.shape[0] - 1)
    xi = np.clip(((XN - XMIN) / cell).astype(int), 0, g.shape[1] - 1)
    v = g[yi, xi]
    seams = ((np.abs(((YN / cell) % 1.0) - 0.5) > 0.42) | (np.abs((((XN - XMIN) / cell) % 1.0) - 0.5) > 0.42)).astype(np.float32)
    col = C(base)[None, None, :] * (1 + (v[..., None] - 0.5) * 2 * var)
    cv.over(np.clip(col, 0, 1), m)
    cv.mul(ndi.gaussian_filter(seams, 0.6) * m, 0.25)


@reg
def hz_sb_map_idrisi():
    """The Book of Roger: in a Norman-Arab hall of pointed arches and gold mosaic, al-Idrisi in his turban and the
    crowned King Roger examine a great silver disc engraved with the map of the world; a weathered sailor and a
    scholar stand by with charts."""
    cv = Canvas(5203)
    cv.LIGHT = (-0.5, -0.8)
    cv.fill('#3a2810')
    mosaic(cv, band(-0.1, 0.8), '#c8962e')
    cv.add('#ffe8a0', rmask(0.5, 0.45, 0.7) ** 1.5 * band(-0.1, 0.8) * 0.4)
    # arches with deep blue mosaic niches and marble columns
    niches = U_(*[parch(xx, 0.16, 0.24, 0.8) for xx in (0.1, 0.5, 0.9)])
    cv.over('#14304a', niches)
    mosaic(cv, niches, '#1a3a58', var=0.25)
    stars8 = U_(*[star(xx, yy, 0.022, 8, 0.55) for xx in (0.1, 0.5, 0.9) for yy in (0.36, 0.56)])
    cv.over('#d8a840', stars8 * niches * 0.85)
    S(cv, sub(U_(*[parch(xx, 0.145, 0.27, 0.8) for xx in (0.1, 0.5, 0.9)]), niches), '#e8d8b0', bevel=0.008, gloss=0.3, shadow=0.0, outline=0.5)
    for xx in (0.3, 0.7):
        S(cv, rect(xx - 0.022, 0.24, xx + 0.022, 0.82), hgrad('#f4ecdc', '#b8ac94', xx - 0.022, xx + 0.022), bevel=0.01, gloss=0.35, shadow=0.0, outline=0.5, grad=0.0)
        S(cv, rect(xx - 0.034, 0.22, xx + 0.034, 0.245), '#d8a840', bevel=0.006, gloss=0.6, shadow=0.0, outline=0.5)
    fr = band(0.06, 0.11)
    cv.over('#6a1a1a', fr)
    cv.over('#d8a840', fr * multi(polys_=[[(xx, 0.105), (xx + 0.03, 0.065), (xx + 0.06, 0.105)] for xx in np.arange(-0.1, 1.1, 0.06)]) * 0.9)
    cv.over('#1f5a6a', fr * multi(ells_=[(xx + 0.03, 0.093, 0.008, 0.008) for xx in np.arange(-0.1, 1.1, 0.06)]))
    # hanging lamps
    for lx in (0.22, 0.78):
        cv.over('#2a1a0a', line([(lx, 0.0), (lx, 0.2)], 0.003))
        G(cv, ell(lx, 0.22, 0.03), '#ffcf70', 0.05, 0.8)
        S(cv, union(ellr(lx, 0.225, 0.028, 0.014), poly([(lx - 0.016, 0.215), (lx, 0.19), (lx + 0.016, 0.215)])), '#d8a040', bevel=0.006, gloss=0.6, shadow=0.0, outline=0.5)
    # the inlaid marble floor
    fl = band(0.8, 1.02)
    cv.over(vgrad('#e8dcc4', '#b8a888', 0.8, 1.0), fl)
    pat = multi(polys_=[[(xx, 0.86), (xx + 0.05, 0.83), (xx + 0.1, 0.86), (xx + 0.05, 0.89)] for xx in np.arange(-0.1, 1.1, 0.1)])
    cv.over('#8a2a24', pat * 0.8)
    cv.over('#2a6a5a', multi(ells_=[(xx + 0.05, 0.86, 0.012, 0.008) for xx in np.arange(-0.1, 1.1, 0.1)]) * 0.9)
    cv.mul(U_(band(0.815, 0.819), band(0.9, 0.904)), 0.4)
    # the silver disc on its stand
    dx, dy, dr = 0.5, 0.46, 0.255
    S(cv, U_(line([(dx - 0.12, 0.84), (dx - 0.06, dy + 0.1)], 0.02), line([(dx + 0.12, 0.84), (dx + 0.06, dy + 0.1)], 0.02)), '#5a3a1e', bevel=0.006, gloss=0.3, shadow=0.35, outline=0.55)
    disc = ell(dx, dy, dr)
    S(cv, disc, rgrad(dx - 0.08, dy - 0.1, 0.4, '#f8fbff', '#8a94a4'), bevel=0.025, gloss=0.6, shadow=0.45, outline=0.6, grad=0.0)
    face = ell(dx, dy, dr * 0.9)
    cv.over(rgrad(dx - 0.06, dy - 0.08, 0.35, '#eef2f8', '#a8b0bc'), face)
    ocean = sub(face, ell(dx, dy, dr * 0.8))
    cv.mul(ocean * np.clip((noise(cv.rng, 40, 2) - 0.3), 0, 1), 0.18)
    land = spoly([(dx - 0.18, dy - 0.02), (dx - 0.15, dy - 0.12), (dx - 0.06, dy - 0.17), (dx + 0.05, dy - 0.18), (dx + 0.15, dy - 0.11),
                  (dx + 0.19, dy - 0.01), (dx + 0.16, dy + 0.08), (dx + 0.08, dy + 0.12), (dx + 0.0, dy + 0.06), (dx - 0.07, dy + 0.13),
                  (dx - 0.15, dy + 0.1)], 5)
    sea = spoly([(dx - 0.12, dy + 0.0), (dx - 0.02, dy - 0.03), (dx + 0.06, dy - 0.01), (dx + 0.02, dy + 0.025), (dx - 0.08, dy + 0.03)], 4)
    gulf = spoly([(dx + 0.07, dy + 0.0), (dx + 0.11, dy + 0.01), (dx + 0.1, dy + 0.07), (dx + 0.08, dy + 0.06)], 4)
    landm = sub(sub(land, sea), gulf) * face
    cv.over('#8a94a6', landm * 0.6)
    hatch = multi(lines_=[[(dx - 0.25 + 0.012 * k, dy - 0.25), (dx - 0.25 + 0.012 * k + 0.12, dy + 0.25)] for k in range(45)], w=0.0018)
    cv.mul(hatch * landm, 0.3)
    edge = np.clip(landm - np.clip(ndi.grey_erosion(landm, size=(5, 5)), 0, 1), 0, 1)
    engrave(cv, edge, dark=0.3, hl='#ffffff', a=0.6, k=0.002)
    cl = multi(lines_=[[(dx - dr * 0.85, yy), (dx + dr * 0.85, yy)] for yy in np.linspace(dy - 0.16, dy + 0.16, 8)] +
               [[(dx - 0.1, dy - 0.1), (dx - 0.05, dy - 0.06), (dx - 0.04, dy - 0.02)], [(dx + 0.12, dy - 0.07), (dx + 0.08, dy - 0.04)]] +
               [[(dx + dr * 0.8 * math.cos(t), dy + dr * 0.8 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 60)]], w=0.0022)
    engrave(cv, cl * face, dark=0.6, hl='#ffffff', a=0.35, k=0.0018)
    cv.add('#ffe8b0', disc * np.clip(1 - np.abs((XN - dx) + (YN - dy) * 0.8 + 0.05) / 0.05, 0, 1) * 0.35)
    cv.add('#ffd890', disc * hmask(dx + dr, dx - dr) * 0.12)
    # the onlookers at the edges, then al-Idrisi and King Roger
    person(cv, 0.06, 0.86, 0.36, d=1, pose='stand', robe='#6a5038', skin='#9a6a44', hat='skull', hatc='#3a3028', beard='short', beardc='#8a8070',
           arms=([(0.04, -0.17), (0.08, -0.3)], [(0.12, -0.1), (0.18, -0.02)]), sh=0.25, lit=('#ffe0a0', 0.6, -0.6, 0.4, 0.004))
    S(cv, rrect(0.1, 0.62, 0.124, 0.72, 0.01), '#e8dcb8', bevel=0.006, gloss=0.2, shadow=0.25, outline=0.5)
    person(cv, 0.95, 0.86, 0.36, d=-1, pose='stand', robe='#2a2830', skin='#c8987a', hat='cap', hatc='#1a1a1e', beard='short', beardc='#6a6058',
           arms=([(0.04, -0.17), (0.08, -0.3)], [(0.1, -0.12), (0.16, -0.06)]), sh=0.25)
    person(cv, 0.2, 0.955, 0.52, d=1, pose='stand', robe='#1f5a62', robe2='#d8b050', skin='#a8724a', hat='turban', hatc='#f4f0e6', beard='short', beardc='#1a120c',
           arms=([(0.05, -0.16), (0.1, -0.3)], [(0.13, 0.02), (0.27, 0.1)]), sh=0.35, lit=('#fff0c0', 0.8, -0.4, 0.5, 0.005))
    person(cv, 0.8, 0.955, 0.54, d=-1, pose='stand', robe='#8a1c20', robe2='#e0b050', skin='#d8a882', hat='crown', hair='#4a2a14', beard='long', beardc='#4a2a14',
           arms=([(0.05, -0.16), (0.1, -0.3)], [(0.12, -0.04), (0.22, 0.04)]), sh=0.35, lit=('#fff0c0', -0.8, -0.4, 0.5, 0.005))
    return fin(cv)


def mercator_map(cv, x0, y0, x1, y1, ink='#2a1a10', land='#c89a5a'):
    """A world map on Mercator's grid inside the rectangle: straight meridians and parallels spreading toward the poles,
    giant polar lands."""
    w, h = x1 - x0, y1 - y0
    P = lambda u, v: (x0 + u * w, y0 + v * h)
    eq = 0.55
    lands = [
        [(0.04, 0.2), (0.12, 0.14), (0.22, 0.13), (0.3, 0.19), (0.31, 0.26), (0.26, 0.32), (0.25, 0.39), (0.21, 0.44), (0.23, 0.5), (0.2, 0.5),
         (0.16, 0.43), (0.11, 0.36), (0.07, 0.29)],
        [(0.25, 0.02), (0.38, 0.015), (0.42, 0.07), (0.38, 0.14), (0.32, 0.16), (0.27, 0.1)],
        [(0.22, 0.52), (0.29, 0.53), (0.34, 0.58), (0.32, 0.66), (0.28, 0.74), (0.26, 0.8), (0.24, 0.76), (0.23, 0.64), (0.2, 0.57)],
        [(0.46, 0.21), (0.52, 0.19), (0.56, 0.24), (0.54, 0.31), (0.5, 0.34), (0.47, 0.3)],
        [(0.45, 0.38), (0.52, 0.37), (0.58, 0.42), (0.6, 0.47), (0.57, 0.55), (0.55, 0.64), (0.52, 0.7), (0.5, 0.66), (0.48, 0.55), (0.44, 0.47)],
        [(0.56, 0.17), (0.65, 0.12), (0.78, 0.11), (0.9, 0.15), (0.95, 0.23), (0.9, 0.32), (0.84, 0.39), (0.78, 0.43), (0.72, 0.46), (0.66, 0.42),
         (0.62, 0.37), (0.58, 0.31), (0.56, 0.24)],
        [(0.67, 0.42), (0.73, 0.43), (0.7, 0.52)],
        [(0.82, 0.6), (0.9, 0.58), (0.93, 0.64), (0.88, 0.68), (0.83, 0.66)],
        [(0.0, 0.86), (0.12, 0.83), (0.3, 0.85), (0.5, 0.82), (0.7, 0.85), (0.9, 0.83), (1.0, 0.85), (1.0, 1.0), (0.0, 1.0)],
    ]
    paper = rect(x0, y0, x1, y1)
    lm = multi(polys_=[[P(u, v) for (u, v) in cr(L, 4, True)] for L in lands]) * paper
    cv.over(land, lm * 0.75)
    edge = np.clip(lm - np.clip(ndi.grey_erosion(lm, size=(3, 3)), 0, 1), 0, 1)
    cv.over(ink, edge * 0.9)
    par = [eq + s * d for s in (-1, 1) for d in (0.0, 0.09, 0.19, 0.31, 0.46)]
    grid = multi(lines_=[[P(u, 0.0), P(u, 1.0)] for u in np.linspace(0.0, 1.0, 13)[1:-1]] + [[P(0.0, v), P(1.0, v)] for v in par if 0 < v < 1], w=0.0018)
    cv.over(ink, grid * paper * 0.55)
    cv.over('#8a2a1a', line([P(0.0, eq), P(1.0, eq)], 0.0028) * paper * 0.8)
    rose = U_(star(*P(0.38, 0.68), 0.03, 8, 0.25), ring(*P(0.38, 0.68), 0.016, 0.016, 0.002))
    cv.over(ink, rose * 0.7)
    rl = multi(lines_=[[P(0.38, 0.68), P(0.38 + 0.6 * math.cos(math.radians(a)), 0.68 + 0.6 * math.sin(math.radians(a)) * w / h)] for a in range(0, 360, 30)], w=0.0012)
    cv.over(ink, rl * paper * 0.3)
    cart = rrect(*P(0.04, 0.6), *P(0.17, 0.74), 0.006)
    cv.over(ink, np.clip(cart - np.clip(ndi.grey_erosion(cart, size=(3, 3)), 0, 1), 0, 1) * 0.7)
    cv.over('#d8b060', cart * 0.25)
    nb = sub(rect(x0 - 0.008, y0 - 0.008, x1 + 0.008, y1 + 0.008), rect(x0, y0, x1, y1))
    cv.over(ink, nb * 0.85)
    cv.over('#d8b060', sub(rect(x0 - 0.005, y0 - 0.005, x1 + 0.005, y1 + 0.005), rect(x0 - 0.003, y0 - 0.003, x1 + 0.003, y1 + 0.003)) * 0.9)


@reg
def hz_sb_map_mercator():
    """Mercator's map: in a sixteenth-century print shop a bearded cartographer in a black cap looks up at a freshly
    printed world map hung up to dry - its straight grid and swollen polar lands - with a globe and a copper plate on
    the table."""
    cv = Canvas(5204)
    cv.LIGHT = (-0.8, -0.5)
    cv.fill(vgrad('#3a2618', '#24160e', 0.0, 1.0))
    planks = multi(lines_=[[(xx, 0.0), (xx, 0.75)] for xx in np.arange(0.0, 1.05, 0.07)], w=0.004)
    cv.mul(planks * band(0.0, 0.75), 0.35)
    tex(cv, band(0.0, 0.75), 18, 0.1)
    S(cv, U_(band(0.0, 0.045), rect(-0.1, 0.0, 0.03, 0.75)), '#2a1a10', bevel=0.012, gloss=0.2, shadow=0.0, outline=0.5)
    # the leaded window and its slanting light
    win = rect(0.05, 0.1, 0.22, 0.48)
    S(cv, rect(0.035, 0.085, 0.235, 0.495), '#4a3020', bevel=0.008, gloss=0.2, shadow=0.0, outline=0.55)
    cv.over(vgrad('#fff6dc', '#f0d8a0', 0.1, 0.48), win)
    lead = multi(lines_=[[(0.05 + 0.034 * k, 0.1), (0.05 + 0.034 * k, 0.48)] for k in range(1, 5)] + [[(0.05, yy), (0.22, yy)] for yy in np.arange(0.14, 0.48, 0.04)], w=0.003)
    cv.over('#3a3028', lead * win)
    S(cv, rect(0.13, 0.1, 0.14, 0.48), '#4a3020', bevel=0.003, gloss=0.2, shadow=0.0, outline=0.4)
    shaft(cv, [(0.05, 0.1), (0.22, 0.1), (0.95, 0.6), (0.62, 0.98)], '#ffe0a0', a=0.22, soft=0.04)
    motes(cv, blur(poly([(0.05, 0.1), (0.22, 0.1), (0.95, 0.6), (0.62, 0.98)]), 0.02), 30, '#fff0c0', 0.5)
    # the map hung on a line to dry, a second sheet beside it
    S(cv, line([(0.26, 0.105), (0.98, 0.1)], 0.003), '#c8b890', bevel=0.0, shadow=0.0, outline=0.3, ow=0.002)
    side = poly([(0.27, 0.11), (0.33, 0.11), (0.33, 0.45), (0.27, 0.44)])
    S(cv, side, '#d8c8a0', bevel=0.004, gloss=0.1, shadow=0.4, outline=0.5)
    sheet = poly([(0.35, 0.11), (0.94, 0.105), (0.945, 0.52), (0.82, 0.528), (0.6, 0.522), (0.35, 0.53)], 0.8)
    S(cv, sheet, vgrad('#f6ecd0', '#e2d0a8', 0.1, 0.53), bevel=0.006, gloss=0.1, shadow=0.45, outline=0.5, grad=0.0)
    mercator_map(cv, 0.37, 0.13, 0.925, 0.505)
    cv.add('#ffe8b0', sheet * hmask(0.95, 0.35) * 0.15)
    pegs = U_(*[rect(xx - 0.006, 0.09, xx + 0.006, 0.13) for xx in (0.29, 0.31, 0.37, 0.55, 0.74, 0.92)])
    S(cv, pegs, '#8a6a40', bevel=0.003, gloss=0.3, shadow=0.2, outline=0.45)
    # the table: copper plate, burin, globe
    tab = poly([(0.3, 0.72), (1.1, 0.7), (1.1, 1.02), (0.22, 1.02)])
    S(cv, tab, vgrad('#6a4428', '#3a2416', 0.7, 1.0), bevel=0.008, gloss=0.25, shadow=0.4, outline=0.55, grad=0.0)
    cv.mul(tab * multi(lines_=[[(0.25, yy), (1.1, yy - 0.01)] for yy in (0.78, 0.86, 0.94)], w=0.003), 0.3)
    plate = poly([(0.42, 0.79), (0.66, 0.785), (0.69, 0.875), (0.4, 0.885)])
    S(cv, plate, hgrad('#f0a070', '#b0603a', 0.4, 0.69), bevel=0.006, gloss=0.7, shadow=0.4, outline=0.55, grad=0.0)
    eng = multi(lines_=[[(0.45 + 0.018 * k, 0.8), (0.44 + 0.018 * k, 0.87)] for k in range(14)] + [[(0.43, 0.8 + 0.016 * k), (0.67, 0.798 + 0.016 * k)] for k in range(6)], w=0.0016)
    cv.mul(eng * plate, 0.3)
    cv.add('#ffffff', plate * np.clip(1 - np.abs((XN - 0.55) * 0.8 + (YN - 0.83)) / 0.02, 0, 1) * 0.4)
    S(cv, union(line([(0.7, 0.9), (0.78, 0.885)], 0.006), ellr(0.79, 0.884, 0.014, 0.009)), '#8a6a40', bevel=0.003, gloss=0.4, shadow=0.3, outline=0.5)
    gx, gy, gr = 0.83, 0.62, 0.085
    S(cv, U_(rect(gx - 0.01, gy + gr, gx + 0.01, 0.74), ellr(gx, 0.745, 0.05, 0.012)), '#5a3a20', bevel=0.006, gloss=0.3, shadow=0.35, outline=0.55)
    K.planet(cv, gx, gy, gr, 'earth', light=(-0.7, -0.5))
    globe = ell(gx, gy, gr)
    cv.over(full3('#b8a070'), globe * 0.35)
    gl = multi(lines_=[arcpts(gx, gy, gr * abs(math.cos(t)), gr, 270, 450, 20) for t in (0.3, 0.9, 1.4)] + [[(gx - gr * math.sqrt(max(0, 1 - k * k)), gy + gr * k), (gx + gr * math.sqrt(max(0, 1 - k * k)), gy + gr * k)] for k in (-0.6, -0.3, 0.0, 0.3, 0.6)], w=0.0018)
    cv.over('#3a2a1a', gl * globe * 0.5)
    S(cv, ring(gx, gy, gr + 0.008, gr + 0.008, 0.008), '#d8a840', bevel=0.003, gloss=0.6, shadow=0.0, outline=0.45)
    # the cartographer in his black cap and gown, looking up at the map, dividers in hand
    lt = ('#ffe0a0', -1.0, -0.4, 0.55, 0.006)
    car = person(cv, 0.2, 0.99, 0.66, d=1, pose='stand', robe='#1e1a1c', robe2='#6a4a30', skin='#d0a07c', hat='beret', hatc='#141214', beard='long', beardc='#7a6a5a',
                 arms=([(0.06, -0.16), (0.14, -0.27)], [(0.12, 0.06), (0.2, 0.17)]), sh=0.35, lit=lt, head_=(0.03, 0.915))
    hx, hy = car['hands'][1]
    S(cv, lines([((hx, hy), (hx + 0.045, hy - 0.06)), ((hx, hy), (hx + 0.06, hy - 0.035))], 0.004), '#d8a840', bevel=0.0, shadow=0.0, outline=0.45, ow=0.002)
    return fin(cv)


@reg
def hz_sb_map_arc():
    """The Great Arc: on a hilltop in the south, Indian and British surveyors gather round an enormous brass theodolite
    on its stone platform, bearers resting by its carrying poles, the snowy Himalaya far away on the horizon."""
    cv = Canvas(5205)
    cv.LIGHT = (0.7, -0.6)
    cv.fill(vgrad('#2a62c0', '#f2eee4', 0.0, 0.52))
    cv.add('#ffe8c0', rmask(0.95, 0.3, 0.7) ** 2 * 0.5)
    n = noise(cv.rng, 5, 3)
    cv.over('#ffffff', np.clip((n - 0.58) * 3, 0, 1) * vmask(0.05, 0.15) * (1 - vmask(0.28, 0.36)) * 0.6)
    cv.LIGHT = (0.8, -0.5)
    back_pts = [(-0.1, 0.36), (0.04, 0.31), (0.12, 0.34), (0.24, 0.25), (0.33, 0.31), (0.45, 0.27), (0.53, 0.3), (0.64, 0.21), (0.74, 0.29),
                (0.86, 0.24), (0.97, 0.31), (1.1, 0.28)]
    bm_ = below(profile(back_pts), 0.8) * band(0.0, 0.53)
    cv.over(vgrad('#e8eaf4', '#b8c2dc', 0.2, 0.5), bm_)
    cv.add('#ffffff', np.clip(bm_ * (1 - shift(bm_, 0.0, 0.003)), 0, 1) * 0.6)
    ridge_pts = [(-0.08, 0.46), (-0.01, 0.37), (0.05, 0.44), (0.11, 0.35), (0.16, 0.43), (0.26, 0.31), (0.33, 0.42), (0.39, 0.37), (0.44, 0.44),
                 (0.55, 0.3), (0.63, 0.41), (0.69, 0.36), (0.75, 0.44), (0.85, 0.33), (0.93, 0.43), (1.0, 0.38), (1.08, 0.46)]
    rm_ = below(profile(ridge_pts), 0.8) * band(0.0, 0.53)
    cv.over(vgrad('#eef2f8', '#8a9cbc', 0.3, 0.53), rm_)
    lit_f, sh_f = [], []
    for i in range(1, len(ridge_pts) - 1, 2):
        (xl, yl), (xp, yp), (xr, yr) = ridge_pts[i - 1], ridge_pts[i], ridge_pts[i + 1]
        foot = (xp + (xr - xl) * 0.08, 0.53)
        sh_f.append([(xl, yl), (xp, yp), foot, (xl, 0.53)])
        lit_f.append([(xp, yp), (xr, yr), (xr, 0.53), foot])
    cv.over('#fff4e8', multi(polys_=lit_f) * rm_ * 0.9)
    cv.over('#a8b8d4', multi(polys_=sh_f) * rm_ * 0.8)
    cv.add('#ffd8b8', multi(polys_=lit_f) * rm_ * vmask(0.45, 0.28) * 0.25)
    cv.add('#ffffff', np.clip(rm_ * (1 - shift(rm_, 0.0, 0.004)), 0, 1) * 0.7)
    cv.add('#ffd8b0', band(0.28, 0.5) * hmask(0.2, 1.0) * 0.12)
    cv.over('#f0eee6', band(0.44, 0.53) * vmask(0.44, 0.53) * 0.7)
    cv.LIGHT = (0.7, -0.6)
    for (y, c, amp) in ((0.53, '#8aa6a0', 0.02), (0.6, '#6a9a6a', 0.035), (0.68, '#5a8a4a', 0.04)):
        K.hills(cv, y, c, amp=amp, seed_scale=4)
    cv.add('#ffffff', band(0.5, 0.62) * vmask(0.62, 0.5) * 0.15)
    hill = below(profile([(-0.1, 0.8), (0.2, 0.74), (0.5, 0.72), (0.8, 0.74), (1.1, 0.8)]), 1.0)
    cv.over(vgrad('#7a9a40', '#4a6a2a', 0.72, 1.0), hill)
    tex(cv, hill, 40, 0.1)
    rocks = U_(*[ellr(xx, yy, 0.03, 0.014) for (xx, yy) in ((0.08, 0.86), (0.93, 0.84), (0.6, 0.97))])
    S(cv, rocks, '#9a9284', bevel=0.008, gloss=0.2, shadow=0.3, outline=0.5)
    # the stone platform and the great theodolite
    S(cv, rect(0.34, 0.74, 0.66, 0.795), '#b4aa98', bevel=0.008, gloss=0.2, shadow=0.4, outline=0.55)
    S(cv, rect(0.38, 0.695, 0.62, 0.745), '#c4baa8', bevel=0.008, gloss=0.2, shadow=0.3, outline=0.55)
    cv.mul(multi(lines_=[[(0.34, 0.768), (0.66, 0.768)], [(0.4, 0.74), (0.4, 0.795)], [(0.5, 0.74), (0.5, 0.795)], [(0.6, 0.74), (0.6, 0.795)],
                         [(0.45, 0.695), (0.45, 0.745)], [(0.55, 0.695), (0.55, 0.745)]], w=0.003), 0.35)
    brass = '#d8a440'
    S(cv, U_(line([(0.44, 0.7), (0.47, 0.66)], 0.012), line([(0.56, 0.7), (0.53, 0.66)], 0.012), rect(0.488, 0.64, 0.512, 0.7)), '#6a5030', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.55)
    hc = ring(0.5, 0.635, 0.13, 0.034, 0.022)
    S(cv, union(hc, ellr(0.5, 0.645, 0.13, 0.02) * band(0.635, 1)), brass, bevel=0.008, gloss=0.75, shadow=0.35, outline=0.6)
    ticks = multi(lines_=[[(0.5 + 0.12 * math.cos(math.radians(a)), 0.635 + 0.031 * math.sin(math.radians(a))),
                           (0.5 + 0.138 * math.cos(math.radians(a)), 0.635 + 0.036 * math.sin(math.radians(a)))] for a in range(0, 360, 8)], w=0.0018)
    cv.mul(ticks * hc, 0.5)
    stand = U_(poly([(0.43, 0.63), (0.455, 0.63), (0.49, 0.5), (0.47, 0.5)]), poly([(0.545, 0.63), (0.57, 0.63), (0.53, 0.5), (0.51, 0.5)]))
    S(cv, stand, brass, bevel=0.006, gloss=0.7, shadow=0.3, outline=0.55)
    vc = ring(0.5, 0.52, 0.062, 0.062, 0.012)
    S(cv, U_(vc, line([(0.45, 0.52), (0.55, 0.52)], 0.005), line([(0.5, 0.47), (0.5, 0.57)], 0.005)), brass, bevel=0.005, gloss=0.75, shadow=0.3, outline=0.55)
    tel = line([(0.33, 0.515), (0.67, 0.485)], 0.026)
    S(cv, tel, hgrad('#f0c860', '#b07a28', 0.33, 0.67), bevel=0.01, gloss=0.8, shadow=0.35, outline=0.6, grad=0.0)
    S(cv, U_(line([(0.33, 0.515), (0.36, 0.512)], 0.03), line([(0.64, 0.488), (0.67, 0.485)], 0.034)), '#3a2a1a', bevel=0.006, gloss=0.4, shadow=0.0, outline=0.5)
    S(cv, ell(0.5, 0.5, 0.016), brass, bevel=0.006, gloss=0.8, shadow=0.0, outline=0.5)
    cv.add('#fff4c0', tel * np.clip(1 - np.abs(YN - (0.5 - (XN - 0.5) * 0.09)) / 0.006, 0, 1) * 0.6)
    # the surveyors: one at the eyepiece, one writing the reading, one pointing to the far peaks
    sun_l = ('#fff4d0', 0.8, -0.6, 0.45, 0.005)
    person(cv, 0.255, 0.745, 0.34, d=1, pose='bend', robe='#24304a', legc='#e8e2d4', skin='#e0b49a', hat='tophat', hatc='#1a1a1e', hem=0.42,
           arms=([(0.08, -0.06), (0.17, -0.02)], [(0.1, -0.04), (0.2, 0.02)]), sh=0.3, lit=sun_l, neck_=(0.12, 0.74), head_=(0.19, 0.79))
    w2 = person(cv, 0.71, 0.745, 0.33, d=-1, pose='stand', robe='#f2eee4', robe2='#c8a050', skin='#9a6a40', hat='turban', hatc='#f8f6f0', beard='short', beardc='#1a120c',
                arms=([(0.06, -0.12), (0.14, -0.12)], [(0.08, -0.14), (0.16, -0.1)]), sh=0.3, lit=sun_l)
    (b0x, b0y), (b1x, b1y) = w2['hands']
    S(cv, rect(min(b0x, b1x) - 0.016, min(b0y, b1y) - 0.016, max(b0x, b1x) + 0.01, max(b0y, b1y) + 0.008), '#5a3a20', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.55)
    cv.over('#f4ecd4', rect(min(b0x, b1x) - 0.01, min(b0y, b1y) - 0.012, max(b0x, b1x) + 0.004, max(b0y, b1y) + 0.0))
    person(cv, 0.86, 0.8, 0.36, d=1, pose='stand', robe='#e8e2d2', robe2='#2a6a8a', skin='#8a5a34', hat='turban', hatc='#c83a2a', beard='short', beardc='#1a120c',
           arms=([(0.04, -0.17), (0.08, -0.31)], [(0.1, 0.12), (0.16, 0.25)]), sh=0.3, lit=sun_l)
    # the carrying poles and the bearers resting beside them
    S(cv, U_(line([(0.04, 0.9), (0.62, 0.875)], 0.012), line([(0.08, 0.925), (0.66, 0.905)], 0.012)), '#c8a860', bevel=0.004, gloss=0.4, shadow=0.35, outline=0.55)
    cv.mul(U_(*[line([(0.1 + 0.08 * k, 0.88), (0.1 + 0.08 * k, 0.93)], 0.003) for k in range(7)]) * U_(line([(0.04, 0.9), (0.62, 0.875)], 0.012), line([(0.08, 0.925), (0.66, 0.905)], 0.012)), 0.4)
    for (x, b, h, d, tc) in ((0.12, 0.985, 0.25, 1, '#f2eee4'), (0.27, 0.99, 0.24, -1, '#e8d8a0'), (0.4, 0.995, 0.25, 1, '#f2eee4'),
                             (0.74, 0.975, 0.23, -1, '#d8c890'), (0.88, 0.985, 0.24, -1, '#f2eee4')):
        person(cv, x, b, h, d=d, pose='cross', robe='#f0ece0', skin='#8a5632', hat='turban', hatc=tc,
               arms=([(0.08, -0.18), (0.16, -0.22)], [(0.1, -0.2), (0.18, -0.24)]), sh=0.3, lit=sun_l)
    return fin(cv)


@reg
def hz_sb_map_orbit():
    """The whole Earth from orbit: a gold-foiled satellite with its solar wings passes over the curve of the Earth,
    a strip of land below it laid down as a band of false-colour pictures; faint rings of a navigation constellation
    circle the planet."""
    cv = Canvas(5206)
    cv.LIGHT = (-0.7, -0.6)
    cv.fill(vgrad('#010206', '#06102a', 0.0, 0.6))
    starfield(cv, 120, region=lambda x, y: y < 0.6)
    # the navigation constellation: faint orbit rings with their satellites
    ex, ey, er = 0.42, 1.22, 0.8
    for (rx, ry, a, ph) in ((1.02, 0.86, 14, 0.4), (1.12, 0.78, -22, 1.6), (1.08, 0.98, 4, 2.6)):
        orb = ellr(ex, ey, rx, ry, a, n=120)
        rg = np.clip(orb - ndi.grey_erosion(orb, size=(3, 3)), 0, 1)
        cv.add('#7fb8ff', blur(rg, 0.0015) * 0.45)
        for k in range(14):
            t = ph + k * 2 * math.pi / 14
            p = rp((ex + rx * math.cos(t), ey + ry * math.sin(t)), (ex, ey), a)
            if 0.0 < p[0] < 1.0 and 0.0 < p[1] < 0.95:
                G(cv, ell(p[0], p[1], 0.005), '#bfe0ff', 0.008, 0.9)
                cv.add('#ffffff', ell(p[0], p[1], 0.0035, soft=0.8))
    # the Earth
    disc = ell(ex, ey, er, soft=1.0)
    G(cv, disc, '#5fa8ff', 0.03, 0.9)
    ocean = vgrad('#2a6ad0', '#123a8a', ey - er, ey - er + 0.5)
    landn = noise(cv.rng, 5, 4)
    land = np.clip((landn - 0.52) * 7, 0, 1)
    col = ocean * (1 - land[..., None]) + vgrad('#7a9a4a', '#a89060', 0.4, 1.0) * land[..., None]
    cl = np.clip((noise(cv.rng, 9, 3) - 0.56) * 4, 0, 1)
    col = col * (1 - cl[..., None] * 0.85) + 0.95 * cl[..., None] * 0.85
    cv.over(np.clip(col, 0, 1), disc)
    cv.mul(disc * np.clip((XN - 0.55) / 0.6, 0, 1), 0.55)
    cv.add('#bfe0ff', np.clip(disc - ell(ex, ey, er - 0.012, soft=3.0), 0, 1) * 0.8)
    # the false-colour swath laid along the ground track
    sw = poly([(0.16, 1.05), (0.33, 1.05), (0.52, 0.46), (0.45, 0.45)], 0.8) * disc
    fl = np.clip((noise(cv.rng, 7, 3) - 0.4) * 5, 0, 1)
    veg = np.clip((noise(cv.rng, 16, 2) - 0.35) * 2, 0, 1)
    fc = (C('#e83a44')[None, None, :] * veg[..., None] + C('#c8a0a8')[None, None, :] * (1 - veg[..., None])) * fl[..., None] + C('#0c1430') * (1 - fl[..., None])
    fc = fc * (1 - cl[..., None] * 0.5) + C('#e8f8ff') * cl[..., None] * 0.5
    cv.over(np.clip(fc, 0, 1), sw * 0.95)
    tiles = multi(lines_=[[(0.16 + (0.45 - 0.16) * t - 0.004, 1.05 - (1.05 - 0.45) * t), (0.33 + (0.52 - 0.33) * t + 0.004, 1.05 - (1.05 - 0.46) * t)] for t in np.linspace(0.1, 0.9, 6)], w=0.0025)
    cv.add('#ffe8a0', (tiles * disc + np.clip(sw - ndi.grey_erosion(sw, size=(3, 3)), 0, 1)) * 0.75)
    # the scanning fan from the satellite down to the strip
    sx, sy = 0.66, 0.26
    cv.add('#ffe0a0', blur(poly([(sx, sy), (0.535, 0.45), (0.44, 0.44)]), 0.01) * 0.18)
    # the satellite: gold-foil body, two solar wings, antennas
    R = lambda m: rot(m, 18, sx, sy)
    wings = R(U_(rect(sx - 0.29, sy - 0.045, sx - 0.07, sy + 0.045), rect(sx + 0.07, sy - 0.045, sx + 0.29, sy + 0.045)))
    S(cv, R(rect(sx - 0.29, sy - 0.006, sx + 0.29, sy + 0.006)), '#9aa4b0', bevel=0.003, gloss=0.4, shadow=0.0, outline=0.45)
    S(cv, wings, vgrad('#2a4fb0', '#16285a', sy - 0.1, sy + 0.1), bevel=0.006, gloss=0.6, shadow=0.0, outline=0.55, grad=0.0)
    cells = R(multi(lines_=[[(sx + u, sy - 0.045), (sx + u, sy + 0.045)] for u in list(np.arange(-0.27, -0.07, 0.022)) + list(np.arange(0.09, 0.29, 0.022))] +
                    [[(sx - 0.29, sy + v), (sx + 0.29, sy + v)] for v in (-0.015, 0.015)], w=0.0018))
    cv.add('#8ab4ff', cells * wings * 0.35)
    body = R(rrect(sx - 0.065, sy - 0.07, sx + 0.065, sy + 0.07, 0.012))
    foil = np.clip(noise(cv.rng, 70, 2), 0, 1)
    S(cv, body, '#d8a838', bevel=0.012, gloss=0.7, shadow=0.0, outline=0.6)
    cv.img = np.clip(cv.img * (1 + (foil[..., None] - 0.5) * 0.7 * body[..., None]), 0, 1)
    cv.add('#fff0b0', body * np.clip((noise(cv.rng, 50, 1) - 0.6) * 4, 0, 1) * 0.6)
    S(cv, R(U_(line([(sx + 0.03, sy + 0.07), (sx + 0.05, sy + 0.12)], 0.004), line([(sx - 0.03, sy - 0.07), (sx - 0.05, sy - 0.13)], 0.004))), '#c8ccd4', bevel=0.0, shadow=0.0, outline=0.4)
    S(cv, R(ellr(sx - 0.05, sy - 0.135, 0.028, 0.012)), '#eef0f4', bevel=0.006, gloss=0.5, shadow=0.0, outline=0.5)
    S(cv, R(rect(sx - 0.02, sy + 0.068, sx + 0.02, sy + 0.09)), '#3a3e48', bevel=0.004, gloss=0.4, shadow=0.0, outline=0.5)
    cv.add('#ffe8a0', R(ell(sx, sy + 0.088, 0.008)) * 0.9)
    return fin(cv)


@reg
def hz_sb_map_sol():
    """Every world mapped: a great domed map hall of the future, its dome drawn with meridians; a floating atlas of
    light shows the planets and moons mapped in colour - red Mars, cloudy Venus, icy moons, Pluto with its pale heart -
    and on a pedestal under glass lies a tiny clay tablet."""
    cv = Canvas(5207)
    cv.LIGHT = (0.0, -1.0)
    cv.fill(vgrad('#060c22', '#18284e', 0.0, 0.8))
    # the dome drawn as a globe seen from inside: meridians and parallels in gold
    dcx, dcy = 0.5, -0.25
    dome = multi(lines_=[arcpts(dcx, dcy, r_, r_ * 0.9, 0, 180, 60) for r_ in (0.35, 0.5, 0.65, 0.8, 0.95)] +
                 [[(dcx + 0.2 * math.cos(math.radians(a)), dcy + 0.2 * math.sin(math.radians(a))), (dcx + 1.2 * math.cos(math.radians(a)), dcy + 1.2 * math.sin(math.radians(a)))] for a in range(20, 170, 12)],
                 w=0.003)
    cv.add('#c8a050', dome * vmask(0.85, 0.2) * 0.55)
    cv.add('#6a8ad8', rmask(0.5, 0.4, 0.6) * 0.18)
    # the gallery round the hall, lit amber, and the dark polished floor
    wallm = band(0.62, 0.8)
    cv.over(vgrad('#1e2a48', '#2a3456', 0.62, 0.8), wallm)
    arches = U_(*[parch(xx, 0.645, 0.075, 0.79) for xx in np.arange(0.06, 1.0, 0.11)])
    cv.over('#0c1226', arches)
    cv.add('#ffb860', arches * vmask(0.65, 0.79) * 0.45)
    S(cv, band(0.785, 0.805), '#3a4466', bevel=0.004, gloss=0.3, shadow=0.0, outline=0.45)
    fl = band(0.805, 1.02)
    cv.over(vgrad('#1a2240', '#0a0e1e', 0.805, 1.0), fl)
    cv.add('#c8a050', multi(lines_=[[(0.5, 0.805), (0.5 + 1.6 * math.cos(math.radians(a)), 0.805 + 1.6 * math.sin(math.radians(a)))] for a in range(10, 171, 20)], w=0.0025) * fl * 0.25)
    # the floating atlas: an orbit of light round a small sun, worlds mapped with fine grids
    ox, oy = 0.5, 0.4
    orb = ellr(ox, oy, 0.4, 0.12, -6, n=120)
    rg = np.clip(orb - ndi.grey_erosion(orb, size=(3, 3)), 0, 1)
    cv.add('#9fd0ff', blur(rg, 0.002) * 0.8)
    G(cv, ell(ox, oy, 0.02), '#ffd870', 0.05, 1.0)
    cv.over('#fff4c8', ell(ox, oy, 0.018))
    worlds = [(0.13, 0.44, 0.026, 'mercury'), (0.22, 0.34, 0.038, 'venus'), (0.36, 0.29, 0.04, 'earth'), (0.53, 0.282, 0.035, 'mars'),
              (0.72, 0.31, 0.06, 'jupiter'), (0.86, 0.42, 0.04, 'saturn'), (0.73, 0.505, 0.034, 'neptune'), (0.58, 0.525, 0.024, 'europa'),
              (0.33, 0.515, 0.03, 'pluto'), (0.2, 0.5, 0.02, 'ice')]
    for (x, y, r, b) in worlds:
        G(cv, ell(x, y, r), '#9fd0ff', r * 0.8, 0.5)
        K.planet(cv, x, y, r, b, light=(-0.2, -0.5))
        gm = ell(x, y, r)
        grid = multi(lines_=[arcpts(x, y, r * abs(math.cos(t)), r, 270, 450, 14) for t in (0.4, 1.1)] + [[(x - r, y), (x + r, y)]], w=0.0016)
        cv.add('#ffe8a0', grid * gm * 0.35)
        if b == 'pluto':
            heart = union(ell(x + r * 0.08, y + r * 0.05, r * 0.28), ell(x + r * 0.42, y + r * 0.05, r * 0.28),
                          poly([(x - r * 0.18, y + r * 0.12), (x + r * 0.25, y + r * 0.62), (x + r * 0.68, y + r * 0.12)]))
            cv.over('#fff4ea', heart * gm * 0.9)
    # the pedestal with the tiny tablet under its glass bell, in a pool of amber light
    shaft(cv, [(0.44, 0.0), (0.56, 0.0), (0.64, 0.98), (0.36, 0.98)], '#ffc870', a=0.12, soft=0.03)
    cv.add('#ffb860', fl * rmask(0.5, 0.95, 0.25) * 0.35)
    S(cv, U_(rect(0.43, 0.76, 0.57, 0.95), rect(0.4, 0.94, 0.6, 0.98)), hgrad('#c8bca8', '#6a6258', 0.4, 0.6), bevel=0.01, gloss=0.4, shadow=0.4, outline=0.55, grad=0.0)
    S(cv, rect(0.41, 0.745, 0.59, 0.768), '#d8ccb4', bevel=0.006, gloss=0.4, shadow=0.0, outline=0.55)
    tm = clay_tablet(cv, cv.rng, 0.5, 0.705, 0.05, 0.066, 0, scale=0.12, light=0.25)
    cv.add('#ffcf90', tm * 0.2)
    bell = union(ellr(0.5, 0.66, 0.068, 0.09) * band(-1, 0.66), rect(0.432, 0.66, 0.568, 0.745))
    cv.add('#bfe0ff', bell * 0.08)
    rimg = np.clip(bell - ndi.grey_erosion(bell, size=(4, 4)), 0, 1)
    cv.add('#e8f6ff', rimg * 0.6)
    cv.add('#ffffff', blur(sline([(0.455, 0.72), (0.452, 0.66), (0.47, 0.6)], 0.008), 0.003) * 0.6)
    # visitors looking up at the worlds
    for (x, h, d) in ((0.18, 0.24, 1), (0.84, 0.26, -1), (0.27, 0.2, 1)):
        person(cv, x, 0.93, h, d=d, pose='stand', robe='#141a30', skin='#2a2a3a', hat='hair', hair='#0e1020', hem=0.03,
               arms=([(0.02, -0.17), (0.04, -0.33)], [(0.04, -0.17), (0.06, -0.33)]), sh=0.0, ol=0.4, face=False,
               lit=('#9fd0ff', 0.0, -1.0, 0.6, 0.004), head_=(0.03, 0.925))
    return fin(cv)


# ============================================================== HEALING
HERB = '#5f9a44'


def herb_bundle(cv, rng, x, y, s, leaf='#6a8a3a', flower=None, cord='#3a2a18'):
    """A bundle of herbs hung upside down to dry: cut stalk ends above the tie, long leaves drooping loosely below."""
    cv.over(cord, line([(x, y - s * 0.55), (x, y)], max(0.002, s * 0.025)) * 0.9)
    stalks = [[(x + (k - 2) * s * 0.025, y + s * 0.02), (x + (k - 2) * s * 0.035, y - s * 0.16 - 0.02 * s * (k % 2))] for k in range(5)]
    hang, blades, heads = [], [], []
    for k in range(11):
        a = (-24 + 48 * k / 10.0 + (rng.random() - 0.5) * 8)
        L = s * (0.55 + 0.4 * rng.random())
        r = math.radians(a)
        p0 = (x + math.sin(r) * s * 0.05, y + s * 0.06)
        mid = (x + math.sin(r) * L * 0.55, y + s * 0.06 + math.cos(r) * L * 0.5)
        p1 = (x + math.sin(r) * L * 0.75 + (rng.random() - 0.5) * s * 0.06, y + s * 0.06 + math.cos(r) * L)
        hang.append([p0, mid, p1])
        for t in (0.45, 0.7, 0.95):
            bx_ = p0[0] + (p1[0] - p0[0]) * t
            by_ = p0[1] + (p1[1] - p0[1]) * t
            blades.append([(bx_ - s * 0.03, by_ - s * 0.07), (bx_ + s * 0.03, by_ - s * 0.07), (bx_ + s * 0.006, by_ + s * 0.07), (bx_ - s * 0.006, by_ + s * 0.07)])
        heads.append((p1[0], p1[1] + s * 0.02, s * 0.035, s * 0.03))
    S(cv, multi(lines_=stalks, w=max(0.002, s * 0.022)), darken(leaf, 0.25), bevel=0.002, gloss=0.1, shadow=0.0, outline=0.35, ow=0.002)
    lm = union(multi(lines_=hang, w=max(0.002, s * 0.018)), multi(polys_=blades))
    S(cv, lm, leaf, bevel=s * 0.02, gloss=0.15, shadow=0.3, outline=0.4, ow=0.003, sh_off=(0.006, 0.01), sh_blur=0.01)
    if flower:
        S(cv, multi(ells_=heads), flower, bevel=s * 0.015, gloss=0.3, shadow=0.0, outline=0.35, ow=0.0025)
    S(cv, rect(x - s * 0.055, y - s * 0.005, x + s * 0.055, y + s * 0.065), '#8a6a3a', bevel=s * 0.02, gloss=0.2, shadow=0.0, outline=0.4, ow=0.003)


def herb_bed(cv, rng, x0, x1, base, h, leafs=('#4f8a3c', '#6aa84a', '#3a7a3a'), flowers=('#b080e0', '#ffffff', '#f0c040'), n=40, lw=0.016):
    """A planter's worth of lush herbs: overlapping leaves in several greens with small flowers."""
    for c in leafs:
        es = []
        for _ in range(n // len(leafs)):
            x = x0 + (x1 - x0) * rng.random()
            y = base - h * rng.random() ** 0.7
            es.append((x, y, lw * (0.8 + 0.6 * rng.random()), lw * 0.6 * (0.8 + 0.6 * rng.random())))
        S(cv, multi(ells_=es), c, bevel=lw * 0.5, gloss=0.25, shadow=0.25, outline=0.4, ow=0.003, sh_off=(0.004, 0.006), sh_blur=0.008)
    for c in flowers:
        es = [(x0 + (x1 - x0) * rng.random(), base - h * (0.6 + 0.45 * rng.random()), lw * 0.32, lw * 0.32) for _ in range(6)]
        S(cv, multi(ells_=es), c, bevel=lw * 0.15, gloss=0.4, shadow=0.0, outline=0.35, ow=0.0025)


def lying(cv, x0, x1, y, h, head_side=-1, blanket='#7a5a3a', skin='#b07850', hair='#2a1a10', pillow=None, bandage=False, prop=0.0):
    """A patient lying under a blanket from x0 to x1 at height y (top of the bed); the head toward head_side.
    prop raises the head and shoulders (0..1)."""
    hx = x0 if head_side < 0 else x1
    hr = h * 0.42
    if pillow:
        S(cv, ellr(hx - head_side * h * 0.1, y - h * 0.15 - prop * h * 0.3, h * 0.55, h * 0.3), pillow, bevel=h * 0.2, gloss=0.2, shadow=0.25, outline=0.5)
    hy = y - h * 0.5 - prop * h * 0.45
    bl = spoly([(x0 + (0.0 if head_side > 0 else h * 0.7), y - h * 0.15), (x0 + (0.0 if head_side > 0 else h * 0.75), y - h * 0.62 - prop * h * 0.3),
                ((x0 + x1) / 2, y - h * 0.75), (x1 - (h * 0.75 if head_side > 0 else 0.0), y - h * 0.62), (x1 - (h * 0.7 if head_side > 0 else -h * 0.05), y - h * 0.4),
                (x1 + (0.0 if head_side > 0 else h * 0.05), y)], 4)
    hm = ellr(hx - head_side * h * 0.3, hy, hr * 0.9, hr)
    S(cv, hm, skin, bevel=hr * 0.45, gloss=0.2, shadow=0.2, outline=0.5, ow=0.004)
    hairm = ellr(hx - head_side * h * 0.3 + head_side * hr * 0.45, hy - hr * 0.1, hr * 0.62, hr * 0.95)
    S(cv, hairm * hm, hair, bevel=hr * 0.3, gloss=0.3, shadow=0.0, outline=0.4, ow=0.003)
    cv.over('#1a120c', ellr(hx - head_side * h * 0.3 - head_side * hr * 0.35, hy - hr * 0.1, hr * 0.18, hr * 0.06) * 0.8)
    if bandage:
        bm = rot(rect(hx - head_side * h * 0.3 - hr * 0.95, hy - hr * 0.55, hx - head_side * h * 0.3 + hr * 0.95, hy - hr * 0.2), -10 * head_side, hx, hy) * ellr(hx - head_side * h * 0.3, hy, hr * 1.02, hr * 1.06)
        S(cv, bm, '#f8f4ea', bevel=hr * 0.2, gloss=0.3, shadow=0.0, outline=0.4, ow=0.003)
    S(cv, bl, blanket, bevel=h * 0.25, gloss=0.2, shadow=0.35, outline=0.55, ow=0.005)
    return bl, (hx - head_side * h * 0.3, hy, hr)


def jar_m(cx, base, h, w):
    return union(ell(cx, base - h * 0.45, w * 0.5, h * 0.38), rect(cx - w * 0.18, base - h * 0.95, cx + w * 0.18, base - h * 0.7),
                 rrect(cx - w * 0.27, base - h * 1.0, cx + w * 0.27, base - h * 0.9, w * 0.05),
                 poly([(cx - w * 0.32, base - h * 0.25), (cx + w * 0.32, base - h * 0.25), (cx + w * 0.1, base), (cx - w * 0.1, base)]))


@reg
def hz_sb_heal_start():
    """The first healers: inside a Neolithic hut by firelight an old healer grinds herbs in a stone bowl under bundles
    of drying plants; a patient rests on a mat with a clean bandage round the head; a woman ties a piece of birch
    fungus on a leather thong to her belt."""
    cv = Canvas(5301)
    cv.LIGHT = (0.0, -0.6)
    fx, fy = 0.47, 0.86
    cv.fill('#0e0805')
    wallm = band(0.3, 0.84)
    cv.over(vgrad('#24160c', '#3a2414', 0.3, 0.84), wallm)
    stakes = multi(lines_=[[(xx, 0.3), (xx + 0.01, 0.84)] for xx in np.arange(-0.02, 1.05, 0.085)], w=0.012)
    S(cv, stakes * wallm, '#2e1c10', bevel=0.004, gloss=0.1, shadow=0.0, outline=0.3)
    weave = multi(lines_=[[(x0, yy + 0.012 * math.sin(x0 * 40)), (x0 + 0.09, yy - 0.012 * math.sin(x0 * 40))] for yy in np.arange(0.33, 0.84, 0.03) for x0 in np.arange(-0.04, 1.05, 0.085)], w=0.006)
    cv.mul(weave * wallm, 0.3)
    tex(cv, wallm, 24, 0.12)
    roof = band(-0.1, 0.31)
    cv.over(vgrad('#0a0604', '#1e120a', 0.0, 0.31), roof)
    straw = multi(lines_=[[(0.5 + 0.2 * math.cos(math.radians(a)), -0.2 + 0.2 * math.sin(math.radians(a))), (0.5 + 1.4 * math.cos(math.radians(a)), -0.2 + 1.4 * math.sin(math.radians(a)))] for a in np.arange(15, 166, 2.5)], w=0.003)
    cv.add('#5a3e22', straw * roof * 0.25)
    rafters = multi(lines_=[[(0.5 + 0.1 * math.cos(math.radians(a)), -0.2 + 0.1 * math.sin(math.radians(a))), (0.5 + 1.4 * math.cos(math.radians(a)), -0.2 + 1.4 * math.sin(math.radians(a)))] for a in np.arange(25, 160, 19)], w=0.014)
    S(cv, rafters * roof, '#2e1c10', bevel=0.005, gloss=0.2, shadow=0.3, outline=0.5)
    S(cv, band(0.29, 0.32), '#2e1c10', bevel=0.006, gloss=0.2, shadow=0.3, outline=0.5)
    cv.add('#ff8a30', rmask(fx, fy - 0.08, 0.95) ** 1.8 * 0.9)
    for (x, y, s, lf, fl) in ((0.1, 0.13, 0.17, '#6a7a36', '#e8d070'), (0.26, 0.11, 0.15, '#8a8040', None), (0.42, 0.1, 0.14, '#5a7034', '#c8a0e0'),
                              (0.58, 0.1, 0.14, '#7a7a3a', '#ffffff'), (0.74, 0.11, 0.15, '#9a8044', None), (0.9, 0.13, 0.17, '#5f7a34', '#e8d070')):
        herb_bundle(cv, cv.rng, x, y, s, leaf=lf, flower=fl)
    cv.add('#ff9a40', rmask(fx, fy, 0.95) ** 2.0 * band(0.05, 0.4) * 0.35)
    flm = band(0.84, 1.02)
    cv.over(vgrad('#3a2416', '#1e120a', 0.84, 1.0), flm)
    cv.add('#ff8a30', rmask(fx, fy, 0.5) ** 1.4 * flm * 0.6)
    tex(cv, flm, 30, 0.12)
    stones = U_(*[ellr(fx + 0.075 * math.cos(math.radians(a)), fy + 0.022 * math.sin(math.radians(a)), 0.016, 0.011) for a in range(0, 360, 40)])
    S(cv, stones, '#6a5a4c', bevel=0.006, gloss=0.2, shadow=0.2, outline=0.5)
    logs(cv, fx, fy + 0.01, 0.1)
    fire(cv, fx, fy, 0.15)
    # the woman tying a birch fungus to her belt
    rl = ('#ffb060', -1.0, -0.2, 0.65, 0.005)
    wm = person(cv, 0.83, 0.83, 0.44, d=-1, pose='stand', robe='#8a5e38', robe2='#5a3a22', skin='#b07a52', hat='long', hair='#2a1810', hem=0.12, legc='#b07a52',
                arms=([(0.06, -0.14), (0.1, -0.25)], [(0.08, -0.16), (0.07, -0.27)]), sh=0.3, lit=rl)
    hx, hy = wm['hands'][1]
    S(cv, line([(hx, hy), (hx + 0.008, hy + 0.045)], 0.004), '#3a2414', bevel=0.0, shadow=0.0, outline=0.3)
    fung = spoly([(hx - 0.006, hy + 0.05), (hx + 0.014, hy + 0.046), (hx + 0.026, hy + 0.058), (hx + 0.022, hy + 0.078), (hx + 0.006, hy + 0.086),
                  (hx - 0.01, hy + 0.08), (hx - 0.014, hy + 0.064)], 4)
    S(cv, fung, '#d8c08e', bevel=0.008, gloss=0.2, shadow=0.3, outline=0.55)
    cv.mul(fung * np.clip(noise(cv.rng, 160, 1) - 0.45, 0, 1), 0.5)
    S(cv, sline([(hx - 0.01, hy + 0.01), (hx - 0.014, hy + 0.04), (hx + 0.006, hy + 0.052)], 0.0035), '#3a2414', bevel=0.0, shadow=0.0, outline=0.3)
    cv.add('#ffb060', fung * 0.2)
    # the patient resting on a reed mat, a clean bandage round the head
    mat = poly([(0.5, 0.875), (0.97, 0.865), (0.99, 0.925), (0.48, 0.935)])
    S(cv, mat, '#b0904e', bevel=0.004, gloss=0.15, shadow=0.35, outline=0.5)
    cv.mul(mat * multi(lines_=[[(0.48 + 0.03 * k, 0.86), (0.49 + 0.03 * k, 0.94)] for k in range(18)], w=0.003), 0.3)
    cv.add('#ff9a40', mat * hmask(0.9, 0.5) * 0.3)
    bl, (px, py, pr) = lying(cv, 0.55, 0.95, 0.875, 0.11, head_side=-1, blanket='#9a6440', skin='#b87e54', hair='#3a2414', bandage=True, prop=0.25)
    cv.mul(bl * np.clip(noise(cv.rng, 120, 1) - 0.4, 0, 1), 0.3)
    cv.add('#ffa050', U_(bl, ell(px, py, pr)) * hmask(0.85, 0.55) * 0.3)
    # the old healer grinding herbs in a stone bowl
    S(cv, union(ellr(0.33, 0.88, 0.058, 0.032), ell(0.33, 0.885, 0.058, 0.04) * band(0.88, 1)), '#7a6e62', bevel=0.012, gloss=0.25, shadow=0.35, outline=0.55)
    cv.over('#3a3a20', ellr(0.33, 0.878, 0.046, 0.022))
    cv.over(HERB, ellr(0.33, 0.882, 0.036, 0.014) * 0.9)
    ll = ('#ffb060', 1.0, -0.3, 0.7, 0.005)
    hl = person(cv, 0.19, 0.9, 0.46, d=1, pose='kneel', robe='#6a4a30', robe2='#9a7a50', skin='#a8724e', hat='bun', hair='#d8d2c8',
                arms=([(0.1, -0.14), (0.24, -0.2)], [(0.12, -0.13), (0.25, -0.18)]), sh=0.35, lit=ll)
    cv.add('#ff8a30', rmask(0.24, 0.62, 0.32) * wallm * 0.25)
    cast_shadow(cv, hl['mask'], fx, fy - 0.02, 1.35, sub(wallm, hl['mask']) * (1 - band(0.84, 1.1)), a=0.65, soft=0.012)
    hx, hy = hl['hands'][1]
    S(cv, line([(hx + 0.005, hy - 0.03), (0.335, 0.875)], 0.011), '#8a8070', bevel=0.004, gloss=0.3, shadow=0.0, outline=0.5)
    for k in range(3):
        cv.add('#ffe0b0', blur(sline([(0.33 + 0.02 * k, 0.86), (0.34 + 0.02 * k, 0.8), (0.33 + 0.02 * k, 0.74)], 0.008), 0.006) * 0.12)
    cv.mul(np.clip((1 - rmask(fx, fy - 0.15, 0.95)) * 1.2, 0, 1) * 0.38, 1.0)
    return fin(cv)


def papyrus_col(cv, x, top, base, w, col='#e2c08a', band_c=('#2a5aa0', '#b03a2a', '#3a8a5a')):
    shaft_m = poly([(x - w * 0.42, base), (x - w * 0.5, top + w * 0.9), (x + w * 0.5, top + w * 0.9), (x + w * 0.42, base)])
    S(cv, shaft_m, hgrad(lighten(col, 0.15), darken(col, 0.3), x - w / 2, x + w / 2), bevel=w * 0.25, gloss=0.25, shadow=0.0, outline=0.5, grad=0.0)
    cv.mul(shaft_m * multi(lines_=[[(x + o * w, top + w), (x + o * w * 0.85, base)] for o in (-0.25, 0.0, 0.25)], w=0.003), 0.25)
    for k, c in enumerate(band_c):
        cv.over(c, shaft_m * band(top + w * 0.9 + k * 0.012, top + w * 0.9 + k * 0.012 + 0.008) * 0.85)
    cap = spoly([(x - w * 0.45, top + w * 0.95), (x - w * 0.95, top + w * 0.1), (x - w * 0.6, top), (x + w * 0.6, top), (x + w * 0.95, top + w * 0.1), (x + w * 0.45, top + w * 0.95)], 4)
    S(cv, cap, col, bevel=w * 0.2, gloss=0.25, shadow=0.0, outline=0.5)
    cv.over('#3a8a5a', cap * multi(polys_=[[(x + o * w, top + w * 0.9), (x + o * w * 1.7 - 0.01, top + w * 0.15), (x + o * w * 1.7 + 0.01, top + w * 0.15)] for o in (-0.4, -0.15, 0.1, 0.35)]) * 0.6)
    S(cv, rect(x - w * 0.7, top - 0.02, x + w * 0.7, top + 0.004), col, bevel=0.006, gloss=0.2, shadow=0.0, outline=0.5)


@reg
def hz_sb_heal_papyri():
    """The House of Life: in a temple scriptorium scribes in white linen copy a long medical papyrus with columns of
    signs and red headings, while a physician-priest examines a worker's bandaged arm; jars of remedies on the shelves."""
    cv = Canvas(5302)
    cv.LIGHT = (-0.7, -0.6)
    cv.fill(vgrad('#d8b070', '#b08048', 0.0, 0.8))
    tex(cv, band(0.0, 0.8), 18, 0.1)
    fr = band(0.04, 0.1)
    cv.over('#efe0b8', fr)
    for k, xx in enumerate(np.arange(-0.02, 1.05, 0.045)):
        c = ('#2a5aa0', '#b03a2a', '#3a8a5a')[k % 3]
        cv.over(c, rrect(xx, 0.05, xx + 0.03, 0.095, 0.012) * 0.9)
    cv.over('#2a5aa0', band(0.11, 0.118) * 0.85)
    cv.over('#b03a2a', band(0.124, 0.13) * 0.85)
    # the clerestory slot and its slanting light
    win = rect(0.28, 0.15, 0.44, 0.2)
    cv.over('#fff4d8', win)
    beam = [(0.28, 0.2), (0.44, 0.2), (0.78, 0.95), (0.5, 0.95)]
    shaft(cv, beam, '#fff0c8', a=0.25, soft=0.03)
    # shelves of remedy jars
    for (y, xs) in ((0.36, (0.6, 0.66, 0.72, 0.79, 0.85)), (0.52, (0.61, 0.68, 0.75, 0.82))):
        S(cv, rect(0.56, y, 0.89, y + 0.016), '#7a5030', bevel=0.004, gloss=0.2, shadow=0.35, outline=0.5)
        for k, xx in enumerate(xs):
            hh = 0.07 + 0.03 * ((k * 7) % 3) / 2.0
            ww = 0.045 + 0.012 * (k % 2)
            c = ('#a8603a', '#2a6ab0', '#c89a5a', '#8a4a2a', '#3a8a8a')[(k + int(y * 10)) % 5]
            S(cv, jar_m(xx, y, hh, ww), c, bevel=0.012, gloss=0.45, shadow=0.3, outline=0.5)
            if k % 2 == 0:
                herb_bed(cv, cv.rng, xx - 0.015, xx + 0.015, y - hh * 0.95, 0.025, leafs=(HERB, '#4a8a3a'), flowers=(), n=8, lw=0.008)
    for xx in (0.1, 0.92):
        papyrus_col(cv, xx, 0.16, 0.82, 0.1)
    # floor
    flm = band(0.8, 1.02)
    cv.over(vgrad('#e2c48e', '#b8945e', 0.8, 1.0), flm)
    tex(cv, flm, 30, 0.08)
    cv.add('#fff0c8', blur(poly([(0.5, 0.82), (0.74, 0.82), (0.82, 1.0), (0.54, 1.0)]), 0.03) * 0.25)
    # the long papyrus unrolled on the floor before the scribes
    pap = poly([(0.06, 0.905), (0.6, 0.895), (0.61, 0.945), (0.05, 0.96)], 0.8)
    S(cv, pap, '#f0e2bc', bevel=0.004, gloss=0.15, shadow=0.35, outline=0.5)
    signs, rubric = [], []
    for c in range(14):
        x = 0.08 + c * 0.037
        for r in range(4):
            y = 0.912 + r * 0.01 - c * 0.0007
            k = (c * 3 + r * 5) % 4
            if r == 0 and c % 3 == 0:
                rubric.append([(x, y - 0.002), (x + 0.02, y - 0.002), (x + 0.02, y + 0.004), (x, y + 0.004)])
            elif k == 0:
                signs.append([(x, y - 0.003), (x + 0.004, y - 0.003), (x + 0.004, y + 0.004), (x, y + 0.004)])
                signs.append([(x + 0.009, y - 0.002), (x + 0.02, y - 0.002), (x + 0.02, y + 0.002), (x + 0.009, y + 0.002)])
            elif k == 1:
                signs.append([(x + 0.002, y + 0.004), (x + 0.008, y - 0.004), (x + 0.014, y + 0.004)])
            else:
                signs.append([(x, y), (x + 0.006, y - 0.003), (x + 0.017, y - 0.002), (x + 0.019, y + 0.003), (x + 0.004, y + 0.004)])
    cv.over('#1a120c', multi(polys_=signs, soft=0.4) * pap * 0.8)
    cv.over('#c02a1a', multi(polys_=rubric, soft=0.4) * pap * 0.9)
    S(cv, union(ellr(0.61, 0.92, 0.012, 0.028), rect(0.6, 0.892, 0.62, 0.948)), '#e2d0a4', bevel=0.006, gloss=0.25, shadow=0.3, outline=0.5)
    # the two scribes copying, palettes and papyri on their laps
    lt = ('#fff0c8', -0.8, -0.6, 0.45, 0.005)
    for (x, b, h) in ((0.16, 0.875, 0.42), (0.38, 0.865, 0.4)):
        sc = person(cv, x, b, h, d=1, pose='cross', robe='#f4f0e6', skin='#a8683e', hat='wig', hatc='#141012',
                    arms=([(0.1, -0.2), (0.2, -0.26)], [(0.12, -0.22), (0.22, -0.24)]), sh=0.3, lit=lt)
        (ax, ay), (bx, by) = sc['hands']
        sheet = poly([(ax - 0.03, by + 0.01), (bx + 0.03, by + 0.004), (bx + 0.032, by + 0.03), (ax - 0.028, by + 0.034)], 0.6)
        S(cv, sheet, '#f0e2bc', bevel=0.003, gloss=0.15, shadow=0.3, outline=0.5)
        cv.over('#1a120c', sheet * multi(lines_=[[(ax - 0.022 + 0.012 * k, by + 0.014), (ax - 0.022 + 0.012 * k, by + 0.028)] for k in range(5)], w=0.002) * 0.6)
        cv.over('#3a2a1a', line([(bx, by), (bx + 0.012, by - 0.03)], 0.0025))
    # the physician-priest examining a worker's bandaged arm
    rl = ('#fff0c8', -0.8, -0.5, 0.45, 0.005)
    wk = person(cv, 0.64, 0.92, 0.38, d=1, pose='sit', robe='#a86a42', robe2='#f4f0e6', skin='#a86a42', hat='hair', hair='#141012',
                arms=([(0.08, -0.17), (0.12, -0.3)], [(0.15, -0.06), (0.31, -0.03)]), sh=0.3, legc='#a86a42', sleeve=0.0, lit=rl)
    S(cv, rect(0.6, 0.83, 0.7, 0.85), '#7a5030', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.5)
    sx_, sy_ = wk['sho'][1]
    hx, hy = wk['hands'][1]
    ex_, ey_ = sx_ + (0.15 * 0.38), sy_ + 0.06 * 0.38
    bandg = sline([(ex_ + (hx - ex_) * 0.15, ey_ + (hy - ey_) * 0.15), (ex_ + (hx - ex_) * 0.85, ey_ + (hy - ey_) * 0.85)], 0.034)
    S(cv, bandg, '#f8f4ea', bevel=0.008, gloss=0.25, shadow=0.0, outline=0.5)
    cv.mul(bandg * multi(lines_=[[(ex_ + (hx - ex_) * t - 0.004, ey_ - 0.02), (ex_ + (hx - ex_) * t + 0.004, ey_ + 0.03)] for t in (0.3, 0.45, 0.6, 0.75)], w=0.0025), 0.25)
    pr = person(cv, 0.86, 0.94, 0.52, d=-1, pose='bend', robe='#f6f2e8', robe2='#d8b040', skin='#9a6040', hat='bald', hair='#9a6040',
                arms=([(0.08, -0.12), (0.17, -0.12)], [(0.1, -0.14), (0.2, -0.17)]), sh=0.35, lit=rl)
    nk = pr['neck']
    S(cv, sub(ellr(nk[0] - 0.012, nk[1] + 0.012, 0.042, 0.034), ellr(nk[0] - 0.012, nk[1] - 0.004, 0.03, 0.022)) * band(nk[1], 2), '#d8a838', bevel=0.005, gloss=0.6, shadow=0.0, outline=0.45)
    S(cv, union(ellr(0.95, 0.94, 0.03, 0.012), ell(0.95, 0.945, 0.03, 0.018) * band(0.94, 1)), '#8a5a3a', bevel=0.006, gloss=0.3, shadow=0.3, outline=0.5)
    herb_bed(cv, cv.rng, 0.93, 0.97, 0.935, 0.03, leafs=(HERB, '#7ab050'), flowers=('#ffffff',), n=12, lw=0.01)
    return fin(cv)


def doric(cv, x, top, base, w, col='#f6f2ea', shade=0.35, flip=1):
    """Fluted Doric column with echinus and abacus; light from the side flip (1 = right)."""
    sm = poly([(x - w * 0.5, base), (x - w * 0.42, top + w * 0.5), (x + w * 0.42, top + w * 0.5), (x + w * 0.5, base)])
    g = hgrad(darken(col, shade), lighten(col, 0.05), x - w / 2, x + w / 2) if flip > 0 else hgrad(lighten(col, 0.05), darken(col, shade), x - w / 2, x + w / 2)
    S(cv, sm, g, bevel=w * 0.2, gloss=0.25, shadow=0.0, outline=0.5, grad=0.0)
    cv.mul(sm * multi(lines_=[[(x + o * w * 0.46, top + w * 0.5), (x + o * w * 0.5, base)] for o in np.linspace(-0.8, 0.8, 7)], w=0.0025), 0.18)
    ech = union(ellr(x, top + w * 0.42, w * 0.6, w * 0.16) * band(-1, top + w * 0.45), rect(x - w * 0.45, top + w * 0.3, x + w * 0.45, top + w * 0.5))
    S(cv, ech, g, bevel=w * 0.12, gloss=0.25, shadow=0.0, outline=0.5, grad=0.0)
    S(cv, rect(x - w * 0.68, top, x + w * 0.68, top + w * 0.3), g, bevel=w * 0.08, gloss=0.25, shadow=0.0, outline=0.5, grad=0.0)


@reg
def hz_sb_heal_kos():
    """The physician of Kos: in a sunny island colonnade a grey-bearded physician sits by a patient's couch, writing on a
    wax tablet as he watches; between the columns lie the blue Aegean and a small white coastal town."""
    cv = Canvas(5303)
    cv.LIGHT = (0.6, -0.75)
    hzn = 0.47
    cv.fill(vgrad('#2a78d4', '#d8f0fc', 0.0, hzn))
    n = noise(cv.rng, 4, 3)
    cv.over('#ffffff', np.clip((n - 0.6) * 3, 0, 1) * vmask(0.1, 0.2) * (1 - vmask(0.3, hzn)) * 0.6)
    isl = below(profile([(0.0, hzn), (0.08, hzn - 0.025), (0.18, hzn - 0.035), (0.3, hzn - 0.01), (0.36, hzn)]), 1.0)
    cv.over('#8aa6c8', isl)
    cv.over(vgrad('#3a8ad8', '#14509c', hzn, 0.75), band(hzn, 1.02))
    st = (np.sin(np.clip((YN - hzn) / 0.3, 0, 1) ** 0.7 * 44 + noise(cv.rng, 30, 2) * 5) > 0.74).astype(np.float32)
    cv.add('#ffffff', ndi.gaussian_filter(st, (0.8, 5.0)) * band(hzn, 0.74) * 0.3)
    # the little white town on its hill
    hill = below(profile([(0.5, 0.5), (0.6, 0.44), (0.72, 0.38), (0.82, 0.37), (0.9, 0.4), (1.0, 0.44), (1.1, 0.5)]), 1.0) * band(0.0, 0.52)
    cv.over(vgrad('#9a9a5a', '#6a7a40', 0.37, 0.52), hill)
    houses = [(0.62, 0.465, 0.035, 0.03), (0.66, 0.445, 0.04, 0.035), (0.71, 0.425, 0.035, 0.03), (0.75, 0.405, 0.04, 0.035), (0.8, 0.395, 0.035, 0.03),
              (0.85, 0.41, 0.04, 0.035), (0.69, 0.47, 0.04, 0.03), (0.74, 0.455, 0.035, 0.035), (0.79, 0.44, 0.04, 0.03), (0.84, 0.455, 0.035, 0.03),
              (0.89, 0.44, 0.04, 0.035), (0.92, 0.47, 0.035, 0.03), (0.78, 0.48, 0.04, 0.025), (0.64, 0.49, 0.035, 0.02)]
    for (x, y, w, h) in houses:
        hm = rect(x - w / 2, y - h, x + w / 2, y)
        cv.over('#fbfaf4', hm)
        cv.over('#b8c4d4', hm * hmask(x - w / 2 + w * 0.35, x - w / 2) * 0.8)
        cv.over('#3a4a6a', rect(x - w * 0.1, y - h * 0.6, x + w * 0.1, y - h * 0.2) * 0.6)
    S(cv, U_(rect(0.805, 0.335, 0.855, 0.37), poly([(0.8, 0.337), (0.83, 0.322), (0.86, 0.337)])), '#fbfaf4', bevel=0.003, gloss=0.2, shadow=0.0, outline=0.3)
    # the colonnade: architrave and three columns, floor with their shadows
    S(cv, band(0.0, 0.085), hgrad('#d8d2c4', '#f8f6f0', 0.0, 1.0), bevel=0.012, gloss=0.25, shadow=0.0, outline=0.55)
    cv.mul(band(0.06, 0.066), 0.3)
    trig = multi(polys_=[[(xx, 0.012), (xx + 0.012, 0.012), (xx + 0.012, 0.052), (xx, 0.052)] for xx in np.arange(0.02, 1.0, 0.06)], soft=0.4)
    cv.mul(trig, 0.18)
    flm = band(0.74, 1.02)
    cv.over(vgrad('#f4efe4', '#d8d0c0', 0.74, 1.0), flm)
    cv.mul(multi(lines_=[[(xx, 0.74), (xx - 0.28, 1.05)] for xx in np.arange(-0.1, 1.4, 0.13)] + [[(-0.1, yy), (1.1, yy)] for yy in (0.79, 0.86, 0.95)], w=0.0025) * flm, 0.18)
    for xx in (0.08, 0.53, 0.97):
        cv.mul(blur(poly([(xx - 0.045, 0.745), (xx + 0.045, 0.745), (xx - 0.14, 1.05), (xx - 0.3, 1.05)]), 0.008) * flm, 0.45)
    S(cv, band(0.725, 0.748), '#e8e2d4', bevel=0.006, gloss=0.25, shadow=0.0, outline=0.5)
    for xx in (0.08, 0.53, 0.97):
        doric(cv, xx, 0.085, 0.73, 0.09)
    # a terracotta pot of herbs by the right-hand column
    S(cv, union(poly([(0.84, 0.86), (0.92, 0.86), (0.905, 0.95), (0.855, 0.95)]), ellr(0.88, 0.86, 0.044, 0.012)), '#b8603a', bevel=0.012, gloss=0.3, shadow=0.35, outline=0.55)
    cv.over('#e8c070', band(0.875, 0.882) * poly([(0.84, 0.86), (0.92, 0.86), (0.905, 0.95), (0.855, 0.95)]) * 0.7)
    herb_bed(cv, cv.rng, 0.83, 0.93, 0.86, 0.1, leafs=('#4f8a3c', '#6aa84a', '#3f7a34'), flowers=('#b080e0', '#ffffff'), n=30, lw=0.014)
    # the patient on the couch
    S(cv, U_(rect(0.1, 0.8, 0.47, 0.83), rect(0.11, 0.83, 0.13, 0.9), rect(0.44, 0.83, 0.46, 0.9)), '#7a4a2a', bevel=0.006, gloss=0.3, shadow=0.35, outline=0.55)
    S(cv, rrect(0.09, 0.775, 0.48, 0.805, 0.012), '#f2ead8', bevel=0.008, gloss=0.2, shadow=0.2, outline=0.5)
    bl, _ = lying(cv, 0.12, 0.47, 0.785, 0.13, head_side=-1, blanket='#b0503a', skin='#d0a07a', hair='#6a4a30', pillow='#f4ecdc', prop=0.7)
    cv.over('#e8c070', bl * band(0.735, 0.745) * 0.7)
    # the physician on his stool, wax tablet and stylus in hand
    S(cv, U_(rect(0.6, 0.845, 0.74, 0.86), line([(0.61, 0.86), (0.64, 0.93)], 0.008), line([(0.73, 0.86), (0.7, 0.93)], 0.008)), '#6a4428', bevel=0.004, gloss=0.3, shadow=0.35, outline=0.5)
    ph = person(cv, 0.67, 0.93, 0.5, d=-1, pose='sit', robe='#f6f2ea', robe2='#2a5aa0', skin='#c89068', hat='hair', hair='#c8c4bc', beard='long', beardc='#d8d4cc',
                arms=([(0.12, -0.14), (0.22, -0.12)], [(0.12, -0.12), (0.2, -0.06)]), legc='#f6f2ea', sh=0.35, lit=('#fffbe8', 0.8, -0.5, 0.45, 0.005))
    (ax, ay), (bx, by) = ph['hands']
    tab = rot(rect(ax - 0.035, ay - 0.04, ax + 0.012, ay + 0.005), -15, ax, ay)
    S(cv, tab, '#6a4428', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.55)
    cv.over('#3a2a1c', rot(rect(ax - 0.03, ay - 0.035, ax + 0.007, ay), -15, ax, ay))
    cv.over('#c8a878', rot(multi(lines_=[[(ax - 0.026, ay - 0.026 + 0.008 * k), (ax + 0.002, ay - 0.026 + 0.008 * k)] for k in range(4)], w=0.0015), -15, ax, ay) * 0.7)
    cv.over('#c8b080', line([(bx, by), (bx - 0.01, by - 0.035)], 0.003))
    return fin(cv)


def tiles_star(cv, m, base='#1f9a9a', line_c='#f2f0e4', cell=0.05, x0=0.0, y0=0.0):
    """Turquoise tilework with eight-pointed stars inside mask m."""
    cv.over(base, m)
    ys, xs = np.where(m > 0.05)
    if not len(ys):
        return
    ya, yb = ys.min() / float(U), ys.max() / float(U)
    xa, xb = (xs.min() - X0) / float(U), (xs.max() - X0) / float(U)
    pts = [(x0 + cell * (i + 0.5), y0 + cell * (j + 0.5)) for i in range(int((xb - x0) / cell) + 2) for j in range(int((yb - y0) / cell) + 2)
           if xa - cell < x0 + cell * (i + 0.5) < xb + cell and ya - cell < y0 + cell * (j + 0.5) < yb + cell]
    sm = multi(polys_=[[(px + cell * 0.42 * (1 if k % 2 == 0 else 0.6) * math.cos(-math.pi / 2 + math.pi * k / 8),
                         py + cell * 0.42 * (1 if k % 2 == 0 else 0.6) * math.sin(-math.pi / 2 + math.pi * k / 8)) for k in range(16)] for (px, py) in pts])
    cv.over(line_c, np.clip(sm - ndi.grey_erosion(sm, size=(3, 3)), 0, 1) * m * 0.8)
    cv.over('#14506a', sm * m * 0.35)


@reg
def hz_sb_heal_canon():
    """The Canon of Medicine: in the courtyard of a bimaristan, with its fountain, pointed arches and turquoise tiles, a
    Persian physician in a turban teaches students at a patient's bedside, an open illuminated book on its stand."""
    cv = Canvas(5304)
    cv.LIGHT = (-0.5, -0.8)
    cv.fill(vgrad('#8ab8e0', '#e8f2f8', 0.0, 0.12))
    stone = '#dcbc8c'
    bld = band(0.07, 0.64)
    cv.over(vgrad(lighten(stone, 0.05), darken(stone, 0.12), 0.07, 0.64), bld)
    tex(cv, bld, 22, 0.08)
    S(cv, band(0.06, 0.085), '#c8a676', bevel=0.006, gloss=0.2, shadow=0.0, outline=0.5)
    tiles_star(cv, band(0.09, 0.13), cell=0.04, y0=0.09)
    # the great iwan with its tiled frame, the side arcades
    frame = rect(0.29, 0.135, 0.71, 0.64)
    tiles_star(cv, frame, cell=0.045, x0=0.29, y0=0.135)
    iw = parch(0.5, 0.17, 0.32, 0.64)
    cv.over(vgrad('#6a5a48', '#b8a07a', 0.17, 0.64), iw)
    muq = U_(*[parch(0.5 + o, 0.2 + abs(o) * 0.5, 0.05, 0.27 + abs(o) * 0.5) for o in (-0.1, -0.05, 0.0, 0.05, 0.1)])
    cv.mul(muq * iw, 0.3)
    cv.add('#fff0d0', iw * vmask(0.3, 0.64) * 0.25)
    S(cv, sub(parch(0.5, 0.155, 0.35, 0.64), iw), '#e8d0a0', bevel=0.008, gloss=0.3, shadow=0.0, outline=0.5)
    for side in (-1, 1):
        for (yt, yb, w, xs) in ((0.16, 0.36, 0.08, (0.07, 0.18)), (0.4, 0.64, 0.1, (0.08, 0.2))):
            for x in xs:
                xx = 0.5 + side * (0.5 - x)
                am = parch(xx, yt, w, yb)
                cv.over(vgrad('#4a3a2c', '#8a7258', yt, yb), am)
                S(cv, sub(parch(xx, yt - 0.01, w + 0.02, yb), am), '#e8d0a0', bevel=0.005, gloss=0.25, shadow=0.0, outline=0.45)
        tiles_star(cv, rect(0.5 + side * 0.5 - (0.27 if side > 0 else 0.0), 0.37, 0.5 + side * 0.5 + (0.0 if side > 0 else 0.27), 0.395), cell=0.03, y0=0.37)
    # the courtyard: paving, the fountain, herb beds
    flm = band(0.64, 1.02)
    cv.over(vgrad('#d8bc8c', '#a88a5a', 0.64, 1.0), flm)
    cv.mul(multi(lines_=[[(0.5, 0.64), (0.5 + (xx - 0.5) * 6, 1.1)] for xx in np.arange(0.3, 0.71, 0.04)] + [[(-0.1, yy), (1.1, yy)] for yy in (0.68, 0.74, 0.82, 0.93)], w=0.0025) * flm, 0.2)
    fx, fy = 0.66, 0.69
    S(cv, union(ellr(fx, fy, 0.13, 0.034), rect(fx - 0.13, fy, fx + 0.13, fy + 0.03), ellr(fx, fy + 0.03, 0.13, 0.034)), '#e8d6b0', bevel=0.008, gloss=0.3, shadow=0.35, outline=0.55)
    cv.over(vgrad('#5fd0d0', '#1f8a9a', fy - 0.03, fy + 0.03), ellr(fx, fy, 0.115, 0.026))
    cv.add('#ffffff', ellr(fx, fy, 0.115, 0.026) * np.clip(noise(cv.rng, 60, 1) - 0.62, 0, 1) * 2.0)
    jet = U_(sline([(fx, fy - 0.005), (fx, 0.54), (fx - 0.045, 0.575), (fx - 0.08, fy - 0.01)], 0.009), sline([(fx, 0.54), (fx + 0.045, 0.575), (fx + 0.08, fy - 0.01)], 0.009))
    cv.add('#e8fbff', blur(jet, 0.004) * 0.85)
    G(cv, jet, '#bff0ff', 0.01, 0.4)
    for xx in (0.22, 0.9):
        S(cv, rect(xx - 0.06, 0.66, xx + 0.06, 0.7), '#c8a676', bevel=0.006, gloss=0.2, shadow=0.3, outline=0.5)
        herb_bed(cv, cv.rng, xx - 0.06, xx + 0.06, 0.665, 0.07, leafs=('#3f7a3a', '#5f9a44', '#2f6a3a'), flowers=('#e05a7a', '#ffffff'), n=36, lw=0.013)
    # the patient on a low bed
    S(cv, U_(rect(0.04, 0.83, 0.42, 0.86), rect(0.05, 0.86, 0.07, 0.92), rect(0.39, 0.86, 0.41, 0.92)), '#6a4428', bevel=0.006, gloss=0.3, shadow=0.35, outline=0.55)
    S(cv, rrect(0.03, 0.805, 0.43, 0.835, 0.012), '#f4ecdc', bevel=0.008, gloss=0.2, shadow=0.2, outline=0.5)
    lying(cv, 0.06, 0.42, 0.815, 0.12, head_side=-1, blanket='#2a8a8a', skin='#c8906a', hair='#2a1a10', pillow='#f4ecdc', prop=0.35)
    # the illuminated book on its folding stand
    S(cv, U_(line([(0.6, 0.94), (0.7, 0.8)], 0.012), line([(0.7, 0.94), (0.6, 0.8)], 0.012)), '#7a4a26', bevel=0.004, gloss=0.3, shadow=0.35, outline=0.55)
    bk = poly([(0.57, 0.79), (0.65, 0.775), (0.73, 0.79), (0.735, 0.835), (0.65, 0.82), (0.565, 0.835)])
    S(cv, bk, '#f4ead0', bevel=0.004, gloss=0.2, shadow=0.35, outline=0.55)
    cv.over('#d8a838', sub(bk, poly([(0.58, 0.795), (0.645, 0.783), (0.645, 0.81), (0.58, 0.823)])) * sub(bk, poly([(0.655, 0.783), (0.72, 0.795), (0.722, 0.823), (0.655, 0.81)])) * 0.85)
    cv.over('#1f6aa0', U_(*[ell(xx, yy, 0.006) for xx, yy in ((0.585, 0.797), (0.64, 0.787), (0.66, 0.787), (0.715, 0.797))]) * 0.9)
    cv.mul(bk * multi(lines_=[[(0.59, 0.8 + 0.006 * k), (0.638, 0.791 + 0.006 * k)] for k in range(4)] + [[(0.662, 0.791 + 0.006 * k), (0.71, 0.8 + 0.006 * k)] for k in range(4)], w=0.0018), 0.35)
    cv.mul(line([(0.65, 0.776), (0.65, 0.821)], 0.003), 0.5)
    # the physician teaching at the bedside, his students listening
    rl = ('#fff6dc', -0.8, -0.6, 0.4, 0.005)
    person(cv, 0.45, 0.965, 0.56, d=-1, pose='stand', robe='#2a2c48', robe2='#d8c090', skin='#c8906a', hat='turban', hatc='#f6f2e8', beard='short', beardc='#2a1a10',
           arms=([(-0.08, 0.06), (-0.1, 0.19)], [(0.12, -0.1), (0.24, -0.16)]), sh=0.35, lit=rl)
    for (x, b, h, rc, tc, pose) in ((0.88, 0.85, 0.44, '#5a7a3a', '#e8c070', 'stand'), (0.8, 0.975, 0.34, '#8a4a2a', '#f4f0e6', 'cross'), (0.93, 0.985, 0.33, '#2a5a8a', '#d8d0c0', 'cross')):
        person(cv, x, b, h, d=-1, pose=pose, robe=rc, skin='#b88060', hat='turban', hatc=tc,
               arms=([(0.06, -0.17), (0.12, -0.24)], [(0.08, -0.18), (0.14, -0.24)]) if pose == 'cross' else ([(0.04, -0.17), (0.08, -0.31)], [(0.08, -0.16), (0.12, -0.28)]),
               sh=0.3, lit=rl)
    return fin(cv)


def thatch_hut(cv, cx, eave, base, w, peak, wall='#7a5a3a', straw='#c8a858'):
    """Rustic garden hut: rough board walls, a steep thatched roof, a dark doorway and two tree-trunk pillars."""
    S(cv, rect(cx - w * 0.42, eave - 0.01, cx + w * 0.42, base), wall, bevel=0.01, gloss=0.15, shadow=0.35, outline=0.55)
    cv.mul(rect(cx - w * 0.42, eave, cx + w * 0.42, base) * multi(lines_=[[(cx - w * 0.42 + w * 0.07 * k, eave), (cx - w * 0.42 + w * 0.07 * k + 0.004, base)] for k in range(13)], w=0.003), 0.35)
    door = union(rect(cx - w * 0.12, eave + (base - eave) * 0.25, cx + w * 0.12, base), ell(cx, eave + (base - eave) * 0.25, w * 0.12, w * 0.07))
    S(cv, door, '#2a1a10', bevel=0.006, depth=-1.0, gloss=0.0, shadow=0.0, outline=0.5)
    roof = spoly([(cx - w * 0.6, eave + 0.02), (cx - w * 0.3, eave - (eave - peak) * 0.55), (cx, peak), (cx + w * 0.3, eave - (eave - peak) * 0.55), (cx + w * 0.6, eave + 0.02),
                  (cx, eave + 0.035)], 4)
    S(cv, roof, vgrad(lighten(straw, 0.1), darken(straw, 0.2), peak, eave), bevel=0.03, depth=1.3, gloss=0.15, shadow=0.4, outline=0.55, grad=0.0)
    cv.mul(roof * multi(lines_=[[(cx, peak), (cx + w * 0.62 * math.cos(math.radians(a)), peak + (eave - peak + 0.04) * math.sin(math.radians(a)) * 1.0)] for a in np.arange(15, 166, 6)], w=0.003), 0.25)
    cv.mul(roof * band(eave - 0.004, eave + 0.04), 0.3)
    for px_ in (cx - w * 0.5, cx + w * 0.5):
        pm = sline([(px_, base + 0.01), (px_ + 0.006, (base + eave) / 2), (px_ - 0.004, eave + 0.01)], 0.02)
        S(cv, pm, '#5a3e24', bevel=0.007, gloss=0.2, shadow=0.35, outline=0.55)
        cv.mul(pm * multi(lines_=[[(px_ - 0.01, yy), (px_ + 0.01, yy + 0.01)] for yy in np.arange(eave, base, 0.03)], w=0.002), 0.4)
    return door


@reg
def hz_sb_heal_vaccinia():
    """The Temple of Vaccinia: by a little thatched garden hut a country doctor in a frock coat gently vaccinates a
    child's arm while mothers with children wait on the garden path; beyond the hedge a cow grazes."""
    cv = Canvas(5305)
    cv.LIGHT = (-0.75, -0.6)
    cv.fill(vgrad('#78acd8', '#f8eedc', 0.0, 0.46))
    n = noise(cv.rng, 4, 3)
    cv.over('#ffffff', np.clip((n - 0.56) * 3, 0, 1) * vmask(0.05, 0.15) * (1 - vmask(0.28, 0.42)) * 0.7)
    cv.add('#fff0d0', rmask(0.0, 0.2, 0.7) * 0.3)
    K.hills(cv, 0.43, '#8aae7a', amp=0.02, seed_scale=3)
    cv.add('#f8eedc', band(0.4, 0.48) * 0.25)
    oak = U_(ell(0.88, 0.2, 0.12, 0.09), ell(0.79, 0.27, 0.09, 0.07), ell(0.97, 0.27, 0.09, 0.07), ell(0.88, 0.3, 0.11, 0.06))
    S(cv, rect(0.87, 0.3, 0.892, 0.47), '#4a3624', bevel=0.006, gloss=0.1, shadow=0.0, outline=0.4)
    S(cv, oak, '#4a7a3a', bevel=0.05, gloss=0.1, shadow=0.0, outline=0.4)
    cv.mul(oak * np.clip(noise(cv.rng, 30, 2) - 0.45, 0, 1), 0.5)
    cv.over(vgrad('#b0d07a', '#86b05a', 0.46, 0.56), band(0.46, 1.02))
    cow(cv, 0.66, 0.51, 0.095, d=-1, col='#8a5232', patch='#f2ece0', graze=True, lit=('#fff6e0', -1.0, -0.4, 0.4, 0.003))
    hedge_p = profile([(-0.1, 0.505), (0.1, 0.498), (0.3, 0.503), (0.5, 0.496), (0.7, 0.502), (0.9, 0.497), (1.1, 0.5)])
    hn = noise(cv.rng, 40, 2)
    hm = ndi.gaussian_filter((YN >= hedge_p[None, :] - (hn[0:1, :] - 0.5) * 0.02).astype(np.float32), 1.0) * band(0.0, 0.585)
    S(cv, hm, '#2f5a2a', bevel=0.012, gloss=0.1, shadow=0.0, outline=0.45)
    cv.mul(hm * np.clip(noise(cv.rng, 60, 2) - 0.4, 0, 1), 0.5)
    cv.add('#c8e890', hm * np.clip(noise(cv.rng, 60, 2) - 0.6, 0, 1) * 0.5)
    lawn = band(0.58, 1.02)
    cv.over(vgrad('#7aaa4a', '#4a7a2a', 0.58, 1.0), lawn)
    tex(cv, lawn, 50, 0.1)
    path = poly([(0.3, 0.8), (0.44, 0.8), (0.98, 1.05), (0.6, 1.05)], 1.5)
    cv.over(vgrad('#e2d0a8', '#c8b088', 0.8, 1.0), path)
    tex(cv, path, 80, 0.1)
    thatch_hut(cv, 0.22, 0.42, 0.8, 0.4, 0.12)
    for (x, y) in ((0.04, 0.8), (0.07, 0.96)):
        herb_bed(cv, cv.rng, x - 0.05, x + 0.06, y, 0.09, leafs=('#3f7a3a', '#5f9a44'), flowers=('#f080a0', '#ffffff', '#f8c8d8'), n=30, lw=0.014)
    lt = ('#fff6e0', -1.0, -0.4, 0.4, 0.005)
    # the child's mother behind; the doctor bending to the child
    person(cv, 0.6, 0.83, 0.37, d=-1, pose='stand', robe='#3a5a8a', robe2='#f4f0e6', skin='#e8bc9a', hat='bonnet', hatc='#e8d8a8', hem=0.03,
           arms=([(0.04, -0.17), (0.07, -0.3)], [(0.12, -0.08), (0.2, -0.06)]), sh=0.3, lit=lt)
    doc = person(cv, 0.35, 0.84, 0.42, d=1, pose='bend', robe='#3a4a36', robe2='#c8b890', skin='#e0b494', hat='hair', hair='#ece8e0', hem=0.38, legc='#f2eee4', shoe='#1a1410',
                 arms=([(0.04, -0.17), (0.1, -0.29)], [(0.06, -0.17), (0.13, -0.3)]), sh=0.35, lit=lt, neck_=(0.12, 0.78), head_=(0.19, 0.85))
    ch = person(cv, 0.505, 0.845, 0.24, d=-1, pose='stand', robe='#f2eee4', skin='#e8bc9a', hat='hair', hair='#8a5a30', hem=0.32, legc='#6a5a4a', sleeve=0.4,
                arms=([(0.03, -0.17), (0.05, -0.32)], [(0.14, -0.06), (0.2, -0.12)]), sh=0.3, lit=lt)
    hx, hy = doc['hands'][1]
    cv.over('#c8ccd4', line([(hx, hy), (hx + 0.01, hy + 0.012)], 0.0028))
    # mothers and children waiting on the path
    m1 = person(cv, 0.72, 0.9, 0.4, d=-1, pose='stand', robe='#8a3a2a', robe2='#f4f0e6', skin='#e0b494', hat='bonnet', hatc='#f4f0e6', hem=0.03,
                arms=([(0.1, -0.14), (0.16, -0.2)], [(0.12, -0.15), (0.17, -0.22)]), sh=0.3, lit=lt)
    (ax, ay), _ = m1['hands']
    S(cv, ellr(ax - 0.012, ay - 0.01, 0.034, 0.022, 15), '#f6f2ea', bevel=0.01, gloss=0.25, shadow=0.25, outline=0.5)
    S(cv, ell(ax - 0.035, ay - 0.022, 0.014), '#ecc4a4', bevel=0.006, gloss=0.25, shadow=0.0, outline=0.45)
    person(cv, 0.82, 0.93, 0.2, d=-1, pose='stand', robe='#c8a040', skin='#e8bc9a', hat='hair', hair='#5a3a1a', hem=0.03,
           arms=([(0.03, -0.17), (0.05, -0.32)], [(-0.05, -0.18), (-0.1, -0.3)]), sh=0.3, lit=lt)
    person(cv, 0.9, 0.95, 0.42, d=-1, pose='stand', robe='#6a5a3a', robe2='#f4f0e6', skin='#e0b494', hat='bonnet', hatc='#d8c890', hem=0.03,
           arms=([(0.04, -0.17), (0.07, -0.3)], [(0.06, -0.18), (0.11, -0.33)]), sh=0.3, lit=lt)
    return fin(cv)


def eflask(cv, x, base, h, liquid='#e8a828', level=0.45, glow=0.0):
    w = h * 0.7
    body = poly([(x - w * 0.14, base - h), (x + w * 0.14, base - h), (x + w * 0.14, base - h * 0.62), (x + w * 0.5, base - h * 0.05),
                 (x + w * 0.44, base), (x - w * 0.44, base), (x - w * 0.5, base - h * 0.05), (x - w * 0.14, base - h * 0.62)], 0.8)
    if glow:
        G(cv, body * band(base - h * level, 2), liquid, h * 0.4, glow)
    S(cv, body, '#d8eef4', bevel=h * 0.06, gloss=0.7, shadow=0.3, outline=0.55, ow=0.003)
    liq = body * band(base - h * level, 2)
    cv.over(liquid, liq * 0.88)
    cv.add('#fff6c0', liq * hmask(x + w * 0.3, x - w * 0.4) * 0.35)
    cv.add('#ffffff', line([(x - w * 0.08, base - h * 0.9), (x - w * 0.08, base - h * 0.62), (x - w * 0.32, base - h * 0.15)], h * 0.05) * 0.45)
    S(cv, rect(x - w * 0.18, base - h * 1.04, x + w * 0.18, base - h * 0.96), '#e8e0d0', bevel=0.003, gloss=0.3, shadow=0.0, outline=0.45)
    return body


def culture_vessel(cv, x, y, w, h):
    """Heatley's flat ceramic culture vessel seen from the side: a flat box with a short spout on top."""
    m = U_(rrect(x - w / 2, y - h, x + w / 2, y, h * 0.3), rect(x + w * 0.28, y - h * 1.5, x + w * 0.4, y - h * 0.8))
    S(cv, m, '#f2ecdc', bevel=h * 0.3, gloss=0.4, shadow=0.3, outline=0.55, ow=0.003)
    cv.mul(m * band(y - h * 0.35, y + 0.01), 0.15)
    return m


@reg
def hz_sb_heal_penicillin():
    """Penicillin for millions: in a 1940s laboratory, among rows of flat ceramic culture vessels and flasks of golden
    liquid, a scientist in a white coat holds one flask up to the window light; through the doorway behind him stand
    the tall steel fermentation tanks of the factory."""
    cv = Canvas(5306)
    cv.LIGHT = (-0.9, -0.4)
    cv.fill(vgrad('#ece2ca', '#d8ccae', 0.0, 0.52))
    dado = band(0.52, 0.76)
    cv.over(vgrad('#8aa69c', '#6a8a80', 0.52, 0.76), dado)
    cv.mul(dado * multi(lines_=[[(-0.1, yy), (1.1, yy)] for yy in np.arange(0.55, 0.76, 0.035)] + [[(xx, 0.52), (xx, 0.76)] for xx in np.arange(0.0, 1.05, 0.05)], w=0.0025), 0.25)
    S(cv, band(0.515, 0.53), '#5a7a70', bevel=0.004, gloss=0.3, shadow=0.0, outline=0.45)
    # the window and its light
    S(cv, rect(0.015, 0.045, 0.245, 0.615), '#8a8478', bevel=0.008, gloss=0.3, shadow=0.0, outline=0.55)
    win = rect(0.03, 0.06, 0.23, 0.6)
    cv.over(vgrad('#fffef4', '#f6eac4', 0.06, 0.6), win)
    cv.over('#6a645a', win * multi(lines_=[[(0.03 + 0.05 * k, 0.06), (0.03 + 0.05 * k, 0.6)] for k in range(1, 4)] + [[(0.03, yy), (0.23, yy)] for yy in np.arange(0.12, 0.6, 0.06)], w=0.004))
    shaft(cv, [(0.03, 0.06), (0.23, 0.06), (0.95, 0.75), (0.7, 1.05)], '#fff2c8', a=0.2, soft=0.04)
    # the doorway onto the factory floor and its steel tanks
    S(cv, rect(0.545, 0.105, 0.915, 0.765), '#4a5058', bevel=0.008, gloss=0.3, shadow=0.0, outline=0.55)
    door = rect(0.565, 0.125, 0.895, 0.765)
    cv.over(vgrad('#e4e8ec', '#a8aeb4', 0.125, 0.765), door)
    cv.add('#ffffff', door * vmask(0.4, 0.13) * 0.3)
    for (x, w, t, b) in ((0.62, 0.075, 0.2, 0.7), (0.73, 0.07, 0.22, 0.68), (0.835, 0.065, 0.24, 0.66)):
        tk = union(rect(x - w / 2, t + w * 0.3, x + w / 2, b), ellr(x, t + w * 0.3, w / 2, w * 0.3))
        S(cv, tk * door, hgrad('#e8eef4', '#7a8490', x - w / 2, x + w / 2), bevel=w * 0.2, gloss=0.6, shadow=0.0, outline=0.5, grad=0.0)
        cv.mul(tk * door * multi(lines_=[[(x - w / 2, yy), (x + w / 2, yy)] for yy in np.arange(t + 0.08, b, 0.07)], w=0.003), 0.3)
    pipes = multi(lines_=[[(0.565, 0.33), (0.895, 0.33)], [(0.565, 0.58), (0.895, 0.58)], [(0.66, 0.33), (0.66, 0.2)], [(0.77, 0.33), (0.77, 0.22)]], w=0.008)
    S(cv, pipes * door, '#8a929c', bevel=0.003, gloss=0.5, shadow=0.0, outline=0.4)
    cv.over('#4a5058', door * multi(lines_=[[(0.565, 0.45), (0.895, 0.45)], [(0.565, 0.47), (0.895, 0.47)]] + [[(xx, 0.45), (xx, 0.47)] for xx in np.arange(0.58, 0.9, 0.03)], w=0.003) * 0.8)
    # floor
    flm = band(0.765, 1.02)
    cv.over(vgrad('#5a6a62', '#3a4842', 0.765, 1.0), flm)
    cv.add('#fff2c8', blur(poly([(0.2, 0.77), (0.5, 0.77), (0.95, 1.05), (0.6, 1.05)]), 0.03) * 0.15)
    # the bench: culture vessels stacked, flasks of golden liquid, the dish of green mould
    S(cv, rect(0.42, 0.775, 1.05, 1.02), vgrad('#5a4030', '#3a2a20', 0.775, 1.0), bevel=0.006, gloss=0.2, shadow=0.4, outline=0.55, grad=0.0)
    S(cv, rect(0.4, 0.755, 1.06, 0.78), '#2a2a2c', bevel=0.004, gloss=0.4, shadow=0.0, outline=0.5)
    for (x0, n_) in ((0.79, 4), (0.92, 3)):
        for k in range(n_):
            culture_vessel(cv, x0, 0.755 - k * 0.028, 0.11, 0.022)
    for (x, h) in ((0.47, 0.1), (0.545, 0.13), (0.62, 0.09)):
        eflask(cv, x, 0.758, h, liquid='#e8a828', level=0.42)
    dish = ellr(0.7, 0.8, 0.05, 0.013)
    S(cv, dish, '#dcecf0', bevel=0.004, gloss=0.6, shadow=0.0, outline=0.5)
    cv.over('#f4ecc8', ellr(0.7, 0.8, 0.042, 0.009) * 0.8)
    mould = U_(ellr(0.69, 0.8, 0.022, 0.006), ellr(0.712, 0.802, 0.012, 0.004))
    cv.over('#3a8a5a', mould)
    cv.over('#f4f8f0', np.clip(mould - ndi.grey_erosion(mould, size=(3, 3)), 0, 1) * 0.8)
    # the scientist holding a flask up to the light
    sci = person(cv, 0.355, 0.985, 0.74, d=-1, pose='stand', robe='#f4f4f0', robe2='#d8dcd8', skin='#e0b494', hat='hair', hair='#3a2a1c', hem=0.26, legc='#3a3a44',
                 arms=([(0.04, -0.17), (0.12, -0.28)], [(0.1, 0.1), (0.15, 0.26)]), sh=0.35, lit=('#fff6d8', -1.0, -0.3, 0.55, 0.006))
    hx, hy = sci['hands'][1]
    G(cv, ell(hx, hy - 0.03, 0.06), '#ffd060', 0.06, 0.7)
    fl = eflask(cv, hx - 0.002, hy + 0.012, 0.11, liquid='#ffc030', level=0.48, glow=1.0)
    cv.add('#fff0a0', fl * 0.3)
    K.rays(cv, hx, hy - 0.03, '#fff0b0', n=10, strength=0.08, length=0.25)
    bx, by = sci['hands'][0]
    S(cv, rot(rect(bx - 0.03, by - 0.02, bx + 0.01, by + 0.035), 12, bx, by), '#5a4a3a', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.5)
    return fin(cv)


def bone_hologram(cv, x0, y0, x1, y1, col='#8ff0ff'):
    """A floating panel of light showing the bones of an arm and hand."""
    pm = rrect(x0, y0, x1, y1, 0.012)
    cv.over('#123a5a', pm * 0.55)
    G(cv, pm, col, 0.025, 0.5)
    cv.add(col, np.clip(pm - ndi.grey_erosion(pm, size=(3, 3)), 0, 1) * 0.9)
    grid = multi(lines_=[[(xx, y0), (xx, y1)] for xx in np.arange(x0 + 0.02, x1, 0.025)] + [[(x0, yy), (x1, yy)] for yy in np.arange(y0 + 0.02, y1, 0.025)], w=0.0015)
    cv.add(col, grid * pm * 0.18)
    w, h = x1 - x0, y1 - y0
    P = lambda u, v: (x0 + u * w, y0 + v * h)
    lines_ = [[P(0.22, 0.97), P(0.42, 0.6)], [P(0.33, 0.98), P(0.5, 0.62)]]
    ends = [(*P(0.22, 0.97), 0.013, 0.013), (*P(0.33, 0.98), 0.012, 0.012), (*P(0.42, 0.6), 0.012, 0.012), (*P(0.5, 0.62), 0.011, 0.011)]
    carp = [(*P(0.46 + 0.07 * (k % 3), 0.53 - 0.06 * (k // 3)), 0.011, 0.011) for k in range(6)]
    fingers = []
    for k, a in enumerate((-58, -30, -10, 10, 32)):
        r = math.radians(a - 90)
        bx_, by_ = P(0.45 + 0.07 * k - 0.04 * (k == 0), 0.42 - (0.0 if k else -0.1))
        L = 0.36 * h * (0.8 if k in (0, 4) else 1.0)
        pts = [(bx_, by_)]
        for j in range(3):
            pts.append((pts[-1][0] + math.cos(r) * L * 0.36, pts[-1][1] + math.sin(r) * L * 0.36))
        fingers.append(pts)
    bm = multi(lines_=lines_ + fingers, w=0.009, ells_=ends + carp)
    G(cv, bm, col, 0.01, 0.9)
    cv.over('#f4ffff', bm * 0.95)


@reg
def hz_sb_heal_sol():
    """Medicine of the Sol age: a bright ward inside a rotating habitat whose land climbs up both sides and meets
    overhead; a doctor kneels to check a child with a glowing picture of the bones; Mars hangs in black space beyond a
    round window, and healing herbs grow along the wall."""
    cv = Canvas(5307)
    cv.LIGHT = (0.0, -1.0)
    cv.fill(vgrad('#eef2f0', '#dce4e2', 0.0, 0.7))
    view = rect(0.0, 0.06, 0.58, 0.56)
    cylinder_view(cv, view, 0.29, 0.29, 0.5, cv.rng)
    S(cv, sub(rect(-0.05, 0.03, 0.61, 0.58), view), '#f6f8f6', bevel=0.008, gloss=0.3, shadow=0.0, outline=0.45)
    S(cv, rect(0.285, 0.06, 0.297, 0.56), '#f2f4f2', bevel=0.004, gloss=0.3, shadow=0.0, outline=0.4)
    wx, wy, wr = 0.79, 0.28, 0.165
    S(cv, ell(wx, wy, wr + 0.03), '#f2f4f2', bevel=0.02, gloss=0.4, shadow=0.3, outline=0.5)
    pane = ell(wx, wy, wr)
    cv.over(vgrad('#02040c', '#0a0e22', wy - wr, wy + wr), pane)
    m_ = Z()
    for _ in range(30):
        x, y = wx + (cv.rng.random() - 0.5) * wr * 2, wy + (cv.rng.random() - 0.5) * wr * 2
        m_ = np.maximum(m_, ell(x, y, 0.002 + 0.002 * cv.rng.random() ** 3, soft=0.8) * (0.4 + 0.6 * cv.rng.random()))
    cv.add('#ffffff', m_ * pane)
    pc = cv.img.copy()
    K.planet(cv, wx + 0.03, wy + 0.03, 0.1, 'mars', light=(-0.7, -0.4))
    cv.img = pc * (1 - pane[..., None]) + cv.img * pane[..., None]
    S(cv, ring(wx, wy, wr, wr, 0.012), '#dfe4e2', bevel=0.005, gloss=0.5, shadow=0.0, outline=0.5)
    cv.add('#ffffff', ellr(wx - 0.07, wy - 0.08, 0.05, 0.02, -40) * pane * 0.2)
    G(cv, rect(0.64, 0.5, 1.0, 0.51), '#e8d8ff', 0.025, 0.7)
    S(cv, rect(0.63, 0.495, 1.02, 0.512), '#e8e4f4', bevel=0.004, gloss=0.5, shadow=0.3, outline=0.45)
    S(cv, rect(0.62, 0.64, 1.02, 0.72), '#f4f6f2', bevel=0.008, gloss=0.3, shadow=0.35, outline=0.5)
    herb_bed(cv, cv.rng, 0.63, 1.0, 0.645, 0.11, leafs=('#3f8a3c', '#5fae4a', '#2f7a3a'), flowers=('#b080e0', '#ffffff', '#f0c040'), n=66, lw=0.016)
    herb_bed(cv, cv.rng, 0.0, 0.06, 0.66, 0.06, leafs=('#3f8a3c', '#5fae4a'), flowers=('#b080e0',), n=16, lw=0.014)
    flm = band(0.72, 1.02)
    cv.over(vgrad('#e2e8e6', '#c8d2d0', 0.72, 1.0), flm)
    cv.add('#ffffff', blur(ellr(0.5, 0.86, 0.3, 0.05), 0.03) * 0.3)
    S(cv, band(0.715, 0.73), '#cfd8d6', bevel=0.004, gloss=0.3, shadow=0.0, outline=0.4)
    bone_hologram(cv, 0.385, 0.38, 0.585, 0.64)
    dlt = ('#bff8ff', 1.0, -0.3, 0.45, 0.005)
    person(cv, 0.28, 0.95, 0.54, d=1, pose='kneel', robe='#f6f8f6', robe2='#7ac8a0', skin='#b47a52', hat='bun', hair='#1e140e',
           arms=([(0.12, -0.08), (0.24, -0.06)], [(0.12, 0.04), (0.22, 0.1)]), sh=0.3, lit=dlt)
    person(cv, 0.665, 0.95, 0.35, d=-1, pose='stand', robe='#f0d070', robe2='#f8f4e8', skin='#e0b090', hat='hair', hair='#5a3a1c', hem=0.3, legc='#4a6a8a',
           arms=([(0.03, -0.17), (0.05, -0.32)], [(0.14, -0.04), (0.27, 0.02)]), sh=0.3, lit=('#bff8ff', -1.0, -0.3, 0.45, 0.005))
    return fin(cv)


def cylinder_view(cv, m, cx, cy, R, rng, rot0=90.0, land=('#4f8e3a', '#72ac4c', '#c8c062'), win='#6aa8e8', haze='#e8f2f6'):
    """Looking down the axis of a spinning cylinder habitat: three land strips and three window strips run away from
    the viewer to the far end cap at (cx, cy); the land climbs both sides and meets overhead.  Drawn inside mask m."""
    ang = np.degrees(np.arctan2(YN - cy, XN - cx))
    d = np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2) + 1e-4
    rel = (ang - rot0 + 35.0) % 120.0
    landm = ndi.gaussian_filter((rel < 70.0).astype(np.float32), 1.0)
    depth = np.log(d / R)
    k = np.floor(depth * 7.0)
    fld = (np.sin(k * 12.9898 + np.floor((ang - rot0) / 9.0) * 78.233) * 43758.5453) % 1.0
    lc = np.where(fld[..., None] < 0.45, C(land[0])[None, None, :], np.where(fld[..., None] < 0.8, C(land[1])[None, None, :], C(land[2])[None, None, :]))
    edge_r = np.abs(((depth * 7.0) % 1.0) - 0.5) > 0.46
    lc = lc * (1 - edge_r[..., None] * 0.25)
    road = np.abs(((rel - 35.0 + 180.0) % 360.0) - 180.0) < 1.2
    lc = lc * (1 - road[..., None]) + C('#e8e0c8') * road[..., None]
    col = lc * landm[..., None] + C(win)[None, None, :] * (1 - landm[..., None])
    hz = np.clip(1 - d / (R * 0.5), 0, 1) ** 1.4
    col = col * (1 - hz[..., None]) + C(haze)[None, None, :] * hz[..., None]
    cv.over(np.clip(col, 0, 1), m)
    glint = (np.abs(((rel - 100.0) % 120.0) - 10.0) < 1.0) * (1 - landm)
    cv.add('#ffffff', glint * m * np.clip(d / R, 0, 1) * 0.6)
    cv.over('#a8b8c4', ring(cx, cy, R * 0.12, R * 0.12, 0.006) * m * 0.8)
    houses = []
    for _ in range(70):
        a = rot0 + (rng.integers(0, 3) * 120.0) + (rng.random() - 0.5) * 60.0
        dd = R * math.exp(-rng.random() * 1.6) * 0.95
        s = 0.012 * dd / R
        if s < 0.003:
            continue
        hx, hy = cx + dd * math.cos(math.radians(a)), cy + dd * math.sin(math.radians(a))
        up = (-(hx - cx) / dd, -(hy - cy) / dd)
        nx_, ny_ = -up[1], up[0]
        houses.append([(hx + nx_ * s, hy + ny_ * s), (hx - nx_ * s, hy - ny_ * s), (hx - nx_ * s + up[0] * s * 1.4, hy - ny_ * s + up[1] * s * 1.4),
                       (hx + nx_ * s + up[0] * s * 1.4, hy + ny_ * s + up[1] * s * 1.4)])
    hm = multi(polys_=houses, soft=0.4) * m * landm
    cv.over('#fbfaf4', hm * (1 - hz * 0.8))
    cv.add('#ffffff', m * (1 - landm) * np.clip(1 - d / R, 0, 1) * 0.3)
    G(cv, ell(cx, cy, R * 0.07) * m, '#ffffff', 0.04, 0.9)


def cast_shadow(cv, m, lx, ly, k, region, a=0.45, soft=0.012):
    """Throw an enlarged shadow of mask m away from a point light at (lx, ly) onto `region` (k = enlargement)."""
    cy_, cx_ = ly * U, X0 + lx * U
    mat = np.array([[1.0 / k, 0.0], [0.0, 1.0 / k]])
    off = np.array([cy_ - cy_ / k, cx_ - cx_ / k])
    sm = ndi.affine_transform(m, mat, offset=off, order=1, mode='constant', cval=0.0)
    cv.mul(blur(np.clip(sm, 0, 1), soft) * region, a)
