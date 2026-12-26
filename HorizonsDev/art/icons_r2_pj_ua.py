"""Horizons round 2, painter pj_ua: 10 projects (icon + splash, violet frame) and 16 units (icon, jade frame).

Projects paint a different composition for the 64 px button and the widescreen splash (the request tables ask for a
simple emblem-like button and a full scene), so each project function dispatches on WIDE to _<name>_icon / _<name>_splash.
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

XL, XR = XMIN - 0.06, XMAX + 0.06
SKIN = '#d6a070'


# ====================================================================== helpers
def rects(rs, soft=0.6):
    im, d = _P._new()
    for (x0, y0, x1, y1) in rs:
        d.rectangle([_P._px(x0), y0 * U, _P._px(x1), y1 * U], fill=255)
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


def bez(p0, p1, p2, n=16):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in np.linspace(0, 1, n)]


def D(cv, m, col, bevel=0.006, gloss=0.2, **kw):
    """Detail sitting ON another shape: no shadow, no outline unless asked."""
    kw.setdefault('shadow', 0)
    kw.setdefault('outline', 0)
    cv.shape(m, col, bevel=bevel, gloss=gloss, **kw)


def thin(cv, m, col, sh=0.2, ol=0.45, ow=0.007, gloss=0.3):
    cv.shape(m, col, bevel=0.004, shadow=sh, outline=ol, ow=ow, gloss=gloss)


def sky2(cv, top, bottom, cl='#ffffff', horizon=0.76, clouds=0.35, sun=None):
    cv.fill(vgrad(top, bottom, 0.0, horizon))
    if clouds:
        n = noise(cv.rng, 5, 3)
        cv.over(cl, np.clip((n - 0.55) * 2.4, 0, 1) * clouds * np.clip(1.15 - YN / max(horizon, 0.01), 0, 1))
    if sun:
        sx, sy, sr, sc = sun
        d = np.sqrt((XN - sx) ** 2 + (YN - sy) ** 2)
        cv.add(sc, np.clip(1 - d / (sr * 4.5), 0, 1) ** 2 * 0.75)
        cv.over(lighten(sc, 0.55), ell(sx, sy, sr, soft=1.5))


def sky2(cv, top, bottom, cl='#ffffff', horizon=0.76, clouds=0.35, sun=None):  # noqa: F811  (December 2026: the older one above stays as reference)
    KS.free_sky(cv, top, bottom, cl=cl, horizon=horizon, clouds=clouds, sun=sun)


def ground(cv, y, col, tex=0.25, scale=14):
    g = vgrad(lighten(col, 0.12), darken(col, 0.38), y, 1.0)
    n = noise(cv.rng, scale, 3)
    cv.over(np.clip(g * (1 - tex / 2 + tex * n[..., None]), 0, 1), band(y, 1.06, 1.0))


def ground(cv, y, col, tex=0.25, scale=14):  # noqa: F811  (December 2026: the older one above stays as reference)
    return KS.free_ground(cv, y, lighten(col, 0.14), darken(col, 0.38), tex, scale)


def lightpool(cv, x, y, r, col, a=0.35):
    d = np.sqrt((XN - x) ** 2 + (YN - y) ** 2)
    cv.add(col, np.clip(1 - d / r, 0, 1) ** 2 * a)


def texture(cv, amt=0.15, scale=7):
    n = noise(cv.rng, scale, 3)
    cv.img = np.clip(cv.img * (1 - amt / 2 + amt * n[..., None]), 0, 1)


def limb(cv, pts, w, col, sh=0.15, gloss=0.15, ol=0.5):
    cv.shape(line(pts, w), col, bevel=max(0.004, w * 0.3), gloss=gloss, shadow=sh, outline=ol, ow=0.006,
             sh_off=(0.006, 0.01), sh_blur=0.012)


def torso_m(n, p, wn, wp):
    dx, dy = p[0] - n[0], p[1] - n[1]
    L = math.hypot(dx, dy) or 1.0
    px, py = -dy / L, dx / L
    q = poly([(n[0] + px * wn / 2, n[1] + py * wn / 2), (p[0] + px * wp / 2, p[1] + py * wp / 2),
              (p[0] - px * wp / 2, p[1] - py * wp / 2), (n[0] - px * wn / 2, n[1] - py * wn / 2)])
    return union(q, ell(n[0], n[1], wn / 2, wn * 0.32), ell(p[0], p[1], wp / 2, wp * 0.3))


def fig(cv, P, s, top, legc=None, armc=None, skin=SKIN, feet='#2a2018', bk=0.25, mid=None, hands=True, tw=0.2,
        head=True, glove=None):
    """Stylised jointed figure of height ~s.  P: 'h' head centre, 'n' neck, 'p' pelvis, 'a1'/'a2' [elbow, hand] of the
    near / far arm, 'l1'/'l2' [knee, foot] of the near / far leg, 'dir' facing (+1 right, -1 left).
    Draw order: far arm, far leg, torso, near leg, head, mid(), near arm."""
    legc = legc or darken(top, 0.3)
    armc = armc or top
    glove = glove or skin
    aw, lw = s * 0.068, s * 0.09
    n, p = P['n'], P['p']
    d = P.get('dir', 1)
    shp = (n[0], n[1] + s * 0.04)

    def arm(key, dk):
        pts = [shp] + list(P[key])
        limb(cv, pts, aw, darken(armc, dk))
        if hands:
            hx, hy = pts[-1]
            cv.shape(ell(hx, hy, aw * 0.62), darken(glove, dk * 0.5), bevel=aw * 0.3, shadow=0.1, outline=0.45, ow=0.005)

    def leg(key, dk):
        pts = [p] + list(P[key])
        limb(cv, pts, lw, darken(legc, dk))
        if feet:
            fx, fy = pts[-1]
            cv.shape(ell(fx + d * lw * 0.35, fy - lw * 0.1, lw * 0.75, lw * 0.42), darken(feet, dk * 0.5), bevel=lw * 0.2,
                     shadow=0.15, outline=0.45, ow=0.005)

    if 'a2' in P:
        arm('a2', bk)
    if 'l2' in P:
        leg('l2', bk)
    cv.shape(torso_m(n, p, s * tw, s * tw * 0.8), top, bevel=s * tw * 0.3, gloss=0.2, shadow=0.2, outline=0.5, ow=0.006)
    if 'l1' in P:
        leg('l1', 0.0)
    if head:
        hx, hy = P['h']
        cv.shape(ell(hx, hy, s * 0.072, s * 0.082), skin, bevel=s * 0.04, gloss=0.2, shadow=0.15, outline=0.5, ow=0.006)
    if mid is not None:
        mid()
    if 'a1' in P:
        arm('a1', 0.0)


from kit_people import fig                  # noqa: E402,F401,F811  (December 2026: better figures with the same joints and arguments; the older one above stays as reference)


def grass(cv, y0, y1, col, n=26, h=0.04, w=0.006):
    segs = []
    for _ in range(int(n * (XMAX - XMIN))):
        x, y = randx(cv.rng), y0 + (y1 - y0) * cv.rng.random()
        hh = h * (0.6 + 0.8 * cv.rng.random())
        segs += [((x, y), (x - hh * 0.3, y - hh)), ((x, y), (x + hh * 0.25, y - hh * 0.85)), ((x, y), (x, y - hh * 1.1))]
    cv.shape(lines(segs, w), col, bevel=0, shadow=0.1, outline=0.25, ow=0.004, grad=0.3)


# ====================================================================== UNITS (jade)
def dog(cv, cx, base, s, col, d=1):
    """Lean hound straining forward. Returns the collar point."""
    def P_(pts):
        return [(cx + d * a * s, base - b * s) for a, b in pts]
    far = darken(col, 0.3)
    limb(cv, P_([(0.16, 0.42), (0.30, 0.22), (0.42, 0.03)]), s * 0.055, far)
    limb(cv, P_([(-0.22, 0.46), (-0.36, 0.26), (-0.50, 0.05)]), s * 0.06, far)
    body = poly(P_([(-0.34, 0.62), (-0.08, 0.60), (0.18, 0.67), (0.30, 0.58), (0.26, 0.40), (0.10, 0.35), (-0.08, 0.47), (-0.30, 0.44)]))
    tail = line(P_([(-0.32, 0.60), (-0.46, 0.72), (-0.58, 0.74)]), s * 0.045)
    neck = line(P_([(0.18, 0.58), (0.38, 0.70)]), s * 0.15)
    hd = union(ell(cx + d * 0.42 * s, base - 0.72 * s, s * 0.09, s * 0.078), poly(P_([(0.40, 0.79), (0.64, 0.73), (0.64, 0.66), (0.42, 0.64)])))
    ear = poly(P_([(0.34, 0.76), (0.37, 0.90), (0.45, 0.78)]))
    cv.shape(union(body, tail, neck, hd, ear), col, bevel=s * 0.05, gloss=0.2, shadow=0.25)
    limb(cv, P_([(0.22, 0.44), (0.38, 0.22), (0.52, 0.04)]), s * 0.06, col)
    limb(cv, P_([(-0.20, 0.46), (-0.30, 0.25), (-0.44, 0.02)]), s * 0.066, col)
    D(cv, ell(cx + d * 0.62 * s, base - 0.715 * s, s * 0.028), '#1a1410')
    D(cv, ell(cx + d * 0.46 * s, base - 0.74 * s, s * 0.018), '#1a1410')
    cv.shape(line(P_([(0.27, 0.71), (0.33, 0.58)]), s * 0.04), '#8a2c1c', bevel=0.003, shadow=0, outline=0.4, ow=0.005)
    return (cx + d * 0.30 * s, base - 0.64 * s)


def hz_houndsman():
    cv = Canvas(5101)
    sky2(cv, '#8a6a8a', '#ffc472', '#ffe0b0', horizon=0.70, clouds=0.25, sun=(0.56, 0.64, 0.11, '#ffc050'))
    K.hills(cv, 0.69, '#5a3e2c', 0.015)
    ground(cv, 0.72, '#7a5a2c')
    grass(cv, 0.74, 1.0, '#a88038', n=20)
    skin, fur = '#8a5434', '#4e3220'
    hand2 = (0.47, 0.52)

    def mid():
        skirt = poly([(0.22, 0.56), (0.36, 0.56), (0.40, 0.71), (0.355, 0.69), (0.33, 0.73), (0.29, 0.70), (0.25, 0.73), (0.22, 0.69), (0.19, 0.71)])
        cv.shape(skirt, fur, bevel=0.012, gloss=0.1, shadow=0.2)
        D(cv, line([(0.205, 0.565), (0.375, 0.565)], 0.022), '#d8b080', bevel=0.006)
        D(cv, line([(0.28, 0.39), (0.36, 0.40)], 0.03), '#d8b080', bevel=0.008, outline=0.3)
        cv.shape(union(ell(0.325, 0.272, 0.05, 0.036), ell(0.30, 0.30, 0.034, 0.05)), '#1a100a', bevel=0.012, shadow=0, outline=0.4)
        thin(cv, line([(0.245, 0.93), (0.355, 0.14)], 0.016), '#8a6038')
        cv.shape(poly([(0.338, 0.14), (0.360, 0.05), (0.372, 0.142)]), '#8c8a86', bevel=0.008, gloss=0.4, shadow=0.15)
    P = dict(h=(0.335, 0.31), n=(0.32, 0.37), p=(0.29, 0.58), dir=1,
             a2=[(0.38, 0.46), hand2], l2=[(0.22, 0.72), (0.17, 0.88)], l1=[(0.35, 0.73), (0.38, 0.89)],
             a1=[(0.27, 0.48), (0.31, 0.45)])
    fig(cv, P, 0.62, fur, legc=skin, armc=skin, skin=skin, feet='#4a3020', mid=mid)
    ca = dog(cv, 0.70, 0.82, 0.29, '#c8a878')
    cb = dog(cv, 0.615, 0.905, 0.32, '#e6cc9c')
    for c in (ca, cb):
        thin(cv, line(bez(hand2, ((hand2[0] + c[0]) / 2, max(hand2[1], c[1]) + 0.04), c, 10), 0.008), '#3a2416', sh=0.1, ol=0.3)
    return fin(cv, 'jade')


def hz_bonesetter():
    cv = Canvas(5102)
    cv.fill(vgrad('#140c08', '#2c1a10', 0, 1))
    texture(cv, 0.2, 6)
    lightpool(cv, 0.5, 0.74, 0.62, '#ff8a30', 0.6)
    ground(cv, 0.84, '#3e2616', tex=0.3)
    for x in (0.40, 0.46, 0.54, 0.60):
        cv.shape(ell(x, 0.865, 0.035, 0.02), '#5a4a40', bevel=0.01, shadow=0.2)
    K.flame(cv, 0.50, 0.86, 0.17)
    wskin, mskin = '#a86e48', '#c08458'
    # man, seated on a log on the right, holding his forearm out to the left
    cv.shape(rrect(0.70, 0.62, 0.97, 0.72, 0.04), '#5a3a20', bevel=0.02, gloss=0.1)
    P = dict(h=(0.745, 0.24), n=(0.74, 0.31), p=(0.79, 0.60), dir=-1,
             l2=[(0.70, 0.66), (0.72, 0.86)], l1=[(0.65, 0.68), (0.66, 0.88)])
    fig(cv, P, 0.62, '#7a3422', legc=mskin, skin=mskin, feet='#3a2416')
    cv.shape(union(ell(0.75, 0.215, 0.05, 0.035), ell(0.775, 0.24, 0.03, 0.05)), '#2a1a10', bevel=0.01, shadow=0, outline=0.4)
    limb(cv, [(0.735, 0.34), (0.71, 0.52)], 0.045, mskin)
    limb(cv, [(0.71, 0.52), (0.40, 0.515)], 0.052, mskin)
    cv.shape(ell(0.375, 0.515, 0.03, 0.028), mskin, bevel=0.012, shadow=0.1, outline=0.45, ow=0.005)
    # splint: two slats bound with fibre cord
    for (y0, y1) in ((0.474, 0.494), (0.536, 0.556)):
        cv.shape(rrect(0.42, y0, 0.67, y1, 0.006), '#e2c486', bevel=0.007, gloss=0.4, shadow=0.25, outline=0.55)
    cord = lines([((x - 0.012, 0.466), (x + 0.012, 0.564)) for x in (0.46, 0.53, 0.60)], 0.014)
    cv.shape(cord, '#c89a40', bevel=0.005, gloss=0.3, shadow=0.15, outline=0.45, ow=0.005)
    # woman kneeling on the left, binding it
    W = dict(h=(0.255, 0.27), n=(0.265, 0.34), p=(0.21, 0.62), dir=1,
             a2=[(0.36, 0.44), (0.465, 0.475)], l2=[(0.20, 0.80), (0.07, 0.83)], l1=[(0.25, 0.80), (0.10, 0.85)],
             a1=[(0.33, 0.58), (0.555, 0.57)])

    def wmid():
        cv.shape(poly([(0.15, 0.56), (0.28, 0.56), (0.31, 0.80), (0.12, 0.80)]), '#b8844a', bevel=0.014, gloss=0.1, shadow=0.15)
        cv.shape(union(ell(0.245, 0.25, 0.052, 0.04), ell(0.205, 0.255, 0.032, 0.03)), '#e2dace', bevel=0.012, shadow=0, outline=0.4)
        thin(cv, line(bez((0.555, 0.57), (0.58, 0.62), (0.56, 0.56), 6), 0.008), '#c89a40', sh=0, ol=0.3)
    fig(cv, W, 0.64, '#b8844a', legc='#b8844a', skin=wskin, feet=None, mid=wmid)
    lightpool(cv, 0.5, 0.66, 0.34, '#ffb060', 0.25)
    return fin(cv, 'jade')


def hz_sickle_swordsman():
    cv = Canvas(5103)
    sky2(cv, '#c08850', '#f8e0a8', '#fff0d0', horizon=0.74, clouds=0.2, sun=(0.80, 0.22, 0.05, '#fff4d0'))
    K.hills(cv, 0.73, '#c89a5a', 0.02)
    ground(cv, 0.77, '#d4a868', tex=0.2)
    skin = '#a86a3c'
    bronze = '#e8a83c'

    def mid():
        cv.shape(poly([(0.375, 0.565), (0.515, 0.565), (0.56, 0.73), (0.35, 0.73)]), '#f0ead8', bevel=0.014, gloss=0.2, shadow=0.2)
        D(cv, poly([(0.43, 0.58), (0.47, 0.58), (0.49, 0.73), (0.41, 0.73)]), '#e0d6c0', bevel=0.006)
        D(cv, rect(0.37, 0.555, 0.52, 0.585), '#8a5a2c', bevel=0.006, outline=0.3)
        D(cv, line([(0.42, 0.42), (0.50, 0.56)], 0.02), '#7a4a24', bevel=0.005, outline=0.3)
        cap = union(ell(0.47, 0.315, 0.058, 0.045) * band(0, 0.33), rect(0.415, 0.30, 0.445, 0.36))
        cv.shape(cap, '#6a4024', bevel=0.012, gloss=0.3, shadow=0, outline=0.5)
        # shield on the far arm, in front of the body
        cv.shape(ell(0.615, 0.52, 0.115), '#5a3a1c', bevel=0.02, gloss=0.2, shadow=0.3)
        D(cv, ell(0.615, 0.52, 0.09), '#a8743e', bevel=0.02, gloss=0.2, depth=1.2)
        cv.shape(ell(0.615, 0.52, 0.03), bronze, bevel=0.015, gloss=0.8, shadow=0.1, outline=0.4)
    P = dict(h=(0.47, 0.34), n=(0.46, 0.41), p=(0.44, 0.62), dir=1,
             a2=[(0.53, 0.53), (0.60, 0.52)], l2=[(0.37, 0.77), (0.30, 0.91)], l1=[(0.52, 0.77), (0.59, 0.91)],
             a1=[(0.36, 0.31), (0.34, 0.20)])
    fig(cv, P, 0.70, skin, legc=skin, skin=skin, feet='#6a4428', mid=mid)
    # khopesh: grip, straight shank, hooked blade
    thin(cv, line([(0.325, 0.235), (0.36, 0.155)], 0.026), '#4a2c18')
    blade = union(line([(0.36, 0.155), (0.46, 0.13)], 0.03),
                  sub(ell(0.53, 0.205, 0.10, 0.10), ell(0.515, 0.26, 0.098, 0.098)) * rect(0.445, 0, 1, 0.30))
    cv.glow(blade, '#fff0a0', 0.03, 0.5)
    cv.shape(blade, bronze, bevel=0.012, gloss=0.9, shadow=0.25, outline=0.6)
    cv.shape(ell(0.338, 0.205, 0.03), skin, bevel=0.012, shadow=0.1, outline=0.45, ow=0.005)
    return fin(cv, 'jade')


def hz_lyrist():
    cv = Canvas(5104)
    K.interior(cv, '#0c1430', '#33467e', 0.42, 0.40)
    cv.shape(band(0.88, 1.06), '#4a2c18', bevel=0, shadow=0, outline=0.4, gloss=0)
    wood, gold, lapis = '#6e3e1e', '#ecbc44', '#2a4ab8'
    # musician behind, on the right: fringed (kaunakes) wool robe
    skin = '#b8784a'
    robe = poly([(0.72, 0.38), (0.90, 0.38), (0.97, 0.96), (0.66, 0.96)])
    cv.shape(union(robe, ell(0.81, 0.39, 0.10, 0.04)), '#d6c49a', bevel=0.02, gloss=0.1, shadow=0.3)
    fr = Z()
    for k, y in enumerate((0.50, 0.62, 0.74, 0.86)):
        fr = union(fr, lines([((0.64 + i * 0.022, y), (0.645 + i * 0.022, y + 0.05)) for i in range(16)], 0.008))
    cv.mul(fr * robe, 0.3)
    cv.shape(ell(0.815, 0.285, 0.055, 0.062), skin, bevel=0.025, shadow=0.15, outline=0.5)
    cv.shape(union(ell(0.825, 0.255, 0.058, 0.04) * band(0, 0.27), poly([(0.77, 0.31), (0.86, 0.31), (0.835, 0.39), (0.80, 0.39)])),
             '#1e1410', bevel=0.012, shadow=0, outline=0.4)
    # sound box with shell-and-lapis inlay bands
    box = rrect(0.17, 0.60, 0.74, 0.86, 0.015)
    cv.shape(box, wood, bevel=0.02, gloss=0.2, shadow=0.35)
    for (y0, y1) in ((0.625, 0.665), (0.80, 0.84)):
        for i in range(14):
            x0 = 0.19 + i * 0.039
            D(cv, rect(x0, y0, x0 + 0.035, y1), [lapis, '#efe6d0', '#a8382a'][i % 3], bevel=0.005, outline=0.2)
    # arms and yoke
    for pts in (((0.31, 0.62), (0.28, 0.15)), ((0.67, 0.62), (0.71, 0.12))):
        cv.shape(line(list(pts), 0.036), '#7a4824', bevel=0.012, gloss=0.3, shadow=0.3)
        D(cv, line([(pts[1][0], pts[1][1] + 0.08), (pts[1][0], pts[1][1] + 0.10)], 0.042), gold, gloss=0.7, outline=0.3)
    cv.shape(line([(0.24, 0.165), (0.75, 0.115)], 0.03), '#7a4824', bevel=0.01, gloss=0.3, shadow=0.3)
    for x in (0.235, 0.755):
        cv.shape(ell(x, 0.165 - (x - 0.235) * 0.098, 0.022), gold, bevel=0.01, gloss=0.8, shadow=0.1)
    st = lines([((0.36 + i * 0.045, 0.62), (0.34 + i * 0.048, 0.16 - i * 0.0045)) for i in range(7)], 0.0045)
    cv.over('#f6e8c8', st * 0.9)
    # musician's arms reaching to the strings
    limb(cv, [(0.76, 0.42), (0.67, 0.48), (0.55, 0.42)], 0.04, darken(skin, 0.2))
    limb(cv, [(0.83, 0.44), (0.76, 0.58), (0.60, 0.54)], 0.042, skin)
    for (x, y) in ((0.55, 0.42), (0.60, 0.54)):
        cv.shape(ell(x, y, 0.024), skin, bevel=0.01, shadow=0.1, outline=0.45, ow=0.005)
    # golden bull's head with lapis beard on the front of the box
    beard = poly([(0.15, 0.57), (0.29, 0.57), (0.27, 0.86), (0.17, 0.86)])
    cv.shape(beard, lapis, bevel=0.016, gloss=0.5, shadow=0.3)
    cv.add('#9ab8ff', lines([((0.16, y), (0.28, y)) for y in np.arange(0.62, 0.85, 0.045)], 0.008) * beard * 0.5)
    for sx in (-1, 1):
        cv.shape(line([(0.22 + sx * 0.06, 0.36), (0.22 + sx * 0.13, 0.31), (0.22 + sx * 0.12, 0.19)], 0.032), gold, bevel=0.012, gloss=0.8, shadow=0.25)
        cv.shape(rot(ell(0.22 + sx * 0.10, 0.39, 0.045, 0.022), sx * 25, 0.22 + sx * 0.10, 0.39), darken(gold, 0.1), bevel=0.01, gloss=0.6, shadow=0.2)
    face = union(poly([(0.13, 0.34), (0.31, 0.34), (0.29, 0.46), (0.265, 0.58), (0.175, 0.58), (0.15, 0.46)]), ell(0.22, 0.34, 0.09, 0.04))
    cv.shape(face, gold, bevel=0.03, depth=1.3, gloss=0.9, shadow=0.3)
    for sx in (-1, 1):
        D(cv, ell(0.22 + sx * 0.045, 0.42, 0.022, 0.016), '#f4ecd8', bevel=0.005, outline=0.4)
        D(cv, ell(0.22 + sx * 0.045, 0.42, 0.011), '#1a2a6a', bevel=0.003)
        D(cv, ell(0.22 + sx * 0.022, 0.555, 0.012, 0.008), '#6a4410', bevel=0.003)
    return fin(cv, 'jade')


def hz_tower_elephant():
    cv = Canvas(5105)
    sky2(cv, '#a88a68', '#ecd8b0', '#f6ead0', horizon=0.76, clouds=0.4)
    for x in (0.08, 0.92, 0.30):
        K.puff(cv, x, 0.72, 0.09, n=4, col='#e0caa0', drift=(0.04, -0.02), a=0.6)
    ground(cv, 0.77, '#a88a5a', tex=0.25)
    grey = '#8c8a8e'
    far = darken(grey, 0.25)
    for x in (0.30, 0.60):
        cv.shape(rrect(x - 0.035, 0.62, x + 0.035, 0.90, 0.015), far, bevel=0.014, shadow=0.2)
    cv.shape(line([(0.20, 0.55), (0.17, 0.66), (0.17, 0.74)], 0.014), far, bevel=0.004, shadow=0.1)
    body = union(ell(0.44, 0.58, 0.27, 0.17), ell(0.70, 0.50, 0.12, 0.13), ell(0.66, 0.42, 0.08, 0.06))
    trunk = line([(0.78, 0.52), (0.84, 0.64), (0.835, 0.78), (0.87, 0.85)], 0.055)
    legs = union(rrect(0.205, 0.62, 0.285, 0.91, 0.02), rrect(0.53, 0.60, 0.615, 0.91, 0.02))
    cv.shape(union(body, trunk, legs), grey, bevel=0.03, gloss=0.2, shadow=0.35)
    cv.mul(lines([((0.81, y), (0.86, y + 0.005)) for y in (0.62, 0.67, 0.72, 0.77)], 0.004) * trunk, 0.35)
    cv.shape(ell(0.635, 0.53, 0.07, 0.11), darken(grey, 0.12), bevel=0.02, gloss=0.1, shadow=0.25, outline=0.4)
    cv.shape(line([(0.765, 0.62), (0.84, 0.66), (0.885, 0.62)], 0.02), '#f4eee0', bevel=0.007, gloss=0.6, shadow=0.2)
    D(cv, ell(0.73, 0.47, 0.012), '#1a1414')
    # caparison
    cap = poly([(0.24, 0.44), (0.60, 0.44), (0.62, 0.64), (0.22, 0.64)]) * ell(0.44, 0.58, 0.28, 0.18)
    cv.shape(cap, '#b8302a', bevel=0.012, gloss=0.2, shadow=0.15, outline=0.4)
    D(cv, rect(0.22, 0.60, 0.62, 0.625) * cap, '#e8b848', bevel=0.004)
    # mahout on the neck
    cv.shape(union(ell(0.68, 0.30, 0.03, 0.034), poly([(0.655, 0.33), (0.705, 0.33), (0.72, 0.42), (0.65, 0.42)])), '#c08050', bevel=0.012, shadow=0.2)
    cv.shape(ell(0.68, 0.28, 0.034, 0.02) * band(0, 0.29), '#e8e0c8', bevel=0.006, shadow=0, outline=0.4)
    thin(cv, line([(0.70, 0.36), (0.79, 0.32)], 0.01), '#4a3020')
    # tower with two archers
    for (x, c) in ((0.33, '#4a5a7a'), (0.48, '#5a4a6a')):
        cv.shape(union(ell(x, 0.155, 0.032, 0.036), rrect(x - 0.04, 0.18, x + 0.04, 0.27, 0.02)), c, bevel=0.012, shadow=0.2)
        cv.shape(ell(x, 0.14, 0.036, 0.024) * band(0, 0.155), '#c8a050', bevel=0.008, gloss=0.6, shadow=0, outline=0.4)
        thin(cv, arc(x + 0.075, 0.20, 0.035, 0.105, -80, 80, 0.012), '#5a3418')
        thin(cv, line([(x + 0.08, 0.10), (x + 0.03, 0.20), (x + 0.08, 0.30)], 0.004), '#efe6d0', sh=0, ol=0.2)
        limb(cv, [(x + 0.01, 0.20), (x + 0.10, 0.20)], 0.022, '#c08050')
    tw = rect(0.27, 0.24, 0.57, 0.45)
    cv.shape(tw, '#8a3a22', bevel=0.016, gloss=0.2, shadow=0.3)
    cv.mul(lines([((0.27, y), (0.57, y)) for y in (0.31, 0.38)], 0.006) * tw, 0.35)
    for x in (0.275, 0.42, 0.565):
        D(cv, rect(x - 0.012, 0.24, x + 0.012, 0.45), '#d8a040', gloss=0.7, outline=0.3)
    D(cv, rect(0.27, 0.235, 0.57, 0.255), '#d8a040', gloss=0.7, outline=0.3)
    return fin(cv, 'jade')


def hz_hydraulic_engineers():
    cv = Canvas(5106)
    sky2(cv, '#7fb4b4', '#eaf4e6', horizon=0.48, clouds=0.3)
    K.mountains(cv, 0.50, '#3f8a6a', n=4, height=0.30, snow=False)
    K.hills(cv, 0.52, '#5aa070', 0.025)
    cv.over(vgrad('#5ab0d0', '#1a5a8a', 0.54, 1.0), band(0.545, 1.06, 1.0))
    n = noise(cv.rng, 22, 2)
    st = ndi.gaussian_filter(np.clip((np.sin(YN * 70 + n * 7) - 0.55) * 3, 0, 1), (0.6 * U / 384, 6 * U / 384))
    cv.add('#ffffff', st * band(0.55, 1.06) * 0.55)
    lev = poly([(0.47, 0.55), (0.53, 0.55), (0.66, 0.66), (0.36, 0.66)])
    cv.shape(lev, '#8a9070', bevel=0.012, gloss=0.1, shadow=0.2)
    for x in (0.44, 0.50, 0.56):
        K.tree(cv, x, 0.63, 0.07, 'round', leaf='#3f7a4a')
    cv.add('#ffffff', ell(0.36, 0.665, 0.05, 0.01, soft=3) * 0.7 + ell(0.66, 0.665, 0.05, 0.01, soft=3) * 0.7)
    hat = '#e2c070'
    # two workers behind the cage
    for (P, c) in ((dict(h=(0.20, 0.42), n=(0.20, 0.48), p=(0.17, 0.68), dir=1, a2=[(0.26, 0.56), (0.30, 0.66)], a1=[(0.24, 0.60), (0.27, 0.69)]), '#3a4a6a'),
                   (dict(h=(0.72, 0.46), n=(0.71, 0.52), p=(0.74, 0.72), dir=-1, a2=[(0.67, 0.60), (0.63, 0.74)], a1=[(0.69, 0.63), (0.66, 0.76)]), '#4a5a4a')):
        fig(cv, P, 0.44, c, skin='#c89060', feet=None)
        hx, hy = P['h']
        cv.shape(poly([(hx - 0.085, hy - 0.005), (hx, hy - 0.07), (hx + 0.085, hy - 0.005)]), hat, bevel=0.016, gloss=0.3, shadow=0.25)
    # the long bamboo cage filled with river stones
    cx, cy, L, Wd, a = 0.48, 0.79, 0.80, 0.15, -9.0
    body = rot(rrect(cx - L / 2, cy - Wd / 2, cx + L / 2, cy + Wd / 2, 0.06), a, cx, cy)
    cv.shape(body, '#4a4a44', bevel=0.02, shadow=0.35)
    es = []
    for _ in range(70):
        u, v = (cv.rng.random() - 0.5) * L, (cv.rng.random() - 0.5) * Wd
        r = 0.018 + 0.012 * cv.rng.random()
        ca, sa = math.cos(math.radians(-a)), math.sin(math.radians(-a))
        es.append((cx + u * ca - v * sa, cy + u * sa + v * ca, r, r * 0.8))
    cv.shape(ells(es) * body, '#a8a69c', bevel=0.01, gloss=0.3, shadow=0.3, outline=0.4, ow=0.005)
    weave = union(rects([(cx - L / 2, cy + k * Wd - 0.006, cx + L / 2, cy + k * Wd + 0.006) for k in (-0.42, -0.14, 0.14, 0.42)]),
                  lines([((cx - L / 2 + i * 0.055, cy - Wd / 2), (cx - L / 2 + i * 0.055 + 0.03, cy + Wd / 2)) for i in range(16)], 0.011),
                  lines([((cx - L / 2 + i * 0.055 + 0.03, cy - Wd / 2), (cx - L / 2 + i * 0.055, cy + Wd / 2)) for i in range(16)], 0.011))
    cv.shape(rot(weave, a, cx, cy) * body, '#e0c060', bevel=0.004, gloss=0.5, shadow=0.2, outline=0.45, ow=0.005)
    wl = rot(rect(cx - L, cy + 0.02, cx + L, cy + 0.5), a, cx, cy)
    cv.over('#2a78a8', wl * body * 0.45)
    cv.add('#ffffff', blur(rot(rect(cx - L / 2 - 0.02, cy + 0.012, cx + L / 2 + 0.03, cy + 0.03), a, cx, cy), 0.008) * 0.7)
    return fin(cv, 'jade')


def hz_longship():
    cv = Canvas(5107)
    sky2(cv, '#4a5a6c', '#bac6d0', '#e2e8ec', horizon=0.62, clouds=0.5)
    K.sea(cv, '#3a5a6e', 0.62, waves=0.6)
    wood = '#6a4a2c'
    # mast, yard and striped square sail
    cv.shape(rect(0.473, 0.09, 0.487, 0.66), '#4a3420', bevel=0.005, shadow=0.2)
    sail = poly([(0.285, 0.135), (0.675, 0.135), (0.71, 0.52), (0.48, 0.57), (0.25, 0.52)])
    cv.shape(sail, '#efe8d8', bevel=0.02, depth=0.8, gloss=0.1, shadow=0.3)
    stripes = rects([(0.25 + i * 0.077, 0.1, 0.25 + i * 0.077 + 0.0385, 0.6) for i in range(6)])
    cv.over('#b8282a', stripes * sail * 0.95)
    cv.mul(sail * np.clip(np.abs(XN - 0.48) / 0.25, 0, 1) * 0.25, 1.0)
    cv.shape(line([(0.26, 0.13), (0.70, 0.13)], 0.02), '#5a3c22', bevel=0.006, shadow=0.2)
    # hull with stern curl and dragon prow
    top = [(0.12, 0.42), (0.15, 0.53), (0.23, 0.61), (0.34, 0.635), (0.62, 0.635), (0.72, 0.61), (0.78, 0.53), (0.80, 0.45)]
    bot = [(0.80, 0.56), (0.74, 0.68), (0.60, 0.74), (0.36, 0.74), (0.24, 0.69), (0.16, 0.60), (0.13, 0.50)]
    hull = poly(top + bot)
    neck = line([(0.79, 0.52), (0.815, 0.40), (0.84, 0.31)], 0.042)
    curl = line([(0.13, 0.46), (0.11, 0.34), (0.135, 0.28), (0.16, 0.30)], 0.03)
    headm = poly([(0.815, 0.27), (0.85, 0.215), (0.88, 0.215), (0.905, 0.25), (0.875, 0.255), (0.90, 0.275), (0.86, 0.285), (0.835, 0.32)])
    crest = poly([(0.815, 0.27), (0.80, 0.22), (0.83, 0.245), (0.835, 0.20), (0.85, 0.22)])
    cv.shape(union(hull, neck, curl, headm, crest), wood, bevel=0.016, gloss=0.25, shadow=0.35)
    cv.mul(lines([((0.16 + 0.02 * k, 0.665 + 0.025 * k), (0.78 - 0.02 * k, 0.665 + 0.025 * k)) for k in range(3)], 0.005) * hull, 0.35)
    D(cv, ell(0.872, 0.238, 0.008), '#f0d040')
    shc = ['#c03028', '#e8c040', '#f0ece0', '#2a5aa0']
    for i in range(8):
        x = 0.30 + i * 0.057
        cv.shape(ell(x, 0.625, 0.031), shc[i % 4], bevel=0.012, gloss=0.4, shadow=0.25, outline=0.55)
        D(cv, ell(x, 0.625, 0.009), '#8a8a8a', gloss=0.8)
    # bow wave and foreground crests
    cv.over('#ffffff', blur(poly([(0.66, 0.74), (0.88, 0.70), (0.92, 0.76), (0.70, 0.77)]), 0.012) * 0.7)
    cv.over('#2c4a5c', band(0.735, 1.06) * np.clip((YN - 0.735) / 0.02, 0, 1) * 0.6)
    n = noise(cv.rng, 24, 2)
    cv.add('#ffffff', np.clip((n - 0.62) * 4, 0, 1) * band(0.75, 1.06) * 0.6)
    return fin(cv, 'jade')


def hz_dhow():
    cv = Canvas(5108)
    sky2(cv, '#2e7fd0', '#dff2f8', horizon=0.60, clouds=0.25, sun=(0.86, 0.14, 0.045, '#fffbe0'))
    cv.shape(band(0.575, 0.605), '#e6d4a0', bevel=0, shadow=0, outline=0, gloss=0)
    for x in (0.05, 0.10, 0.15, 0.24, 0.80, 0.88, 0.95) + ((-0.18, -0.10, 1.05, 1.15) if WIDE else ()):
        K.tree(cv, x, 0.59, 0.10 + 0.03 * ((int(x * 100) % 3) / 2.0), 'palm', leaf='#2a6a4a', trunk='#6a5030')
    K.sea(cv, '#18b0b8', 0.60, waves=0.5)
    hullc = '#b8803c'
    # raked mast, long lateen yard, triangular sail
    cv.shape(line([(0.52, 0.68), (0.47, 0.16)], 0.016), '#5a3c20', bevel=0.005, shadow=0.2)
    sail = poly(bez((0.14, 0.52), (0.42, 0.66), (0.76, 0.62), 12) + [(0.86, 0.10)])
    cv.shape(sail, vgrad('#f6e6c0', '#d8b880', 0.1, 0.62), bevel=0.025, depth=0.8, gloss=0.15, shadow=0.35)
    cv.mul(lines([((0.84 - k * 0.12, 0.13 + k * 0.05), (0.74 - k * 0.15, 0.60 + k * 0.0)) for k in range(1, 5)], 0.004) * sail, 0.18)
    cv.shape(line([(0.11, 0.53), (0.885, 0.075)], 0.016), '#5a3c20', bevel=0.005, shadow=0.25)
    hull = poly([(0.09, 0.60), (0.22, 0.665), (0.60, 0.675), (0.80, 0.615), (0.865, 0.56), (0.85, 0.72), (0.62, 0.765), (0.30, 0.755), (0.17, 0.705)])
    cv.shape(hull, hullc, bevel=0.018, gloss=0.3, shadow=0.35)
    D(cv, poly([(0.09, 0.60), (0.22, 0.665), (0.60, 0.675), (0.80, 0.615), (0.865, 0.56), (0.862, 0.59), (0.80, 0.645), (0.60, 0.70), (0.22, 0.69)]),
      '#e8c890', bevel=0.004)
    D(cv, rect(0.70, 0.60, 0.86, 0.63) * hull, '#7a4a20', bevel=0.004)
    cv.over('#ffffff', blur(poly([(0.12, 0.70), (0.30, 0.76), (0.20, 0.79), (0.06, 0.74)]), 0.012) * 0.7)
    return fin(cv, 'jade')


def hz_intelligencer():
    cv = Canvas(5109)
    cv.fill('#0c0a0c')
    texture(cv, 0.3, 5)
    lightpool(cv, 0.78, 0.46, 0.85, '#ff9a3a', 0.45)
    cv.mul(lines([((x, 0), (x, 0.74)) for x in np.arange(0.1, 1.0, 0.16)], 0.006), 0.3)
    cv.over(vgrad('#4a2c16', '#1e120a', 0.74, 1.0), band(0.74, 1.06))
    lightpool(cv, 0.72, 0.80, 0.4, '#ffa040', 0.35)
    black = '#1c1a22'
    # sleeves and doublet
    limb(cv, [(0.20, 0.52), (0.29, 0.71), (0.45, 0.66)], 0.075, black, gloss=0.4)
    limb(cv, [(0.55, 0.52), (0.62, 0.71), (0.66, 0.62)], 0.075, black, gloss=0.4)
    cv.shape(union(poly([(0.17, 0.47), (0.57, 0.47), (0.61, 0.76), (0.13, 0.76)]), ell(0.21, 0.50, 0.06, 0.05), ell(0.53, 0.50, 0.06, 0.05)),
             black, bevel=0.03, gloss=0.5, shadow=0.3)
    for y in (0.52, 0.58, 0.64, 0.70):
        D(cv, ell(0.37, y, 0.009), '#d8a848', gloss=0.8)
    ruff = union(ell(0.37, 0.44, 0.15, 0.052), ells([(0.37 + 0.15 * math.cos(a), 0.44 + 0.052 * math.sin(a), 0.018, 0.016)
                                                     for a in np.linspace(0, 2 * math.pi, 22, endpoint=False)]))
    cv.shape(ruff, '#f6f2e8', bevel=0.016, gloss=0.3, shadow=0.35)
    cv.mul(lines([((0.37 + 0.06 * math.cos(a), 0.44 + 0.02 * math.sin(a)), (0.37 + 0.16 * math.cos(a), 0.44 + 0.056 * math.sin(a)))
                  for a in np.linspace(0, 2 * math.pi, 22, endpoint=False)], 0.004) * ruff, 0.3)
    cv.shape(union(ell(0.37, 0.25, 0.07, 0.045), ell(0.315, 0.29, 0.022, 0.05), ell(0.425, 0.29, 0.022, 0.05)), '#3a2214', bevel=0.016, gloss=0.3, shadow=0.2)
    cv.shape(ell(0.37, 0.32, 0.064, 0.08), '#e6b890', bevel=0.03, gloss=0.2, shadow=0.15)
    cv.shape(union(poly([(0.335, 0.36), (0.405, 0.36), (0.39, 0.415), (0.37, 0.45), (0.35, 0.415)]),
                   line([(0.335, 0.352), (0.37, 0.345), (0.405, 0.352)], 0.014)), '#3a2214', bevel=0.008, gloss=0.2, shadow=0.1, outline=0.4)
    D(cv, lines([((0.343, 0.312), (0.36, 0.318)), ((0.38, 0.318), (0.397, 0.312))], 0.007), '#2a1608')
    # the letter, lit by the candle
    letter = rot(rect(0.44, 0.52, 0.66, 0.68), 10, 0.55, 0.60)
    cv.shape(letter, '#f2e6c4', bevel=0.006, gloss=0.2, shadow=0.35)
    cv.mul(rot(lines([((0.47, y), (0.63 - (y * 37 % 0.05), y)) for y in np.arange(0.55, 0.66, 0.022)], 0.006), 10, 0.55, 0.60) * letter, 0.4)
    for (x, y) in ((0.455, 0.655), (0.66, 0.60)):
        cv.shape(ell(x, y, 0.026, 0.022), '#e0b088', bevel=0.01, shadow=0.15, outline=0.45, ow=0.005)
    # cipher sheet and broken seal on the table
    sheet = rot(rect(0.10, 0.80, 0.38, 0.95), 5, 0.24, 0.875)
    cv.shape(sheet, '#e6d8b6', bevel=0.006, gloss=0.1, shadow=0.35)
    sym = Z()
    for j in range(3):
        for i in range(6):
            x, y = 0.13 + i * 0.042, 0.83 + j * 0.04
            k = (i * 7 + j * 3) % 4
            if k == 0:
                m = ring(x, y, 0.009, 0.009, 0.005)
            elif k == 1:
                m = lines([((x - 0.01, y - 0.01), (x + 0.01, y + 0.01)), ((x - 0.01, y + 0.01), (x + 0.01, y - 0.01))], 0.005)
            elif k == 2:
                m = lines([((x - 0.01, y + 0.01), (x, y - 0.01)), ((x, y - 0.01), (x + 0.01, y + 0.01))], 0.005)
            else:
                m = lines([((x, y - 0.012), (x, y + 0.012)), ((x - 0.008, y), (x + 0.008, y))], 0.005)
            sym = union(sym, m)
    cv.over('#2a1a10', rot(sym, 5, 0.24, 0.875) * sheet * 0.85)
    for (dx, a0, a1) in ((-0.008, 90, 270), (0.012, 270, 450)):
        cv.shape(pie(0.55 + dx, 0.86, 0.04, a0, a1), '#b81c1c', bevel=0.012, gloss=0.6, shadow=0.35, outline=0.5)
    # candle
    cv.shape(ell(0.80, 0.74, 0.075, 0.022), '#c8a048', bevel=0.01, gloss=0.7, shadow=0.3)
    cv.shape(rect(0.775, 0.52, 0.825, 0.735), '#f2e8cc', bevel=0.012, gloss=0.3, shadow=0.2)
    K.flame(cv, 0.80, 0.52, 0.10)
    return fin(cv, 'jade')


def hz_survey_party():
    cv = Canvas(5110)
    sky2(cv, '#3f86d0', '#d6ecf8', horizon=0.72, clouds=0.4)
    K.hills(cv, 0.66, '#8ab0b8', 0.03)
    K.hills(cv, 0.71, '#7aa070', 0.03)
    hill = poly([(XL, 0.69), (0.20, 0.675), (0.52, 0.715), (0.74, 0.80), (XR, 0.92), (XR, 1.06), (XL, 1.06)], soft=1.5)
    cv.over(vgrad('#9ab850', '#4a7a30', 0.68, 1.0), hill)
    cv.mul(sub(shift(hill, 0, -0.006), hill), 0.4)
    grass(cv, 0.74, 1.0, '#6a9a40', n=10, h=0.03)
    brass, khaki = '#d6a640', '#b8a070'
    # porter with the measuring staff, lower right
    Pp = dict(h=(0.79, 0.57), n=(0.79, 0.61), p=(0.79, 0.715), dir=-1, l2=[(0.775, 0.77), (0.77, 0.835)], l1=[(0.80, 0.77), (0.80, 0.835)],
              a1=[(0.83, 0.67), (0.865, 0.63)])
    fig(cv, Pp, 0.30, '#ece6d6', legc='#8a7a5a', skin='#a86a3c')
    cv.shape(ell(0.79, 0.555, 0.03, 0.02) * band(0, 0.565), '#e8e0d0', bevel=0.006, shadow=0, outline=0.4)
    staff = rect(0.857, 0.40, 0.875, 0.85)
    cv.shape(staff, '#f4f0e6', bevel=0.004, shadow=0.2, outline=0.5)
    cv.over('#c0302a', rects([(0.857, 0.40 + k * 0.09, 0.875, 0.445 + k * 0.09) for k in range(5)]) * staff)
    cv.shape(ell(0.866, 0.63, 0.017), '#a86a3c', bevel=0.006, shadow=0.1, outline=0.45, ow=0.005)
    # tripod and theodolite
    thin(cv, lines([((0.50, 0.49), (0.39, 0.71)), ((0.50, 0.49), (0.61, 0.725))], 0.018), '#8a5a30')
    thin(cv, line([(0.50, 0.49), (0.515, 0.735)], 0.016), '#6a4424')
    cv.shape(rrect(0.43, 0.46, 0.57, 0.50, 0.01), darken(brass, 0.1), bevel=0.01, gloss=0.6, shadow=0.25)
    cv.shape(union(rect(0.445, 0.36, 0.465, 0.47), rect(0.535, 0.36, 0.555, 0.47)), brass, bevel=0.006, gloss=0.7, shadow=0.2)
    cv.shape(ell(0.555, 0.385, 0.045), darken(brass, 0.05), bevel=0.012, gloss=0.6, shadow=0.2)
    D(cv, ring(0.555, 0.385, 0.033, 0.033, 0.006), darken(brass, 0.4))
    tube = union(line([(0.36, 0.39), (0.62, 0.36)], 0.042), line([(0.60, 0.362), (0.665, 0.355)], 0.056))
    cv.shape(tube, brass, bevel=0.014, gloss=0.8, shadow=0.3)
    D(cv, line([(0.50, 0.375), (0.50, 0.376)], 0.05), darken(brass, 0.3))
    # surveyor bent to the eyepiece
    P = dict(h=(0.325, 0.375), n=(0.29, 0.41), p=(0.21, 0.52), dir=1,
             a2=[(0.31, 0.49), (0.38, 0.44)], l2=[(0.17, 0.61), (0.15, 0.70)], l1=[(0.24, 0.61), (0.25, 0.695)],
             a1=[(0.34, 0.50), (0.43, 0.47)])

    def mid():
        cv.shape(union(ell(0.32, 0.345, 0.062, 0.05) * band(0, 0.355), ell(0.32, 0.352, 0.085, 0.018)), '#ece4cc', bevel=0.012, gloss=0.4,
                 shadow=0.15, outline=0.5)
    fig(cv, P, 0.46, khaki, legc='#8a7450', skin='#e0a880', feet='#4a3020', mid=mid)
    return fin(cv, 'jade')


def hz_bolt_action_rifleman():
    cv = Canvas(5111)
    sky2(cv, '#c4b08a', '#efe4c8', '#fbf4e2', horizon=0.72, clouds=0.3)
    K.hills(cv, 0.71, '#b8a07a', 0.02)
    ground(cv, 0.74, '#c8aa78', tex=0.25)
    for x in (0.12, 0.86):
        cv.shape(union(ell(x, 0.76, 0.05, 0.03), ell(x + 0.04, 0.75, 0.035, 0.025)), '#7a7a48', bevel=0.012, shadow=0.2)
    khaki, olive, leather = '#b09a62', '#6e6a40', '#6a4424'
    skin = '#d8a074'

    def rifle():
        r = line([(0.255, 0.475), (0.40, 0.445)], 0.05)
        stock = union(r, line([(0.40, 0.445), (0.70, 0.40)], 0.03))
        cv.shape(stock, '#7a4a28', bevel=0.01, gloss=0.4, shadow=0.3)
        cv.shape(line([(0.40, 0.425), (0.92, 0.37)], 0.016), '#3a3a42', bevel=0.005, gloss=0.6, shadow=0.25)
        cv.shape(rrect(0.40, 0.41, 0.50, 0.44, 0.006), '#4a4a52', bevel=0.006, gloss=0.6, shadow=0.15)
        cv.shape(line([(0.43, 0.418), (0.43, 0.385)], 0.012), '#5a5a62', bevel=0.004, gloss=0.8, shadow=0.15)
        cv.shape(ell(0.43, 0.38, 0.013), '#6a6a72', bevel=0.006, gloss=0.8, shadow=0.1)

    def mid():
        band_ = line([(0.30, 0.42), (0.37, 0.58)], 0.032)
        cv.shape(band_, leather, bevel=0.008, gloss=0.3, shadow=0.15, outline=0.45)
        cv.over('#e8c860', lines([((0.31 + k * 0.012, 0.44 + k * 0.026), (0.322 + k * 0.012, 0.44 + k * 0.026)) for k in range(5)], 0.01) * band_)
        cv.shape(rect(0.28, 0.58, 0.40, 0.61), leather, bevel=0.006, shadow=0, outline=0.4)
        hat = union(ell(0.385, 0.29, 0.095, 0.022), ell(0.385, 0.27, 0.05, 0.04) * band(0, 0.29), poly([(0.31, 0.29), (0.33, 0.22), (0.35, 0.29)]))
        cv.shape(hat, '#8a7448', bevel=0.012, gloss=0.2, shadow=0.15, outline=0.5)
        D(cv, rect(0.335, 0.272, 0.435, 0.284), '#4a3a24')
        rifle()
    P = dict(h=(0.385, 0.33), n=(0.36, 0.40), p=(0.31, 0.65), dir=1,
             a2=[(0.48, 0.50), (0.60, 0.415)], l2=[(0.33, 0.885), (0.16, 0.89)], l1=[(0.50, 0.68), (0.49, 0.885)],
             a1=[(0.36, 0.52), (0.435, 0.405)])
    fig(cv, P, 0.62, khaki, legc=olive, skin=skin, feet='#3a2a1a', mid=mid)
    for (x0, x1) in ((0.465, 0.505), (0.15, 0.20)):
        pass
    D(cv, lines([((0.475, 0.80), (0.505, 0.80)), ((0.475, 0.84), (0.505, 0.84))], 0.008), darken(olive, 0.3))
    return fin(cv, 'jade')


def hz_vaudeville_troupe():
    cv = Canvas(5112)
    cv.fill(vgrad('#3a1418', '#160606', 0, 0.8))
    lightpool(cv, 0.5, 0.56, 0.55, '#ffc070', 0.45)
    floor = band(0.80, 1.06)
    cv.over(vgrad('#8a5a30', '#4a2a14', 0.80, 1.0), floor)
    cv.mul(lines([((0.5 + (x - 0.5) * 0.4, 0.80), (x, 1.02)) for x in np.arange(-0.4, 1.5, 0.12)], 0.004) * floor, 0.35)
    lightpool(cv, 0.5, 0.86, 0.38, '#ffd890', 0.4)
    # dancers
    man = dict(h=(0.37, 0.33), n=(0.37, 0.395), p=(0.36, 0.61), dir=-1, a2=[(0.43, 0.47), (0.50, 0.49)],
               l2=[(0.40, 0.73), (0.42, 0.865)], l1=[(0.32, 0.73), (0.29, 0.865)], a1=[(0.28, 0.46), (0.23, 0.53)])

    def mmid():
        tor = torso_m(man['n'], man['p'], 0.62 * 0.2, 0.62 * 0.16)
        cv.over('#c0303a', rects([(0.30 + k * 0.03, 0.3, 0.315 + k * 0.03, 0.7) for k in range(6)]) * tor * 0.9)
        cv.shape(union(ell(0.37, 0.278, 0.085, 0.02), rect(0.325, 0.235, 0.415, 0.28)), '#e8c870', bevel=0.008, gloss=0.4, shadow=0.15, outline=0.5)
        D(cv, rect(0.325, 0.258, 0.415, 0.272), '#1e1a20')
        thin(cv, line([(0.23, 0.53), (0.17, 0.86)], 0.012), '#1e1a20')
        D(cv, ell(0.23, 0.525, 0.012), '#f0ece0')
    fig(cv, man, 0.62, '#f0e6c8', legc='#2a2a3a', skin='#e8b890', feet='#1a1a1a', mid=mmid)
    wom = dict(h=(0.625, 0.31), n=(0.625, 0.37), p=(0.62, 0.58), dir=1, a2=[(0.56, 0.46), (0.505, 0.49)],
               l2=[(0.61, 0.72), (0.60, 0.865)], l1=[(0.72, 0.53), (0.84, 0.46)], a1=[(0.70, 0.31), (0.74, 0.21)])
    dress = '#e8bc4c'

    def wmid():
        sk = poly([(0.575, 0.53), (0.67, 0.53), (0.76, 0.58), (0.72, 0.66), (0.66, 0.63), (0.62, 0.68), (0.57, 0.65), (0.53, 0.67)])
        cv.shape(sk, dress, bevel=0.014, gloss=0.5, shadow=0.2)
        sp = np.clip((noise(cv.rng, 60, 1) - 0.62) * 6, 0, 1)
        cv.add('#fff8d8', sp * union(sk, torso_m(wom['n'], wom['p'], 0.12, 0.1)) * 0.9)
        cv.shape(union(ell(0.625, 0.285, 0.06, 0.045) * band(0, 0.30), ell(0.585, 0.315, 0.02, 0.035), ell(0.665, 0.315, 0.02, 0.035)), '#2a1a14', bevel=0.012, shadow=0, outline=0.45)
        D(cv, rect(0.565, 0.272, 0.685, 0.283), '#e8bc4c', gloss=0.6)
        cv.shape(rot(ell(0.66, 0.235, 0.012, 0.04), -30, 0.66, 0.235), '#f4f0f0', bevel=0.006, shadow=0, outline=0.3)
    fig(cv, wom, 0.62, dress, legc='#f0c8a8', skin='#f0c0a0', feet='#c03040', mid=wmid)
    # footlights
    for x in np.arange(XMIN + 0.04, XMAX, 0.11):
        cv.glow(ell(x, 0.94, 0.03, 0.012), '#ffd070', 0.05, 0.9)
        cv.shape(ell(x, 0.94, 0.022, 0.012), '#fff0b0', bevel=0.006, gloss=0.8, shadow=0, outline=0.3)
    # red curtains with gold fringe
    folds = 0.82 + 0.18 * np.sin(XN * 90)
    red = np.clip(C('#b81c24')[None, None, :] * folds[..., None], 0, 1)
    for sgn in (-1, 1):
        if sgn < 0:
            m = poly([(XL, 0), (0.22, 0), (0.18, 0.40), (0.11, 0.62), (0.16, 1.06), (XL, 1.06)], soft=1.2)
        else:
            m = poly([(XR, 0), (0.78, 0), (0.82, 0.40), (0.89, 0.62), (0.84, 1.06), (XR, 1.06)], soft=1.2)
        cv.shape(m, red, bevel=0.03, gloss=0.3, shadow=0.45, grad=0.25)
        tx = 0.12 if sgn < 0 else 0.88
        cv.shape(ell(tx, 0.62, 0.03, 0.02), '#e8b848', bevel=0.01, gloss=0.8, shadow=0.2)
    val = union(band(0, 0.10), ells([(x, 0.10, 0.07, 0.04) for x in np.arange(XMIN - 0.03, XMAX + 0.1, 0.14)]))
    cv.shape(val, red, bevel=0.025, gloss=0.3, shadow=0.45)
    fringe = sub(union(band(0, 0.13), ells([(x, 0.10, 0.07, 0.055) for x in np.arange(XMIN - 0.03, XMAX + 0.1, 0.14)])), val)
    cv.shape(fringe * band(0.06, 0.2), '#e8b848', bevel=0.006, gloss=0.7, shadow=0.2, outline=0.3)
    return fin(cv, 'jade')


def hz_mountain_infantry():
    cv = Canvas(5113)
    sky2(cv, '#2a6ad0', '#d4eaf8', horizon=0.66, clouds=0.2)
    K.mountains(cv, 0.68, '#8a9ab0', n=4, height=0.40)
    ridge = poly([(XL, 1.06), (XL, 0.86), (0.10, 0.83), (0.30, 0.785), (0.52, 0.715), (0.78, 0.63), (0.90, 0.62), (XR, 0.60), (XR, 1.06)], soft=1.0)
    cv.shape(ridge, vgrad('#7a7a80', '#3a3a42', 0.6, 1.0), bevel=0.03, gloss=0.1, shadow=0.3)
    cv.mul(lines([((0.2, 0.86), (0.36, 0.95)), ((0.52, 0.76), (0.64, 0.9)), ((0.78, 0.68), (0.86, 0.82))], 0.008) * ridge, 0.35)
    cv.over('#f4f8fc', ells([(0.06, 0.88, 0.07, 0.015), (0.62, 0.72, 0.05, 0.012), (0.93, 0.65, 0.06, 0.012)], soft=1.2) * ridge * 0.9)
    unif = '#5a6a52'
    rope = '#c8a060'

    def mid():
        cv.shape(rot(ring(0.47, 0.47, 0.06, 0.09, 0.018), -25, 0.47, 0.47), rope, bevel=0.006, gloss=0.3, shadow=0.2, outline=0.5)
        hat = union(ell(0.51, 0.265, 0.075, 0.018), poly([(0.465, 0.27), (0.48, 0.20), (0.54, 0.20), (0.555, 0.27)]))
        cv.shape(hat, '#4a5a44', bevel=0.012, gloss=0.2, shadow=0.15, outline=0.5)
        D(cv, rect(0.47, 0.245, 0.55, 0.258), '#2a2a24')
        cv.shape(rot(ell(0.455, 0.20, 0.012, 0.05), 25, 0.455, 0.22), '#f4f0e8', bevel=0.006, shadow=0, outline=0.4)
    # rifle slung across the back
    cv.shape(line([(0.37, 0.18), (0.52, 0.60)], 0.02), '#3a2a1c', bevel=0.006, gloss=0.4, shadow=0.25)
    P = dict(h=(0.51, 0.30), n=(0.49, 0.37), p=(0.44, 0.58), dir=1,
             a2=[(0.38, 0.50), (0.36, 0.60)], l2=[(0.37, 0.69), (0.33, 0.78)], l1=[(0.55, 0.57), (0.585, 0.685)],
             a1=[(0.60, 0.42), (0.69, 0.40)])
    fig(cv, P, 0.62, unif, legc='#4a5644', skin='#e0a880', feet='#2a2420', mid=mid)
    thin(cv, line([(0.69, 0.395), (0.76, 0.63)], 0.016), '#8a6a44')
    cv.shape(union(line([(0.64, 0.39), (0.73, 0.40)], 0.018), poly([(0.64, 0.38), (0.62, 0.42), (0.655, 0.40)])), '#9aa4b0', bevel=0.005,
             gloss=0.8, shadow=0.25, outline=0.5)
    cv.shape(ell(0.69, 0.40, 0.026), '#e0a880', bevel=0.01, shadow=0.1, outline=0.45, ow=0.005)
    return fin(cv, 'jade')


def hz_air_freighter():
    cv = Canvas(5114)
    sky2(cv, '#5e6eb0', '#f8c8a0', '#ffe6d0', horizon=0.70, clouds=0.3, sun=(0.88, 0.62, 0.05, '#ffd8a0'))
    cv.shape(union(rect(0.94, 0.48, 0.97, 0.70), rect(0.925, 0.45, 0.985, 0.49)), '#5a5a70', bevel=0.004, shadow=0, outline=0.3)
    ground(cv, 0.70, '#8a8a90', tex=0.12)
    cv.over('#e8c840', line([(XL, 0.86), (XR, 0.82)], 0.008) * 0.8)
    white, grey = '#eef0f4', '#9aa2ae'
    # tail fin, far wing and engines
    cv.shape(poly([(0.74, 0.46), (0.83, 0.20), (0.89, 0.20), (0.90, 0.47)]), white, bevel=0.014, gloss=0.4, shadow=0.25)
    D(cv, poly([(0.81, 0.27), (0.835, 0.21), (0.885, 0.21), (0.89, 0.27)]), '#2a5aa8', bevel=0.006)
    for (x, y, k) in ((0.53, 0.60, 0.25),):
        cv.shape(rrect(x - 0.06, y - 0.022, x + 0.06, y + 0.022, 0.02), darken(white, k), bevel=0.012, gloss=0.4, shadow=0.15)
    # landing gear
    for (x, y) in ((0.22, 0.73), (0.48, 0.735), (0.55, 0.735), (0.62, 0.735)):
        thin(cv, line([(x, 0.58), (x, y - 0.02)], 0.012), '#5a5a62')
        cv.shape(ell(x, y, 0.025), '#1e1e22', bevel=0.01, gloss=0.3, shadow=0.3)
    fus = union(rrect(0.24, 0.42, 0.92, 0.58, 0.07), poly([(0.86, 0.43), (0.94, 0.45), (0.94, 0.49), (0.86, 0.56)]))
    cv.shape(fus, vgrad(white, '#c8ced8', 0.42, 0.58), bevel=0.03, gloss=0.5, shadow=0.35)
    cv.shape(ell(0.40, 0.43, 0.15, 0.045) * band(0, 0.44), white, bevel=0.016, gloss=0.5, shadow=0.15)
    D(cv, rect(0.24, 0.49, 0.90, 0.505) * fus, '#2a5aa8', bevel=0.004)
    D(cv, rects([(0.29 + i * 0.05, 0.455, 0.305 + i * 0.05, 0.47) for i in range(12)]) * fus, '#2a3240', bevel=0.003)
    cv.shape(poly([(0.40, 0.55), (0.66, 0.56), (0.70, 0.59), (0.44, 0.585)]), grey, bevel=0.008, gloss=0.4, shadow=0.2)
    for (x, y) in ((0.46, 0.625), (0.60, 0.63)):
        cv.shape(rrect(x - 0.065, y - 0.026, x + 0.065, y + 0.026, 0.024), white, bevel=0.012, gloss=0.6, shadow=0.25)
        D(cv, ell(x - 0.062, y, 0.012, 0.022), '#2a2e36', outline=0.3)
    cv.shape(poly([(0.84, 0.47), (0.95, 0.44), (0.95, 0.46), (0.86, 0.49)]), grey, bevel=0.004, gloss=0.3, shadow=0.15)
    # open cargo door: dark interior and the nose visor swung up
    cv.shape(ell(0.25, 0.50, 0.03, 0.078), '#2a2a30', bevel=0.01, depth=-1.0, shadow=0, gloss=0)
    nose = union(rrect(0.13, 0.42, 0.30, 0.58, 0.07) * rect(0, 0, 0.255, 1), ell(0.255, 0.43, 0.04, 0.02) * rect(0, 0, 0.255, 1))
    cv.shape(rot(nose, -42, 0.255, 0.42), white, bevel=0.025, gloss=0.6, shadow=0.35)
    D(cv, rot(rect(0.15, 0.448, 0.20, 0.465), -42, 0.255, 0.42), '#2a3240', bevel=0.003)
    # orange loader with a netted pallet
    for k in (0, 1):
        thin(cv, line([(0.03 + 0.17 * k, 0.70), (0.20 - 0.17 * k, 0.56)], 0.012), '#4a4a50')
    cv.shape(rect(0.02, 0.69, 0.22, 0.73), '#e8802a', bevel=0.01, gloss=0.4, shadow=0.3)
    for x in (0.05, 0.18):
        cv.shape(ell(x, 0.745, 0.018), '#1e1e22', bevel=0.008, shadow=0.2)
    cv.shape(rect(0.03, 0.535, 0.24, 0.565), '#f0902c', bevel=0.01, gloss=0.4, shadow=0.3)
    pal = rect(0.08, 0.44, 0.20, 0.535)
    cv.shape(pal, '#c8a070', bevel=0.012, gloss=0.2, shadow=0.3)
    cv.mul(union(lines([((0.08 + k * 0.03, 0.44), (0.08 + k * 0.03, 0.535)) for k in range(1, 4)], 0.005),
                 lines([((0.08, 0.44 + k * 0.03), (0.20, 0.44 + k * 0.03)) for k in range(1, 3)], 0.005)) * pal, 0.45)
    return fin(cv, 'jade')


def hz_networked_infantry():
    cv = Canvas(5115)
    sky2(cv, '#16243a', '#c8966a', '#e0b890', horizon=0.74, clouds=0.25)
    K.hills(cv, 0.73, '#6a5a48', 0.02)
    ground(cv, 0.76, '#a88a5a', tex=0.2)
    cyan = '#5ff0ff'
    # holographic map overlay
    pan = poly([(0.56, 0.12), (0.92, 0.17), (0.92, 0.52), (0.56, 0.49)])
    cv.add('#1a6a8a', pan * 0.35)
    grid = union(lines([((0.56 + k * 0.06, 0.12 + k * 0.0083), (0.56 + k * 0.06, 0.49 + k * 0.005)) for k in range(7)], 0.003),
                 lines([((0.56, 0.12 + k * 0.062), (0.92, 0.17 + k * 0.058)) for k in range(7)], 0.003))
    cv.add(cyan, grid * pan * 0.35)
    cv.add(cyan, arc(0.72, 0.34, 0.10, 0.06, 0, 360, 0.004) * 0.5 + arc(0.72, 0.34, 0.055, 0.032, 0, 360, 0.004) * 0.5)
    X.network(cv, [(0.62, 0.22), (0.72, 0.34), (0.86, 0.26), (0.84, 0.44), (0.65, 0.42)], [(0, 1), (1, 2), (1, 3), (1, 4), (0, 4)], col=cyan,
              node=0.014, w=0.005)
    cv.add(cyan, ring(0.86, 0.26, 0.03, 0.03, 0.005) * 0.8)
    camo_n = noise(cv.rng, 18, 2)
    tan, green = '#b49a6a', '#4a5a3a'

    def camo(m, base):
        cv.shape(m, base, bevel=0.02, gloss=0.25, shadow=0.3)
        cv.over(green, np.clip((camo_n - 0.55) * 8, 0, 1) * m * 0.8)
        cv.over('#6a5038', np.clip((0.40 - camo_n) * 8, 0, 1) * m * 0.7)
    # far arm reaching to the handguard
    far_arm = line([(0.42, 0.52), (0.55, 0.64), (0.64, 0.61)], 0.075)
    camo(far_arm, darken(tan, 0.2))
    # torso and plate carrier
    tor = union(poly([(0.22, 0.47), (0.46, 0.47), (0.50, 1.0), (0.18, 1.0)]), ell(0.24, 0.50, 0.06, 0.045), ell(0.44, 0.50, 0.06, 0.045))
    camo(tor, tan)
    vest = poly([(0.25, 0.50), (0.44, 0.50), (0.47, 0.94), (0.22, 0.94)])
    cv.shape(vest, '#6e6648', bevel=0.016, gloss=0.2, shadow=0.15, outline=0.45)
    for x in (0.25, 0.32, 0.39):
        D(cv, rrect(x, 0.70, x + 0.06, 0.80, 0.01), '#5a5238', bevel=0.008, outline=0.4)
    D(cv, rect(0.36, 0.53, 0.40, 0.60), '#3a3a30', outline=0.4)
    cv.glow(ell(0.38, 0.545, 0.008), '#7fff9a', 0.012, 0.9)
    # head, helmet, flip-down display
    cv.shape(ell(0.36, 0.36, 0.07, 0.08), '#c08a60', bevel=0.03, gloss=0.2, shadow=0.2)
    helmet = union(ell(0.35, 0.325, 0.11, 0.095) * band(0, 0.34), rect(0.24, 0.32, 0.46, 0.35))
    camo(helmet, '#5a6040')
    cv.shape(line([(0.43, 0.30), (0.45, 0.355)], 0.016), '#2a2a2e', bevel=0.004, shadow=0.1, outline=0.4)
    disp = rrect(0.405, 0.35, 0.475, 0.385, 0.008)
    cv.glow(disp, cyan, 0.05, 1.0)
    cv.shape(disp, '#3ae0f4', bevel=0.006, gloss=0.9, shadow=0.15, outline=0.5)
    D(cv, rect(0.33, 0.405, 0.40, 0.415), '#2a2a2e')
    # rifle with an electronic sight, held at the ready
    gun = union(line([(0.22, 0.84), (0.50, 0.67)], 0.05), line([(0.50, 0.67), (0.80, 0.50)], 0.026), line([(0.44, 0.72), (0.46, 0.79)], 0.03))
    cv.shape(gun, '#24262a', bevel=0.01, gloss=0.5, shadow=0.35)
    sight = rot(rrect(0.44, 0.585, 0.56, 0.625, 0.008), 30, 0.50, 0.605)
    cv.shape(sight, '#3a3c42', bevel=0.008, gloss=0.6, shadow=0.25)
    cv.glow(ell(0.548, 0.575, 0.014), cyan, 0.025, 1.0)
    cv.shape(ell(0.548, 0.575, 0.012), '#9ff8ff', bevel=0.004, gloss=0.9, shadow=0, outline=0.4)
    near_arm = line([(0.24, 0.52), (0.27, 0.72), (0.43, 0.76)], 0.08)
    camo(near_arm, tan)
    for (x, y) in ((0.44, 0.76), (0.64, 0.61)):
        cv.shape(ell(x, y, 0.03), '#3a3428', bevel=0.012, shadow=0.1, outline=0.45, ow=0.005)
    return fin(cv, 'jade')


def hz_epidemic_response_team():
    cv = Canvas(5116)
    sky2(cv, '#6ab0e8', '#eef6fa', horizon=0.64, clouds=0.3)
    ground(cv, 0.64, '#c8c4b4', tex=0.18)
    # field tent with a red cross
    tent = poly([(0.06, 0.66), (0.14, 0.38), (0.50, 0.12), (0.86, 0.38), (0.94, 0.66)])
    cv.shape(tent, vgrad('#c4d4e0', '#9ab0c0', 0.12, 0.66), bevel=0.02, gloss=0.2, shadow=0.3)
    cv.mul(lines([((0.50, 0.12), (0.28, 0.66)), ((0.50, 0.12), (0.72, 0.66))], 0.006) * tent, 0.2)
    cv.shape(poly([(0.42, 0.66), (0.50, 0.40), (0.58, 0.66)]), '#3a4a5a', bevel=0.008, depth=-1, shadow=0, gloss=0)
    cv.shape(rrect(0.41, 0.17, 0.59, 0.35, 0.02), '#f6f8fa', bevel=0.01, gloss=0.3, shadow=0.15, outline=0.4)
    cv.shape(union(rect(0.475, 0.19, 0.525, 0.33), rect(0.43, 0.235, 0.57, 0.285)), '#d8282a', bevel=0.006, gloss=0.4, shadow=0, outline=0.3)
    suit, glove = '#f2f4f6', '#4a6ad8'

    def hood(hx, hy):
        cv.shape(ell(hx, hy, 0.062, 0.07), suit, bevel=0.025, gloss=0.4, shadow=0.15, outline=0.55)
        D(cv, rrect(hx - 0.05, hy - 0.025, hx + 0.05, hy + 0.006, 0.012), '#3a6aa0', gloss=0.9, outline=0.4)
        D(cv, ell(hx, hy + 0.03, 0.035, 0.022), '#b8d8f0', outline=0.35)
    # table and lab case
    thin(cv, lines([((0.44, 0.71), (0.42, 0.90)), ((0.66, 0.71), (0.68, 0.90))], 0.012), '#6a7480')
    cv.shape(rect(0.40, 0.69, 0.70, 0.72), '#8a96a4', bevel=0.008, gloss=0.3, shadow=0.3)
    cv.shape(rect(0.43, 0.48, 0.67, 0.57), '#3e5a78', bevel=0.012, gloss=0.4, shadow=0.25)
    scr = rect(0.46, 0.50, 0.58, 0.55)
    cv.glow(scr, '#7fe0ff', 0.02, 0.6)
    D(cv, scr, '#5ad0f0', gloss=0.8, outline=0.4)
    cv.shape(rect(0.43, 0.57, 0.67, 0.69), '#4a6a8a', bevel=0.012, gloss=0.4, shadow=0.25)
    D(cv, rect(0.45, 0.59, 0.65, 0.67), '#2a3442', depth=-1)
    for i in range(5):
        cv.shape(rect(0.465 + i * 0.035, 0.585, 0.485 + i * 0.035, 0.62), ['#d8282a', '#f2f2f2', '#e8c040', '#d8282a', '#f2f2f2'][i], bevel=0.004,
                 gloss=0.6, shadow=0.1, outline=0.4, ow=0.004)
    # worker on the right, bent over the case
    B = dict(h=(0.76, 0.40), n=(0.755, 0.46), p=(0.79, 0.67), dir=-1, a2=[(0.71, 0.56), (0.66, 0.62)], l2=[(0.82, 0.78), (0.82, 0.90)],
             l1=[(0.77, 0.78), (0.76, 0.90)], a1=[(0.73, 0.60), (0.67, 0.65)])
    fig(cv, B, 0.54, suit, legc='#e2e6ea', skin=suit, feet='#3a6aa0', glove=glove, head=False, mid=lambda: hood(0.76, 0.40))
    # worker on the left holding up a sample tube
    A = dict(h=(0.27, 0.36), n=(0.27, 0.42), p=(0.27, 0.66), dir=1, a2=[(0.20, 0.54), (0.22, 0.64)], l2=[(0.24, 0.78), (0.23, 0.90)],
             l1=[(0.30, 0.78), (0.31, 0.90)], a1=[(0.36, 0.52), (0.43, 0.44)])

    def amid():
        hood(0.27, 0.36)
        D(cv, rect(0.17, 0.50, 0.22, 0.52), '#d8282a', outline=0.3)
        cv.shape(rrect(0.425, 0.33, 0.445, 0.43, 0.008), '#e8f4fa', bevel=0.005, gloss=0.8, shadow=0.15, outline=0.5)
        D(cv, rect(0.425, 0.39, 0.445, 0.425), '#8ad0e0', outline=0.2)
        cv.shape(rect(0.42, 0.315, 0.45, 0.34), '#d8282a', bevel=0.004, gloss=0.6, shadow=0, outline=0.4)
    fig(cv, A, 0.56, suit, legc='#e2e6ea', skin=suit, feet='#3a6aa0', glove=glove, head=False, mid=amid)
    return fin(cv, 'jade')


ICONS = {
    'hz_houndsman': hz_houndsman,
    'hz_bonesetter': hz_bonesetter,
    'hz_sickle_swordsman': hz_sickle_swordsman,
    'hz_lyrist': hz_lyrist,
    'hz_tower_elephant': hz_tower_elephant,
    'hz_hydraulic_engineers': hz_hydraulic_engineers,
    'hz_longship': hz_longship,
    'hz_dhow': hz_dhow,
    'hz_intelligencer': hz_intelligencer,
    'hz_survey_party': hz_survey_party,
    'hz_bolt_action_rifleman': hz_bolt_action_rifleman,
    'hz_vaudeville_troupe': hz_vaudeville_troupe,
    'hz_mountain_infantry': hz_mountain_infantry,
    'hz_air_freighter': hz_air_freighter,
    'hz_networked_infantry': hz_networked_infantry,
    'hz_epidemic_response_team': hz_epidemic_response_team,
}

# ====================================================================== PROJECT helpers
def sun_disc(cv, cx, cy, r, inner='#fff6c8', outer='#f29a2c', glow=0.9):
    if glow:
        cv.glow(ell(cx, cy, r), '#ffb040', r * 0.8, glow)
    cv.over(rgrad(cx - r * 0.1, cy - r * 0.1, r * 1.05, inner, outer, 1.6), ell(cx, cy, r, soft=1.0))


def tricorn(cv, hx, hy, s, col='#1a1a1e'):
    m = union(poly([(hx - s * 0.11, hy - s * 0.055), (hx, hy - s * 0.11), (hx + s * 0.11, hy - s * 0.055), (hx, hy - s * 0.035)]),
              ell(hx, hy - s * 0.08, s * 0.06, s * 0.04))
    cv.shape(m, col, bevel=s * 0.02, gloss=0.3, shadow=0.1, outline=0.5)


def ship3(cv, cx, wl, L, hull='#4a3426', trim='#c8a050', sails=False):
    """Three-masted 18th-century ship at anchor (sails furled unless sails=True), bow to the right."""
    rig = Z()
    masts = [(cx - 0.28 * L, 0.78 * L), (cx + 0.02 * L, 0.92 * L), (cx + 0.30 * L, 0.80 * L)]
    for (mx, mh) in masts:
        rig = union(rig, line([(mx, wl - 0.05 * L), (cx + 0.62 * L, wl - 0.16 * L)], 0.0025), line([(mx, wl - mh), (cx - 0.5 * L, wl - 0.2 * L)], 0.0025))
    cv.over('#2a2420', rig * 0.7)
    for (mx, mh) in masts:
        cv.shape(rect(mx - 0.004, wl - mh, mx + 0.004, wl - 0.05 * L), '#3a2a1c', bevel=0.003, shadow=0.15, outline=0.3, ow=0.004)
        for k, f in enumerate((0.30, 0.55, 0.80)):
            y = wl - mh * f
            hw = L * (0.20 - 0.05 * k)
            if sails:
                cv.shape(poly([(mx - hw, y), (mx + hw, y), (mx + hw * 0.92, y + mh * 0.22), (mx - hw * 0.92, y + mh * 0.22)]), '#f2ead6',
                         bevel=0.01, gloss=0.1, shadow=0.2, outline=0.4)
            cv.shape(line([(mx - hw, y), (mx + hw, y)], 0.006), '#3a2a1c', bevel=0.002, shadow=0.1, outline=0.3, ow=0.004)
            if not sails:
                cv.shape(line([(mx - hw * 0.9, y + 0.006), (mx + hw * 0.9, y + 0.006)], 0.008), '#ece2c8', bevel=0.003, shadow=0, outline=0.3, ow=0.004)
    cv.shape(line([(cx + 0.46 * L, wl - 0.075 * L), (cx + 0.72 * L, wl - 0.2 * L)], 0.006), '#3a2a1c', bevel=0.002, shadow=0.1, outline=0.3, ow=0.004)
    h = poly([(cx - 0.50 * L, wl - 0.16 * L), (cx - 0.30 * L, wl - 0.11 * L), (cx + 0.36 * L, wl - 0.10 * L), (cx + 0.52 * L, wl - 0.14 * L),
              (cx + 0.42 * L, wl), (cx - 0.44 * L, wl)])
    cv.shape(h, hull, bevel=0.008, gloss=0.3, shadow=0.25)
    D(cv, band(wl - 0.10 * L, wl - 0.075 * L) * h, trim, bevel=0.003)
    cv.over('#ffffff', rects([(cx - 0.3 * L + i * 0.06 * L, wl - 0.065 * L, cx - 0.28 * L + i * 0.06 * L, wl - 0.05 * L) for i in range(11)]) * h * 0.3)
    cv.shape(poly([(cx - 0.5 * L, wl - 0.22 * L), (cx - 0.5 * L, wl - 0.16 * L), (cx - 0.42 * L, wl - 0.19 * L)]), '#c8302a', bevel=0.002, shadow=0, outline=0.3, ow=0.004)
    cv.over(hull, blur(rect(cx - 0.44 * L, wl, cx + 0.42 * L, wl + 0.04 * L), 0.006) * 0.35)


def pharaoh(cv, cx, cy, s, col='#d8884a', crown=True, beard=True, outline=0.5, shadow=0.35):
    """Front view of a colossal crowned pharaoh head (nemes + double crown). cy = face centre, s = scale."""
    stone = C(col)
    half = [(0.21, -0.28), (0.30, -0.10), (0.34, 0.04), (0.33, 0.10), (0.25, 0.16), (0.25, 0.42)]
    nem = poly([(cx - a * s, cy + b * s) for a, b in half] + [(cx + a * s, cy + b * s) for a, b in reversed(half)])
    cv.shape(nem, darken(col, 0.08), bevel=s * 0.04, gloss=0.15, shadow=shadow, outline=outline)
    cv.mul(lines([((cx - 0.4 * s, cy - 0.2 * s + k * 0.07 * s), (cx + 0.4 * s, cy - 0.2 * s + k * 0.07 * s)) for k in range(10)], s * 0.026) * nem, 0.25)
    if crown:
        cr = poly([(cx - 0.21 * s, cy - 0.25 * s), (cx - 0.18 * s, cy - 0.42 * s), (cx - 0.11 * s, cy - 0.45 * s), (cx - 0.10 * s, cy - 0.58 * s),
                   (cx - 0.05 * s, cy - 0.65 * s), (cx + 0.05 * s, cy - 0.65 * s), (cx + 0.10 * s, cy - 0.58 * s), (cx + 0.11 * s, cy - 0.45 * s),
                   (cx + 0.18 * s, cy - 0.42 * s), (cx + 0.21 * s, cy - 0.25 * s)])
        cv.shape(cr, lighten(col, 0.05), bevel=s * 0.05, gloss=0.2, shadow=shadow * 0.6, outline=outline)
        cv.mul(line([(cx - 0.19 * s, cy - 0.41 * s), (cx + 0.19 * s, cy - 0.41 * s)], s * 0.012), 0.3)
    face = ell(cx, cy, 0.155 * s, 0.215 * s)
    cv.shape(face, lighten(col, 0.1), bevel=s * 0.06, depth=1.2, gloss=0.2, shadow=0.2, outline=outline * 0.7)
    D(cv, rect(cx - 0.17 * s, cy - 0.28 * s, cx + 0.17 * s, cy - 0.22 * s), darken(col, 0.02), bevel=s * 0.015, outline=0.3)
    D(cv, poly([(cx - 0.02 * s, cy - 0.22 * s), (cx, cy - 0.31 * s), (cx + 0.02 * s, cy - 0.22 * s)]), lighten(col, 0.2), bevel=s * 0.01)
    for sx in (-1, 1):
        D(cv, ell(cx + sx * 0.068 * s, cy - 0.04 * s, 0.045 * s, 0.017 * s), darken(col, 0.55), bevel=s * 0.01)
        cv.mul(arc(cx + sx * 0.068 * s, cy - 0.06 * s, 0.05 * s, 0.025 * s, 200, 340, s * 0.012), 0.35)
    D(cv, poly([(cx - 0.02 * s, cy - 0.05 * s), (cx + 0.02 * s, cy - 0.05 * s), (cx + 0.035 * s, cy + 0.08 * s), (cx - 0.035 * s, cy + 0.08 * s)]),
      lighten(col, 0.2), bevel=s * 0.015)
    cv.mul(poly([(cx + 0.02 * s, cy - 0.05 * s), (cx + 0.035 * s, cy + 0.08 * s), (cx + 0.01 * s, cy + 0.08 * s)]), 0.25)
    D(cv, line([(cx - 0.055 * s, cy + 0.135 * s), (cx + 0.055 * s, cy + 0.135 * s)], s * 0.016), darken(col, 0.45))
    if beard:
        cv.shape(rrect(cx - 0.045 * s, cy + 0.19 * s, cx + 0.045 * s, cy + 0.40 * s, 0.01 * s), darken(col, 0.05), bevel=s * 0.02, gloss=0.15,
                 shadow=0.2, outline=outline * 0.8)
        cv.mul(lines([((cx - 0.045 * s, cy + 0.24 * s + k * 0.05 * s), (cx + 0.045 * s, cy + 0.24 * s + k * 0.05 * s)) for k in range(3)], s * 0.01), 0.3)


def colossus(cv, cx, base, s, col='#d0844a', head=True, keep=1.0):
    """Seated colossus (front view) of height s; keep < 1 shows only the lower part (dismantled)."""
    top_cut = base - s * keep
    clip = band(top_cut, 2)
    throne = rect(cx - 0.32 * s, base - 0.55 * s, cx + 0.32 * s, base)
    cv.shape(throne * clip, darken(col, 0.15), bevel=0.01, gloss=0.1, shadow=0.25, outline=0.4)
    legs = union(rect(cx - 0.17 * s, base - 0.30 * s, cx - 0.02 * s, base), rect(cx + 0.02 * s, base - 0.30 * s, cx + 0.17 * s, base),
                 rrect(cx - 0.19 * s, base - 0.38 * s, cx + 0.19 * s, base - 0.27 * s, 0.03 * s))
    body = union(poly([(cx - 0.16 * s, base - 0.38 * s), (cx + 0.16 * s, base - 0.38 * s), (cx + 0.20 * s, base - 0.64 * s), (cx - 0.20 * s, base - 0.64 * s)]),
                 rect(cx - 0.24 * s, base - 0.62 * s, cx - 0.17 * s, base - 0.36 * s), rect(cx + 0.17 * s, base - 0.62 * s, cx + 0.24 * s, base - 0.36 * s))
    cv.shape(union(legs, body) * clip, col, bevel=0.012, gloss=0.15, shadow=0.3, outline=0.45)
    cv.mul(rect(cx - 0.005 * s, base - 0.30 * s, cx + 0.005 * s, base) * clip, 0.4)
    if head and keep >= 1.0:
        pharaoh(cv, cx, base - 0.76 * s, s * 0.36, col, outline=0.4, shadow=0.2)
    if keep < 1.0:
        cv.shape(rect(cx - 0.3 * s, top_cut - 0.004, cx + 0.3 * s, top_cut + 0.012) * sub(union(throne, legs, body), Z()), lighten(col, 0.15), bevel=0, shadow=0, outline=0.3)


def numbered_block(cv, x, base, w, h, col='#d89050', seed=0):
    m = rect(x - w / 2, base - h, x + w / 2, base)
    cv.shape(m, col, bevel=0.008, gloss=0.15, shadow=0.3, outline=0.45)
    k = seed % 3
    marks = rects([(x - w * 0.25 + i * w * 0.14, base - h * 0.62, x - w * 0.19 + i * w * 0.14, base - h * 0.38) for i in range(2 + k)], soft=0.5)
    cv.over('#5a1e10', marks * 0.8)


def jeep(cv, cx, base, s, col='#ecece4', emblem='#2a6ad0', d=1):
    def P_(pts):
        return [(cx + d * a * s, base - b * s) for a, b in pts]
    body = poly(P_([(-0.5, 0.18), (-0.5, 0.52), (-0.1, 0.52), (0.02, 0.88), (0.32, 0.88), (0.36, 0.52), (0.5, 0.48), (0.5, 0.18)]))
    for x in (-0.3, 0.3):
        cv.shape(ell(cx + d * x * s, base - 0.14 * s, 0.14 * s), '#1e1e22', bevel=0.02, gloss=0.3, shadow=0.35)
        D(cv, ell(cx + d * x * s, base - 0.14 * s, 0.06 * s), '#8a8a90', gloss=0.6)
    cv.shape(body, col, bevel=0.015, gloss=0.4, shadow=0.3)
    D(cv, poly(P_([(0.06, 0.82), (0.28, 0.82), (0.31, 0.56), (0.0, 0.56)])), '#4a6a88', gloss=0.8, outline=0.35)
    D(cv, poly(P_([(-0.42, 0.82), (-0.06, 0.82), (-0.02, 0.56), (-0.42, 0.56)])), '#4a6a88', gloss=0.8, outline=0.35)
    cv.shape(ell(cx - d * 0.18 * s, base - 0.36 * s, 0.075 * s), emblem, bevel=0.006, gloss=0.5, shadow=0, outline=0.4)
    cv.shape(ell(cx - d * 0.55 * s, base - 0.38 * s, 0.1 * s, 0.13 * s), '#2a2a2e', bevel=0.01, shadow=0.2)


def aurora(cv, y0, amp, cols=('#40ff9a', '#a05aff'), strength=0.8, height=0.25, phase=0.0, freq=4.0):
    yc = y0 + amp * np.sin(XN * freq + phase) + amp * 0.5 * np.sin(XN * freq * 2.3 + phase * 1.7)
    d = YN - yc
    curtain = np.where(d < 0, np.exp(np.clip(d, -5, 0) / height), np.exp(-np.clip(d, 0, 5) / 0.012))
    r = noise(cv.rng, 40, 2)
    r = ndi.gaussian_filter(r, (30 * U / 384.0, 0.8 * U / 384.0))
    r = (r - r.min()) / max(1e-6, r.max() - r.min())
    m = np.clip(curtain * (0.25 + 1.2 * r) * strength, 0, 1)
    t = np.clip(-d / height, 0, 1)[..., None]
    col = C(cols[0]) * (1 - t) + C(cols[1]) * t
    cv.add(col, m)


def obs_dome(cv, cx, base, rx, col='#eef2f6', slit_ang=0.0, tube=True, ry=None):
    """White observatory: drum + dome with an open slit (slit_ang tilts it, degrees)."""
    ry = ry or rx * 0.9
    cv.shape(rect(cx - rx * 0.96, base - rx * 0.55, cx + rx * 0.96, base), darken(col, 0.06), bevel=0.012, gloss=0.3, shadow=0.35)
    dm = ell(cx, base - rx * 0.55, rx, ry) * band(-1, base - rx * 0.55 + 0.003)
    cv.shape(dm, col, bevel=rx * 0.3, depth=1.4, gloss=0.5, shadow=0.3)
    slit = rot(rect(cx - rx * 0.13, base - rx * 0.55 - ry * 1.1, cx + rx * 0.13, base - rx * 0.55), slit_ang, cx, base - rx * 0.55) * dm
    cv.shape(slit, '#10142a', bevel=0.006, depth=-1, gloss=0, shadow=0, outline=0.3)
    if tube:
        a = math.radians(slit_ang)
        tx, ty = cx - math.sin(a) * ry * 0.75, base - rx * 0.55 - math.cos(a) * ry * 0.75
        cv.shape(rot(rrect(cx - rx * 0.07, base - rx * 0.55 - ry * 0.95, cx + rx * 0.07, base - rx * 0.55 - ry * 0.4, 0.008), slit_ang, cx, base - rx * 0.55) * slit,
                 '#8a94a4', bevel=0.006, gloss=0.6, shadow=0, outline=0.3)
    cv.mul(line([(cx - rx * 0.96, base - rx * 0.56), (cx + rx * 0.96, base - rx * 0.56)], 0.006), 0.3)


def asteroid(cv, cx, cy, r, col='#8a7a68', seed_rot=0.0):
    pts = []
    for i in range(14):
        a = 2 * math.pi * i / 14 + seed_rot
        rr = r * (0.82 + 0.3 * cv.rng.random())
        pts.append((cx + rr * math.cos(a), cy + rr * 0.8 * math.sin(a)))
    m = poly(pts, soft=1.5)
    cv.shape(m, col, bevel=r * 0.5, depth=1.4, gloss=0.15, shadow=0.2)
    for _ in range(4):
        a, dd = cv.rng.random() * 6.28, cv.rng.random() * r * 0.55
        x, y, rr = cx + dd * math.cos(a), cy + dd * 0.8 * math.sin(a), r * (0.1 + 0.12 * cv.rng.random())
        cm = ell(x, y, rr, rr * 0.8) * m
        cv.mul(cm, 0.35)
        cv.add('#ffffff', sub(shift(cm, 0.006, 0.008), cm) * m * 0.2)
    return m


def seed_fill(cv, m, s=0.02, n=120, cols=('#8a5a2c', '#c8902c', '#5a3418', '#a83a2a', '#e8c870', '#2a2018', '#d8b890', '#6a7a2a')):
    """Fill mask m with a heap of small seeds of different shapes and colours."""
    ys, xs = np.where(m > 0.5)
    if len(xs) == 0:
        return
    x0, x1 = (xs.min() - X0) / float(U), (xs.max() - X0) / float(U)
    y0, y1 = ys.min() / float(U), ys.max() / float(U)
    groups = [[] for _ in cols]
    for _ in range(n):
        x, y = x0 + (x1 - x0) * cv.rng.random(), y0 + (y1 - y0) * cv.rng.random()
        r = s * (0.6 + 0.8 * cv.rng.random())
        groups[int(cv.rng.integers(0, len(cols)))].append((x, y, r, r * (0.55 + 0.4 * cv.rng.random())))
    cv.flat(m, '#3a2414', 1.0)
    for c, g in zip(cols, groups):
        if g:
            cv.shape(ells(g) * m, c, bevel=s * 0.5, gloss=0.5, shadow=0.25, outline=0.35, ow=0.004, grad=0)


# ====================================================================== PROJECTS (violet): icons and splashes
# --- Transit of Venus
def _transit_icon():
    cv = Canvas(6101)
    cv.fill(rgrad(0.56, 0.40, 0.85, '#f0a050', '#0c1c48', 0.7))
    sun_disc(cv, 0.56, 0.40, 0.30)
    cv.mul(ell(0.765, 0.30, 0.055, soft=2.0), 0.25)
    cv.shape(ell(0.765, 0.30, 0.04), '#141018', bevel=0.012, gloss=0.15, shadow=0, outline=0.3)
    wood, brass = '#6a4428', '#a87a34'
    thin(cv, lines([((0.31, 0.71), (0.16, 0.95)), ((0.31, 0.71), (0.42, 0.95))], 0.022), wood)
    thin(cv, line([(0.31, 0.71), (0.30, 0.96)], 0.02), darken(wood, 0.2))
    cv.shape(line([(0.11, 0.85), (0.45, 0.585)], 0.07), brass, bevel=0.022, gloss=0.6, shadow=0.35)
    cv.shape(line([(0.43, 0.60), (0.51, 0.54)], 0.095), lighten(brass, 0.1), bevel=0.025, gloss=0.7, shadow=0.3)
    cv.shape(line([(0.075, 0.88), (0.13, 0.835)], 0.04), darken(brass, 0.3), bevel=0.01, gloss=0.5, shadow=0.2)
    cv.mul(lines([((0.20 + k * 0.08 - 0.03, 0.78 - k * 0.062 - 0.04), (0.20 + k * 0.08 + 0.03, 0.78 - k * 0.062 + 0.04)) for k in range(3)], 0.01) *
           line([(0.11, 0.85), (0.45, 0.585)], 0.07), 0.4)
    cv.shape(ell(0.31, 0.71, 0.03), darken(brass, 0.2), bevel=0.01, gloss=0.6, shadow=0.2)
    return fin(cv, 'violet')


def _transit_splash():
    cv = Canvas(6102)
    sky2(cv, '#3f9ae0', '#fff0d2', '#ffffff', horizon=0.52, clouds=0.25)
    lightpool(cv, 0.06, 0.20, 0.7, '#fff0b0', 0.45)
    K.rays(cv, 0.06, 0.20, '#fff6d0', n=14, strength=0.18, length=0.6)
    sun_disc(cv, 0.06, 0.20, 0.08, '#fffbe8', '#ffc040', glow=1.0)
    cv.shape(ell(0.10, 0.182, 0.013), '#141018', bevel=0.004, gloss=0.1, shadow=0, outline=0.2)
    isl = poly([(0.52, 0.535), (0.66, 0.45), (0.78, 0.41), (0.88, 0.30), (0.98, 0.35), (1.08, 0.32), (1.18, 0.41), (XR, 0.46), (XR, 0.535)], soft=1.5)
    cv.shape(isl, vgrad('#3e7e5e', '#6a9e7c', 0.3, 0.53), bevel=0.02, gloss=0.05, shadow=0, outline=0.15)
    cv.over('#d8f0ea', isl * 0.25)
    cv.over(vgrad('#6adcd4', '#1ea2b6', 0.52, 0.70), band(0.52, 0.72, 1.0))
    n = noise(cv.rng, 30, 2)
    cv.add('#ffffff', np.clip((np.sin(YN * 140 + n * 6) - 0.8) * 5, 0, 1) * band(0.53, 0.70) * 0.35)
    cv.over('#ffffff', lines([((x, 0.535), (x + 0.12, 0.535)) for x in np.arange(XMIN, XMAX, 0.2)], 0.004) * 0.5)
    ship3(cv, 0.93, 0.585, 0.34)
    # beach
    prof = 0.66 + 0.025 * np.sin(XN * 5.0 + 1.0)
    sand = ndi.gaussian_filter((YN >= prof).astype(np.float32), 1.5)
    cv.over('#c8d8c0', ndi.gaussian_filter((YN >= prof - 0.012).astype(np.float32), 2.0) * 0.6)
    cv.over(vgrad('#fbf0d0', '#e2c690', 0.64, 1.0), sand)
    tex = noise(cv.rng, 40, 2)
    cv.img = np.clip(cv.img * (1 - 0.06 * sand[..., None] + 0.12 * sand[..., None] * tex[..., None]), 0, 1)
    # longboat pulled up on the sand
    boat = poly([(-0.21, 0.732), (-0.01, 0.732), (-0.025, 0.757), (-0.06, 0.772), (-0.16, 0.772), (-0.195, 0.757)])
    cv.shape(boat, '#7a4a2c', bevel=0.008, gloss=0.3, shadow=0.35)
    D(cv, band(0.732, 0.742) * boat, '#c8a060')
    thin(cv, lines([((-0.17, 0.74), (-0.05, 0.70)), ((-0.15, 0.745), (-0.03, 0.715))], 0.005), '#b89060')
    # observatory: plank hut with a canvas roof
    hut = rect(0.10, 0.70, 0.32, 0.87)
    cv.shape(hut, '#9a7048', bevel=0.01, gloss=0.2, shadow=0.35)
    cv.mul(lines([((x, 0.70), (x, 0.87)) for x in np.arange(0.12, 0.32, 0.025)], 0.003) * hut, 0.3)
    cv.shape(rect(0.155, 0.74, 0.255, 0.87), '#2a1c14', bevel=0.006, depth=-1, shadow=0, gloss=0)
    cv.shape(ell(0.205, 0.785, 0.022), '#e8dcb8', bevel=0.006, gloss=0.4, shadow=0, outline=0.4)
    roof = poly([(0.07, 0.715), (0.21, 0.60), (0.35, 0.715)])
    cv.shape(roof, '#efe6cc', bevel=0.016, gloss=0.2, shadow=0.35)
    cv.mul(lines([((0.21, 0.60), (0.14, 0.715)), ((0.21, 0.60), (0.28, 0.715))], 0.003) * roof, 0.25)
    thin(cv, line([(0.21, 0.56), (0.21, 0.61)], 0.006), '#5a3a20')
    cv.shape(poly([(0.21, 0.56), (0.25, 0.57), (0.21, 0.58)]), '#c8302a', bevel=0.002, shadow=0, outline=0.3)
    # palms
    for (x, b, s) in ((-0.19, 0.99, 0.44), (-0.08, 0.84, 0.30), (1.20, 0.99, 0.44), (1.09, 0.80, 0.27), (0.39, 0.70, 0.20)):
        K.tree(cv, x, b, s, 'palm', leaf='#2f7a40', trunk='#8a6440')
    # telescope on its tripod, aimed at the sun
    thin(cv, lines([((0.55, 0.575), (0.47, 0.925)), ((0.55, 0.575), (0.61, 0.925))], 0.009), '#6a4428')
    thin(cv, line([(0.55, 0.575), (0.555, 0.935)], 0.008), '#5a3a20')
    cv.shape(line([(0.645, 0.645), (0.44, 0.50)], 0.026), '#b88a3c', bevel=0.008, gloss=0.7, shadow=0.3)
    cv.shape(line([(0.455, 0.51), (0.425, 0.49)], 0.036), '#c89a48', bevel=0.01, gloss=0.7, shadow=0.2)
    coat, white = '#1f2f5a', '#ece6d8'

    def tails(px, py, d):
        cv.shape(poly([(px - 0.03, py - 0.02), (px + 0.03, py - 0.02), (px + 0.035 - d * 0.01, py + 0.09), (px - 0.035 - d * 0.01, py + 0.09)]), coat,
                 bevel=0.008, gloss=0.2, shadow=0.15, outline=0.45)
    O1 = dict(h=(0.672, 0.615), n=(0.70, 0.655), p=(0.765, 0.745), dir=-1, l2=[(0.785, 0.835), (0.80, 0.925)], l1=[(0.745, 0.835), (0.735, 0.925)],
              a2=[(0.69, 0.72), (0.65, 0.665)], a1=[(0.715, 0.73), (0.66, 0.672)])

    def m1():
        tails(0.765, 0.75, -1)
        cv.shape(ell(0.70, 0.632, 0.011, 0.014), '#f0ece4', bevel=0.004, shadow=0, outline=0.4)
        tricorn(cv, 0.672, 0.615, 0.36)
    fig(cv, O1, 0.36, coat, legc=white, skin='#e8b890', feet='#1a1a1a', mid=m1)
    O2 = dict(h=(0.865, 0.60), n=(0.865, 0.645), p=(0.87, 0.775), dir=-1, l2=[(0.885, 0.85), (0.89, 0.925)], l1=[(0.855, 0.85), (0.85, 0.925)],
              a2=[(0.895, 0.70), (0.89, 0.77)], a1=[(0.835, 0.715), (0.80, 0.695)])

    def m2():
        tails(0.87, 0.78, -1)
        cv.shape(ell(0.89, 0.615, 0.011, 0.014), '#f0ece4', bevel=0.004, shadow=0, outline=0.4)
        tricorn(cv, 0.865, 0.60, 0.36)
        cv.shape(rot(rect(0.775, 0.67, 0.81, 0.715), 15, 0.79, 0.69), '#7a2a1c', bevel=0.004, shadow=0.2, outline=0.4)
        D(cv, rot(rect(0.78, 0.675, 0.805, 0.71), 15, 0.79, 0.69), '#f2ead6')
    fig(cv, O2, 0.36, coat, legc=white, skin='#e0b088', feet='#1a1a1a', mid=m2)
    return fin(cv, 'violet')


def hz_transit_of_venus():
    return _transit_splash() if WIDE else _transit_icon()


# --- Cassini survey
def quadrant(cv, ax, ay, R, col='#d8a840', w=0.03, ticks=True):
    fr = union(line([(ax, ay), (ax + R, ay)], w), line([(ax, ay), (ax, ay + R)], w), arc(ax, ay, R, R, 0, 90, w * 1.6),
               line([(ax, ay), (ax + R * math.cos(math.radians(30)), ay + R * math.sin(math.radians(30)))], w * 0.6),
               line([(ax, ay), (ax + R * math.cos(math.radians(60)), ay + R * math.sin(math.radians(60)))], w * 0.6),
               arc(ax, ay, R * 0.5, R * 0.5, 0, 90, w * 0.55))
    cv.shape(fr, col, bevel=w * 0.4, gloss=0.8, shadow=0.35)
    if ticks:
        tk = lines([((ax + (R - w * 0.7) * math.cos(math.radians(a)), ay + (R - w * 0.7) * math.sin(math.radians(a))),
                     (ax + (R + w * 0.7) * math.cos(math.radians(a)), ay + (R + w * 0.7) * math.sin(math.radians(a)))) for a in range(5, 90, 5)], max(0.003, w * 0.12))
        cv.mul(tk, 0.5)
    cv.shape(line([(ax - w, ay - w * 0.9), (ax + R * 1.08, ay - w * 0.9)], w * 1.1), lighten(col, 0.05), bevel=w * 0.45, gloss=0.8, shadow=0.3)
    for x in (ax - w, ax + R * 1.08):
        cv.shape(ell(x, ay - w * 0.9, w * 0.75), darken(col, 0.2), bevel=w * 0.3, gloss=0.7, shadow=0.1)
    cv.shape(ell(ax, ay, w * 0.8), darken(col, 0.15), bevel=w * 0.3, gloss=0.8, shadow=0.1)


def _cassini_icon():
    cv = Canvas(6103)
    cv.fill('#3a2a1c')
    texture(cv, 0.25, 6)
    frag = poly([(0.07, 0.10), (0.30, 0.065), (0.62, 0.09), (0.93, 0.07), (0.95, 0.40), (0.92, 0.70), (0.94, 0.93), (0.60, 0.95), (0.30, 0.92),
                 (0.06, 0.94), (0.08, 0.60), (0.05, 0.35)], soft=1.0)
    paper = np.clip(rgrad(0.5, 0.45, 0.7, '#f0e0b4', '#c0a066') * (0.88 + 0.24 * noise(cv.rng, 9, 4)[..., None]), 0, 1)
    cv.mul(blur(shift(frag, 0.01, 0.015), 0.015), 0.5)
    cv.over(paper, frag)
    cv.mul(frag * (1 - blur(frag, 0.025)) * 2, 0.4)
    ink = '#3a2614'
    hach = Z()
    for (hx, hy) in ((0.70, 0.40), (0.82, 0.32), (0.62, 0.70), (0.18, 0.72), (0.84, 0.80)):
        hach = union(hach, arc(hx, hy, 0.05, 0.03, 190, 350, 0.006),
                     lines([((hx + k * 0.016, hy - 0.025 + abs(k) * 0.004), (hx + k * 0.02, hy + 0.012)) for k in range(-2, 3)], 0.004))
    cv.over(ink, hach * frag * 0.55)
    cv.over('#2a3a5a', line(bez((0.08, 0.50), (0.45, 0.62), (0.94, 0.48), 20), 0.008) * frag * 0.6)
    pts = [(0.14, 0.18), (0.44, 0.13), (0.80, 0.18), (0.22, 0.52), (0.56, 0.48), (0.88, 0.58), (0.30, 0.87), (0.72, 0.86)]
    lk = [(0, 1), (1, 2), (0, 3), (1, 3), (1, 4), (2, 4), (2, 5), (3, 4), (4, 5), (3, 6), (4, 6), (4, 7), (5, 7), (6, 7)]
    net = lines([(pts[i], pts[j]) for i, j in lk], 0.006)
    cv.over(ink, net * frag * 0.75)
    for (x, y) in pts:
        cv.over(ink, ring(x, y, 0.016, 0.016, 0.006) * frag)
        cv.over(ink, ell(x, y, 0.006) * frag)
    brass = '#dcaa44'
    thin(cv, lines([((0.47, 0.62), (0.30, 0.93)), ((0.47, 0.62), (0.64, 0.93))], 0.022), '#6a4428')
    cv.shape(rect(0.455, 0.42, 0.485, 0.66), darken(brass, 0.25), bevel=0.01, gloss=0.5, shadow=0.3)
    quadrant(cv, 0.22, 0.24, 0.54, brass, w=0.034)
    return fin(cv, 'violet')


def _cassini_splash():
    cv = Canvas(6104)
    sky2(cv, '#6a9ad0', '#f6ead0', '#ffffff', horizon=0.42, clouds=0.3)
    lightpool(cv, -0.2, -0.1, 1.0, '#fff0c0', 0.3)
    K.hills(cv, 0.41, '#9ab4a8', 0.02)
    # signal pole on a distant hilltop (right), distant church (left)
    cv.shape(ell(1.06, 0.45, 0.14, 0.05) * band(0, 0.45), '#8aa890', bevel=0.02, gloss=0.05, shadow=0, outline=0.2)
    thin(cv, line([(1.06, 0.30), (1.06, 0.405)], 0.005), '#3a2a1c', sh=0, ol=0.3)
    cv.shape(poly([(1.06, 0.30), (1.10, 0.31), (1.06, 0.32)]), '#c8302a', bevel=0, shadow=0, outline=0.3)
    cv.shape(rect(-0.125, 0.38, -0.095, 0.43), '#a8a090', bevel=0.004, shadow=0, outline=0.3)
    cv.shape(poly([(-0.13, 0.385), (-0.11, 0.33), (-0.09, 0.385)]), '#6a6a78', bevel=0.004, shadow=0, outline=0.3)
    for (y, c) in ((0.45, '#8aaa6c'), (0.50, '#c4b062'), (0.55, '#86a656'), (0.61, '#b8984e'), (0.68, '#78984a')):
        m = K.hills(cv, y, c, 0.018, seed_scale=4)
        cv.mul(sub(shift(m, 0, -0.005), m), 0.35)
    hedge = Z()
    for _ in range(int(14 * (XMAX - XMIN))):
        x, y = randx(cv.rng), 0.50 + 0.25 * cv.rng.random()
        L = 0.05 + 0.08 * cv.rng.random()
        hedge = union(hedge, line([(x, y), (x + L, y + (cv.rng.random() - 0.5) * 0.03)], 0.004))
    cv.mul(hedge, 0.25)
    # road and village
    road = Z()
    pts = bez((-0.10, 0.82), (0.30, 0.70), (0.38, 0.575), 18)
    for i in range(len(pts) - 1):
        road = union(road, line([pts[i], pts[i + 1]], 0.035 * (1 - i / len(pts)) + 0.006))
    cv.over('#e8d8a8', road * 0.9)
    for (x, b, w, h, rc) in ((0.30, 0.585, 0.05, 0.03, '#a84a2c'), (0.35, 0.575, 0.045, 0.028, '#8a3a24'), (0.44, 0.57, 0.05, 0.03, '#b05a34'),
                             (0.50, 0.58, 0.04, 0.025, '#9a4a2a'), (0.55, 0.575, 0.05, 0.028, '#a84a2c')):
        cv.shape(rect(x - w / 2, b - h, x + w / 2, b), '#ece0c4', bevel=0.004, gloss=0.2, shadow=0.2, outline=0.35)
        cv.shape(poly([(x - w * 0.6, b - h + 0.002), (x, b - h - 0.022), (x + w * 0.6, b - h + 0.002)]), rc, bevel=0.004, shadow=0, outline=0.35)
    cv.shape(rect(0.39, 0.50, 0.41, 0.57), '#ece0c4', bevel=0.004, shadow=0.2, outline=0.35)
    cv.shape(poly([(0.385, 0.505), (0.40, 0.455), (0.415, 0.505)]), '#5a5a6a', bevel=0.004, shadow=0, outline=0.35)
    X.windmill(cv, 0.645, 0.64, 0.20)
    for x in (0.72, 0.76, 0.98, 1.03, 0.12, 0.17):
        K.tree(cv, x, 0.64 + (0.02 if x < 0.3 else 0), 0.09, 'round', leaf='#4a7a3a')
    # triangulation network across the sky
    pts = [(-0.11, 0.33), (-0.20, 0.10), (0.18, 0.08), (0.62, 0.06), (1.00, 0.10), (1.06, 0.30), (0.40, 0.45), (1.20, 0.12)]
    lk = [(0, 1), (1, 2), (0, 2), (2, 3), (2, 6), (0, 6), (3, 6), (3, 4), (4, 6), (4, 5), (5, 6), (4, 7), (5, 7)]
    ink = '#3a2614'
    cv.over(ink, lines([(pts[i], pts[j]) for i, j in lk], 0.0035) * 0.45)
    for (x, y) in pts:
        cv.over(ink, ring(x, y, 0.009, 0.009, 0.003) * 0.6)
    # tower top: stone parapet in the foreground
    par = band(0.80, 1.06)
    cv.shape(par, vgrad('#d8ccb0', '#8a7e68', 0.80, 1.0), bevel=0.02, gloss=0.15, shadow=0.4)
    cv.shape(band(0.785, 0.815), '#e4dac2', bevel=0.008, gloss=0.2, shadow=0.3)
    cv.mul(union(lines([((x, 0.815), (x, 0.90)) for x in np.arange(XMIN, XMAX, 0.16)], 0.004),
                 lines([((x, 0.90), (x, 1.0)) for x in np.arange(XMIN + 0.08, XMAX, 0.16)], 0.004), band(0.898, 0.903)), 0.35)
    for x in (XMIN + 0.02, XMAX - 0.02):
        cv.shape(rect(x - 0.06, 0.64, x + 0.06, 0.82), '#cfc3a6', bevel=0.012, gloss=0.15, shadow=0.35)
        cv.shape(poly([(x - 0.07, 0.645), (x, 0.56), (x + 0.07, 0.645)]), '#b8ac90', bevel=0.012, shadow=0.2)
    # surveyor at the quadrant, assistant with notebook
    coat = '#6a4a2a'
    s = 0.46
    S = dict(h=(0.315, 0.545), n=(0.30, 0.59), p=(0.27, 0.80), dir=1, a2=[(0.35, 0.66), (0.40, 0.60)], a1=[(0.35, 0.69), (0.43, 0.65)])

    def smid():
        cv.shape(ell(0.285, 0.555, 0.012, 0.016), '#f0ece4', bevel=0.004, shadow=0, outline=0.4)
        D(cv, rect(0.288, 0.61, 0.312, 0.74), '#a8302a', outline=0.3)
        tricorn(cv, 0.315, 0.545, s)
    fig(cv, S, s, coat, skin='#e8b890', mid=smid)
    cv.shape(rect(0.445, 0.62, 0.465, 0.80), '#5a4030', bevel=0.006, gloss=0.3, shadow=0.3)
    quadrant(cv, 0.355, 0.535, 0.21, '#dcaa44', w=0.014)
    A = dict(h=(0.84, 0.56), n=(0.84, 0.605), p=(0.85, 0.80), dir=-1, a2=[(0.87, 0.70), (0.80, 0.715)], a1=[(0.80, 0.69), (0.77, 0.67)])

    def amid():
        cv.shape(ell(0.865, 0.57, 0.012, 0.016), '#f0ece4', bevel=0.004, shadow=0, outline=0.4)
        tricorn(cv, 0.84, 0.56, s)
        bk = rot(rect(0.755, 0.675, 0.82, 0.715), 12, 0.785, 0.695)
        cv.shape(bk, '#f2ead6', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.45)
        cv.mul(rot(lines([((0.76, y), (0.815, y)) for y in (0.686, 0.697, 0.707)], 0.003), 12, 0.785, 0.695) * bk, 0.4)
        thin(cv, line([(0.77, 0.67), (0.74, 0.61)], 0.005), '#f4f0e8', sh=0, ol=0.3)
    fig(cv, A, s, '#2a3a6a', skin='#e0b088', mid=amid)
    return fin(cv, 'violet')


def hz_cassini_survey():
    return _cassini_splash() if WIDE else _cassini_icon()


# --- Prime Meridian Conference
def _meridian_icon():
    cv = Canvas(6105)
    K.interior(cv, '#2e1c14', '#7a5034', 0.45, 0.40)
    cx, cy, r = 0.46, 0.45, 0.335
    disc = ell(cx, cy, r)
    cv.glow(disc, '#ffd890', 0.04, 0.25)
    cv.shape(disc, rgrad(cx - r * 0.35, cy - r * 0.4, r * 1.6, '#4a7ad0', '#0a1840'), bevel=r * 0.25, depth=1.2, gloss=0.4, shadow=0.45, grad=0)
    n = noise(cv.rng, 4, 3)
    cv.over('#2c5c90', np.clip((n - 0.52) * 6, 0, 1) * blur(disc, 0.02) * ell(cx, cy, r * 0.93) * 0.8)
    grid = Z()
    for lat in (-60, -30, 0, 30, 60):
        y = cy + r * math.sin(math.radians(lat))
        hw = r * math.cos(math.radians(lat))
        grid = union(grid, arc(cx, y, hw, hw * 0.12, 0, 180, 0.005))
    for lon in (30, 60, 80):
        grid = union(grid, ring(cx, cy, r * math.sin(math.radians(lon)), r, 0.005))
    cv.add('#8ab0f0', grid * disc * 0.35)
    mer = arc(cx, cy, r * 0.14, r, -90, 90, 0.032)
    cv.glow(mer, '#ffd860', 0.03, 0.7)
    cv.shape(mer, '#f2c64a', bevel=0.012, gloss=0.9, shadow=0.25, outline=0.45)
    for y in (cy - r, cy + r):
        cv.shape(ell(cx, y, 0.022), '#f2c64a', bevel=0.01, gloss=0.9, shadow=0.2)
    kx, ky, kr = 0.755, 0.755, 0.15
    cv.shape(ell(kx, ky, kr + 0.025), '#c89a3c', bevel=0.016, gloss=0.8, shadow=0.45)
    cv.shape(ell(kx, ky, kr), rgrad(kx - 0.04, ky - 0.05, kr * 1.5, '#ffffff', '#dcdad2'), bevel=0.02, depth=-0.6, gloss=0.1, shadow=0, outline=0.5, grad=0)
    tk = lines([((kx + kr * 0.78 * math.cos(math.radians(a)), ky + kr * 0.78 * math.sin(math.radians(a))),
                 (kx + kr * 0.92 * math.cos(math.radians(a)), ky + kr * 0.92 * math.sin(math.radians(a)))) for a in range(0, 360, 30)], 0.008)
    cv.over('#1a1a24', tk * 0.85)
    D(cv, union(line([(kx, ky), (kx + kr * 0.42 * math.cos(math.radians(-150)), ky + kr * 0.42 * math.sin(math.radians(-150)))], 0.016),
                line([(kx, ky), (kx + kr * 0.68 * math.cos(math.radians(-30)), ky + kr * 0.68 * math.sin(math.radians(-30)))], 0.011)), '#1a1a24')
    D(cv, ell(kx, ky, 0.014), '#c89a3c', gloss=0.8)
    return fin(cv, 'violet')


def gas_lamp(cv, x, base, h=0.34):
    cv.shape(rect(x - 0.007, base - h, x + 0.007, base), '#1e2a24', bevel=0.004, gloss=0.4, shadow=0.3)
    cv.shape(rect(x - 0.016, base - 0.02, x + 0.016, base), '#1e2a24', bevel=0.004, shadow=0.2)
    lm = poly([(x - 0.022, base - h - 0.05), (x + 0.022, base - h - 0.05), (x + 0.015, base - h), (x - 0.015, base - h)])
    cv.glow(lm, '#ffc860', 0.06, 0.9)
    cv.shape(lm, '#ffe6a0', bevel=0.004, gloss=0.8, shadow=0, outline=0.5)
    cv.shape(poly([(x - 0.028, base - h - 0.05), (x, base - h - 0.075), (x + 0.028, base - h - 0.05)]), '#1e2a24', bevel=0.004, shadow=0)


def _meridian_splash():
    cv = Canvas(6106)
    sky2(cv, '#2e2462', '#f49a5e', '#ffc8a0', horizon=0.62, clouds=0.3)
    K.stars(cv, 20, region=lambda x, y: y < 0.16)
    trees = ells([(x, 0.53 + 0.02 * math.sin(x * 9), 0.06 + 0.03 * ((int(x * 50) % 3) / 2.0), 0.07) for x in np.arange(XMIN, XMAX + 0.05, 0.07)])
    cv.shape(union(trees, band(0.53, 0.70)), '#2a2a3c', bevel=0.02, gloss=0.05, shadow=0, outline=0.2)
    brick, stone, lead = '#a8503a', '#efe6d4', '#6a7a8a'
    lit = '#ffd890'
    for x in (0.28, 0.72):
        cv.shape(rect(x - 0.04, 0.20, x + 0.04, 0.36), brick, bevel=0.01, gloss=0.2, shadow=0.3)
        cv.shape(ell(x, 0.20, 0.045, 0.05) * band(0, 0.203), lead, bevel=0.015, gloss=0.5, shadow=0.2)
        thin(cv, line([(x, 0.15), (x, 0.125)], 0.006), lead)
    thin(cv, line([(0.72, 0.15), (0.72, 0.02)], 0.008), '#3a3a40')
    thin(cv, lines([((0.70, 0.11), (0.74, 0.11)), ((0.70, 0.04), (0.74, 0.04))], 0.004), '#3a3a40')
    cv.shape(ell(0.72, 0.075, 0.028), '#d8302a', bevel=0.012, gloss=0.7, shadow=0.2)
    cv.shape(rect(0.36, 0.24, 0.64, 0.38), brick, bevel=0.012, gloss=0.2, shadow=0.35)
    cv.shape(rect(0.35, 0.225, 0.65, 0.245), stone, bevel=0.006, gloss=0.3, shadow=0.2)
    main = rect(0.18, 0.36, 0.82, 0.68)
    cv.shape(main, vgrad('#b45a40', '#8a3a28', 0.36, 0.68), bevel=0.014, gloss=0.2, shadow=0.4)
    cv.shape(rect(0.17, 0.34, 0.83, 0.365), stone, bevel=0.006, gloss=0.3, shadow=0.25)
    cv.shape(rect(0.18, 0.30, 0.82, 0.34) * sub(Z() + 1, rects([(0.20 + i * 0.03, 0.31, 0.215 + i * 0.03, 0.335) for i in range(21)])), stone, bevel=0.004,
             gloss=0.2, shadow=0.2, outline=0.35)
    D(cv, rect(0.18, 0.505, 0.82, 0.52), stone, outline=0.3)
    win = []
    for row in ((0.39, 0.48), (0.55, 0.64)):
        for x in (0.22, 0.29, 0.36, 0.64, 0.71, 0.78):
            win.append((x - 0.02, row[0], x + 0.02, row[1]))
    win += [(0.44, 0.27, 0.47, 0.35), (0.53, 0.27, 0.56, 0.35), (0.475, 0.39, 0.525, 0.48)]
    wm = rects(win)
    cv.glow(wm, '#ffb040', 0.03, 0.6)
    cv.shape(wm, vgrad('#fff0b0', '#ffb848', 0.3, 0.65), bevel=0.004, gloss=0.4, shadow=0, outline=0.45)
    cv.mul(union(lines([((x, 0.38), (x, 0.66)) for x in (0.22, 0.29, 0.36, 0.64, 0.71, 0.78, 0.50)], 0.003),
                 band(0.43, 0.434), band(0.594, 0.598)) * wm, 0.45)
    door = union(rect(0.465, 0.57, 0.535, 0.68), ell(0.50, 0.57, 0.035))
    cv.shape(door, '#3a2418', bevel=0.006, depth=-1, shadow=0, gloss=0)
    # courtyard paving and the brass meridian line
    yard = band(0.68, 1.06)
    cv.over(vgrad('#6a6070', '#a89a8c', 0.68, 1.0), yard)
    jl = lines([((0.5 + (x - 0.5) * 0.15, 0.68), (x, 1.06)) for x in np.arange(-1.0, 2.0, 0.09)], 0.003)
    jl = union(jl, *[band(0.68 + 0.38 * (k / 8.0) ** 1.6, 0.683 + 0.38 * (k / 8.0) ** 1.6) for k in range(1, 9)])
    cv.mul(jl * yard, 0.3)
    lightpool(cv, 0.50, 0.70, 0.4, '#ffc070', 0.35)
    ln = poly([(0.497, 0.68), (0.503, 0.68), (0.535, 1.06), (0.465, 1.06)])
    cv.glow(ln, '#ffd060', 0.02, 0.6)
    cv.shape(ln, vgrad('#ffe890', '#d0a040', 0.68, 1.0), bevel=0.004, gloss=0.9, shadow=0, outline=0.4)
    for x in (0.10, 0.90) + ((-0.15, 1.15) if WIDE else ()):
        gas_lamp(cv, x, 0.92 if 0 < x < 1 else 0.86, 0.36 if 0 < x < 1 else 0.30)
    # gentleman with a pocket watch
    G = dict(h=(0.635, 0.585), n=(0.632, 0.63), p=(0.64, 0.79), dir=-1, l2=[(0.655, 0.87), (0.66, 0.95)], l1=[(0.625, 0.87), (0.615, 0.95)],
             a2=[(0.665, 0.72), (0.665, 0.80)], a1=[(0.605, 0.72), (0.585, 0.69)])

    def gmid():
        cv.shape(poly([(0.61, 0.76), (0.67, 0.76), (0.675, 0.87), (0.605, 0.87)]), '#22202a', bevel=0.008, gloss=0.2, shadow=0.15, outline=0.45)
        cv.shape(union(ell(0.635, 0.565, 0.04, 0.009), rect(0.615, 0.505, 0.655, 0.566)), '#141218', bevel=0.006, gloss=0.4, shadow=0.1, outline=0.5)
        D(cv, line([(0.585, 0.69), (0.63, 0.70)], 0.003), '#e8c048')
    fig(cv, G, 0.42, '#22202a', legc='#2a2a34', skin='#e8b890', feet='#101010', mid=gmid)
    cv.glow(ell(0.58, 0.687, 0.012), '#ffe080', 0.02, 0.8)
    cv.shape(ell(0.58, 0.687, 0.011), '#f2c64a', bevel=0.004, gloss=0.9, shadow=0, outline=0.4)
    return fin(cv, 'violet')


def hz_prime_meridian_conference():
    return _meridian_splash() if WIDE else _meridian_icon()


# --- Transcontinental Telegraph
def insulator(cv, x, y, s=1.0):
    cv.shape(rect(x - 0.006 * s, y, x + 0.006 * s, y + 0.035 * s), '#6a4a2a', bevel=0.003, shadow=0.1, outline=0.3, ow=0.004)
    m = union(ell(x, y - 0.012 * s, 0.022 * s, 0.022 * s), rect(x - 0.03 * s, y - 0.01 * s, x + 0.03 * s, y + 0.012 * s))
    cv.shape(m, '#3ab48a', bevel=0.012 * s, gloss=0.9, shadow=0.25, outline=0.5)
    cv.add('#c8ffe8', ell(x - 0.008 * s, y - 0.015 * s, 0.006 * s, 0.012 * s, soft=1.5) * 0.6)


def _telegraph_icon():
    cv = Canvas(6107)
    sky2(cv, '#3a7ac8', '#d6e8f4', horizon=0.80, clouds=0.35)
    K.hills(cv, 0.79, '#9aa8b0', 0.01)
    ground(cv, 0.80, '#c8a048', tex=0.2)
    grass(cv, 0.82, 1.0, '#e0b858', n=14, h=0.03)
    wood = '#7a5a3a'
    cv.over('#20242a', line(bez((0.52, 0.155), (0.76, 0.27), (1.02, 0.22), 14), 0.006) * 0.9)
    cv.over('#20242a', line(bez((0.18, 0.155), (0.08, 0.20), (-0.02, 0.21), 8), 0.006) * 0.9)
    pole = rect(0.30, 0.13, 0.37, 0.97)
    cv.shape(pole, wood, bevel=0.022, gloss=0.2, shadow=0.4)
    cv.mul(lines([((0.31 + k * 0.014, 0.15), (0.312 + k * 0.014, 0.95)) for k in range(4)], 0.003) * pole, 0.3)
    cv.shape(rect(0.13, 0.19, 0.57, 0.23), darken(wood, 0.05), bevel=0.012, gloss=0.2, shadow=0.35)
    for x in (0.18, 0.52):
        insulator(cv, x, 0.155, 1.6)
    # brass Morse key on a wooden base
    cv.shape(rrect(0.46, 0.80, 0.93, 0.91, 0.015), '#7a4a28', bevel=0.016, gloss=0.3, shadow=0.4)
    for x in (0.50, 0.89):
        cv.shape(ell(x, 0.815, 0.022, 0.012), '#d8a840', bevel=0.006, gloss=0.8, shadow=0.15)
    cv.shape(rect(0.58, 0.74, 0.64, 0.81), '#c89a38', bevel=0.008, gloss=0.8, shadow=0.25)
    cv.shape(line([(0.54, 0.745), (0.86, 0.705)], 0.024), '#e0b048', bevel=0.008, gloss=0.9, shadow=0.35)
    cv.shape(rect(0.85, 0.66, 0.87, 0.71), '#3a3a40', bevel=0.004, shadow=0.1)
    cv.shape(ell(0.86, 0.655, 0.05, 0.026), '#1a1a1e', bevel=0.014, gloss=0.6, shadow=0.3)
    cv.shape(ell(0.77, 0.80, 0.02, 0.01), '#c89a38', bevel=0.004, gloss=0.8, shadow=0.1)
    return fin(cv, 'violet')


def ox(cv, cx, base, s, col='#8a5a3a', d=-1):
    def P_(pts):
        return [(cx + d * a * s, base - b * s) for a, b in pts]
    for (a, k) in ((0.30, 0.25), (-0.30, 0.25)):
        limb(cv, P_([(a + 0.04, 0.4), (a + 0.04, 0.0)]), s * 0.09, darken(col, k))
    body = union(rrect(cx - 0.42 * s, base - 0.72 * s, cx + 0.42 * s, base - 0.32 * s, 0.12 * s),
                 ell(cx + d * 0.28 * s, base - 0.70 * s, 0.16 * s, 0.08 * s))
    cv.shape(body, col, bevel=0.02, gloss=0.2, shadow=0.3)
    hd = poly(P_([(0.40, 0.70), (0.62, 0.66), (0.66, 0.40), (0.56, 0.38), (0.44, 0.52)]))
    cv.shape(hd, darken(col, 0.05), bevel=0.012, gloss=0.2, shadow=0.2)
    cv.shape(line(P_([(0.46, 0.70), (0.52, 0.80), (0.60, 0.84)]), s * 0.04), '#ece4d0', bevel=0.004, gloss=0.5, shadow=0.1, outline=0.4)
    for a in (0.30, -0.30):
        limb(cv, P_([(a, 0.40), (a, 0.0)]), s * 0.09, col)
    cv.shape(line(P_([(-0.42, 0.62), (-0.48, 0.40)]), s * 0.03), col, bevel=0.003, shadow=0.1)


def wheel(cv, cx, cy, r, col='#5a3a20'):
    m = union(ring(cx, cy, r, r, r * 0.18), lines([((cx + r * math.cos(a), cy + r * math.sin(a)), (cx - r * math.cos(a), cy - r * math.sin(a)))
                                                   for a in np.linspace(0, math.pi, 6, endpoint=False)], r * 0.1), ell(cx, cy, r * 0.2))
    cv.shape(m, col, bevel=0.005, gloss=0.3, shadow=0.3, outline=0.5)


def _telegraph_splash():
    cv = Canvas(6108)
    sky2(cv, '#5a9ad8', '#f4ecd0', '#ffffff', horizon=0.60, clouds=0.35, sun=(1.16, 0.40, 0.04, '#ffe0a0'))
    lightpool(cv, 1.16, 0.40, 0.8, '#ffd090', 0.3)
    K.mountains(cv, 0.605, '#8a9ab8', n=5, height=0.16)
    cv.over('#e8dcc0', band(0.56, 0.61, 2.0) * 0.35)
    ground(cv, 0.60, '#c8a050', tex=0.25)
    n = noise(cv.rng, 25, 2)
    cv.add('#fff0b0', ndi.gaussian_filter(np.clip((n - 0.6) * 4, 0, 1), (0.6 * U / 384, 8 * U / 384)) * band(0.62, 1.06) * 0.4)
    grass(cv, 0.86, 1.0, '#e2bc60', n=16, h=0.035)
    # the line of poles receding to the horizon
    VP, x0, b0, h0 = (1.10, 0.60), 0.40, 0.90, 0.58
    tops = []
    for k in (0.70, 0.45, 0.29, 0.19, 0.125, 0.08, 0.05, 0.03):
        x, b, h = VP[0] + (x0 - VP[0]) * k, VP[1] + (b0 - VP[1]) * k, h0 * k
        tops.append((x, b - h))
        cv.shape(rect(x - 0.012 * k, b - h, x + 0.012 * k, b), '#6a4a2c', bevel=0.006 * k + 0.001, gloss=0.2, shadow=0.2 * k, outline=0.45 * min(1, k * 2))
        cv.shape(rect(x - 0.06 * k, b - h + 0.03 * k, x + 0.06 * k, b - h + 0.045 * k), '#6a4a2c', bevel=0.002, shadow=0, outline=0.4 * min(1, k * 2))
        if k > 0.25:
            insulator(cv, x + 0.045 * k, b - h + 0.02 * k, k * 0.9)
    wire = Z()
    for (a, b) in zip(tops[:-1], tops[1:]):
        wire = union(wire, line(bez((a[0] + 0.03, a[1] + 0.01), ((a[0] + b[0]) / 2, max(a[1], b[1]) + 0.02), (b[0] + 0.004, b[1] + 0.005), 8), 0.003))
    cv.over('#2a2a30', wire * 0.85)
    # lone rider galloping along the line
    rx, ry = 1.15, 0.64
    horse = union(ell(rx, ry, 0.034, 0.014), line([(rx + 0.028, ry - 0.004), (rx + 0.045, ry - 0.022)], 0.012),
                  ell(rx + 0.05, ry - 0.024, 0.012, 0.007),
                  lines([((rx - 0.024, ry + 0.006), (rx - 0.05, ry + 0.022)), ((rx - 0.018, ry + 0.008), (rx - 0.035, ry + 0.03)),
                         ((rx + 0.022, ry + 0.006), (rx + 0.05, ry + 0.016)), ((rx + 0.018, ry + 0.008), (rx + 0.03, ry + 0.03))], 0.006),
                  line([(rx - 0.032, ry - 0.004), (rx - 0.05, ry + 0.004)], 0.006))
    cv.shape(horse, '#5a3a24', bevel=0.004, gloss=0.2, shadow=0.1, outline=0.35, ow=0.004)
    cv.shape(union(line([(rx - 0.002, ry - 0.012), (rx + 0.006, ry - 0.036)], 0.012), ell(rx + 0.008, ry - 0.046, 0.008)), '#2a2a3a', bevel=0.003,
             shadow=0, outline=0.35, ow=0.004)
    cv.add('#f0e2c0', ell(rx - 0.075, ry + 0.022, 0.04, 0.01, soft=3) * 0.5)
    # line crew raising a new pole with ropes
    pole = line([(0.46, 0.92), (0.24, 0.40)], 0.03)
    cv.shape(pole, '#7a5634', bevel=0.01, gloss=0.2, shadow=0.35)
    cv.shape(rect(0.425, 0.905, 0.50, 0.93), '#5a4024', bevel=0.004, shadow=0.1, outline=0.3)
    cv.shape(rot(rect(0.19, 0.438, 0.33, 0.458), 23, 0.26, 0.448), '#7a5634', bevel=0.004, shadow=0.2)
    shirts = ['#a83a2a', '#3a5a8a', '#7a6a3a']
    hat = '#5a4630'
    pull = [(0.62, 0.66, 0.0), (0.73, 0.77, 0.02)]
    for i, (hx, px, dy) in enumerate(pull):
        P = dict(h=(hx - 0.01, 0.53 + dy), n=(hx - 0.005, 0.585 + dy), p=(px, 0.74 + dy * 0.5), dir=-1, l1=[(px - 0.03, 0.83), (px - 0.06, 0.92)],
                 l2=[(px + 0.02, 0.83), (px + 0.04, 0.92)], a2=[(hx - 0.02, 0.645 + dy), (hx - 0.05, 0.625 + dy)], a1=[(hx - 0.01, 0.655 + dy), (hx - 0.045, 0.635 + dy)])
        cv.over('#c8b088', line([(0.265, 0.46), (hx - 0.05, 0.63 + dy)], 0.005))
        fig(cv, P, 0.40, shirts[i], legc='#4a4a5a', skin='#d8a070', feet='#2a1a10',
            mid=(lambda hx=hx, dy=dy: cv.shape(union(ell(hx - 0.01, 0.512 + dy, 0.045, 0.01), ell(hx - 0.01, 0.50 + dy, 0.025, 0.02)), hat, bevel=0.006,
                                                 shadow=0, outline=0.45)))
    P = dict(h=(0.235, 0.63), n=(0.24, 0.68), p=(0.22, 0.80), dir=1, l2=[(0.18, 0.86), (0.15, 0.92)], l1=[(0.25, 0.86), (0.27, 0.92)],
             a2=[(0.26, 0.615), (0.285, 0.565)], a1=[(0.27, 0.605), (0.30, 0.555)])
    fig(cv, P, 0.36, shirts[2], legc='#4a4a5a', skin='#d8a070', feet='#2a1a10',
        mid=lambda: cv.shape(union(ell(0.235, 0.61, 0.04, 0.009), ell(0.235, 0.60, 0.022, 0.018)), hat, bevel=0.006, shadow=0, outline=0.45))
    # ox wagon loaded with poles and coils of wire (left)
    thin(cv, line([(-0.02, 0.85), (-0.10, 0.82)], 0.01), '#4a3020')
    ox(cv, -0.12, 0.90, 0.17, '#7a4a2e', d=-1)
    ox(cv, -0.15, 0.94, 0.17, '#a87048', d=-1)
    wheel(cv, 0.03, 0.885, 0.045)
    cv.shape(rect(-0.02, 0.78, 0.24, 0.86), '#8a6038', bevel=0.01, gloss=0.2, shadow=0.35)
    cv.mul(lines([((-0.02, 0.81), (0.24, 0.81)), ((-0.02, 0.835), (0.24, 0.835))], 0.003) * rect(-0.02, 0.78, 0.24, 0.86), 0.3)
    logs = lines([((-0.05, 0.765 - k * 0.018 + (k % 2) * 0.002), (0.30, 0.765 - k * 0.018)) for k in range(3)], 0.018)
    cv.shape(logs, '#9a7048', bevel=0.006, gloss=0.2, shadow=0.3)
    for k in range(3):
        D(cv, ell(0.30, 0.765 - k * 0.018, 0.009), '#d8b080', outline=0.35)
    for x in (0.08, 0.15):
        cv.shape(ring(x, 0.725, 0.03, 0.022, 0.012), '#b8742c', bevel=0.004, gloss=0.6, shadow=0.25, outline=0.45)
    wheel(cv, 0.19, 0.88, 0.05)
    return fin(cv, 'violet')


def hz_transcontinental_telegraph():
    return _telegraph_splash() if WIDE else _telegraph_icon()


# --- Smallpox eradication
def _smallpox_icon():
    cv = Canvas(6109)
    cv.fill(rgrad(0.5, 0.45, 0.8, '#f4f8fa', '#a8bccc'))
    cv.shape(ell(0.5, 0.5, 0.39), rgrad(0.44, 0.42, 0.5, '#d0eaf8', '#8ec4e6'), bevel=0.03, depth=-0.6, gloss=0.1, shadow=0, outline=0.3, grad=0)
    # vial with a blue cap
    va = 18
    vial = rot(rrect(0.33, 0.37, 0.51, 0.82, 0.03), va, 0.42, 0.6)
    cv.shape(vial, '#e4f2f8', bevel=0.03, gloss=0.8, shadow=0.35)
    cv.over('#f2d890', rot(rect(0.33, 0.62, 0.51, 0.82), va, 0.42, 0.6) * shift(vial, 0, 0) * 0.55)
    cv.shape(rot(rect(0.355, 0.33, 0.485, 0.38), va, 0.42, 0.6), '#c8ccd2', bevel=0.008, gloss=0.8, shadow=0.15)
    cv.shape(rot(rrect(0.335, 0.245, 0.505, 0.34, 0.02), va, 0.42, 0.6), '#2a64c8', bevel=0.02, gloss=0.6, shadow=0.25)
    cv.add('#ffffff', rot(rect(0.355, 0.42, 0.375, 0.78), va, 0.42, 0.6) * 0.45)
    # bifurcated needle crossing the vial
    a0, a1 = (0.18, 0.84), (0.76, 0.24)
    cv.shape(line([a0, a1], 0.034), hgrad('#7a8694', '#e8eef4', 0.2, 0.8), bevel=0.012, gloss=0.9, shadow=0.4)
    ux, uy = (a1[0] - a0[0]), (a1[1] - a0[1])
    L = math.hypot(ux, uy)
    ux, uy = ux / L, uy / L
    px, py = -uy, ux
    tip = (a1[0] + ux * 0.10, a1[1] + uy * 0.10)
    prongs = union(line([a1, (tip[0] + px * 0.022, tip[1] + py * 0.022)], 0.02), line([a1, (tip[0] - px * 0.022, tip[1] - py * 0.022)], 0.02))
    cv.shape(prongs, '#dfe6ee', bevel=0.006, gloss=0.9, shadow=0.3)
    return fin(cv, 'violet')


def _smallpox_splash():
    cv = Canvas(6110)
    sky2(cv, '#7ab0d8', '#f4e4c0', '#ffffff', horizon=0.56, clouds=0.3)
    K.hills(cv, 0.55, '#a89a70', 0.02)
    ground(cv, 0.58, '#c8986a', tex=0.25)
    # mud-brick houses behind
    for (x, w, h, roof) in ((-0.20, 0.16, 0.12, 0), (-0.03, 0.14, 0.10, 1), (0.14, 0.18, 0.13, 0), (0.36, 0.12, 0.09, 1), (0.52, 0.16, 0.12, 0),
                            (0.70, 0.14, 0.10, 1), (1.12, 0.18, 0.12, 0)):
        b = 0.60
        cv.shape(rect(x - w / 2, b - h, x + w / 2, b), '#b8865a', bevel=0.008, gloss=0.1, shadow=0.3)
        cv.shape(rect(x - w * 0.12, b - h * 0.55, x + w * 0.12, b), '#3a2418', bevel=0.004, depth=-1, shadow=0, gloss=0)
        if roof:
            cv.shape(poly([(x - w * 0.62, b - h + 0.01), (x, b - h - 0.07), (x + w * 0.62, b - h + 0.01)]), '#c8a85a', bevel=0.012, gloss=0.1, shadow=0.25)
        else:
            cv.shape(rect(x - w * 0.54, b - h - 0.012, x + w * 0.54, b - h + 0.006), '#9a6a40', bevel=0.004, shadow=0.15)
    # big shade tree on the right with waiting mothers and children
    cv.mul(ell(1.02, 0.80, 0.32, 0.06, soft=4), 0.35)
    cv.shape(union(line([(1.02, 0.80), (1.00, 0.55), (0.96, 0.40)], 0.05), line([(1.00, 0.55), (1.10, 0.42)], 0.035)), '#5a4030', bevel=0.012, gloss=0.1, shadow=0.3)
    can = ells([(0.82, 0.30, 0.18, 0.10), (1.02, 0.24, 0.22, 0.13), (1.20, 0.30, 0.16, 0.10), (0.94, 0.36, 0.20, 0.08), (1.12, 0.37, 0.18, 0.08)])
    cv.shape(can, vgrad('#5a9a48', '#2f6a30', 0.14, 0.45), bevel=0.05, gloss=0.1, shadow=0.35)
    cv.add('#d0f0a0', np.clip((noise(cv.rng, 16, 2) - 0.6) * 3, 0, 1) * can * 0.3)
    wraps = ['#d8502a', '#c82a7a', '#e8b830', '#2a8a6a', '#7a3ab0', '#e07a2a']
    for i, x in enumerate((0.74, 0.84, 0.94, 1.04, 1.14, 1.23)):
        P = dict(h=(x, 0.575), n=(x, 0.615), p=(x + 0.005, 0.74), dir=-1, l1=[(x - 0.005, 0.80), (x - 0.01, 0.855)], l2=[(x + 0.01, 0.80), (x + 0.015, 0.855)],
                 a1=[(x - 0.025, 0.68), (x - 0.04, 0.71)])
        fig(cv, P, 0.30, wraps[i % 6], legc=wraps[i % 6], skin='#7a4a2c', feet=None,
            mid=(lambda x=x, c=wraps[(i + 2) % 6]: cv.shape(poly([(x - 0.03, 0.66), (x + 0.03, 0.66), (x + 0.04, 0.86), (x - 0.04, 0.86)]), c, bevel=0.008,
                                                           gloss=0.15, shadow=0.15, outline=0.45)))
        cv.shape(ell(x, 0.555, 0.028, 0.018), wraps[(i + 3) % 6], bevel=0.006, shadow=0, outline=0.45)
        kx = x - 0.05
        cv.shape(union(ell(kx, 0.725, 0.018, 0.02), poly([(kx - 0.02, 0.745), (kx + 0.02, 0.745), (kx + 0.022, 0.855), (kx - 0.022, 0.855)])),
                 ['#f0e8d0', '#e8c060', '#9ad0e8'][i % 3], bevel=0.008, gloss=0.2, shadow=0.2, outline=0.45)
        D(cv, ell(kx, 0.722, 0.016, 0.018), '#6a4028', outline=0.3)
    # the jeep (left)
    jeep(cv, -0.02, 0.86, 0.36, d=1)
    # the health worker vaccinating a child
    kx = 0.56
    cv.shape(union(ell(kx, 0.68, 0.032, 0.036), poly([(kx - 0.04, 0.715), (kx + 0.04, 0.715), (kx + 0.045, 0.88), (kx - 0.045, 0.88)])), '#e8c060',
             bevel=0.012, gloss=0.2, shadow=0.3)
    D(cv, ell(kx, 0.675, 0.03, 0.033), '#6a4028', bevel=0.012, outline=0.4)
    cv.shape(union(ell(kx, 0.655, 0.033, 0.016) * band(0, 0.66)), '#1e1410', bevel=0.004, shadow=0, outline=0.3)
    limb(cv, [(kx - 0.03, 0.73), (kx - 0.07, 0.77)], 0.022, '#6a4028')
    M = dict(h=(0.66, 0.53), n=(0.66, 0.575), p=(0.665, 0.73), dir=-1, l1=[(0.66, 0.81), (0.655, 0.885)], l2=[(0.675, 0.81), (0.68, 0.885)],
             a1=[(0.62, 0.66), (0.59, 0.70)])
    fig(cv, M, 0.36, '#2a8a9a', legc='#2a8a9a', skin='#6a4028', feet=None,
        mid=lambda: cv.shape(poly([(0.625, 0.66), (0.70, 0.66), (0.71, 0.89), (0.615, 0.89)]), '#2a8a9a', bevel=0.008, gloss=0.15, shadow=0.15, outline=0.45))
    cv.shape(ell(0.66, 0.51, 0.032, 0.02), '#e8b830', bevel=0.006, shadow=0, outline=0.45)
    H = dict(h=(0.455, 0.58), n=(0.45, 0.625), p=(0.43, 0.76), dir=1, a2=[(0.48, 0.69), (0.52, 0.715)], l2=[(0.40, 0.84), (0.37, 0.89)],
             l1=[(0.47, 0.83), (0.48, 0.89)], a1=[(0.49, 0.72), (0.53, 0.735)])

    def hmid():
        cv.shape(poly([(0.395, 0.70), (0.47, 0.70), (0.49, 0.84), (0.38, 0.84)]), '#f4f4f0', bevel=0.01, gloss=0.2, shadow=0.15, outline=0.45)
        cv.shape(ell(0.455, 0.56, 0.032, 0.018) * band(0, 0.57), '#1e1410', bevel=0.004, shadow=0, outline=0.3)
        thin(cv, line([(0.53, 0.735), (0.548, 0.728)], 0.004), '#e8eef4', sh=0, ol=0.3)
    fig(cv, H, 0.38, '#f4f4f0', legc='#4a5a7a', skin='#7a4a2c', feet='#2a2018', mid=hmid)
    cv.shape(rect(0.30, 0.78, 0.38, 0.84), '#3a6ab0', bevel=0.008, gloss=0.4, shadow=0.3)
    D(cv, rect(0.31, 0.79, 0.37, 0.80), '#f4f4f0')
    return fin(cv, 'violet')


def hz_smallpox_eradication():
    return _smallpox_splash() if WIDE else _smallpox_icon()


# --- Nubian Monuments Campaign
def _nubian_icon():
    cv = Canvas(6111)
    sky2(cv, '#123c8a', '#5a9ad0', horizon=1.0, clouds=0.15)
    s, cx, cy = 1.0, 0.5, 0.66
    pharaoh(cv, cx, cy, s, '#d8884a', outline=0.6, shadow=0.45)
    for sx in (-1, 1):
        cv.mul(line([(cx + sx * 0.10, cy - 0.04), (cx + sx * 0.135, cy - 0.05)], 0.01), 0.5)
    y0, y1 = cy + 0.045, cy + 0.02
    cut = line([(0.04, y0), (0.96, y1)], 0.02)
    head = union(poly([(cx - 0.30 * s, cy - 0.10 * s), (cx + 0.30 * s, cy - 0.10 * s), (cx + 0.345 * s, cy + 0.06 * s), (cx + 0.25 * s, cy + 0.42 * s),
                       (cx - 0.25 * s, cy + 0.42 * s), (cx - 0.345 * s, cy + 0.06 * s)]), ell(cx, cy, 0.16 * s, 0.22 * s))
    cv.over('#1e0e04', cut * head)
    cv.add('#ffe8c0', line([(0.04, y0 + 0.014), (0.96, y1 + 0.014)], 0.006) * head * 0.6)
    cv.over('#1e0e04', line([(cx + 0.012, y1), (cx + 0.02, 1.05)], 0.012) * band(y1, 2) * head * 0.85)
    return fin(cv, 'violet')


def lattice_m(cx, base, h, wb=0.16, wt=0.06, n=6, lw=0.008):
    xb, xt = h * wb / 2, h * wt / 2
    top = base - h
    segs = [((cx - xb, base), (cx - xt, top)), ((cx + xb, base), (cx + xt, top))]
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        w0, w1 = xb + (xt - xb) * t0, xb + (xt - xb) * t1
        y0, y1 = base - h * t0, base - h * t1
        segs += [((cx - w1, y1), (cx + w1, y1)), ((cx - w0, y0), (cx + w1, y1)), ((cx + w0, y0), (cx - w1, y1))]
    return lines(segs, lw)


def _nubian_splash():
    cv = Canvas(6112)
    sky2(cv, '#1f6ac0', '#eaf0f4', horizon=0.62, clouds=0.15)
    lightpool(cv, 0.5, -0.1, 0.9, '#ffffff', 0.25)
    # rising lake behind, left
    cv.over(vgrad('#2a62b8', '#123a8a', 0.55, 0.72), poly([(XL, 0.55), (0.10, 0.55), (0.10, 0.74), (XL, 0.74)], soft=1.0))
    cv.add('#ffffff', lines([((x, y), (x + 0.06, y)) for x in np.arange(XMIN, 0.05, 0.09) for y in (0.60, 0.66)], 0.003) * 0.4)
    # cliff with the cut facade and the four colossi
    cliff = poly([(-0.02, 0.76), (0.0, 0.30), (0.08, 0.22), (0.30, 0.20), (0.52, 0.17), (0.74, 0.21), (0.92, 0.20), (1.00, 0.30), (1.03, 0.76)], soft=1.2)
    cv.shape(cliff, vgrad('#c87a44', '#9a5a30', 0.2, 0.76), bevel=0.03, gloss=0.05, shadow=0.35)
    texture(cv, 0.0)
    cv.shape(rect(0.04, 0.24, 0.96, 0.78), vgrad('#dc9858', '#b47040', 0.24, 0.78), bevel=0.012, depth=-0.5, gloss=0.05, shadow=0, outline=0.35)
    cv.shape(union(rect(0.465, 0.56, 0.535, 0.76), ell(0.50, 0.56, 0.035)), '#2a160c', bevel=0.006, depth=-1, shadow=0, gloss=0)
    s = 0.52
    colossus(cv, 0.15, 0.78, s)
    colossus(cv, 0.375, 0.78, s)
    colossus(cv, 0.625, 0.78, s, keep=0.66)
    colossus(cv, 0.85, 0.78, s, keep=0.36)
    # crane lifting a colossal face
    cv.shape(lattice_m(1.22, 0.88, 0.82, wb=0.14, wt=0.06), '#7a8490', bevel=0.003, shadow=0.25, outline=0.45, ow=0.006)
    jib = union(lines([((0.90, 0.055), (1.40, 0.055)), ((0.90, 0.08), (1.40, 0.08))], 0.008),
                lines([((0.90 + i * 0.05, 0.08), (0.925 + i * 0.05, 0.055)) for i in range(10)], 0.005),
                lines([((1.22, 0.015), (0.94, 0.055))], 0.004))
    cv.shape(jib, '#7a8490', bevel=0.003, shadow=0.25, outline=0.45, ow=0.006)
    cv.shape(rect(1.20, 0.02, 1.24, 0.09), "#e0b030", bevel=0.006, gloss=0.4, shadow=0.2)
    hx = 1.07
    thin(cv, line([(hx, 0.08), (hx, 0.14)], 0.005), '#3a3a40')
    cv.shape(rect(hx - 0.012, 0.135, hx + 0.012, 0.15), '#e0b030', bevel=0.003, gloss=0.4, shadow=0.1)
    thin(cv, lines([((hx, 0.15), (hx - 0.075, 0.27)), ((hx, 0.15), (hx + 0.075, 0.27))], 0.004), '#3a3a40')
    pharaoh(cv, hx, 0.36, 0.34, '#d48a4c', crown=False, beard=False, outline=0.5, shadow=0.5)
    cv.over('#5a3016', rect(hx - 0.085, 0.497, hx + 0.085, 0.505) * 0.7)
    # sand, numbered blocks, workers
    sand = poly([(XL, 0.74), (0.2, 0.765), (0.6, 0.77), (XR, 0.74), (XR, 1.06), (XL, 1.06)], soft=1.5)
    cv.over(vgrad('#ecc488', '#c8964e', 0.74, 1.0), sand)
    texture(cv, 0.08, 20)
    for i, (x, b, w, h) in enumerate(((-0.17, 0.92, 0.10, 0.07), (-0.07, 0.92, 0.09, 0.07), (-0.12, 0.85, 0.10, 0.065), (0.06, 0.90, 0.09, 0.06),
                                      (0.70, 0.93, 0.11, 0.075), (0.82, 0.93, 0.10, 0.07), (0.76, 0.86, 0.10, 0.065), (1.12, 0.95, 0.12, 0.08),
                                      (1.03, 0.89, 0.09, 0.06))):
        numbered_block(cv, x, b, w, h, '#d89050' if i % 2 else '#cc8448', seed=i)
    robes = '#f2f0e8'
    for (x, b, s2, d) in ((0.20, 0.92, 0.20, 1), (0.30, 0.90, 0.19, -1), (0.48, 0.94, 0.21, 1), (0.95, 0.94, 0.20, -1), (0.60, 0.88, 0.18, 1)):
        P = dict(h=(x, b - s2 * 0.88), n=(x, b - s2 * 0.80), p=(x, b - s2 * 0.45), dir=d, l1=[(x + 0.01 * d, b - s2 * 0.22), (x + 0.02 * d, b)],
                 l2=[(x - 0.01 * d, b - s2 * 0.22), (x - 0.02 * d, b)], a1=[(x + 0.04 * d, b - s2 * 0.58), (x + 0.06 * d, b - s2 * 0.66)])
        fig(cv, P, s2, robes, legc=robes, skin='#7a4a2c', feet=None,
            mid=(lambda x=x, b=b, s2=s2: (cv.shape(poly([(x - s2 * 0.13, b - s2 * 0.5), (x + s2 * 0.13, b - s2 * 0.5), (x + s2 * 0.16, b), (x - s2 * 0.16, b)]),
                                                    robes, bevel=0.006, gloss=0.1, shadow=0.15, outline=0.45),
                                           cv.shape(ell(x, b - s2 * 0.93, s2 * 0.09, s2 * 0.06) * band(0, b - s2 * 0.91), '#f0c838', bevel=0.004,
                                                    gloss=0.6, shadow=0, outline=0.45))))
    return fin(cv, 'violet')


def hz_nubian_monuments_campaign():
    return _nubian_splash() if WIDE else _nubian_icon()


# --- International Geophysical Year
def sputnik(cv, cx, cy, r, ends):
    for (ex, ey) in ends:
        cv.shape(line([(cx, cy), (ex, ey)], max(0.006, r * 0.1)), '#d8dee6', bevel=0.003, gloss=0.8, shadow=0.15, outline=0.4, ow=0.005)
    cv.glow(ell(cx, cy, r), '#ffffff', r * 0.5, 0.35)
    cv.shape(ell(cx, cy, r), rgrad(cx - r * 0.35, cy - r * 0.4, r * 1.6, '#ffffff', '#5a6878'), bevel=r * 0.5, depth=1.2, gloss=0.9, shadow=0.2, grad=0)
    cv.add('#ffffff', ell(cx - r * 0.35, cy - r * 0.38, r * 0.22, r * 0.15, soft=2) * 0.8)
    cv.mul(arc(cx, cy, r * 0.98, r * 0.25, 0, 180, max(0.004, r * 0.05)), 0.25)


def _igy_icon():
    cv = Canvas(6113)
    K.space(cv, '#0a1238', nstars=70)
    K.limb(cv, 'earth', y=0.76, r=0.95, cx=0.42)
    d = np.sqrt((XN - 0.42) ** 2 + (YN - (0.76 + 0.95)) ** 2)
    band_ = np.exp(-np.abs(d - 1.01) / 0.03) * (d > 0.95)
    r = noise(cv.rng, 40, 2)
    ang = np.arctan2(YN - 1.71, XN - 0.42)
    streak = 0.5 + 0.5 * np.sin(ang * 260 + r * 4)
    cv.add('#40ff90', np.clip(band_ * (0.4 + 0.8 * streak), 0, 1) * 0.9)
    cv.add('#a060ff', np.clip(np.exp(-np.abs(d - 1.07) / 0.03) * (d > 1.0) * 0.5, 0, 1))
    sputnik(cv, 0.40, 0.33, 0.11, [(0.88, 0.26), (0.90, 0.40), (0.84, 0.52), (0.76, 0.60)])
    return fin(cv, 'violet')


def _igy_splash():
    cv = Canvas(6114)
    cv.fill(vgrad('#04061a', '#1a2a52', 0.0, 0.64))
    K.stars(cv, 90, region=lambda x, y: y < 0.64)
    aurora(cv, 0.40, 0.06, strength=0.85, height=0.24, phase=0.5, freq=3.2)
    aurora(cv, 0.30, 0.05, cols=('#50ffb0', '#c070ff'), strength=0.5, height=0.18, phase=2.2, freq=4.5)
    tr = line([(0.62, 0.11), (0.84, 0.075)], 0.003)
    cv.add('#c8d8ff', blur(tr, 0.002) * 0.35)
    cv.glow(ell(0.84, 0.075, 0.006), '#ffffff', 0.012, 1.0)
    cv.add('#ffffff', ell(0.84, 0.075, 0.005, soft=1.0))
    # snowfield
    snow = Z()
    prof = 0.64 + 0.02 * np.sin(XN * 4.0) + 0.01 * np.sin(XN * 11.0)
    snow = ndi.gaussian_filter((YN >= prof).astype(np.float32), 1.5)
    cv.over(vgrad('#c8d8ec', '#8aa0c4', 0.62, 1.0), snow)
    cv.add('#60ffa0', snow * np.clip(1 - (YN - 0.62) / 0.3, 0, 1) * 0.12)
    # huts half buried, mast, snow vehicle
    for (x, w, h) in ((0.04, 0.20, 0.08), (0.24, 0.14, 0.065), (1.06, 0.18, 0.075)):
        hut = rrect(x - w / 2, 0.66 - h, x + w / 2, 0.70, 0.02)
        cv.shape(hut, '#5a4a40', bevel=0.012, gloss=0.2, shadow=0.3)
        cv.shape(ell(x, 0.66 - h, w * 0.55, 0.018), '#e8f0fa', bevel=0.008, gloss=0.3, shadow=0.1)
        for k in (-1, 1):
            wm = rect(x + k * w * 0.22 - 0.015, 0.63 - h * 0.4, x + k * w * 0.22 + 0.015, 0.655 - h * 0.4 + 0.02)
            cv.glow(wm, '#ffc860', 0.03, 0.6)
            D(cv, wm, '#ffe090', gloss=0.6, outline=0.4)
        cv.shape(ell(x, 0.705, w * 0.62, 0.03), '#d8e4f2', bevel=0.012, gloss=0.2, shadow=0)
    m = lattice_m(0.34, 0.68, 0.46, wb=0.10, wt=0.03, n=8, lw=0.006)
    cv.shape(m, '#4a4a54', bevel=0.003, shadow=0.15, outline=0.4, ow=0.005)
    cv.over('#8a96a8', lines([((0.34, 0.23), (0.22, 0.70)), ((0.34, 0.23), (0.48, 0.70))], 0.002) * 0.6)
    cv.glow(ell(0.34, 0.22, 0.01), '#ff4a3a', 0.02, 1.0)
    # tracked snow vehicle
    vx, vb = 0.92, 0.84
    cv.shape(rrect(vx - 0.13, vb - 0.05, vx + 0.13, vb, 0.025), '#22222a', bevel=0.01, gloss=0.3, shadow=0.35)
    cv.over('#5a5a64', ells([(vx - 0.09 + i * 0.045, vb - 0.025, 0.016, 0.016) for i in range(5)]))
    cv.shape(union(rect(vx - 0.12, vb - 0.12, vx + 0.12, vb - 0.05), rect(vx - 0.05, vb - 0.18, vx + 0.10, vb - 0.11)), '#e06a24', bevel=0.012, gloss=0.4, shadow=0.3)
    wn = rects([(vx - 0.035, vb - 0.165, vx + 0.02, vb - 0.125), (vx + 0.03, vb - 0.165, vx + 0.085, vb - 0.125)])
    cv.glow(wn, '#ffd080', 0.02, 0.5)
    D(cv, wn, '#ffe0a0', gloss=0.6, outline=0.35)
    # two scientists launching a weather balloon
    bx, by = 0.585, 0.29
    thin(cv, line(bez((bx, by + 0.07), (bx + 0.02, 0.50), (0.57, 0.655), 10), 0.003), '#d8e0e8', sh=0, ol=0.2)
    cv.glow(ell(bx, by, 0.07, 0.075), '#c0ffe0', 0.05, 0.4)
    cv.shape(ell(bx, by, 0.065, 0.072), rgrad(bx - 0.02, by - 0.03, 0.1, '#ffffff', '#b8c8d8'), bevel=0.03, gloss=0.7, shadow=0.2, grad=0)
    parka = ['#d8562a', '#2a5ab0']
    for i, (x, d) in enumerate(((0.55, 1), (0.66, -1))):
        P = dict(h=(x, 0.60), n=(x, 0.64), p=(x, 0.76), dir=d, l1=[(x + 0.01 * d, 0.81), (x + 0.015 * d, 0.87)], l2=[(x - 0.01 * d, 0.81), (x - 0.015 * d, 0.87)],
                 a1=([(x + 0.03, 0.62), (0.57, 0.655)] if i == 0 else [(x - 0.04, 0.70), (x - 0.06, 0.68)]))
        fig(cv, P, 0.30, parka[i], legc='#2a2a34', skin='#e8b890', feet='#1a1a1a', tw=0.26,
            mid=(lambda x=x, c=parka[i]: cv.shape(sub(ell(x, 0.60, 0.032, 0.035), ell(x + 0.003, 0.603, 0.018, 0.022)), '#e8dcc4', bevel=0.006, gloss=0.2,
                                                  shadow=0, outline=0.45)))
    cv.shape(rect(0.585, 0.665, 0.61, 0.695), '#f2f2ea', bevel=0.003, shadow=0.15, outline=0.4)
    return fin(cv, 'violet')


def hz_geophysical_year():
    return _igy_splash() if WIDE else _igy_icon()


# --- Submarine Cable Ring
def cable_face(cv, cx, cy, r):
    cv.shape(ell(cx, cy, r), '#16161a', bevel=r * 0.18, gloss=0.5, shadow=0.45)
    n = 18
    ar = r * 0.095
    for i in range(n):
        a = 2 * math.pi * i / n
        x, y = cx + r * 0.76 * math.cos(a), cy + r * 0.76 * math.sin(a)
        cv.shape(ell(x, y, ar), rgrad(x - ar * 0.4, y - ar * 0.4, ar * 1.6, '#f0f4f8', '#5a6470'), bevel=ar * 0.6, gloss=0.8, shadow=0.15, outline=0.45,
                 ow=0.004, grad=0)
    cv.shape(ell(cx, cy, r * 0.62), '#e8e4d6', bevel=r * 0.08, gloss=0.4, shadow=0.25)
    cv.shape(ell(cx, cy, r * 0.42), '#c8743a', bevel=r * 0.06, gloss=0.8, shadow=0.15)
    core = ell(cx, cy, r * 0.32)
    cv.shape(core, '#0a2a3a', bevel=r * 0.05, depth=-1, gloss=0, shadow=0, outline=0.4)
    cv.glow(core, '#40e8ff', r * 0.4, 0.8)
    pts = [(cx, cy)] + [(cx + r * 0.19 * math.cos(2 * math.pi * k / 6), cy + r * 0.19 * math.sin(2 * math.pi * k / 6)) for k in range(6)]
    fm = ells([(x, y, r * 0.065, r * 0.065) for x, y in pts])
    cv.glow(fm, '#9ff8ff', r * 0.15, 1.0)
    cv.shape(fm, '#c8ffff', bevel=r * 0.03, gloss=0.9, shadow=0, outline=0.2)


def _cable_icon():
    cv = Canvas(6115)
    cv.fill(rgrad(0.4, 0.38, 0.8, '#155a72', '#04141e'))
    texture(cv, 0.12, 6)
    gx, gy, gr = 0.36, 0.36, 0.25
    rm = rot(ring(gx, gy, gr * 1.45, gr * 0.42, 0.016), 20, gx, gy)
    back = rm * rot(band(-1, gy), 20, gx, gy)
    cv.glow(back, '#40e0ff', 0.02, 0.6)
    cv.over('#7ff0ff', back * 0.9)
    K.planet(cv, gx, gy, gr, 'earth')
    front = rm * rot(band(gy, 2), 20, gx, gy)
    cv.glow(front, '#40e0ff', 0.02, 0.8)
    cv.shape(front, '#9ff6ff', bevel=0.004, gloss=0.8, shadow=0.2, outline=0.4, ow=0.005)
    # a length of cable coming out of the depth toward the viewer
    cx, cy, r = 0.64, 0.64, 0.25
    body = poly([(cx + r * 0.9, cy - r * 0.4), (1.3, 0.75), (1.3, 1.3), (cx - r * 0.4, cy + r * 0.9)])
    cv.shape(body, hgrad('#2a2a30', '#0a0a0c', cx, 1.0), bevel=0.04, gloss=0.4, shadow=0.4)
    cable_face(cv, cx, cy, r)
    return fin(cv, 'violet')


def fish(cv, cx, cy, s, col='#9ad8d8', d=1):
    m = union(ell(cx, cy, s, s * 0.38), poly([(cx - d * s * 0.85, cy), (cx - d * s * 1.4, cy - s * 0.45), (cx - d * s * 1.4, cy + s * 0.45)]))
    cv.shape(m, col, bevel=s * 0.25, gloss=0.6, shadow=0.1, outline=0.35, ow=0.004)


def _cable_splash():
    cv = Canvas(6116)
    WL = 0.47
    sky2(cv, '#3a8ad8', '#d8eef8', '#ffffff', horizon=WL, clouds=0.35)
    cv.over('#7aa8c8', band(WL - 0.012, WL, 1.0) * 0.6)
    cv.over(vgrad('#1a8a9a', '#021820', WL, 1.0), band(WL, 1.06, 0.8))
    ang = np.arctan2(YN - (WL - 0.4), XN - 0.3)
    rays = np.clip(np.sin(ang * 40 + noise(cv.rng, 3, 1) * 3) - 0.3, 0, 1) * np.clip(1 - (YN - WL) / 0.45, 0, 1) * (YN > WL)
    cv.add('#6ad8e0', ndi.gaussian_filter(rays, 3.0) * 0.18)
    # sea floor
    floor = ndi.gaussian_filter((YN >= 0.86 + 0.03 * np.sin(XN * 6) + 0.015 * np.sin(XN * 17)).astype(np.float32), 1.5)
    cv.over(vgrad('#2a4a48', '#0a1618', 0.84, 1.0), floor)
    for (x, y, rx, ry) in ((0.12, 0.88, 0.07, 0.05), (0.30, 0.90, 0.05, 0.035), (0.86, 0.87, 0.09, 0.06), (1.10, 0.89, 0.06, 0.04), (-0.12, 0.88, 0.08, 0.05)):
        cv.shape(ell(x, y, rx, ry) * band(0, y + ry * 0.5), '#3a4a48', bevel=0.02, gloss=0.1, shadow=0.3)
    for (x, h) in ((0.05, 0.12), (0.92, 0.15), (1.16, 0.10), (-0.08, 0.13)):
        thin(cv, line(bez((x, 0.89), (x + 0.03, 0.89 - h * 0.5), (x - 0.01, 0.89 - h), 8), 0.008), '#2a6a4a', sh=0, ol=0.2)
    # the cable: from the stern sheave down to the floor and away into the dark
    path = bez((0.06, 0.29), (-0.04, 0.32), (-0.02, WL), 8) + bez((-0.02, WL), (0.0, 0.85), (0.50, 0.905), 14)[1:] + bez((0.50, 0.905), (0.95, 0.93), (XR, 0.915), 10)[1:]
    cab = line(path, 0.016)
    cv.shape(cab, '#141418', bevel=0.006, gloss=0.5, shadow=0.3, outline=0.4)
    cv.over('#021820', cab * band(0.6, 1.06) * np.clip((XN - 0.5) / 0.75, 0, 1) * 0.7)
    for (x, y, s, d) in ((0.36, 0.62, 0.022, 1), (0.40, 0.65, 0.018, 1), (0.33, 0.66, 0.02, 1), (0.70, 0.74, 0.026, -1), (0.75, 0.77, 0.02, -1),
                         (1.02, 0.62, 0.02, -1), (-0.16, 0.70, 0.022, 1), (0.18, 0.80, 0.016, 1)):
        fish(cv, x, y, s, '#9ad8d8', d)
    # the cable ship, seen low on the water
    hull = poly([(0.02, 0.36), (1.02, 0.34), (1.16, 0.30), (1.10, 0.52), (0.06, 0.54)])
    cv.shape(hull * band(0, WL), '#f2f4f6', bevel=0.016, gloss=0.4, shadow=0.35)
    D(cv, band(0.36, 0.38) * hull, '#2a4a7a', outline=0.3)
    cv.over('#8a2a24', hull * band(WL, 1) * 0.55)
    cv.over('#1a5a6a', hull * band(WL, 1) * 0.35)
    sup = union(rect(0.62, 0.20, 0.98, 0.35), rect(0.70, 0.13, 0.94, 0.21), rect(0.76, 0.08, 0.90, 0.14))
    cv.shape(sup, '#f4f6f8', bevel=0.012, gloss=0.4, shadow=0.3)
    D(cv, rects([(0.64 + i * 0.04, 0.24, 0.665 + i * 0.04, 0.27) for i in range(8)] + [(0.72 + i * 0.04, 0.16, 0.745 + i * 0.04, 0.185) for i in range(5)]),
      '#2a3a50', outline=0.2)
    cv.shape(rect(0.80, 0.02, 0.86, 0.10), '#c8302a', bevel=0.008, gloss=0.3, shadow=0.2)
    thin(cv, line([(0.92, 0.08), (0.92, -0.05)], 0.006), '#5a6470')
    thin(cv, lines([((0.04, 0.36), (0.10, 0.18)), ((0.16, 0.36), (0.10, 0.18))], 0.014), '#e8ecf0')
    cv.shape(ring(0.07, 0.25, 0.065, 0.065, 0.016), '#c8302a', bevel=0.006, gloss=0.5, shadow=0.3)
    cv.shape(lines([((0.07 + 0.06 * math.cos(a), 0.25 + 0.06 * math.sin(a)), (0.07 - 0.06 * math.cos(a), 0.25 - 0.06 * math.sin(a)))
                    for a in np.linspace(0, math.pi, 4, endpoint=False)], 0.006), '#c8302a', bevel=0.003, shadow=0.1, outline=0.35)
    cv.shape(ell(0.07, 0.25, 0.014), '#5a6470', bevel=0.005, gloss=0.6, shadow=0)
    cv.shape(line([(0.20, 0.33), (0.10, 0.19), (0.07, 0.185)], 0.014), '#141418', bevel=0.005, gloss=0.5, shadow=0.2, outline=0.4)
    cv.add('#ffffff', band(WL - 0.004, WL + 0.004, 1.5) * 0.5)
    cv.add('#ffffff', ell(-0.02, WL, 0.04, 0.008, soft=2) * 0.8)
    return fin(cv, 'violet')


def hz_submarine_cable_ring():
    return _cable_splash() if WIDE else _cable_icon()


# --- Millennium Seed Bank Partnership
def seed_jar(cv, x0, y0, x1, y1, lid='#c8ced6', frost=0.5, seeds=120, seed_s=0.02):
    body = rrect(x0, y0, x1, y1, (x1 - x0) * 0.16)
    cv.shape(body, '#d8ecf4', bevel=(x1 - x0) * 0.12, gloss=0.6, shadow=0.4)
    inner = rrect(x0 + (x1 - x0) * 0.07, y0 + (y1 - y0) * 0.08, x1 - (x1 - x0) * 0.07, y1 - (y1 - y0) * 0.04, (x1 - x0) * 0.12)
    seed_fill(cv, inner, seed_s, seeds)
    cv.add('#ffffff', rect(x0 + (x1 - x0) * 0.14, y0 + (y1 - y0) * 0.12, x0 + (x1 - x0) * 0.24, y1 - (y1 - y0) * 0.1) * 0.35)
    cv.add('#e8f6ff', body * np.clip((noise(cv.rng, 30, 2) - 0.45) * 3, 0, 1) * frost)
    cv.shape(rrect(x0 - (x1 - x0) * 0.03, y0 - (y1 - y0) * 0.12, x1 + (x1 - x0) * 0.03, y0 + (y1 - y0) * 0.02, (x1 - x0) * 0.04), lid,
             bevel=(x1 - x0) * 0.06, gloss=0.7, shadow=0.25)


def _seedbank_icon():
    cv = Canvas(6117)
    K.interior(cv, '#142436', '#58789a', 0.45, 0.42)
    cv.shape(band(0.86, 1.06), '#9ab0c4', bevel=0.01, gloss=0.3, shadow=0, outline=0.4)
    seed_jar(cv, 0.20, 0.30, 0.62, 0.86, seeds=150, seed_s=0.026)
    # seedling
    cv.shape(ell(0.78, 0.865, 0.11, 0.045) * band(0, 0.87), '#6a4424', bevel=0.02, gloss=0.2, shadow=0.35)
    thin(cv, line(bez((0.78, 0.85), (0.76, 0.75), (0.79, 0.66), 8), 0.016), '#4ab040', sh=0.2)
    for (lx, ly, a, s) in ((0.71, 0.63, -20, 0.20), (0.86, 0.60, -150, 0.20)):
        lf = X.leaf(lx, ly, s, a)
        cv.glow(lf, '#a0ff80', 0.02, 0.3)
        cv.shape(lf, '#56d040', bevel=0.02, gloss=0.6, shadow=0.3)
    edge = 1 - ell(0.5, 0.5, 0.62, 0.62, soft=0)
    cv.add('#e8f6ff', blur(edge, 0.05) * np.clip((noise(cv.rng, 20, 3) - 0.35) * 2.5, 0, 1) * 0.5)
    return fin(cv, 'violet')


def _seedbank_splash():
    cv = Canvas(6118)
    VX, VY = 0.50, 0.48
    bx0, by0, bx1, by1 = 0.30, 0.30, 0.70, 0.66
    cv.fill('#dfe8f0')
    ceil = poly([(XL, -0.02), (XR, -0.02), (bx1, by0), (bx0, by0)])
    cv.over(vgrad('#b8c8d8', '#e8eef4', 0, by0), ceil)
    for t in (0.15, 0.45, 0.75):
        y = by0 * t
        f = 1 - t
        lm = poly([(VX - 0.22 * f - 0.10 * (1 - f), y - 0.004), (VX + 0.22 * f + 0.10 * (1 - f), y - 0.004),
                   (VX + 0.2 * f + 0.09 * (1 - f), y + 0.02 * f + 0.006), (VX - 0.2 * f - 0.09 * (1 - f), y + 0.02 * f + 0.006)])
        cv.glow(lm, '#ffffff', 0.03, 0.6)
        cv.over('#ffffff', lm)
    floor = poly([(bx0, by1), (bx1, by1), (XR, 1.06), (XL, 1.06)])
    cv.over(vgrad('#a8b8c8', '#7a8ea4', by1, 1.0), floor)
    cv.mul(lines([((VX + (x - VX) * 0.2, by1), (x, 1.06)) for x in np.arange(-0.6, 1.7, 0.2)], 0.003) * floor, 0.25)
    # the lab beyond the glass wall: sunlight, seedlings in trays
    win = rect(bx0, by0, bx1, by1)
    cv.over(vgrad('#fff6d0', '#e8f0c0', by0, by1), win)
    lightpool(cv, 0.42, 0.34, 0.3, '#fff8c0', 0.5)
    cv.add('#fffbe0', poly([(0.30, 0.30), (0.40, 0.30), (0.62, 0.66), (0.48, 0.66)]) * win * 0.3)
    for (y, x0_, x1_) in ((0.54, 0.32, 0.68), (0.62, 0.33, 0.67)):
        cv.shape(rect(x0_, y, x1_, y + 0.022), '#9a7a5a', bevel=0.004, gloss=0.2, shadow=0.2, outline=0.35)
        sp = []
        for i in range(int((x1_ - x0_) / 0.02)):
            x = x0_ + 0.012 + i * 0.02
            sp.append(((x, y), (x - 0.006, y - 0.028)))
            sp.append(((x, y), (x + 0.007, y - 0.024)))
        cv.shape(lines(sp, 0.007), '#4ab040', bevel=0.002, gloss=0.4, shadow=0.1, outline=0.3, ow=0.003)
    cv.shape(sub(rect(bx0 - 0.012, by0 - 0.012, bx1 + 0.012, by1 + 0.006), rect(bx0, by0, bx1, by1)), '#c8d4e0', bevel=0.005, gloss=0.5, shadow=0.2)
    thin(cv, line([(0.50, by0), (0.50, by1)], 0.006), '#c8d4e0', sh=0)
    cv.add('#ffffff', poly([(0.34, 0.31), (0.38, 0.31), (0.32, 0.45), (0.31, 0.45)]) * 0.3)
    # side walls lined with shelves of jars
    jarc = ['#8a5a2c', '#c8902c', '#a83a2a', '#e8c870', '#6a7a2a', '#5a3418', '#d8b890']
    for side in (-1, 1):
        ex = bx0 if side < 0 else bx1
        far_x = XL if side < 0 else XR
        wall = poly([(far_x, -0.02), (ex, by0), (ex, by1), (far_x, 1.06)])
        cv.over(hgrad('#c8d4e0', '#eef2f6', far_x, ex) if side < 0 else hgrad('#eef2f6', '#c8d4e0', ex, far_x), wall)
        for k, sy in enumerate((0.36, 0.50, 0.64)):
            # shelf line from the far wall edge (y at the picture edge) to the back wall
            yn = VY + (sy - VY) * 1.0
            y_edge = VY + (sy - VY) * (abs(far_x - VX) / abs(ex - VX))
            shelf = line([(far_x, y_edge), (ex, yn)], 0.008)
            cv.shape(shelf * wall, '#9aa8b8', bevel=0.003, gloss=0.6, shadow=0.25, outline=0.35, ow=0.004)
            for j in range(9):
                t = (j + 0.5) / 9.0
                x = far_x + (ex - far_x) * t ** 0.7
                f = abs(x - VX) / abs(ex - VX)
                yb = VY + (sy - VY) * f
                h = 0.075 * f
                w = 0.05 * f
                if w < 0.012:
                    continue
                c = jarc[(j * 3 + k * 2 + (side > 0)) % len(jarc)]
                jm = rrect(x - w / 2, yb - h, x + w / 2, yb - 0.004 * f, w * 0.2)
                cv.shape(jm, '#d8ecf4', bevel=w * 0.15, gloss=0.6, shadow=0.2, outline=0.35, ow=0.004)
                cv.shape(rect(x - w * 0.38, yb - h * 0.75, x + w * 0.38, yb - 0.008 * f) * jm, c, bevel=w * 0.1, gloss=0.3, shadow=0, outline=0)
                cv.shape(rect(x - w * 0.55, yb - h - h * 0.12, x + w * 0.55, yb - h + h * 0.06), '#c8ced6', bevel=w * 0.08, gloss=0.6, shadow=0.1,
                         outline=0.3, ow=0.004)
        cv.add('#ffffff', wall * np.clip((noise(cv.rng, 30, 2) - 0.55) * 3, 0, 1) * 0.35)
    # the scientist lifting out a jar
    s = 0.56
    P = dict(h=(0.26, 0.48), n=(0.26, 0.535), p=(0.25, 0.75), dir=1, a2=[(0.33, 0.63), (0.38, 0.59)], a1=[(0.31, 0.68), (0.385, 0.655)],
             l2=[(0.23, 0.86), (0.21, 0.97)], l1=[(0.28, 0.86), (0.29, 0.97)])
    jacket = '#2a5aa0'

    def smid():
        cv.shape(union(ell(0.26, 0.455, 0.045, 0.032) * band(0, 0.47), rect(0.22, 0.45, 0.235, 0.50)), '#c03a3a', bevel=0.01, gloss=0.2, shadow=0, outline=0.45)
        tor = torso_m((0.26, 0.535), (0.25, 0.75), s * 0.28, s * 0.24)
        cv.mul(lines([((0.1, y), (0.4, y + 0.01)) for y in np.arange(0.57, 0.78, 0.04)], 0.004) * tor, 0.3)
        seed_jar(cv, 0.355, 0.55, 0.42, 0.655, seeds=30, seed_s=0.008, frost=0.4)
    fig(cv, P, s, jacket, legc='#3a3a48', skin='#e8b890', tw=0.28, glove='#3a3a44', feet='#2a2a30', mid=smid)
    return fin(cv, 'violet')


def hz_seed_bank_partnership():
    return _seedbank_splash() if WIDE else _seedbank_icon()


# --- Spaceguard Survey
def detection_streak(cv, p0, p1, n, r, col='#ffe6c0', glowc='#ffa040'):
    """A faint moving object caught on successive exposures: a short row of dots, the latest the brightest."""
    for i in range(n):
        t = i / float(n - 1)
        x, y = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
        m = ell(x, y, r * (0.8 + 0.3 * t))
        cv.glow(m, glowc, r * 2.2, 0.35 + 0.55 * t)
        cv.add(col, m * (0.45 + 0.55 * t))


def orbit_arc(cv, pts, w, col='#ffb060', a=0.7):
    m = line(pts, w)
    cv.glow(m, col, w * 2.5, 0.4 * a)
    cv.over(col, m * a)


def _spaceguard_icon():
    cv = Canvas(6119)
    K.space(cv, '#141c50', nstars=60)
    orbit_arc(cv, bez((0.30, 0.50), (0.66, 0.42), (0.94, 0.06), 24), 0.007, '#ffb060', 0.75)
    detection_streak(cv, (0.50, 0.33), (0.80, 0.15), 5, 0.026)
    ridge = poly([(XL, 1.06), (XL, 0.84), (0.20, 0.80), (0.45, 0.83), (0.75, 0.79), (XR, 0.82), (XR, 1.06)], soft=1.2)
    cv.shape(ridge, '#1e2034', bevel=0.02, gloss=0.1, shadow=0.2)
    obs_dome(cv, 0.40, 0.84, 0.25, slit_ang=-30, ry=0.25)
    return fin(cv, 'violet')


def _spaceguard_splash():
    cv = Canvas(6120)
    cv.fill(vgrad('#04051a', '#2e2462', 0.0, 0.66))
    # Milky Way band
    t = (XN - 0.5) * math.cos(math.radians(-28)) + (YN - 0.3) * math.sin(math.radians(-28))
    u = -(XN - 0.5) * math.sin(math.radians(-28)) + (YN - 0.3) * math.cos(math.radians(-28))
    mw = np.exp(-(u / 0.12) ** 2) * (0.6 + 0.6 * noise(cv.rng, 8, 4))
    cv.add('#c8c0e8', np.clip(mw * 0.45, 0, 1))
    cv.mul(np.exp(-(u / 0.025) ** 2) * np.clip((noise(cv.rng, 10, 3) - 0.45) * 3, 0, 1), 0.4)
    K.stars(cv, 120)
    dense = noise(cv.rng, 150, 1)
    cv.add('#ffffff', np.clip((dense - 0.8) * 8, 0, 1) * np.exp(-(u / 0.1) ** 2) * 0.6)
    # a faint asteroid caught as a dotted streak of successive positions, its fitted orbit beside it
    orbit_arc(cv, bez((0.76, 0.43), (1.02, 0.32), (1.30, 0.06), 30), 0.0035, '#ffb060', 0.55)
    detection_streak(cv, (0.86, 0.32), (1.02, 0.225), 6, 0.009)
    # mountain top
    far = poly([(XL, 0.70), (-0.05, 0.62), (0.15, 0.66), (0.35, 0.60), (0.60, 0.63), (0.85, 0.58), (1.05, 0.63), (XR, 0.60), (XR, 1.06), (XL, 1.06)], soft=1.5)
    cv.shape(far, '#2a2448', bevel=0.02, gloss=0.05, shadow=0, outline=0.2)
    near = poly([(XL, 0.88), (0.05, 0.76), (0.25, 0.71), (0.55, 0.70), (0.80, 0.68), (1.00, 0.74), (XR, 0.80), (XR, 1.06), (XL, 1.06)], soft=1.5)
    cv.shape(near, vgrad('#24203a', '#0c0a16', 0.68, 1.0), bevel=0.03, gloss=0.05, shadow=0.3)
    # domes with red work lights
    for (x, b, r, a) in ((0.32, 0.72, 0.17, -30), (0.70, 0.70, 0.13, -24)):
        cv.add('#ff2a2a', blur(poly([(x - r * 0.9, b + 0.01), (x - r * 1.6, b - 0.5), (x - r * 0.6, b - 0.5)]), 0.02) * 0.25)
        obs_dome(cv, x, b, r, slit_ang=a)
        cv.glow(ell(x - r * 0.9, b + 0.005, 0.01), '#ff3a2a', 0.03, 1.0)
        cv.add('#ff4a3a', ell(x, b + 0.02, r * 1.4, 0.03, soft=4) * 0.35)
    cv.add('#ff4a3a', poly([(0.47, 0.73), (0.40, 0.98), (0.56, 0.98)], soft=3) * 0.12)
    return fin(cv, 'violet')


def hz_spaceguard_survey():
    return _spaceguard_splash() if WIDE else _spaceguard_icon()


ICONS.update({
    'hz_transit_of_venus': hz_transit_of_venus,
    'hz_cassini_survey': hz_cassini_survey,
    'hz_prime_meridian_conference': hz_prime_meridian_conference,
    'hz_transcontinental_telegraph': hz_transcontinental_telegraph,
    'hz_smallpox_eradication': hz_smallpox_eradication,
    'hz_nubian_monuments_campaign': hz_nubian_monuments_campaign,
    'hz_geophysical_year': hz_geophysical_year,
    'hz_submarine_cable_ring': hz_submarine_cable_ring,
    'hz_seed_bank_partnership': hz_seed_bank_partnership,
    'hz_spaceguard_survey': hz_spaceguard_survey,
})

if __name__ == '__main__':
    from sheet import run
    run('icons_r2_pj_ua', 'r2_pj_ua', procs=6)
