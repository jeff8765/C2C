"""Horizons round 7 "Tapestry" - story-event pictures (256 px, `event` mode) for batch ZC.

Eighteen true stories of how things came to be known: the clay envelope and its tokens, the bribed schoolmaster,
Aristotle's catfish, the bond traders who read the semaphore, the censor who hid the Encyclopedie, the engine boy,
Davy's potassium, the first two letters of the network, the rift on the drafting table, the Bermuda rule, the
mountain battery, stone made from air, and six space stories (moondust, the parted tether, the comet that stinks,
the last plunge into Jupiter, the breathless biosphere, the solar lens).

People are drawn with body() / hd() from icons_r4_qa.  No text anywhere: writing is suggested by strokes only.

Render:  PAINT_MODE=event python icons_r7_zc.py [ids]
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
from icons_r2_ev import rects, lines, ells, polys, hmask, vmask, rmask, rim, bez, sag, sparkles
from icons_r4_qa import (body, hd, arm_draw, ellp, spoly, sline, arcpts, rp, tfm, shp, motion, steam, edge_m,
                         helmet, sitting, partial)

ICONS = {}


def reg(f):
    ICONS[f.__name__] = f
    return f


# ============================================================== helpers
def stand(cv, x, b, s, d, cloth, skin, arms=None, legs=None, robe=None, robec=None, legc=None, shoe='#3a2a1c',
          sleeve=0.5, hk=None, lean=0.0, sw=0.27, hw=0.22, leg_front=False, hr=0.11, aw=0.075):
    """Standing person: x, b = feet centre / ground, s = height, d = facing.  arms / legs / robe in local units
    (u forward along d, v up from the ground, both in units of s)."""
    dd = d if d else 1

    def R(u, v):
        return (x + dd * (u + lean * v) * s, b - v * s)
    neck, hip, head = R(0, 0.78), R(0, 0.42), R(0.01, 0.92)
    A = arms if arms is not None else ([(-0.05, 0.6), (-0.04, 0.45)], [(0.05, 0.6), (0.07, 0.45)])
    A = tuple(None if a is None else [R(*p) for p in a] for a in A)
    L = legs if legs is not None else ([(0.02, 0.2), (0.03, 0.0)], [(-0.02, 0.2), (-0.03, 0.0)])
    L = tuple(None if l is None else [R(*p) for p in l] for l in L)
    rb = [R(*p) for p in robe] if robe else None
    bd = body(cv, neck, hip, s, d, arms=A, legs=L, cloth=cloth, skin=skin, legc=legc, shoe=shoe, sleeve=sleeve,
              robe=rb, robec=robec, head=head, sw=sw, hw=hw, leg_front=leg_front, aw=aw)
    bd['hm'] = hd(cv, head[0], head[1], hr * s, skin, d=d, **(hk or {}))
    bd['head'] = head
    bd['R'] = R
    return bd


def texture(cv, m, amt=0.25, scale=12, seed_mul=1.0):
    n = noise(cv.rng, scale, 3)
    cv.img = np.clip(cv.img * (1 - m[..., None] * amt * (n[..., None] - 0.5) * 2 * seed_mul), 0, 1)


def blur_img(cv, sigma, m=None):
    """Blur the whole picture (or only where mask m is) by sigma (normalised units)."""
    s = sigma * U
    b = ndi.gaussian_filter(cv.img, (s, s, 0))
    if m is None:
        cv.img = b
    else:
        cv.img = cv.img * (1 - m[..., None]) + b * m[..., None]


def bricks(cv, y0, y1, h=0.055, w=0.12, a=0.3, lw=0.005):
    segs = []
    for i, y in enumerate(np.arange(y0, y1, h)):
        segs.append(((XMIN, y), (XMAX, y)))
        off = w / 2 if i % 2 else 0.0
        for x in np.arange(XMIN + off, XMAX, w):
            segs.append(((x, y), (x, y + h)))
    cv.mul(lines(segs, lw) * band(y0, y1), a)


def jar(cv, x, base, h, col, band_c=None):
    w = h * 0.36
    m = union(ellp(x, base - h * 0.45, w, h * 0.42), rect(x - w * 0.35, base - h * 0.98, x + w * 0.35, base - h * 0.7),
              ell(x, base - h * 0.98, w * 0.5, h * 0.06), ell(x, base - h * 0.06, w * 0.45, h * 0.08))
    cv.shape(m, col, bevel=w * 0.5, gloss=0.25, shadow=0.35, outline=0.5, ow=0.006)
    cv.mul(ell(x, base - h * 0.98, w * 0.33, h * 0.035), 0.7)
    if band_c:
        cv.over(band_c, m * band(base - h * 0.66, base - h * 0.62) * 0.7)
    return m


def clay_token(cv, kind, x, y, s, col, ang=0.0, inset=False):
    if kind == 'cone':
        m = poly(tfm([(-0.5, 0.45), (-0.2, -0.5), (0, -0.85), (0.2, -0.5), (0.5, 0.45), (0, 0.6)], x, y, s, ang))
    elif kind == 'disc':
        m = ellp(x, y, s * 0.75, s * 0.38, ang)
    elif kind == 'tetra':
        m = poly(tfm([(-0.6, 0.4), (0, -0.6), (0.6, 0.4)], x, y, s, ang))
    elif kind == 'cyl':
        m = poly(tfm([(-0.75, -0.25), (0.75, -0.25), (0.75, 0.25), (-0.75, 0.25)], x, y, s, ang))
    else:
        m = ell(x, y, s * 0.5)
    if inset:
        cv.shape(m, darken(col, 0.25), bevel=s * 0.3, depth=-1.2, gloss=0.0, shadow=0, outline=0.25, ow=0.004)
    else:
        cv.shape(m, col, bevel=s * 0.35, gloss=0.3, shadow=0.35, outline=0.5, ow=0.005)
        if kind == 'disc':
            cv.over(darken(col, 0.3), m * shift(ellp(x, y, s * 0.75, s * 0.38, ang), 0, s * 0.18) * 0.0)
    return m


def window_light(cv, pts, col='#fff4d0', a=0.25, soft=0.02):
    cv.add(col, blur(poly(pts), soft) * a)


# ============================================================== 1. the clay envelope
@reg
def hz_zc_clay_envelope():
    cv = Canvas(7101)
    cv.fill(vgrad('#5a3a22', '#9a6a40', 0.0, 0.64))
    texture(cv, band(0, 0.64), 0.18, 9)
    bricks(cv, 0.035, 0.64, 0.058, 0.13, 0.3)
    cv.add('#ffd8a0', rmask(0.12, 0.08, 0.85) ** 1.5 * 0.4)
    for (x, h, c) in ((0.11, 0.38, '#b8683a'), (0.25, 0.3, '#a85a30'), (0.74, 0.32, '#b06438'), (0.89, 0.4, '#9a5230')):
        jar(cv, x, 0.67, h, c, '#3a2214')
    cv.over(vgrad('#7a5432', '#4a3020', 0.62, 1.0), band(0.63, 1.1))
    mat = poly([(-0.05, 0.67), (1.05, 0.67), (1.2, 1.05), (-0.2, 1.05)])
    cv.shape(mat, '#c8a864', bevel=0.01, gloss=0.1, shadow=0.3, outline=0.4)
    w1 = (np.sin(XN * 2 * math.pi / 0.045) > 0)
    w2 = (np.sin(YN * 2 * math.pi / 0.035) > 0)
    cv.mul(mat * blur((w1 ^ w2).astype(np.float32), 0.002) * 0.18)
    cv.mul(mat * lines([((XMIN, y), (XMAX, y)) for y in np.arange(0.68, 1.0, 0.0175)], 0.003), 0.25)
    # the ball
    bx, by, br = 0.42, 0.49, 0.18
    cv.mul(blur(ell(bx + 0.05, 0.685, br * 1.15, 0.04), 0.02), 0.55)
    ball = ell(bx, by, br)
    cv.shape(ball, rgrad(bx - 0.08, by - 0.1, br * 1.8, '#d49a5c', '#7a4a24'), bevel=0.12, gloss=0.04, shadow=0, outline=0.6, ow=0.008)
    texture(cv, ball, 0.22, 40)
    texture(cv, ball, 0.12, 12)
    # cylinder-seal roll: an inset band of little figures across the top of the ball
    sb = arc(bx + 0.01, by + 0.07, br * 0.9, br * 0.62, 196, 300, 0.042) * ball
    cv.shape(sb, '#a8723e', bevel=0.012, depth=-1.0, gloss=0.0, shadow=0, outline=0.35, ow=0.004)
    figs = Z()
    for i, a in enumerate(np.arange(204, 296, 13)):
        t = math.radians(a)
        fx, fy = bx + 0.01 + br * 0.9 * math.cos(t), by + 0.07 + br * 0.62 * math.sin(t)
        if i % 2:
            figs = union(figs, line([(fx, fy - 0.01), (fx, fy + 0.012)], 0.006), ell(fx, fy - 0.014, 0.0065))
        else:
            figs = union(figs, line([(fx - 0.008, fy + 0.01), (fx, fy - 0.012), (fx + 0.008, fy + 0.01)], 0.005))
    cv.mul(figs * sb, 0.5)
    # token impressions
    for (k, x, y, s, a) in (('cone', 0.31, 0.52, 0.055, 20), ('disc', 0.37, 0.6, 0.045, -10), ('sph', 0.29, 0.43, 0.045, 0),
                            ('cone', 0.4, 0.44, 0.05, -25), ('sph', 0.31, 0.62, 0.035, 0)):
        m = clay_token(cv, k, x, y, s, '#8a5a30', a, inset=True)
        cv.mul(m, 0.25)
    # the broken-open side
    op = poly([(0.43, 0.7), (0.47, 0.62), (0.45, 0.56), (0.5, 0.51), (0.49, 0.46), (0.55, 0.43), (0.57, 0.37),
               (0.62, 0.34), (0.72, 0.5), (0.62, 0.74)]) * ball
    cav = op * ell(bx, by, br - 0.02)
    edge = np.clip(op - cav, 0, 1)
    cv.over('#2e1a0c', op)
    cv.over(rgrad(0.56, 0.6, 0.12, '#6a4020', '#2a160a'), cav)
    cv.shape(edge, '#e2b27a', bevel=0.004, gloss=0.2, shadow=0, outline=0.3, ow=0.003)
    cracks = lines([((0.45, 0.56), (0.38, 0.55), (0.33, 0.58)), ((0.5, 0.51), (0.47, 0.44), (0.43, 0.4), (0.4, 0.36)),
                    ((0.47, 0.62), (0.41, 0.66))], 0.005)
    cv.mul(cracks * ball, 0.6)
    # tokens inside and spilling out
    for (k, x, y, s, c, a) in (('sph', 0.53, 0.6, 0.035, '#d8a870', 0), ('cone', 0.57, 0.55, 0.04, '#c89058', 30),
                               ('disc', 0.56, 0.65, 0.04, '#e0b880', -5)):
        clay_token(cv, k, x, y, s, c, a)
    spill = (('cone', 0.66, 0.72, 0.05, '#d8a870', 60), ('disc', 0.6, 0.79, 0.055, '#e0b880', 10), ('sph', 0.72, 0.8, 0.04, '#c89058', 0),
             ('tetra', 0.54, 0.86, 0.05, '#d09a60', 15), ('cone', 0.8, 0.74, 0.045, '#c08048', -40), ('disc', 0.86, 0.86, 0.05, '#d8a870', -20),
             ('sph', 0.66, 0.9, 0.045, '#e4bc84', 0), ('cyl', 0.42, 0.84, 0.045, '#c89058', 25), ('sph', 0.33, 0.9, 0.035, '#d8a870', 0),
             ('cone', 0.76, 0.92, 0.05, '#e0b07a', 110))
    for (k, x, y, s, c, a) in spill:
        clay_token(cv, k, x, y, s, c, a)
    # a piece of the broken shell
    sh_out = union(ellp(0.17, 0.82, 0.1, 0.035), ellp(0.17, 0.83, 0.1, 0.06) * band(0.82, 1.0))
    cv.shape(sh_out, '#c08a52', bevel=0.02, gloss=0.15, shadow=0.4, outline=0.55, ow=0.005)
    cv.shape(ellp(0.17, 0.818, 0.085, 0.026), '#6a4222', bevel=0.012, depth=-1, gloss=0, shadow=0, outline=0.3, ow=0.003)
    # the clerk's hand with a reed stylus
    cv.shape(line([(0.88, 0.25), (0.665, 0.4)], 0.013), '#d8c070', bevel=0.004, gloss=0.4, shadow=0.35, outline=0.55, ow=0.005)
    lit = '#ffe0b0'
    m, _ = arm_draw(cv, [(1.1, 0.12), (0.97, 0.22), (0.83, 0.3)], 0.75, '#b07848', '#ece4d0', sleeve=0.55)
    rim(cv, m, lit, -0.6, -0.8, 0.5, 0.006)
    cv.shape(ellp(0.8, 0.315, 0.018, 0.01, -35), '#b07848', bevel=0.006, gloss=0.2, shadow=0, outline=0.5, ow=0.004)
    return fin(cv, vig=0.35)


# ============================================================== 2. schooldays
@reg
def hz_zc_schooldays():
    cv = Canvas(7102)
    cv.fill(vgrad('#1a2454', '#5a5a8e', 0.0, 0.2))
    sparkles(cv, 8, 0.1, 0.07, 0.9, 0.15, '#ffffff', 0.002, 0.004, 0.8, 0.2)
    cv.over(vgrad('#8a6a4a', '#5e4028', 0.16, 0.76), band(0.16, 0.76))
    texture(cv, band(0.16, 0.76), 0.16, 10)
    bricks(cv, 0.19, 0.76, 0.05, 0.11, 0.25)
    cv.shape(band(0.15, 0.19), '#a8845c', bevel=0.006, gloss=0.2, shadow=0.35)
    cv.over('#1a1008', rect(0.07, 0.36, 0.17, 0.76))
    cv.shape(rect(0.06, 0.34, 0.18, 0.37), '#6a4a2a', bevel=0.005, shadow=0.3)
    # lamp in its niche
    cv.over('#2a1a0e', union(rect(0.21, 0.32, 0.29, 0.4), ell(0.25, 0.32, 0.04)))
    cv.add('#ffb050', rmask(0.25, 0.34, 0.75) ** 2 * 0.55)
    cv.shape(union(ellp(0.25, 0.385, 0.03, 0.012), ellp(0.275, 0.38, 0.012, 0.006, -20)), '#b86a3a', bevel=0.006, gloss=0.3, shadow=0.3, outline=0.5, ow=0.004)
    K.flame(cv, 0.283, 0.377, 0.035)
    # floor
    cv.over(vgrad('#a07850', '#5a3e26', 0.76, 1.0), band(0.76, 1.1))
    cv.mul(lines([((XMIN, y), (XMAX, y)) for y in (0.8, 0.85, 0.91, 0.98)] +
                  [((0.5 + (k - 7) * 0.07, 0.76), (0.5 + (k - 7) * 0.16, 1.0)) for k in range(15)], 0.004) * band(0.76, 1.1), 0.25)
    lt = ('#ffc070', -1, -0.3, 0.5)
    # folded garment on a stool
    cv.shape(rect(0.07, 0.8, 0.19, 0.83), '#6a4428', bevel=0.005, gloss=0.2, shadow=0.35)
    cv.shape(rects([(0.08, 0.83, 0.095, 0.93), (0.165, 0.83, 0.18, 0.93)]), '#5a3a22', bevel=0.004, shadow=0.3)
    for i, c in enumerate(('#2a4a8a', '#3a5a9a', '#2a4a8a')):
        y = 0.8 - 0.022 * (i + 1)
        cv.shape(rrect(0.08, y, 0.18, y + 0.024, 0.008), c, bevel=0.006, gloss=0.25, shadow=0.2, outline=0.5, ow=0.004)
    cv.over('#e0c060', lines([((0.08 + k * 0.012, 0.8), (0.08 + k * 0.012, 0.81)) for k in range(9)], 0.003))
    # the high chair
    wood = '#5a3a22'
    cv.shape(rect(0.19, 0.36, 0.225, 0.93), wood, bevel=0.006, gloss=0.3, shadow=0.35)
    cv.shape(rects([(0.22, 0.63, 0.245, 0.93), (0.37, 0.63, 0.395, 0.93)]), wood, bevel=0.006, gloss=0.3, shadow=0.35)
    cv.shape(rect(0.19, 0.6, 0.41, 0.64), '#6a4428', bevel=0.007, gloss=0.3, shadow=0.35)
    cv.shape(ell(0.19 + 0.0175, 0.355, 0.022), '#e0b040', bevel=0.008, gloss=0.6, shadow=0.2)
    cv.shape(rect(0.36, 0.85, 0.5, 0.885), '#6a4428', bevel=0.005, gloss=0.2, shadow=0.35)
    # the teacher
    sk = '#c08458'
    tb = body(cv, (0.305, 0.39), (0.29, 0.59), 0.56, d=1, arms=([(0.31, 0.5), (0.37, 0.56)], [(0.39, 0.47), (0.465, 0.455)]),
              legs=([(0.4, 0.6), (0.41, 0.85)], [(0.42, 0.61), (0.445, 0.85)]), cloth='#a8784a', skin=sk, sleeve=0.3,
              robe=[(0.23, 0.55), (0.36, 0.55), (0.46, 0.6), (0.47, 0.83), (0.38, 0.83), (0.34, 0.66), (0.24, 0.66)],
              head=(0.315, 0.33), shoe='#4a2a18')
    ph = (YN * 16) % 1.0
    tufts = np.clip(ph * 1.4 - 0.2, 0, 1) * blur((np.sin(XN * 300 + np.floor(YN * 16) * 1.7) > 0.1).astype(np.float32), 0.001)
    cv.mul(tb['mask'] * tufts * band(0.42, 0.85), 0.45)
    cv.add('#f0d8a8', tb['mask'] * np.clip(1 - ph * 5, 0, 1) * band(0.42, 0.85) * 0.3)
    rim(cv, tb['mask'], lt[0], lt[1], lt[2], lt[3], 0.006)
    hd(cv, 0.318, 0.328, 0.056, sk, d=1, expr='serene', hair='bald', hairc='#c8c0b4', nose=0.3, look=(1, 0))
    # the father slips a ring on his finger
    fs = '#b47a50'
    fb = stand(cv, 0.62, 0.935, 0.6, -1, '#3a5a8a', fs,
               arms=([(0.08, 0.6), (0.19, 0.76)], [(0.1, 0.63), (0.205, 0.795)]),
               robe=[(-0.11, 0.47), (0.11, 0.47), (0.13, 0.07), (-0.13, 0.07)], robec='#8a5a3a', sleeve=0.3,
               hk=dict(expr='calm', hair='short', hairc='#1e140c', beard='full', beardc='#1e140c', look=(1, 0)))
    cv.mul(fb['mask'] * ((YN * 30) % 1.0) ** 3 * band(0.62, 0.9), 0.35)
    cv.shape(ring(0.484, 0.452, 0.011, 0.011, 0.006), '#f4c840', bevel=0.003, gloss=0.8, shadow=0.2, outline=0.5, ow=0.003)
    cv.glow(ell(0.48, 0.444, 0.005), '#fff0a0', 0.02, 0.9)
    sparkles(cv, 3, 0.47, 0.43, 0.5, 0.46, '#fff4c0', 0.003, 0.005, 1.0, 0.6)
    # the boy peeks from behind the post
    stand(cv, 0.83, 0.94, 0.42, -1, '#d8c8a0', '#c88a5a', arms=([(0.02, 0.55), (0.06, 0.45)], [(0.05, 0.6), (0.1, 0.5)]),
          lean=0.08, hk=dict(expr='grin', hair='short', hairc='#1e140c', look=(1, 0), tilt=-14))
    cv.shape(rrect(0.755, 0.66, 0.8, 0.725, 0.006), '#c89a62', bevel=0.006, gloss=0.2, shadow=0.3, outline=0.5, ow=0.004)
    cv.mul(lines([((0.762, y), (0.792, y)) for y in (0.675, 0.69, 0.705)], 0.003), 0.4)
    cv.shape(ell(0.775, 0.69, 0.013), '#c88a5a', bevel=0.005, gloss=0.2, shadow=0.1, outline=0.5, ow=0.004)
    post = rect(0.845, 0.16, 0.93, 0.96)
    cv.shape(post, hgrad('#a07850', '#4a3020', 0.845, 0.93), bevel=0.02, gloss=0.2, shadow=0.4, outline=0.55)
    cv.shape(rect(0.83, 0.92, 0.945, 0.96), '#7a5a3a', bevel=0.005, shadow=0.3)
    return fin(cv, vig=0.4)


# ============================================================== 3. the catfish father
def small_fish(cv, x, y, s, d=1, col='#d8e4ea'):
    m = union(ellp(x, y, s, s * 0.34), poly([(x - d * s * 0.8, y), (x - d * s * 1.35, y - s * 0.4), (x - d * s * 1.25, y), (x - d * s * 1.35, y + s * 0.4)]))
    cv.shape(m, vgrad(lighten(col, 0.3), darken(col, 0.3), y - s * 0.4, y + s * 0.4), bevel=s * 0.25, gloss=0.6, shadow=0.15, outline=0.45, ow=0.004)
    cv.over('#101820', ell(x + d * s * 0.6, y - s * 0.06, s * 0.09))


@reg
def hz_zc_catfish_father():
    cv = Canvas(7103)
    WL = 0.37
    # above the surface (seen blurred through it)
    cv.fill(vgrad('#9cc8e0', '#e8efe4', 0.0, WL))
    K.hills(cv, 0.3, '#7a9a6a', amp=0.03)
    hull = spoly([(0.26, 0.29), (0.5, 0.31), (0.92, 0.27), (0.88, 0.35), (0.6, 0.39), (0.32, 0.37)], 4)
    sk = '#c89070'
    stand(cv, 0.77, 0.32, 0.26, -1, '#8a5a3a', sk, arms=([(0.02, 0.6), (0.0, 0.45)], [(0.2, 0.62), (0.36, 0.42)]),
          robe=[(-0.12, 0.47), (0.12, 0.47), (0.12, 0.25), (-0.12, 0.25)],
          hk=dict(expr='surprise', hair='short', hairc='#2a1a10', beard='short', beardc='#2a1a10'))
    sb = body(cv, (0.5, 0.2), (0.6, 0.29), 0.27, d=-1, arms=([(0.47, 0.25), (0.43, 0.27)], [(0.46, 0.24), (0.42, 0.25)]),
              legs=(None, None), cloth='#f0ece0', skin=sk, head=(0.47, 0.17))
    hd(cv, 0.468, 0.168, 0.03, sk, d=-1, expr='awe', hair='short', hairc='#e8e2d8', beard='long', beardc='#e8e2d8', look=(0, 1))
    cv.shape(rrect(0.4, 0.235, 0.445, 0.27, 0.004), '#7a5030', bevel=0.004, gloss=0.3, shadow=0.2, outline=0.5, ow=0.004)
    cv.over('#3a2a1a', rect(0.405, 0.24, 0.44, 0.265))
    cv.shape(hull, '#6a4428', bevel=0.012, gloss=0.25, shadow=0.2, outline=0.5)
    cv.shape(line([(0.27, 0.29), (0.92, 0.27)], 0.008), '#8a5a34', bevel=0.003, shadow=0, outline=0.4)
    blur_img(cv, 0.008)
    cv.over('#9ad8d8', band(0, WL) * 0.25)
    # under the water
    prof = WL + 0.006 * np.sin(XN * 45)
    wm = np.clip((YN - prof) * U / 2.0, 0, 1)
    cv.over(vgrad('#4ab4a8', '#0c3640', WL, 1.0), wm)
    cv.add('#e0fff8', wm * np.clip(1 - (YN - prof) / 0.03, 0, 1) * 0.55)
    rays = Z()
    for x in (0.1, 0.32, 0.55, 0.75, 0.95):
        rays = union(rays, poly([(x, WL), (x + 0.04, WL), (x + 0.2, 1.0), (x + 0.1, 1.0)]))
    cv.add('#c8fff0', blur(rays, 0.02) * wm * vmask(1.0, WL) * 0.2)
    # river bed
    K.hills(cv, 0.86, '#8a7a5a', amp=0.02, seed_scale=6)
    pb = ells([(randx(cv.rng), 0.88 + 0.1 * cv.rng.random(), 0.012 + 0.012 * cv.rng.random(), 0.008) for _ in range(30)])
    cv.shape(pb * band(0.86, 1.1), '#a89a7a', bevel=0.004, gloss=0.3, shadow=0.2, outline=0.3, ow=0.003)
    # eelgrass
    for i, x in enumerate((0.08, 0.13, 0.18, 0.84, 0.89, 0.93, 0.7)):
        h = 0.3 + 0.12 * ((i * 37) % 5) / 5.0
        pts = [(x + 0.02 * math.sin(t * 5 + i), 0.92 - h * t) for t in np.linspace(0, 1, 8)]
        cv.shape(sline(pts, 0.014), '#3a7a3a' if i % 2 else '#4a8a3a', bevel=0.004, gloss=0.2, shadow=0.15, outline=0.4, ow=0.004)
    # the nest of eggs among the plants
    nest = lines([((0.36, 0.86), (0.45, 0.8), (0.55, 0.83)), ((0.42, 0.88), (0.52, 0.79), (0.64, 0.84)),
                  ((0.5, 0.88), (0.6, 0.8), (0.68, 0.86))], 0.008)
    cv.shape(nest, '#5a4a2a', bevel=0.003, shadow=0.2, outline=0.4, ow=0.003)
    eggs = []
    for _ in range(45):
        a = cv.rng.random() * 6.283
        r = cv.rng.random() ** 0.5
        eggs.append((0.52 + 0.13 * r * math.cos(a), 0.82 + 0.035 * r * math.sin(a), 0.009, 0.009))
    cv.shape(ells(eggs), '#f2e8b0', bevel=0.004, gloss=0.6, shadow=0.15, outline=0.35, ow=0.003)
    # small fish kept at bay
    for (x, y, s) in ((0.12, 0.47, 0.024), (0.17, 0.53, 0.026), (0.11, 0.58, 0.022), (0.2, 0.45, 0.02), (0.16, 0.63, 0.024),
                      (0.22, 0.58, 0.02), (0.1, 0.68, 0.02), (0.24, 0.5, 0.018), (0.14, 0.42, 0.018)):
        small_fish(cv, x, y, s, 1)
    # the catfish
    up = [(0.27, 0.6), (0.31, 0.565), (0.38, 0.545), (0.5, 0.55), (0.62, 0.565), (0.74, 0.575), (0.84, 0.575), (0.9, 0.56)]
    lo = [(0.9, 0.6), (0.8, 0.61), (0.66, 0.63), (0.52, 0.65), (0.4, 0.66), (0.31, 0.65), (0.27, 0.63)]
    tail = spoly([(0.88, 0.585), (0.93, 0.53), (0.955, 0.56), (0.94, 0.585), (0.955, 0.62), (0.93, 0.64)], 4)
    fins = union(poly([(0.5, 0.645), (0.88, 0.6), (0.89, 0.625), (0.62, 0.69), (0.5, 0.675)]), tail)
    cv.shape(fins, '#5a5a3a', bevel=0.006, gloss=0.2, shadow=0.2, outline=0.5, ow=0.005)
    cv.mul(fins * (np.sin(XN * 300) > 0.3), 0.25)
    fm = spoly(up + lo, 4)
    cv.shape(fm, vgrad('#5a5a38', '#c8c0a0', 0.55, 0.66), bevel=0.04, gloss=0.35, shadow=0.3, outline=0.6, ow=0.007)
    n = noise(cv.rng, 18, 2)
    cv.mul(fm * np.clip((n - 0.55) * 4, 0, 1) * vmask(0.66, 0.55), 0.35)
    cv.shape(poly([(0.42, 0.55), (0.44, 0.515), (0.47, 0.548)]), '#4a4a2e', bevel=0.003, shadow=0, outline=0.5, ow=0.004)
    cv.shape(ellp(0.37, 0.645, 0.04, 0.014, 35), '#5a5a3a', bevel=0.004, gloss=0.2, shadow=0, outline=0.5, ow=0.004)
    cv.over('#2a2418', line(arcpts(0.265, 0.6, 0.02, 0.02, 20, 120, 8), 0.005))
    barb = union(sline([(0.285, 0.585), (0.22, 0.55), (0.17, 0.53), (0.13, 0.55)], 0.006),
                 sline([(0.285, 0.595), (0.21, 0.6), (0.16, 0.64), (0.15, 0.69)], 0.006),
                 sline([(0.29, 0.635), (0.265, 0.67), (0.25, 0.69)], 0.005), sline([(0.31, 0.64), (0.3, 0.68)], 0.005))
    cv.shape(barb, '#4a4a30', bevel=0.002, gloss=0.2, shadow=0.2, outline=0.5, ow=0.003)
    cv.over('#f4f0d0', ell(0.305, 0.582, 0.009))
    cv.over('#101008', ell(0.303, 0.582, 0.005))
    for (x, y, r) in ((0.24, 0.5, 0.008), (0.25, 0.45, 0.006), (0.23, 0.41, 0.005)):
        cv.shape(ring(x, y, r, r, 0.003), '#e0fff8', bevel=0, shadow=0, outline=0)
    return fin(cv, vig=0.4)


# ============================================================== 4. the semaphore and the spyglass
def top_hat(cv, hx, hy, hr, col='#1e1e24', tilt=0.0):
    c = (hx, hy)
    T = lambda u, v: rp((hx + u * hr, hy + v * hr), c, tilt)
    crown = poly([T(-0.78, -0.7), T(-0.86, -2.1), T(0.86, -2.1), T(0.78, -0.7)])
    brim = poly([T(-1.3, -0.62), T(-1.2, -0.82), T(1.2, -0.82), T(1.3, -0.62), T(1.0, -0.55), T(-1.0, -0.55)])
    cv.shape(crown, col, bevel=hr * 0.3, gloss=0.4, shadow=0.2, outline=0.55, ow=0.005)
    cv.over('#4a3a2a', poly([T(-0.8, -0.92), T(0.8, -0.92), T(0.81, -1.1), T(-0.81, -1.1)]))
    cv.shape(brim, col, bevel=hr * 0.1, gloss=0.4, shadow=0.1, outline=0.55, ow=0.005)


@reg
def hz_zc_telegraph_errors():
    cv = Canvas(7104)
    K.sky(cv, 'arctic', clouds=0.3)
    cv.over('#eae6d8', vmask(0.0, 0.7) * 0.4)
    K.hills(cv, 0.62, '#8aa078', amp=0.03, seed_scale=4)
    hill = spoly([(-0.3, 0.75), (0.05, 0.62), (0.22, 0.56), (0.36, 0.545), (0.5, 0.57), (0.68, 0.66), (1.3, 0.75), (1.3, 1.1), (-0.3, 1.1)], 4)
    cv.shape(hill, vgrad('#7a9a5a', '#4a6a3a', 0.54, 0.9), bevel=0.02, gloss=0.05, shadow=0.15, outline=0.35)
    # the Chappe station: hut, mast, regulator and two indicators
    tx = 0.36
    cv.shape(rect(tx - 0.08, 0.48, tx + 0.08, 0.565), '#c8c0b0', bevel=0.008, gloss=0.2, shadow=0.3, outline=0.55, ow=0.006)
    cv.mul(lines([((tx - 0.08, y), (tx + 0.08, y)) for y in (0.505, 0.53)], 0.003), 0.25)
    cv.shape(poly([(tx - 0.095, 0.485), (tx, 0.43), (tx + 0.095, 0.485)]), '#7a4a3a', bevel=0.008, gloss=0.2, shadow=0.3, outline=0.55, ow=0.006)
    cv.over('#3a3028', rect(tx - 0.02, 0.51, tx + 0.015, 0.565))
    cv.shape(rect(tx - 0.009, 0.16, tx + 0.009, 0.46), '#3a2e26', bevel=0.004, gloss=0.3, shadow=0.25, outline=0.55, ow=0.005)
    cv.mul(lines([((tx - 0.009, y), (tx + 0.009, y)) for y in np.arange(0.22, 0.45, 0.02)], 0.003), 0.4)
    cy = 0.19
    ang = -8.0
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    L = 0.19
    a0, a1 = (tx - L * ca, cy - L * sa), (tx + L * ca, cy + L * sa)

    def slat(p, q, w):
        m = line([p, q], w)
        cv.shape(m, '#16161a', bevel=0.004, gloss=0.3, shadow=0.25, outline=0.6, ow=0.005)
        n = 6
        cv.add('#8a8a90', union(*[line([(p[0] + (q[0] - p[0]) * (k + 0.5) / n - 0.0, p[1] + (q[1] - p[1]) * (k + 0.5) / n),
                                        (p[0] + (q[0] - p[0]) * (k + 0.7) / n, p[1] + (q[1] - p[1]) * (k + 0.7) / n)], w * 0.5)
                                   for k in range(n)]) * m * 0.35)
    slat(a0, a1, 0.026)
    i0 = (a0[0] + 0.0, a0[1] - 0.11)
    i1 = (a1[0] + 0.078, a1[1] + 0.078)
    slat(a0, i0, 0.02)
    slat(a1, i1, 0.02)
    cv.shape(ells([(a0[0], a0[1], 0.009, 0.009), (a1[0], a1[1], 0.009, 0.009), (tx, cy, 0.011, 0.011)]), '#6a6a70', bevel=0.004, gloss=0.5, shadow=0, outline=0.5, ow=0.004)
    cv.shape(line([(i0[0], i0[1] + 0.01), (a0[0] - 0.035, a0[1] + 0.04)], 0.008), '#16161a', bevel=0.003, shadow=0.2, outline=0.5, ow=0.004)
    # hedge
    hm = Z()
    for _ in range(int(40 * (XMAX - XMIN))):
        x = randx(cv.rng)
        hm = union(hm, ell(x, 0.74 + 0.03 * cv.rng.random(), 0.04 + 0.03 * cv.rng.random()))
    hm = union(hm, band(0.77, 1.1))
    # the watcher behind the hedge
    sk = '#e0b090'
    hx, hy, hr = 0.73, 0.47, 0.066
    bb = body(cv, (0.735, 0.55), (0.74, 0.82), 0.66, d=-1, arms=([(0.86, 0.66), (0.82, 0.73)], [(0.66, 0.58), (0.62, 0.45)]),
              cloth='#2e3e30', skin=sk, sleeve=0.9, head=(hx, hy), sw=0.3)
    cv.shape(poly([(0.71, 0.54), (0.76, 0.54), (0.755, 0.585), (0.735, 0.6), (0.715, 0.585)]), '#f4f0e6', bevel=0.005, gloss=0.3, shadow=0.15, outline=0.45, ow=0.004)
    hd(cv, hx, hy, hr, sk, d=-1, expr='calm', hair='short', hairc='#5a3a20', look=(-1, -0.5), nose=0.2)
    top_hat(cv, hx + 0.004, hy, hr, tilt=-8)
    # brass spyglass at his eye, aimed at the station
    e = (hx - 0.54 * hr, hy - 0.08 * hr)
    tip = (0.5, 0.33)
    dx, dy = tip[0] - e[0], tip[1] - e[1]
    for k, (t0, t1, w) in enumerate(((0.0, 0.42, 0.024), (0.38, 0.72, 0.03), (0.68, 1.0, 0.036))):
        p = (e[0] + dx * t0, e[1] + dy * t0)
        q = (e[0] + dx * t1, e[1] + dy * t1)
        cv.shape(line([p, q], w, round_caps=False), '#c89a3a', bevel=0.008, gloss=0.7, shadow=0.3, outline=0.6, ow=0.005)
        cv.shape(line([(q[0] - dx * 0.02, q[1] - dy * 0.02), q], w * 1.12, round_caps=False), '#e8c060', bevel=0.004, gloss=0.8, shadow=0, outline=0.5, ow=0.004)
    cv.shape(ell(0.62, 0.445, 0.018), sk, bevel=0.008, gloss=0.2, shadow=0.2, outline=0.5, ow=0.004)
    # the hedge in front
    cv.shape(hm, vgrad('#4a7a3a', '#1e3a1a', 0.7, 1.0), bevel=0.02, gloss=0.1, shadow=0.3, outline=0.45)
    n = noise(cv.rng, 40, 2)
    cv.add('#8ac060', hm * np.clip((n - 0.6) * 4, 0, 1) * 0.35)
    cv.mul(hm * np.clip((0.45 - n) * 4, 0, 1), 0.3)
    # the notebook of prices held on the hedge
    nb = poly([(0.8, 0.72), (0.9, 0.705), (0.91, 0.79), (0.81, 0.805)])
    cv.shape(nb, '#f2ead4', bevel=0.005, gloss=0.2, shadow=0.35, outline=0.55, ow=0.005)
    cv.mul(lines([((0.815, 0.735 + k * 0.013), (0.895, 0.722 + k * 0.013)) for k in range(5)], 0.003) * nb, 0.5)
    cv.over('#c84030', line([(0.86, 0.73), (0.87, 0.785)], 0.003) * nb * 0.7)
    cv.shape(ell(0.82, 0.77, 0.017), sk, bevel=0.008, gloss=0.2, shadow=0.2, outline=0.5, ow=0.004)
    return fin(cv, vig=0.3)


# ============================================================== 5. the censor's house full of papers
def bundle(cv, x0, y0, x1, y1, col='#e8dcc0', string='#8a6a3a', ang=0.0):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    m = rot(rrect(x0, y0, x1, y1, 0.004), ang, cx, cy)
    cv.shape(m, col, bevel=0.006, gloss=0.15, shadow=0.3, outline=0.55, ow=0.004)
    cv.mul(m * rot(lines([((x0, y), (x1, y)) for y in np.arange(y0 + 0.006, y1, 0.006)], 0.0025), ang, cx, cy), 0.15)
    s = rot(union(line([(cx, y0), (cx, y1)], 0.004), line([(x0, cy), (x1, cy)], 0.004)), ang, cx, cy) * m
    cv.over(string, s)
    return m


@reg
def hz_zc_hidden_manuscripts():
    cv = Canvas(7105)
    cv.fill(vgrad('#1a2a30', '#2a3a3c', 0.0, 0.82))
    for (x0, x1) in ((0.07, 0.25), (0.3, 0.52)):
        pm = rect(x0 + 0.02, 0.12, x1 - 0.02, 0.5)
        cv.over('#d0a848', edge_m(pm, 5) * 0.8)
        pm2 = rect(x0 + 0.02, 0.56, x1 - 0.02, 0.76)
        cv.over('#d0a848', edge_m(pm2, 5) * 0.7)
    cv.shape(band(0.76, 0.8), '#3a2a20', bevel=0.004, gloss=0.2, shadow=0.3)
    cv.over(vgrad('#7a4a28', '#3a2214', 0.8, 1.0), band(0.8, 1.1))
    cv.mul(lines([((0.5 + (k - 8) * 0.06, 0.8), (0.5 + (k - 8) * 0.15, 1.0)) for k in range(17)], 0.004) * band(0.8, 1.1), 0.3)
    # candle sconce with its warm glow
    cv.add('#ffb050', rmask(0.18, 0.2, 0.8) ** 2 * 0.5)
    cv.shape(union(rect(0.17, 0.24, 0.19, 0.3), arc(0.18, 0.24, 0.07, 0.03, 0, 180, 0.008)), '#d8a840', bevel=0.004, gloss=0.6, shadow=0.3, outline=0.5, ow=0.004)
    for x in (0.11, 0.18, 0.25):
        cv.shape(rect(x - 0.008, 0.19, x + 0.008, 0.24), '#f4ecd8', bevel=0.003, gloss=0.3, shadow=0.2, outline=0.4, ow=0.003)
        K.flame(cv, x, 0.19, 0.04)
    # the study through the open door, piled to the ceiling
    dx0, dx1, dy0 = 0.6, 0.92, 0.16
    cv.over(vgrad('#6a4428', '#3a2414', dy0, 0.8), rect(dx0, dy0, dx1, 0.8))
    cv.add('#ffc070', rect(dx0, dy0, dx1, 0.8) * rmask(0.76, 0.5, 0.4) * 0.35)
    cols = ('#e8dcc0', '#d8c8a0', '#efe4cc', '#c8b890', '#e0d0b0')
    for c_, x in enumerate((0.63, 0.705, 0.78, 0.855)):
        y = 0.8
        k = 0
        while y > dy0 + 0.02:
            h = 0.035 + 0.015 * ((k * 7 + c_ * 3) % 3)
            w = 0.065 + 0.01 * ((k + c_) % 2)
            bundle(cv, x - w / 2 + 0.006 * ((k % 3) - 1), y - h, x + w / 2 + 0.006 * ((k % 3) - 1), y, cols[(k + c_) % 5], ang=((k * 5 + c_) % 3 - 1) * 2.0)
            y -= h
            k += 1
    # a servant stacking one more bundle
    stand(cv, 0.73, 0.82, 0.42, -1, '#7a2a2a', '#e0b090', arms=([(0.08, 0.86), (0.04, 1.0)], [(0.12, 0.85), (0.1, 1.01)]),
          legc='#f0ece0', shoe='#2a2020', sleeve=0.8, hk=dict(expr='strain', hair='wig', hairc='#e8e4dc', look=(0, -1)))
    bundle(cv, 0.66, 0.36, 0.77, 0.4, '#efe4cc')
    cv.shape(edge_m(rect(dx0 - 0.02, dy0 - 0.02, dx1 + 0.02, 0.8), 9), '#e8dcc0', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.5)
    # the door leaf, held open
    door = poly([(0.6, 0.16), (0.53, 0.19), (0.53, 0.83), (0.6, 0.8)])
    cv.shape(door, '#ece4d4', bevel=0.008, gloss=0.3, shadow=0.4, outline=0.55, ow=0.005)
    cv.over('#c8a040', edge_m(poly([(0.59, 0.21), (0.54, 0.23), (0.54, 0.47), (0.59, 0.46)]), 4) * 0.9)
    cv.over('#c8a040', edge_m(poly([(0.59, 0.5), (0.54, 0.51), (0.54, 0.78), (0.59, 0.76)]), 4) * 0.9)
    lt = ('#ffc070', -1, -0.4, 0.55)
    # the official in his wig, smiling
    ob = stand(cv, 0.43, 0.95, 0.64, -1, '#22222e', '#ecc0a0',
               arms=([(-0.1, 0.62), (-0.17, 0.55)], [(0.08, 0.58), (0.0, 0.48)]),
               robe=[(-0.13, 0.5), (0.13, 0.5), (0.16, 0.2), (-0.17, 0.2)], legc='#f0ece0', shoe='#1a1a1a', sleeve=0.85,
               hk=dict(expr='grin', hair='wig', hairc='#ecebe6', look=(1, 0), blush=0.2))
    rim(cv, ob['mask'], lt[0], lt[1], lt[2], lt[3], 0.007)
    cv.shape(poly([(0.415, 0.42), (0.445, 0.42), (0.44, 0.47), (0.43, 0.48), (0.42, 0.47)]), '#f6f2ea', bevel=0.004, gloss=0.3, shadow=0.1, outline=0.4, ow=0.003)
    cv.over('#d8a840', ob['mask'] * ells([(0.405, y, 0.004, 0.004) for y in (0.52, 0.56, 0.6)]))
    # the worried writer with the last bundle
    ws = '#e4b494'
    wb = stand(cv, 0.19, 0.95, 0.6, 1, '#6a5a44', ws, arms=([(0.07, 0.6), (0.14, 0.55)], [(0.08, 0.58), (0.15, 0.6)]),
               robe=[(-0.12, 0.5), (0.12, 0.5), (0.14, 0.22), (-0.14, 0.22)], legc='#4a3e30', shoe='#2a2020', sleeve=0.9,
               hk=dict(expr='hope', hair='short', hairc='#4a3020', look=(1, 0)))
    rim(cv, wb['mask'], lt[0], lt[1], lt[2], lt[3], 0.007)
    bundle(cv, 0.205, 0.55, 0.3, 0.63, '#e8dcc0', ang=8)
    cv.shape(ell(0.27, 0.6, 0.017), ws, bevel=0.007, gloss=0.2, shadow=0.15, outline=0.5, ow=0.004)
    return fin(cv, vig=0.45)


# ============================================================== 6. the engine boy
@reg
def hz_zc_engine_boy():
    cv = Canvas(7106)
    K.sky(cv, 'storm', clouds=0.45)
    cv.over('#c8c0b0', vmask(0.0, 0.7) * 0.35)
    K.hills(cv, 0.62, '#5a5a4a', amp=0.03)
    # chimney and smoke
    cv.shape(rect(0.09, 0.08, 0.15, 0.4), '#8a3a2a', bevel=0.008, gloss=0.2, shadow=0.3, outline=0.55)
    bricks(cv, 0.08, 0.4, 0.02, 0.03, 0.0)
    for i in range(6):
        K.puff(cv, 0.14 + 0.05 * i, 0.07 - 0.005 * i, 0.04 + 0.01 * i, 3, '#4a4448', (0.03, -0.004), 0.75)
    # the engine house
    hm = rect(0.06, 0.28, 0.5, 0.82)
    cv.shape(hm, '#a84a32', bevel=0.01, gloss=0.15, shadow=0.35, outline=0.55)
    bm = hm * lines([((0.06, y), (0.5, y)) for y in np.arange(0.3, 0.82, 0.022)], 0.003)
    cv.mul(bm, 0.3)
    texture(cv, hm, 0.15, 30)
    cv.shape(poly([(0.04, 0.29), (0.2, 0.19), (0.5, 0.24), (0.52, 0.29)]), '#4a4446', bevel=0.008, gloss=0.2, shadow=0.3, outline=0.55)
    # doorway with the engine-man
    dm = union(rect(0.19, 0.5, 0.41, 0.82), ell(0.3, 0.5, 0.11, 0.06))
    cv.over('#2a1a12', dm)
    cv.add('#ff8a30', dm * rmask(0.24, 0.72, 0.25) * 0.7)
    eb = stand(cv, 0.3, 0.83, 0.4, 1, '#c8b49a', '#e0a080', arms=([(-0.12, 0.6), (-0.15, 0.52)], [(0.12, 0.64), (0.16, 0.75)]),
               robe=[(-0.16, 0.6), (0.16, 0.6), (0.17, 0.12), (-0.17, 0.12)], robec='#6a4426', legc='#4a3a2a', sleeve=0.5,
               sw=0.36, hw=0.32, hk=dict(expr='surprise', hair='bald', hairc='#4a3020', beard='short', beardc='#4a3020', look=(1, 0.5)))
    cv.shape(edge_m(dm, 9), '#c8b8a0', bevel=0.004, gloss=0.2, shadow=0.2, outline=0.5)
    # valve handles on the wall, and the cords tied to the beam
    cv.shape(lines([((0.5, 0.47), (0.57, 0.455)), ((0.5, 0.53), (0.57, 0.53))], 0.012), '#3a3a3e', bevel=0.004, gloss=0.5, shadow=0.3, outline=0.55, ow=0.004)
    cv.shape(ells([(0.575, 0.453, 0.01, 0.01), (0.575, 0.53, 0.01, 0.01)]), '#5a5a60', bevel=0.004, gloss=0.6, shadow=0.2, outline=0.5, ow=0.004)
    # the great beam rocking on the wall top
    piv = (0.5, 0.235)
    ang = 9.0
    a, b = rp((0.26, 0.235), piv, ang), rp((0.92, 0.235), piv, ang)
    cv.shape(line([a, b], 0.04, round_caps=False), '#6a4a2a', bevel=0.01, gloss=0.25, shadow=0.35, outline=0.6, ow=0.006)
    cv.mul(line([a, b], 0.04, round_caps=False) * lines([((x, 0.0), (x + 0.02, 1.0)) for x in np.arange(0.28, 0.92, 0.09)], 0.003), 0.4)
    cv.shape(rect(0.47, 0.235, 0.53, 0.29), '#5a5a5e', bevel=0.005, gloss=0.4, shadow=0.3, outline=0.55)
    cv.shape(ell(piv[0], piv[1], 0.016), '#8a8a90', bevel=0.006, gloss=0.6, shadow=0.2, outline=0.5)
    cv.shape(lines([(rp((0.63, 0.24), piv, ang), (0.57, 0.455)), (rp((0.66, 0.24), piv, ang), (0.57, 0.53))], 0.005), '#e0d0a8', bevel=0, shadow=0.2, outline=0.4, ow=0.003)
    arc_c = rp((0.88, 0.25), piv, ang)
    cv.shape(arc(arc_c[0] - 0.03, arc_c[1], 0.06, 0.06, -60, 60, 0.02), '#5a3a20', bevel=0.005, gloss=0.2, shadow=0.3, outline=0.55)
    cv.shape(line([(arc_c[0] + 0.03, arc_c[1]), (arc_c[0] + 0.03, 0.66)], 0.016), '#5a3a20', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.55)
    motion(cv, [arcpts(0.5, 0.235, 0.36, 0.36, -30, -12, 6), arcpts(0.5, 0.235, 0.4, 0.4, -28, -14, 6)], '#ffffff', 0.004, 0.7)
    # shaft head and coal
    cv.shape(rect(0.82, 0.62, 0.96, 0.68), '#5a4026', bevel=0.006, gloss=0.2, shadow=0.35, outline=0.55)
    cv.shape(spoly([(0.86, 0.72), (0.95, 0.62), (1.05, 0.7), (1.05, 0.8), (0.86, 0.8)], 4), '#1e1e22', bevel=0.02, gloss=0.4, shadow=0.3, outline=0.5)
    # muddy yard
    yard = band(0.8, 1.1)
    cv.over(vgrad('#6a5a44', '#3a3026', 0.8, 1.0), yard)
    texture(cv, yard, 0.2, 20)
    cv.add('#b8b8b0', ells([(0.2, 0.9, 0.09, 0.018), (0.45, 0.95, 0.06, 0.012)], soft=1.5) * 0.4)
    # the boy at marbles
    cv.over('#2a2018', ring(0.47, 0.88, 0.08, 0.025, 0.004) * 0.6)
    marbles = ((0.44, 0.88, '#d83a3a'), (0.49, 0.87, '#3a7ad8'), (0.47, 0.9, '#3ac04a'), (0.52, 0.89, '#f0c030'), (0.42, 0.87, '#e8e8f0'))
    for (x, y, c) in marbles:
        cv.shape(ell(x, y, 0.011), c, bevel=0.006, gloss=0.9, shadow=0.35, outline=0.5, ow=0.004)
    sk = '#e4a882'
    bb = body(cv, (0.66, 0.72), (0.7, 0.85), 0.42, d=-1, arms=([(0.73, 0.79), (0.7, 0.85)], [(0.61, 0.79), (0.56, 0.875)]),
              legs=([(0.77, 0.9), (0.84, 0.92)], [(0.62, 0.87), (0.63, 0.93)]), cloth='#8a6a4a', skin=sk, legc='#5a4a3a',
              sleeve=0.6, head=(0.655, 0.67))
    cv.over('#b89a6a', rect(0.655, 0.75, 0.685, 0.78) * bb['mask'])
    cv.over('#5a3a2a', rect(0.7, 0.86, 0.73, 0.88) * bb['mask'])
    hd(cv, 0.652, 0.665, 0.047, sk, d=-1, expr='grin', hair='tousled', hairc='#6a3a1a', look=(1, 0.6), soot=0.3)
    return fin(cv, vig=0.4)


# ============================================================== 7. Davy's globules of fire
def bottle(cv, x, base, h, col='#4a9a6a'):
    w = h * 0.32
    m = union(rrect(x - w, base - h * 0.62, x + w, base, w * 0.4), rect(x - w * 0.35, base - h, x + w * 0.35, base - h * 0.6))
    cv.shape(m, col, bevel=w * 0.5, gloss=0.8, shadow=0.3, outline=0.5, ow=0.004)
    cv.add('#ffffff', rect(x - w * 0.6, base - h * 0.55, x - w * 0.35, base - h * 0.1) * 0.35)


@reg
def hz_zc_potassium():
    cv = Canvas(7107)
    cv.fill(vgrad('#2a1a10', '#3e2818', 0.0, 0.66))
    cv.mul(lines([((x, 0.0), (x, 0.66)) for x in np.arange(-0.2, 1.3, 0.16)], 0.006), 0.35)
    cv.add('#ffb060', rmask(0.15, 0.2, 0.7) ** 2 * 0.4)
    # shelf of green glass
    cv.shape(rect(XMIN, 0.27, XMAX, 0.295), '#6a4428', bevel=0.006, gloss=0.3, shadow=0.4)
    for (x, h, c) in ((0.3, 0.13, '#3a8a5a'), (0.38, 0.1, '#5aa06a'), (0.46, 0.15, '#2a7a5a'), (0.62, 0.11, '#4a9a6a'), (0.7, 0.14, '#3a8a5a'), (0.86, 0.12, '#5a9a5a')):
        bottle(cv, x, 0.27, h, c)
    cv.shape(rect(0.13, 0.2, 0.17, 0.27), '#f4ecd8', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.4)
    K.flame(cv, 0.15, 0.2, 0.05)
    # the assistant laughing behind the bench
    stand(cv, 0.53, 1.0, 0.5, -1, '#5a6a4a', '#ecbc98', arms=([(0.04, 0.6), (0.08, 0.5)], [(0.1, 0.58), (0.12, 0.66)]),
          hk=dict(expr='laugh', hair='short', hairc='#3a2414', look=(1, 0)))
    # bench
    cv.shape(rect(XMIN, 0.645, 0.7, 0.69), '#8a5a34', bevel=0.008, gloss=0.3, shadow=0.4, outline=0.55)
    cv.shape(rect(XMIN, 0.69, 0.68, 1.1), '#4a2e1a', bevel=0.01, gloss=0.15, shadow=0.3, outline=0.55)
    cv.mul(lines([((x, 0.7), (x, 1.0)) for x in (0.2, 0.45)], 0.006), 0.4)
    # the trough battery
    cv.shape(poly([(0.07, 0.6), (0.45, 0.6), (0.43, 0.575), (0.09, 0.575)]), '#2a1a10', bevel=0, shadow=0, outline=0.5)
    pl = Z()
    pz = Z()
    for i, x in enumerate(np.arange(0.1, 0.43, 0.018)):
        m = rect(x, 0.535, x + 0.009, 0.6)
        if i % 2:
            pz = union(pz, m)
        else:
            pl = union(pl, m)
    cv.shape(pl, '#d87a3a', bevel=0.003, gloss=0.6, shadow=0.2, outline=0.5, ow=0.003)
    cv.shape(pz, '#b0b8c0', bevel=0.003, gloss=0.6, shadow=0.2, outline=0.5, ow=0.003)
    cv.shape(rect(0.06, 0.6, 0.46, 0.65), '#7a4a26', bevel=0.007, gloss=0.25, shadow=0.35, outline=0.55)
    # wires to the little dish
    cv.shape(union(sline(sag(0.08, 0.55, 0.57, 0.625, 0.08), 0.006), sline(sag(0.44, 0.55, 0.63, 0.63, 0.03), 0.006)), '#d88a4a', bevel=0.002, gloss=0.5, shadow=0.25, outline=0.5, ow=0.003)
    cv.shape(ellp(0.6, 0.64, 0.055, 0.014), '#d8dce0', bevel=0.006, gloss=0.7, shadow=0.35, outline=0.55, ow=0.004)
    for (x, y, r) in ((0.585, 0.632, 0.007), (0.605, 0.628, 0.009), (0.625, 0.634, 0.006), (0.6, 0.6, 0.006), (0.64, 0.6, 0.005)):
        fl = drop(x, y - r * 0.6, r * 2.8)
        cv.glow(fl, '#c890ff', 0.05, 0.9)
        cv.add('#d8a8ff', fl * 0.9)
        cv.shape(ell(x, y, r), '#f4f6f8', bevel=r * 0.6, gloss=1.0, shadow=0, outline=0.4, ow=0.003)
    sparkles(cv, 14, 0.53, 0.5, 0.68, 0.62, '#e8c8ff', 0.002, 0.005, 1.0, 0.6)
    cv.add('#b080ff', rmask(0.6, 0.6, 0.35) ** 2 * 0.35)
    cv.over(vgrad('#4a3020', '#2a1a10', 0.9, 1.0), band(0.9, 1.1) * hmask(0.66, 0.7))
    # Davy leaping for joy
    sk = '#f0c4a0'
    lt = ('#d8b0ff', -1, 0.3, 0.6)
    db = body(cv, (0.82, 0.38), (0.82, 0.58), 0.6, d=-1, arms=([(0.9, 0.3), (0.94, 0.2)], [(0.75, 0.29), (0.71, 0.2)]),
              legs=([(0.88, 0.7), (0.86, 0.8)], [(0.77, 0.69), (0.73, 0.78)]), cloth='#f2efe6', skin=sk, legc='#2e2e3a',
              shoe='#1a1a1a', sleeve=0.45, head=(0.82, 0.31))
    cv.shape(union(poly([(0.785, 0.4), (0.81, 0.4), (0.818, 0.5), (0.81, 0.58), (0.78, 0.57)]),
                   poly([(0.83, 0.4), (0.855, 0.4), (0.86, 0.57), (0.83, 0.58), (0.822, 0.5)])), '#3a5a3a', bevel=0.008, gloss=0.3, shadow=0.1, outline=0.5, ow=0.005)
    cv.over('#d8b040', ells([(0.826, y, 0.004, 0.004) for y in (0.52, 0.545)]))
    rim(cv, db['mask'], lt[0], lt[1], lt[2], lt[3], 0.007)
    hd(cv, 0.82, 0.3, 0.06, sk, d=-1, expr='delight', hair='tousled', hairc='#6a3418', look=(1, 0.6), blush=0.25)
    motion(cv, [[(0.79, 0.86), (0.8, 0.92)], [(0.86, 0.86), (0.87, 0.92)]], '#ffffff', 0.005, 0.6)
    cv.mul(blur(ell(0.82, 0.93, 0.08, 0.015), 0.01), 0.5)
    return fin(cv, vig=0.45)


def drop(x, y, r):
    """Flame tongue: round base at (x, y), point upward."""
    return union(ell(x, y, r * 0.55), poly([(x - r * 0.52, y), (x, y - r * 1.6), (x + r * 0.52, y)]))


# ============================================================== 8. the first two letters
@reg
def hz_zc_lo():
    cv = Canvas(7108)
    cv.fill(vgrad('#1a2028', '#2a323c', 0.0, 0.8))
    cv.shape(rect(0.08, 0.075, 0.62, 0.095), '#e8f4ff', bevel=0.004, gloss=0.5, shadow=0, outline=0.4)
    cv.glow(rect(0.08, 0.075, 0.62, 0.095), '#a8d0ff', 0.05, 0.8)
    cv.add('#7aa0c8', rmask(0.35, 0.1, 0.8) ** 2 * 0.3)
    # minicomputer cabinets with lamps and a tape drive
    for i, x0 in enumerate((0.07, 0.25, 0.43, 0.61)):
        cm = rect(x0, 0.16, x0 + 0.17, 0.74)
        cv.shape(cm, '#8a9098', bevel=0.008, gloss=0.3, shadow=0.35, outline=0.55)
        cv.mul(cm * band(0.16, 0.19), 0.3)
        if i == 1:
            for y in (0.28, 0.45):
                cv.shape(ell(x0 + 0.085, y, 0.06), '#3a3e44', bevel=0.01, gloss=0.4, shadow=0.2, outline=0.5)
                cv.shape(ell(x0 + 0.085, y, 0.02), '#c8ccd0', bevel=0.004, gloss=0.5, shadow=0, outline=0.4)
        else:
            cv.shape(rect(x0 + 0.015, 0.22, x0 + 0.155, 0.36), '#2a2e34', bevel=0.004, gloss=0.3, shadow=0, outline=0.4)
            for r_ in range(5):
                for c_ in range(6):
                    lx, ly = x0 + 0.028 + c_ * 0.022, 0.24 + r_ * 0.025
                    on = cv.rng.random() < 0.5
                    col = ('#ff5a3a', '#ffc040', '#f0f0e0')[int(cv.rng.integers(0, 3))]
                    if on:
                        cv.glow(ell(lx, ly, 0.005), col, 0.012, 0.8)
                        cv.add(col, ell(lx, ly, 0.006))
                    else:
                        cv.over('#4a4038', ell(lx, ly, 0.005))
        cv.mul(cm * lines([((x0 + 0.01, y), (x0 + 0.16, y)) for y in np.arange(0.42 if i != 1 else 0.56, 0.72, 0.03)], 0.003), 0.3)
    cv.over(vgrad('#3a3a42', '#22222a', 0.74, 1.0), band(0.74, 1.1))
    # desk lamp glow
    cv.add('#ffc870', blur(poly([(0.76, 0.42), (0.86, 0.42), (0.98, 0.66), (0.56, 0.66)]), 0.04) * 0.35)
    # desk
    cv.shape(rect(0.3, 0.635, XMAX, 0.67), '#7a6a58', bevel=0.006, gloss=0.3, shadow=0.4, outline=0.55)
    cv.shape(rect(0.76, 0.67, 0.95, 0.98), '#5a5044', bevel=0.008, gloss=0.2, shadow=0.35, outline=0.55)
    cv.shape(rect(0.32, 0.67, 0.34, 0.98), '#4a4238', bevel=0.003, shadow=0.3, outline=0.5)
    # the teletype
    cv.shape(poly([(0.58, 0.52), (0.88, 0.52), (0.9, 0.635), (0.56, 0.635)]), '#c8c0a4', bevel=0.012, gloss=0.3, shadow=0.4, outline=0.55)
    cv.shape(poly([(0.54, 0.6), (0.7, 0.6), (0.71, 0.64), (0.53, 0.64)]), '#b0a890', bevel=0.006, gloss=0.3, shadow=0.2, outline=0.5)
    keys = ells([(0.555 + c_ * 0.019 + r_ * 0.004, 0.608 + r_ * 0.011, 0.006, 0.0045) for r_ in range(3) for c_ in range(8)])
    cv.shape(keys, '#2a2a2e', bevel=0.002, gloss=0.6, shadow=0.1, outline=0.3, ow=0.002)
    cv.shape(rect(0.62, 0.47, 0.86, 0.53), '#a8a090', bevel=0.008, gloss=0.3, shadow=0.3, outline=0.55)
    cv.shape(rrect(0.635, 0.455, 0.845, 0.485, 0.014), '#3a3a3e', bevel=0.006, gloss=0.5, shadow=0.2, outline=0.5)
    paper = spoly([(0.66, 0.465), (0.82, 0.465), (0.83, 0.36), (0.86, 0.31), (0.68, 0.3), (0.67, 0.36)], 3)
    cv.shape(paper, '#fbfaf2', bevel=0.006, gloss=0.2, shadow=0.3, outline=0.5, ow=0.004)
    cv.add('#fff0c0', paper * 0.15)
    cv.mul(paper * lines([((0.69, 0.4), (0.8, 0.4)), ((0.69, 0.42), (0.77, 0.42))], 0.0035), 0.2)
    cv.over('#1a1a20', rects([(0.69, 0.437, 0.698, 0.451), (0.703, 0.437, 0.711, 0.451)]) * paper)
    # desk lamp
    cv.shape(union(line([(0.93, 0.635), (0.95, 0.5), (0.87, 0.38)], 0.012), ell(0.93, 0.63, 0.04, 0.012)), '#2a2a2e', bevel=0.004, gloss=0.5, shadow=0.3, outline=0.5)
    shade = poly([(0.84, 0.36), (0.9, 0.35), (0.88, 0.43), (0.78, 0.44)])
    cv.shape(shade, '#3a5a4a', bevel=0.008, gloss=0.5, shadow=0.2, outline=0.55)
    cv.glow(line([(0.785, 0.44), (0.88, 0.43)], 0.008), '#fff0b0', 0.03, 1.0)
    # desk telephone
    cv.shape(spoly([(0.36, 0.635), (0.37, 0.6), (0.45, 0.6), (0.46, 0.635)], 3), '#1a1a1e', bevel=0.008, gloss=0.6, shadow=0.35, outline=0.5)
    cv.shape(ring(0.41, 0.615, 0.014, 0.008, 0.004), '#c8c8c8', bevel=0, shadow=0, outline=0)
    # chair and the student
    cv.shape(rect(0.17, 0.7, 0.3, 0.73), '#3a3a40', bevel=0.006, gloss=0.4, shadow=0.35, outline=0.55)
    cv.shape(rect(0.165, 0.45, 0.19, 0.72), '#3a3a40', bevel=0.006, gloss=0.4, shadow=0.35, outline=0.55)
    cv.shape(rect(0.23, 0.73, 0.245, 0.93), '#6a6a70', bevel=0.003, gloss=0.5, shadow=0.3, outline=0.5)
    sk = '#e8b898'
    lt = ('#ffd890', 1, -0.2, 0.5)
    sb = body(cv, (0.27, 0.44), (0.25, 0.7), 0.62, d=1, arms=([(0.33, 0.58), (0.55, 0.615)], [(0.37, 0.57), (0.6, 0.6)]),
              legs=([(0.42, 0.72), (0.43, 0.92)], [(0.44, 0.73), (0.46, 0.92)]), cloth='#eef2f6', skin=sk, legc='#2e3a5a',
              shoe='#2a2018', sleeve=0.55, head=(0.28, 0.37), leg_front=True)
    rim(cv, sb['mask'], lt[0], lt[1], lt[2], lt[3], 0.007)
    hd(cv, 0.285, 0.365, 0.062, sk, d=1, expr='wonder', hair='long', hairc='#6a4020', look=(1, 0.5), tilt=14)
    rcv = rot(union(rrect(0.205, 0.33, 0.235, 0.47, 0.012), ell(0.22, 0.335, 0.022, 0.016), ell(0.22, 0.465, 0.022, 0.016)), 25, 0.22, 0.4)
    cv.shape(rcv, '#141418', bevel=0.008, gloss=0.6, shadow=0.3, outline=0.5)
    cv.shape(line([(0.2, 0.46), (0.22, 0.55), (0.3, 0.6), (0.37, 0.62)], 0.004), '#141418', bevel=0, shadow=0.2, outline=0.3)
    return fin(cv, vig=0.45)


# ============================================================== 9. the rift on the drafting table
@reg
def hz_zc_rift_valley():
    cv = Canvas(7109)
    cv.fill(vgrad('#a8b4a0', '#c8ccb8', 0.0, 0.8))
    cv.add('#fff8e0', rmask(0.7, 0.05, 0.9) * 0.25)
    # echo-sounding records pinned on the wall
    for (y0, y1) in ((0.09, 0.2), (0.22, 0.32)):
        pm = rect(0.07, y0, 0.93, y1)
        cv.shape(pm, '#f2ecd8', bevel=0.004, gloss=0.2, shadow=0.35, outline=0.5)
        xs = np.linspace(0.07, 0.93, 80)
        prof = [(x, y0 + (y1 - y0) * (0.35 + 0.25 * math.sin(x * 23 + y0 * 40) + 0.12 * math.sin(x * 71))) for x in xs]
        fill_m = poly(prof + [(0.93, y1), (0.07, y1)]) * pm
        cv.over('#5a5a60', fill_m * np.clip(np.sin(XN * 900) * 0.5 + 0.6, 0, 1) * 0.6)
        cv.over('#1a1a20', line(prof, 0.004) * pm)
        cv.over('#d83a2a', ells([(0.09, y0 + 0.012, 0.007, 0.007), (0.91, y0 + 0.012, 0.007, 0.007)]))
    # the woman at the board (behind it)
    sk = '#f0c8a8'
    wb = body(cv, (0.2, 0.43), (0.19, 0.66), 0.64, d=1, arms=([(0.22, 0.55), (0.28, 0.6)], None), cloth='#6a8ab8', skin=sk,
              sleeve=0.6, head=(0.205, 0.36))
    hd(cv, 0.21, 0.355, 0.066, sk, d=1, expr='calm', hair='short', hairc='#7a4a24', look=(1, 0.8), tilt=8)
    # the man in a tie leaning in
    ms = '#e0b090'
    mb = stand(cv, 0.84, 1.15, 0.85, -1, '#f4f4f0', ms, lean=0.18, arms=([(0.02, 0.62), (0.12, 0.5)], [(0.1, 0.62), (0.18, 0.6)]),
               legs=(None, None), sleeve=0.85, hk=dict(expr='puzzled', hair='short', hairc='#3a2a1c', look=(1, 0.8), tilt=-10))
    neck = mb['R'](0, 0.78)
    cv.shape(poly([(neck[0] - 0.012, neck[1] + 0.01), (neck[0] + 0.012, neck[1] + 0.01), (neck[0] + 0.02, neck[1] + 0.12), (neck[0], neck[1] + 0.14), (neck[0] - 0.01, neck[1] + 0.12)]),
             '#8a2a2a', bevel=0.004, gloss=0.4, shadow=0.1, outline=0.5, ow=0.004)
    # the drafting board
    board = poly([(0.12, 0.5), (0.9, 0.5), (0.98, 0.84), (0.04, 0.84)])
    cv.shape(board, '#c8a878', bevel=0.012, gloss=0.2, shadow=0.45, outline=0.6)
    sheet = poly([(0.16, 0.52), (0.86, 0.52), (0.92, 0.81), (0.09, 0.81)])
    cv.shape(sheet, '#f6f0e0', bevel=0.004, gloss=0.15, shadow=0.2, outline=0.4)

    def P(u, v):  # board coords -> picture
        y = 0.53 + v * 0.27
        x0 = 0.16 + (0.09 - 0.16) * (v)
        x1 = 0.86 + (0.92 - 0.86) * (v)
        return (x0 + (x1 - x0) * u, y)
    prof = []
    for u in np.linspace(0, 1, 120):
        r = abs(u - 0.5)
        h = 0.78 - 0.62 * math.exp(-r * 4.5) + 0.07 * abs(math.sin(u * 45)) * math.exp(-r * 2.5)
        if r < 0.05:
            h += 0.42 * (1 - r / 0.05)
        prof.append(P(u, 0.08 + h * 0.85))
    sea_m = poly([P(0, 0.12)] + [P(1, 0.12)] + prof[::-1]) * sheet
    cv.over('#7aa8d0', sea_m * 0.85)
    floor_m = poly(prof + [P(1, 0.95), P(0, 0.95)]) * sheet
    cv.over(vgrad('#b88a5a', '#7a5432', 0.6, 0.8), floor_m)
    cv.over('#1a1a24', line(prof[:75], 0.006) * sheet)
    cv.over('#6a6a74', line(prof[74:], 0.004) * sheet * 0.8)
    cv.shape(rect(0.0, 0.84, 1.0, 0.87), '#7a5a3a', bevel=0.005, gloss=0.3, shadow=0.3, outline=0.5)
    cv.shape(rects([(0.12, 0.87, 0.15, 1.0), (0.85, 0.87, 0.88, 1.0)]), '#5a5a5e', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.5)
    # her drawing arm with the pen at the notch
    cv.shape(line([(0.585, 0.652), (0.61, 0.59)], 0.007), '#1a1a20', bevel=0.002, gloss=0.6, shadow=0.2, outline=0.4)
    m, h = arm_draw(cv, [(0.235, 0.47), (0.4, 0.5), (0.595, 0.615)], 0.64, sk, '#6a8ab8', sleeve=0.55)
    # his hand on the board
    cv.shape(ell(0.71, 0.62, 0.02, 0.013), ms, bevel=0.006, gloss=0.2, shadow=0.3, outline=0.5, ow=0.004)
    return fin(cv, vig=0.35)


# ============================================================== 10. the Bermuda rule
@reg
def hz_zc_bermuda_rule():
    cv = Canvas(7110)
    cv.fill(vgrad('#f4efe4', '#e2d8c6', 0.0, 0.8))
    for (x0, x1) in ((0.07, 0.3), (0.35, 0.58)):
        wm = rect(x0, 0.08, x1, 0.6)
        cv.over(vgrad('#5ab0ec', '#bfe4f8', 0.08, 0.38), wm)
        cv.over(vgrad('#3ad6cc', '#1a9aa8', 0.38, 0.6), wm * band(0.38, 0.62))
        cv.add('#ffffff', wm * band(0.38, 0.62) * (np.sin(YN * 260 + XN * 30) > 0.85) * 0.4)
        cv.over('#5a9a4a', wm * spoly([(x0 - 0.05, 0.4), (x0 + 0.05, 0.36), (x1 - 0.06, 0.37), (x1 + 0.05, 0.4), (x1, 0.41), (x0, 0.41)], 3))
        cv.over('#ffffff', wm * rects([(x0 + 0.04, 0.37, x0 + 0.06, 0.385), (x0 + 0.11, 0.365, x0 + 0.135, 0.38), (x1 - 0.06, 0.37, x1 - 0.04, 0.385)]))
        cv.over('#f6f2ea', wm * union(rect(x0, (0.08 + 0.6) / 2 - 0.007, x1, (0.08 + 0.6) / 2 + 0.007), rect((x0 + x1) / 2 - 0.007, 0.08, (x0 + x1) / 2 + 0.007, 0.6)))
        cv.shape(edge_m(wm, 9), '#fbfaf6', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.4)
    K.tree(cv, 0.13, 0.44, 0.22, 'palm', '#3a8a3a', '#7a5a3a')
    # sun patches
    window_light(cv, [(0.07, 0.62), (0.3, 0.62), (0.42, 0.98), (0.12, 0.98)], '#fff4d0', 0.3)
    # whiteboard
    wb = rect(0.64, 0.12, 0.94, 0.5)
    cv.shape(wb, '#fbfcfd', bevel=0.004, gloss=0.3, shadow=0.35, outline=0.5)
    cv.shape(edge_m(wb, 7), '#b8c0c8', bevel=0.003, gloss=0.6, shadow=0, outline=0.4)
    cv.over('#1a3a8a', ring(0.72, 0.23, 0.05, 0.05, 0.006))
    cv.over('#1a3a8a', lines([((0.72, 0.23), (0.72, 0.195)), ((0.72, 0.23), (0.745, 0.24))], 0.006))
    cv.over('#1a3a8a', union(*[line([(0.72 + 0.04 * math.cos(a), 0.23 + 0.04 * math.sin(a)), (0.72 + 0.047 * math.cos(a), 0.23 + 0.047 * math.sin(a))], 0.004) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)]))
    cv.over('#c83a2a', arc(0.72, 0.23, 0.07, 0.07, 200, 520, 0.005))
    cv.over('#c83a2a', poly([(0.646, 0.22), (0.664, 0.2), (0.668, 0.228)]))
    xs = np.linspace(0.66, 0.92, 60)
    s1 = [(x, 0.37 + 0.035 * math.sin((x - 0.66) * 36)) for x in xs]
    s2 = [(x, 0.37 - 0.035 * math.sin((x - 0.66) * 36)) for x in xs]
    rcol = ('#2a9a3a', '#2a4ac8', '#1a1a1a', '#d83a2a')
    for i, x in enumerate(np.linspace(0.67, 0.91, 18)):
        y1 = 0.37 + 0.035 * math.sin((x - 0.66) * 36)
        cv.over(rcol[i % 4], line([(x, y1), (x, 0.74 - y1)], 0.005))
    cv.over('#1a3a8a', union(line(s1, 0.007), line(s2, 0.007)))
    cv.over('#4a4a4a', lines([((0.8, 0.2), (0.91, 0.2)), ((0.8, 0.24), (0.89, 0.24)), ((0.8, 0.28), (0.9, 0.28))], 0.005) * 0.5)
    # the scientist writing
    sk = '#d8a07a'
    stand(cv, 0.62, 0.93, 0.6, 1, '#7ab0e0', sk, arms=([(0.05, 0.6), (0.07, 0.46)], [(0.1, 0.72), (0.15, 0.9)]),
          legc='#5a5a62', shoe='#3a2a20', sleeve=0.4, hk=dict(expr='happy', hair='short', hairc='#3a2a1a', beard='short', beardc='#3a2a1a', look=(1, -0.5)))
    cv.shape(line([(0.71, 0.385), (0.725, 0.35)], 0.008), '#1a3a8a', bevel=0.002, gloss=0.5, shadow=0.2, outline=0.4)
    # table with scientists
    for (x, d, c, sk2, hair, hc, ex) in ((0.15, 1, '#f2f2ec', '#f0c8a8', 'short', '#8a5a2a', 'happy'),
                                         (0.43, -1, '#e8a87a', '#8a5a3a', 'short', '#1a1210', 'grin')):
        stand(cv, x, 1.02, 0.66, d, c, sk2, arms=([(0.04, 0.6), (0.1, 0.5)], [(0.08, 0.6), (0.16, 0.52)]), legs=(None, None),
              sleeve=0.45, hk=dict(expr=ex, hair=hair, hairc=hc, look=(1, 0)))
    top = poly([(XMIN, 0.7), (0.62, 0.7), (0.66, 0.78), (XMIN, 0.78)])
    cv.shape(top, '#f0e6d0', bevel=0.008, gloss=0.3, shadow=0.4, outline=0.55)
    cv.shape(rect(XMIN, 0.78, 0.64, 0.8), '#b89a70', bevel=0.004, shadow=0.3, outline=0.5)
    # fan-fold printouts spilling to the floor
    folds = [(0.38, 0.74), (0.5, 0.8), (0.42, 0.85), (0.54, 0.9), (0.45, 0.95), (0.58, 1.0)]
    for i in range(len(folds) - 1):
        (x0, y0), (x1, y1) = folds[i], folds[i + 1]
        pm = poly([(x0 - 0.06, y0), (x0 + 0.06, y0), (x1 + 0.06, y1), (x1 - 0.06, y1)])
        cv.shape(pm, '#fbfaf4' if i % 2 else '#eceae0', bevel=0.003, gloss=0.2, shadow=0.25, outline=0.45, ow=0.004)
        for k, c in enumerate(rcol):
            pts = [(x0 + (x1 - x0) * t - 0.04 + 0.08 * ((t * 7 + k * 0.23) % 1), y0 + (y1 - y0) * t) for t in np.linspace(0.1, 0.9, 6)]
            cv.over(c, line(pts, 0.003) * pm * 0.8)
    for (x, y) in ((0.2, 0.74), (0.3, 0.73)):
        cv.shape(rect(x - 0.05, y - 0.012, x + 0.05, y + 0.012), '#fbfaf4', bevel=0.003, gloss=0.2, shadow=0.2, outline=0.4)
    return fin(cv, vig=0.25)


# ============================================================== 11. the mountain that holds the lights
def house(cv, x, base, w, h, wall, roof, lit=True, kettle=True):
    cv.shape(rect(x - w / 2, base - h, x + w / 2, base), wall, bevel=0.006, gloss=0.2, shadow=0.35, outline=0.55)
    cv.shape(poly([(x - w / 2 - 0.012, base - h), (x, base - h - w * 0.45), (x + w / 2 + 0.012, base - h)]), roof, bevel=0.006, gloss=0.25, shadow=0.3, outline=0.55)
    for (u, v) in ((-0.22, 0.65), (0.22, 0.65), (-0.22, 0.3), (0.22, 0.3)):
        wx, wy = x + u * w, base - v * h
        wm = rect(wx - w * 0.11, wy - h * 0.11, wx + w * 0.11, wy + h * 0.11)
        cv.over('#ffd860', wm)
        cv.glow(wm, '#ffc040', 0.03, 0.7)
        cv.shape(rect(wx - w * 0.14, wy + h * 0.11, wx + w * 0.14, wy + h * 0.14), '#d8d0c0', bevel=0.002, shadow=0.2, outline=0.4, ow=0.003)
        if kettle:
            k = union(ell(wx, wy + h * 0.06, w * 0.085, w * 0.065), line([(wx + w * 0.07, wy + h * 0.05), (wx + w * 0.13, wy - h * 0.0)], w * 0.03), rect(wx - w * 0.02, wy + h * 0.06 - w * 0.09, wx + w * 0.02, wy + h * 0.06 - w * 0.06))
            cv.shape(k, '#2a2a30', bevel=0.002, gloss=0.6, shadow=0, outline=0.3, ow=0.002)
            steam(cv, wx + w * 0.1, wy + h * 0.01, h * 0.25, n=1, w=0.006, a=0.8, amp=0.006)


@reg
def hz_zc_kettle_surge():
    cv = Canvas(7111)
    cv.fill(vgrad('#04081e', '#1a2a5e', 0.0, 0.8))
    K.stars(cv, 50, region=lambda x, y: y < 0.5)
    cv.shape(ell(0.82, 0.14, 0.035), '#f4f0dc', bevel=0.01, gloss=0.4, shadow=0, outline=0.3)
    cv.glow(ell(0.82, 0.14, 0.035), '#c8d8ff', 0.05, 0.5)
    K.hills(cv, 0.72, '#141c34', amp=0.04)
    # the mountain in section
    mt = poly([(XMIN, 0.98), (-0.02, 0.62), (0.1, 0.42), (0.2, 0.26), (0.28, 0.2), (0.3, 0.25), (0.5, 0.25), (0.53, 0.2),
               (0.62, 0.28), (0.72, 0.5), (0.8, 0.7), (0.86, 0.98)])
    cv.shape(mt, vgrad('#4a4a5a', '#2a2a36', 0.2, 1.0), bevel=0.015, gloss=0.1, shadow=0.3, outline=0.6)
    cv.mul(mt * lines([((XMIN, 0.3 + 0.12 * k), (1.0, 0.25 + 0.12 * k + 0.05)) for k in range(7)], 0.005), 0.35)
    texture(cv, mt, 0.2, 14)
    cv.over('#e8f0ff', edge_m(mt, 5) * vmask(0.5, 0.2) * 0.35)
    lake_u = spoly([(0.3, 0.25), (0.5, 0.25), (0.49, 0.285), (0.31, 0.285)], 3)
    cv.shape(lake_u, vgrad('#3a5aa0', '#1a2a60', 0.25, 0.29), bevel=0.005, depth=-1, gloss=0.6, shadow=0, outline=0.5)
    cv.add('#e8f0ff', ellp(0.42, 0.258, 0.04, 0.003) * 0.7)
    lake_l = poly([(XMIN, 0.84), (0.26, 0.84), (0.36, 0.95), (XMIN, 0.95)])
    cv.shape(lake_l, vgrad('#2a4a90', '#10204a', 0.88, 1.0), bevel=0.005, gloss=0.6, shadow=0, outline=0.5)
    cv.add('#c8d8ff', lake_l * (np.sin(XN * 120) > 0.8) * vmask(0.86, 0.98) * 0.3)
    # shafts and pipes
    pipe = union(line([(0.4, 0.28), (0.4, 0.42), (0.36, 0.56)], 0.034), line([(0.22, 0.7), (0.16, 0.8), (0.12, 0.88)], 0.034))
    cv.shape(pipe, '#7a8090', bevel=0.01, gloss=0.5, shadow=0.3, outline=0.6)
    flow = union(line([(0.4, 0.29), (0.4, 0.42), (0.36, 0.56)], 0.012), line([(0.22, 0.7), (0.16, 0.8), (0.12, 0.88)], 0.012))
    cv.add('#7ad0ff', flow * 0.8)
    cv.glow(flow, '#4ab0ff', 0.02, 0.5)
    # the cavern with its spinning sets
    cav = rrect(0.16, 0.54, 0.62, 0.73, 0.06)
    cv.over(vgrad('#f8d890', '#c88a40', 0.54, 0.73), cav)
    cv.glow(cav, '#ffc060', 0.04, 0.6)
    cv.mul(edge_m(cav, 9), 0.6)
    cv.shape(line([(0.2, 0.575), (0.58, 0.575)], 0.008), '#c83a2a', bevel=0.003, gloss=0.5, shadow=0.2, outline=0.5)
    for x in (0.26, 0.39, 0.52):
        cv.shape(rect(x - 0.045, 0.64, x + 0.045, 0.72), '#d8602a', bevel=0.008, gloss=0.4, shadow=0.35, outline=0.55)
        cv.shape(ellp(x, 0.64, 0.045, 0.015), '#f08a3a', bevel=0.006, gloss=0.6, shadow=0, outline=0.5)
        motion(cv, [arcpts(x, 0.635, 0.055, 0.025, 200, 330, 8)], '#ffffff', 0.004, 0.9)
    # power line to the town
    for (x, y) in ((0.67, 0.5), (0.78, 0.66)):
        cv.shape(union(line([(x, y), (x, y - 0.1)], 0.006), line([(x - 0.025, y - 0.085), (x + 0.025, y - 0.085)], 0.005)), '#8a90a0', bevel=0, shadow=0.2, outline=0.5)
    cv.over('#a0a8c0', union(line(sag(0.58, 0.35, 0.67, 0.415, 0.01), 0.003), line(sag(0.67, 0.415, 0.78, 0.575, 0.015), 0.003),
                             line(sag(0.78, 0.575, 0.95, 0.7, 0.02), 0.003)) * 0.8)
    # the town, every window lit at once
    cv.shape(band(0.9, 1.1) * hmask(0.55, 0.62), '#141c30', bevel=0, shadow=0, outline=0)
    house(cv, 0.665, 0.935, 0.15, 0.17, "#5a5a70", "#3a2a3a")
    house(cv, 0.845, 0.935, 0.17, 0.22, "#6a6070", "#4a2a2a")
    cv.over("#141c30", band(0.935, 1.1))
    return fin(cv, vig=0.4)


# ============================================================== 12. white stone in black basalt
@reg
def hz_zc_stone_from_air():
    cv = Canvas(7112)
    cv.fill(vgrad('#d8dcdc', '#c0c4c4', 0.0, 1.0))
    wn = rect(0.08, 0.07, 0.92, 0.56)
    cv.over(vgrad('#8a929c', '#c8ccd0', 0.07, 0.35), wn)
    m1 = spoly([(0.05, 0.36), (0.2, 0.25), (0.34, 0.3), (0.5, 0.22), (0.7, 0.29), (0.95, 0.26), (0.95, 0.4), (0.05, 0.4)], 4)
    cv.over('#5a6068', m1 * wn)
    cv.over(vgrad('#3a3c38', '#22241e', 0.35, 0.56), band(0.35, 0.6) * wn)
    n = noise(cv.rng, 20, 2)
    cv.over('#5a6a4a', wn * band(0.35, 0.6) * np.clip((n - 0.55) * 3, 0, 1) * 0.6)
    # the geothermal plant and its steam
    for (x, y, w, h) in ((0.52, 0.42, 0.14, 0.06), (0.68, 0.43, 0.08, 0.05), (0.42, 0.44, 0.06, 0.035)):
        cv.shape(rect(x - w / 2, y - h, x + w / 2, y) * wn, '#e8eaea', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.5)
    for (x, s) in ((0.48, 0.05), (0.58, 0.06), (0.7, 0.045), (0.82, 0.035)):
        for k in range(4):
            cv.over('#ffffff', ell(x + 0.015 * k, 0.33 - 0.045 * k, s + 0.012 * k, soft=3.0) * wn * 0.75)
    cv.shape(union(line([(0.08, 0.5), (0.3, 0.48), (0.33, 0.46), (0.36, 0.48), (0.5, 0.465)], 0.008),
                   line([(0.62, 0.45), (0.92, 0.49)], 0.008)) * wn, '#c8ccd0', bevel=0.003, gloss=0.6, shadow=0.25, outline=0.5)
    cv.shape(edge_m(wn, 11), '#f4f4f0', bevel=0.006, gloss=0.3, shadow=0.35, outline=0.5)
    cv.over('#f4f4f0', rect(0.495, 0.07, 0.505, 0.56))
    # bench
    cv.shape(rect(XMIN, 0.62, XMAX, 1.1), vgrad('#eef0f0', '#a8acb0', 0.62, 1.0), bevel=0.008, gloss=0.3, shadow=0.35, outline=0.5)
    for k, x in enumerate((0.12, 0.16, 0.2)):
        cv.shape(rrect(x - 0.012, 0.5, x + 0.012, 0.63, 0.01), '#d8eef4', bevel=0.004, gloss=0.8, shadow=0.25, outline=0.45)
        cv.over(('#c8e0f0', '#f0f4f4', '#e8f8f0')[k], rrect(x - 0.01, 0.57, x + 0.01, 0.625, 0.008) * 0.8)
    cv.shape(rect(0.09, 0.6, 0.23, 0.635), '#5a7ab0', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.5)
    # the split drill core
    c0, c1 = (0.14, 0.8), (0.76, 0.6)
    ang = -math.degrees(math.atan2(c1[1] - c0[1], c1[0] - c0[0]))
    cx, cy = (c0[0] + c1[0]) / 2, (c0[1] + c1[1]) / 2
    L = math.hypot(c1[0] - c0[0], c1[1] - c0[1])
    cv.mul(blur(shift(rot(rrect(cx - L / 2, cy - 0.05, cx + L / 2, cy + 0.06, 0.03), ang, cx, cy), 0.02, 0.06), 0.02), 0.5)
    outer = rot(rrect(cx - L / 2, cy - 0.045, cx + L / 2, cy + 0.065, 0.03), ang, cx, cy)
    cv.shape(outer, '#26282a', bevel=0.03, gloss=0.5, shadow=0, outline=0.6, ow=0.006)
    face = rot(rrect(cx - L / 2 + 0.006, cy - 0.045, cx + L / 2 - 0.006, cy + 0.03, 0.025), ang, cx, cy)
    cv.shape(face, '#3e4042', bevel=0.006, gloss=0.2, shadow=0, outline=0.4, ow=0.004)
    texture(cv, face, 0.25, 50)
    holes = []
    for _ in range(26):
        u = (cv.rng.random() - 0.5) * L * 0.92
        v = (cv.rng.random() - 0.5) * 0.06 - 0.008
        r = 0.006 + 0.012 * cv.rng.random() ** 2
        holes.append((cx + u, cy + v, r * 1.3, r))
    hm = rot(ells(holes), ang, cx, cy) * face
    veins = rot(lines([((cx - 0.18, cy - 0.03), (cx - 0.1, cy + 0.0), (cx - 0.02, cy - 0.01)), ((cx + 0.08, cy + 0.02), (cx + 0.16, cy - 0.025))], 0.005), ang, cx, cy) * face
    wm = union(hm, veins)
    cv.shape(wm, '#f8fafc', bevel=0.004, gloss=0.8, shadow=0, outline=0.3, ow=0.003)
    sparkles(cv, 10, 0.2, 0.6, 0.7, 0.75, '#ffffff', 0.002, 0.004, 1.0, 0.4)
    cv.add('#ffffff', edge_m(face, 5) * vmask(0.8, 0.55) * 0.3)
    # the gloved hand holding it to the light
    gl = '#4a7ad8'
    m, h = arm_draw(cv, [(1.1, 0.95), (0.95, 0.82), (0.8, 0.66)], 0.9, gl, '#f4f6f8', sleeve=0.6)
    fingers = union(*[ellp(0.745 + 0.018 * k, 0.6 - 0.008 * k + 0.004, 0.012, 0.03, -20) for k in range(4)])
    cv.shape(fingers, gl, bevel=0.008, gloss=0.4, shadow=0.25, outline=0.55, ow=0.004)
    cv.shape(ellp(0.775, 0.68, 0.014, 0.032, 40), gl, bevel=0.008, gloss=0.4, shadow=0.2, outline=0.55, ow=0.004)
    return fin(cv, vig=0.3)


# ============================================================== 13. moondust in the airlock
@reg
def hz_zc_moondust():
    cv = Canvas(7113)
    cv.fill(vgrad('#3a3e46', '#22252a', 0.0, 1.0))
    ribs = lines([((x, 0.0), (x, 1.0)) for x in np.arange(-0.2, 1.3, 0.09)], 0.012)
    cv.shape(ribs, '#5a5e66', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.4)
    # work lamps
    for x in (0.16, 0.5):
        lm = rrect(x - 0.08, 0.08, x + 0.08, 0.11, 0.01)
        cv.shape(lm, '#ffffff', bevel=0.004, gloss=0.4, shadow=0.2, outline=0.5)
        cv.glow(lm, '#e8f0ff', 0.06, 0.8)
    cv.add('#d8e4f0', rmask(0.33, 0.1, 0.8) ** 2 * 0.3)
    # the window: black sky, Earth low, the glowing furnace
    wx, wy, wr = 0.75, 0.3, 0.14
    wm = ell(wx, wy, wr)
    sv = Canvas(7213)
    sv.fill(vgrad('#000000', '#04060c', 0.0, 1.0))
    K.stars(sv, 20, region=lambda x, y: y < 0.36)
    K.planet(sv, 0.83, 0.34, 0.035, 'earth', light=(-0.8, -0.3))
    sv.over(vgrad('#a8a8a4', '#5a5a58', 0.36, 0.45), band(0.37, 1.1) * union(hmask(0.0, 0.01), Z() + 1))
    K.hills(sv, 0.38, '#8a8a86', amp=0.008, seed_scale=5)
    sv.shape(rect(0.66, 0.31, 0.74, 0.38), '#9a9ca0', bevel=0.004, gloss=0.4, shadow=0.0, outline=0.5)
    sv.shape(line([(0.7, 0.31), (0.7, 0.26)], 0.008), '#8a8c90', bevel=0.002, shadow=0, outline=0.4)
    fm = rect(0.68, 0.335, 0.72, 0.37)
    sv.over('#ffa030', fm)
    sv.glow(fm, '#ff7a20', 0.03, 0.9)
    cv.over(sv.img, wm)
    cv.shape(ring(wx, wy, wr + 0.012, wr + 0.012, 0.03), '#8a8e96', bevel=0.012, gloss=0.6, shadow=0.35, outline=0.55)
    cv.shape(ells([(wx + (wr + 0.012) * math.cos(a), wy + (wr + 0.012) * math.sin(a), 0.006, 0.006) for a in np.linspace(0, 6.28, 10, endpoint=False)]),
             '#c8ccd0', bevel=0.003, gloss=0.8, shadow=0, outline=0.4, ow=0.003)
    cv.add('#ffffff', ellp(wx - 0.06, wy - 0.07, 0.04, 0.012, -40) * 0.3)
    # the hatch with dusty seals
    hm = rrect(0.62, 0.5, 0.95, 1.05, 0.06)
    cv.shape(hm, '#6a6e76', bevel=0.012, gloss=0.4, shadow=0.35, outline=0.55)
    seal = edge_m(rrect(0.64, 0.52, 0.93, 1.03, 0.05), 11)
    cv.shape(seal, '#8a8880', bevel=0.004, gloss=0.1, shadow=0, outline=0.3)
    cv.over('#a8a69c', seal * np.clip(noise(cv.rng, 60, 1) * 1.6 - 0.3, 0, 1))
    cv.shape(line([(0.7, 0.75), (0.86, 0.75)], 0.02), '#c8a040', bevel=0.006, gloss=0.6, shadow=0.3, outline=0.5)
    # the miner
    sk = '#e8b898'
    suit = '#e4e2dc'
    mb = body(cv, (0.38, 0.45), (0.37, 0.8), 0.95, d=1, arms=([(0.24, 0.64), (0.22, 0.73)], [(0.5, 0.56), (0.53, 0.44)]),
              cloth=suit, skin='#8a8a86', sleeve=0.8, head=(0.39, 0.33), sw=0.34, hw=0.3, aw=0.1, hand_r=1.2)
    dust = np.clip(noise(cv.rng, 30, 2) * 1.8 - 0.6, 0, 1)
    cv.over('#7a7a76', mb['mask'] * dust * 0.6)
    cv.shape(ring(0.385, 0.43, 0.075, 0.03, 0.022), '#a8acb4', bevel=0.006, gloss=0.6, shadow=0.2, outline=0.5)
    cv.shape(rect(0.42, 0.55, 0.48, 0.6), '#3a8ac8', bevel=0.004, gloss=0.4, shadow=0.1, outline=0.5)
    hd(cv, 0.395, 0.33, 0.092, sk, d=1, expr='sniff', hair='bun', hairc='#2a1a12', look=(1, 0), nose=0.15, blush=0.15)
    cv.over('#5a3a2a', lines([((0.47, 0.305), (0.485, 0.31)), ((0.468, 0.318), (0.483, 0.32))], 0.004) * 0.8)
    # gloved hand coated in dust under her nose
    gm = union(ellp(0.535, 0.4, 0.035, 0.028, -20), *[ellp(0.52 + 0.016 * k, 0.37 - 0.004 * k, 0.01, 0.022, -10) for k in range(3)])
    cv.shape(gm, '#8a8a86', bevel=0.012, gloss=0.2, shadow=0.3, outline=0.55, ow=0.005)
    cv.over('#5a5a58', gm * np.clip(noise(cv.rng, 80, 1) * 1.5 - 0.4, 0, 1) * 0.7)
    # the helmet under her other arm
    helmet(cv, 0.2, 0.78, 0.085, d=1)
    cv.over('#8a8a86', ell(0.2, 0.78, 0.085) * np.clip(noise(cv.rng, 50, 1) * 1.6 - 0.8, 0, 1) * 0.6)
    cv.shape(ellp(0.24, 0.73, 0.03, 0.02, 30), '#8a8a86', bevel=0.008, gloss=0.2, shadow=0.2, outline=0.5)
    # drifting dust
    sparkles(cv, 50, 0.1, 0.12, 0.9, 0.9, '#c8c8c0', 0.0015, 0.004, 0.6, 0.2)
    return fin(cv, vig=0.4)


# ============================================================== 14. the parted tether
def frayed(cv, x, y, ang, L, col='#f4ecd0', w=0.0055):
    """Splayed, scorched strands at the end of a line; ang = direction the strands point (deg, screen)."""
    m = Z()
    for k in range(5):
        a = math.radians(ang + (k - 2) * 14)
        l = L * (0.6 + 0.4 * ((k * 37) % 5) / 4.0)
        m = union(m, line([(x, y), (x + math.cos(a) * l * 0.5, y + math.sin(a) * l * 0.5 + 0.004 * (k - 2)), (x + math.cos(a) * l, y + math.sin(a) * l)], w * 0.6))
    cv.over(col, m)
    cv.over('#2a1a10', m * rmask(x + math.cos(math.radians(ang)) * L, y + math.sin(math.radians(ang)) * L, L * 0.9) * 1.5)
    tip = ell(x + math.cos(math.radians(ang)) * L * 0.9, y + math.sin(math.radians(ang)) * L * 0.9, 0.006)
    cv.glow(tip, '#ff7a20', 0.015, 0.8)


@reg
def hz_zc_parted_tether():
    cv = Canvas(7114)
    K.space(cv, '#04060e', nstars=60)
    K.limb(cv, 'earth', y=0.74, r=1.2, cx=0.6)
    cv.add('#7ac0ff', blur(sub(ell(0.6, 0.74 + 1.2, 1.215), ell(0.6, 0.74 + 1.2, 1.2)), 0.01) * 0.9)
    # the tether trailing from the satellite
    sx, sy, sr = 0.72, 0.25, 0.085
    pts = [(sx - 0.05, sy + 0.07), (0.56, 0.38), (0.44, 0.5), (0.34, 0.6)]
    tl = sline(pts, 0.006)
    cv.glow(tl, '#fff4d0', 0.01, 0.5)
    cv.over('#fff8e8', tl)
    frayed(cv, 0.34, 0.6, 135, 0.035)
    # the satellite tumbling away
    motion(cv, [arcpts(sx, sy, sr * 1.35, sr * 1.35, 200, 260, 10), arcpts(sx, sy, sr * 1.35, sr * 1.35, 20, 80, 10),
                arcpts(sx, sy, sr * 1.6, sr * 1.6, 210, 245, 8)], '#c8d8ff', 0.005, 0.7)
    sm = ell(sx, sy, sr)
    cv.shape(sm, '#f4f4f0', bevel=sr * 0.9, gloss=0.6, shadow=0, outline=0.55)
    cv.mul(sm * np.clip((XN - sx) * 6 + (YN - sy) * 6, 0, 1), 0.65)
    cv.over('#c8a040', rot(band(sy - 0.01, sy + 0.01), -25, sx, sy) * sm * 0.85)
    cv.shape(rot(rect(sx - 0.004, sy - sr - 0.07, sx + 0.004, sy - sr + 0.01), -25, sx, sy), '#c8ccd0', bevel=0.002, gloss=0.6, shadow=0, outline=0.5)
    cv.add('#ffffff', ellp(sx - sr * 0.4, sy - sr * 0.4, sr * 0.2, sr * 0.12, -40) * 0.8)
    # the reel arm with its stopped spool
    arm = line([(-0.05, 1.05), (0.2, 0.8)], 0.06)
    cv.shape(arm, '#a8b0bc', bevel=0.01, gloss=0.5, shadow=0, outline=0.6)
    cv.mul(arm * lines([((x, 1.1), (x + 0.15, 0.7)) for x in np.arange(-0.2, 0.3, 0.035)], 0.004), 0.45)
    rx, ry = 0.21, 0.79
    cv.shape(ellp(rx, ry, 0.07, 0.07), '#c8ccd4', bevel=0.012, gloss=0.6, shadow=0, outline=0.6)
    cv.shape(ellp(rx, ry, 0.05, 0.05), '#e8d8a8', bevel=0.01, gloss=0.4, shadow=0, outline=0.5)
    cv.mul(ellp(rx, ry, 0.05, 0.05) * (np.sin(np.hypot(XN - rx, YN - ry) * 600) > 0.3), 0.15)
    cv.shape(ell(rx, ry, 0.016), '#5a5e66', bevel=0.005, gloss=0.6, shadow=0, outline=0.5)
    cv.over('#fff8e8', line([(rx + 0.04, ry - 0.035), (0.29, 0.69)], 0.006))
    frayed(cv, 0.29, 0.69, -45, 0.03)
    cv.add('#ffffff', edge_m(ellp(rx, ry, 0.07, 0.07), 5) * vmask(0.86, 0.72) * hmask(0.28, 0.14) * 0.5)
    return fin(cv, vig=0.3)


# ============================================================== 15. the comet that stinks
def molecule(cv, x, y, s, centre, n, linear=False):
    """Ball-and-stick glyph: a coloured central atom with n small white ones (no letters)."""
    if linear:
        pos = [(x - s, y), (x + s, y)]
    elif n == 2:
        pos = [(x - s * 0.8, y + s * 0.6), (x + s * 0.8, y + s * 0.6)]
    else:
        pos = [(x - s * 0.9, y + s * 0.5), (x + s * 0.9, y + s * 0.5), (x, y + s * 1.0)]
    for p in pos:
        cv.over('#c8f0ff', line([(x, y), p], 0.005))
    for i, p in enumerate(pos):
        c = '#6a8aff' if (linear and i == 1) else '#f4f8ff'
        r = s * (0.45 if (linear and i == 1) else 0.35)
        cv.over(c, ell(p[0], p[1], r))
    cv.over(centre, ell(x, y, s * 0.55))
    cv.add('#ffffff', ell(x - s * 0.15, y - s * 0.15, s * 0.15) * 0.7)


@reg
def hz_zc_comet_perfume():
    cv = Canvas(7115)
    K.space(cv, '#060a16', nstars=60)
    # gas jets in low sunlight (sun to the right)
    for (x0, y0, x1, y1, w) in ((0.8, 0.3, 1.05, 0.12, 0.08), (0.62, 0.17, 0.7, -0.05, 0.07), (0.86, 0.45, 1.1, 0.48, 0.07), (0.38, 0.12, 0.42, -0.05, 0.05)):
        jm = poly([(x0, y0), (x1 - w, y1), (x1 + w, y1)])
        cv.add('#a8c8f0', blur(jm, 0.03) * 0.35)
    # two-lobed nucleus
    def blob(cx, cy, rx, ry, a):
        t = math.radians(a)
        dx, dy = XN - cx, YN - cy
        u = (dx * math.cos(t) + dy * math.sin(t)) / rx
        v = (-dx * math.sin(t) + dy * math.cos(t)) / ry
        return np.exp(-(u * u + v * v) * 1.4)
    n = noise(cv.rng, 7, 4)
    f = blob(0.62, 0.38, 0.27, 0.17, -8) + blob(0.26, 0.23, 0.15, 0.12, 20) + 0.35 * blob(0.43, 0.31, 0.1, 0.07, 10) + (n - 0.5) * 0.35
    nuc = np.clip((f - 0.42) * 30, 0, 1).astype(np.float32)
    f0 = blob(0.62, 0.38, 0.27, 0.17, -8) + blob(0.26, 0.23, 0.15, 0.12, 20) + 0.35 * blob(0.43, 0.31, 0.1, 0.07, 10)
    hgt = ndi.gaussian_filter(np.sqrt(np.clip(f0 - 0.2, 0, 2)) * 0.5 + nuc * 0.15, U * 0.015) + (noise(cv.rng, 16, 3) - 0.5) * 0.012
    gy, gx = np.gradient(hgt)
    shade = 0.1 + 0.85 * np.clip(0.18 - gx * U * 0.2 - gy * U * 0.05, 0, 1)
    base = np.stack([shade * 0.78 + 0.07, shade * 0.74 + 0.07, shade * 0.7 + 0.08], -1)
    cv.over(base.astype(np.float32), nuc)
    cv.mul(blur(np.clip(nuc - shift(nuc, -0.004, 0), 0, 1), 0.002), 0.0)
    cv.add('#fff0d8', np.clip(nuc - shift(nuc, -0.01, 0.003), 0, 1) * 0.9)
    crat = ells([(0.55, 0.33, 0.03, 0.018), (0.7, 0.42, 0.025, 0.014), (0.3, 0.2, 0.025, 0.017), (0.78, 0.3, 0.02, 0.012)])
    cv.mul(crat * nuc, 0.5)
    cv.add('#fff0d8', np.clip(shift(crat, -0.006, 0) - crat, 0, 1) * nuc * 0.5)
    cv.over('#000000', edge_m(nuc, 5) * 0.5)
    # harvesting rigs clamped to the cliffs
    for (x, y, s) in ((0.62, 0.45, 1.0), (0.76, 0.3, 0.8)):
        cv.shape(lines([((x - 0.04 * s, y + 0.04 * s), (x - 0.06 * s, y + 0.07 * s)), ((x + 0.04 * s, y + 0.04 * s), (x + 0.06 * s, y + 0.07 * s))], 0.006), '#8a8c90', bevel=0.002, gloss=0.4, shadow=0.2, outline=0.5)
        cv.shape(rrect(x - 0.05 * s, y - 0.02 * s, x + 0.05 * s, y + 0.04 * s, 0.015 * s), '#e8e8e4', bevel=0.008, gloss=0.6, shadow=0.3, outline=0.55)
        cv.shape(union(ell(x - 0.02 * s, y - 0.035 * s, 0.022 * s), ell(x + 0.025 * s, y - 0.035 * s, 0.022 * s)), '#d8dce4', bevel=0.008, gloss=0.6, shadow=0.2, outline=0.5)
        cv.shape(line([(x, y + 0.04 * s), (x, y + 0.1 * s)], 0.008), '#c8a040', bevel=0.003, gloss=0.5, shadow=0.2, outline=0.5)
    cv.glow(ell(0.67, 0.43, 0.008), '#ffb040', 0.05, 1.0)
    cv.add('#ffe0a0', ell(0.67, 0.43, 0.007))
    cv.add('#ffb050', nuc * rmask(0.67, 0.46, 0.12) * 0.4)
    # the technician and the readout
    lt = ('#ffffff', 1, -0.3, 0.6)
    sb = body(cv, (0.28, 0.83), (0.27, 1.12), 0.85, d=1, arms=(None, [(0.45, 0.98), (0.6, 0.86)]), cloth='#d8dce4', skin='#c8ccd4',
              sleeve=1.0, head=(0.28, 0.68), sw=0.36, aw=0.1)
    cv.shape(ring(0.28, 0.8, 0.1, 0.035, 0.03), '#5a6a8a', bevel=0.008, gloss=0.6, shadow=0.2, outline=0.5)
    hx, hy = 0.29, 0.69
    hm = ell(hx, hy, 0.115)
    cv.over('#1a2030', hm * 0.7)
    hd(cv, hx + 0.01, hy + 0.01, 0.07, '#d8a888', d=1, expr='annoyed', hair='short', hairc='#2a1a12', look=(1, 0.6), nose=0.2)
    cv.over('#5a3a2a', lines([((0.37, 0.67), (0.385, 0.675)), ((0.368, 0.682), (0.383, 0.685))], 0.004) * 0.8)
    cv.add('#a8d0ff', hm * 0.12)
    cv.shape(edge_m(hm, 9), '#c8ccd4', bevel=0.004, gloss=0.6, shadow=0, outline=0.5)
    cv.add('#ffffff', ellp(hx + 0.05, hy - 0.06, 0.035, 0.014, -35, soft=1.5) * 0.8)
    cv.add('#ffffff', ellp(hx - 0.07, hy + 0.02, 0.01, 0.035, 0, soft=1.5) * 0.3)
    tab = rot(rrect(0.56, 0.7, 0.9, 0.92, 0.02), 6, 0.73, 0.81)
    cv.shape(tab, '#3a3e48', bevel=0.008, gloss=0.5, shadow=0.4, outline=0.6)
    scr = rot(rrect(0.58, 0.72, 0.88, 0.9, 0.012), 6, 0.73, 0.81)
    cv.over('#0a1a24', scr)
    cv.glow(scr, '#3ac8e8', 0.02, 0.3)
    molecule(cv, 0.64, 0.78, 0.028, '#f0d030', 2)
    molecule(cv, 0.74, 0.78, 0.028, '#5a7aff', 3)
    molecule(cv, 0.835, 0.79, 0.028, '#585a60', 1, linear=True)
    cv.over('#3ac8e8', rects([(0.6 + 0.03 * k, 0.88 - 0.035 * ((k * 3) % 4 + 1) / 4.0, 0.62 + 0.03 * k, 0.885) for k in range(8)]) * scr * 0.8)
    cv.shape(ellp(0.6, 0.86, 0.03, 0.022, 20), '#c8ccd4', bevel=0.01, gloss=0.4, shadow=0.2, outline=0.55)
    return fin(cv, vig=0.35)


# ============================================================== 16. the last plunge
@reg
def hz_zc_last_dive():
    cv = Canvas(7116)
    K.space(cv, '#03040a', nstars=55)
    em = ell(0.2, 0.2, 0.065)
    cv.shape(em, rgrad(0.16, 0.17, 0.11, '#fbf8f2', '#b8b0a4'), bevel=0.03, gloss=0.3, shadow=0, outline=0.5)
    cv.over('#9a5a32', union(line([(0.14, 0.16), (0.2, 0.19), (0.26, 0.23)], 0.005), line([(0.15, 0.24), (0.22, 0.17), (0.25, 0.14)], 0.004),
                             line([(0.17, 0.26), (0.25, 0.2)], 0.004), line([(0.18, 0.14), (0.21, 0.26)], 0.003)) * em * 0.8)
    cv.mul(em * np.clip((XN - 0.2) * 14 + 0.2, 0, 1), 0.6)
    K.limb(cv, 'jupiter', y=0.5, r=1.1, cx=0.4)
    disc = ell(0.4, 1.6, 1.1)
    n = noise(cv.rng, 4, 3)
    yy = np.hypot(XN - 0.4, YN - 1.6)
    dep = np.clip(1.1 - yy, 0, 1)
    bands = np.sin(np.sqrt(dep) * 34 + n * 1.2)
    cv.over('#c8783a', disc * np.clip(bands, 0, 1) * 0.55)
    cv.over('#f6ecd6', disc * np.clip(-bands, 0, 1) * 0.45)
    swirl = np.clip((noise(cv.rng, 18, 2) - 0.55) * 4, 0, 1)
    cv.over('#fff4e0', disc * swirl * 0.25)
    cv.mul(disc * hmask(0.4, 1.1) * 0.4)
    cv.add('#ffe8c0', blur(sub(disc, shift(disc, 0.01, 0.01)), 0.006) * 0.5)
    # the probe falling, its dish behind, its leading edge aglow
    px, py = 0.6, 0.43
    trail = line([(px - 0.03, py - 0.03), (0.4, 0.2), (0.22, 0.02)], 0.006)
    cv.glow(trail, '#ff9030', 0.02, 0.6)
    cv.add('#ffd090', trail * hmask(0.2, 0.6) * 0.8)
    a = -40
    dish = rot(ellp(px - 0.03, py - 0.035, 0.075, 0.03), a, px - 0.03, py - 0.035)
    cv.shape(dish, '#f2f2ee', bevel=0.012, gloss=0.6, shadow=0, outline=0.6)
    cv.mul(dish * np.clip((XN - px) * 8 + 0.3, 0, 1), 0.3)
    cv.shape(line([(px - 0.03, py - 0.035), (px - 0.06, py - 0.07)], 0.006), '#c8c8c0', bevel=0.002, shadow=0, outline=0.5)
    bus = rot(rect(px - 0.025, py - 0.02, px + 0.025, py + 0.03), a, px, py)
    cv.shape(bus, '#c8a040', bevel=0.006, gloss=0.6, shadow=0, outline=0.6)
    cv.shape(union(line([(px - 0.01, py + 0.01), (px - 0.09, py + 0.07)], 0.007), line([(px + 0.015, py - 0.005), (px + 0.1, py - 0.05)], 0.007),
                   line([(px, py), (px - 0.04, py + 0.11)], 0.004)), '#8a8c90', bevel=0.002, gloss=0.4, shadow=0, outline=0.5)
    cv.shape(ells([(px - 0.09, py + 0.07, 0.012, 0.012), (px + 0.1, py - 0.05, 0.012, 0.012)]), '#5a5a5e', bevel=0.004, gloss=0.5, shadow=0, outline=0.5)
    edge = ell(px + 0.035, py + 0.04, 0.03)
    cv.glow(edge, '#ffb040', 0.04, 1.0)
    cv.add('#fff0c0', ellp(px + 0.025, py + 0.035, 0.03, 0.012, -40) * 0.9)
    return fin(cv, vig=0.3)


# ============================================================== 17. the breathless biosphere
@reg
def hz_zc_breathing_concrete():
    cv = Canvas(7117)
    K.space(cv, '#04060c', nstars=60)
    cv.shape(ell(0.8, 0.14, 0.02), '#fffcf0', bevel=0.005, gloss=0.3, shadow=0, outline=0)
    cv.glow(ell(0.8, 0.14, 0.02), '#fff0c0', 0.08, 0.9)
    # the space frame of glass
    gl = Z()
    for k in range(-14, 26):
        x = k * 0.07
        gl = union(gl, line([(x, 0.62), (x + 0.36, 0.0)], 0.006), line([(x, 0.62), (x - 0.36, 0.0)], 0.006))
    gl = union(gl, lines([((XMIN, y), (XMAX, y)) for y in (0.2, 0.4)], 0.008))
    cv.over('#7a90a8', gl * band(0.0, 0.62) * 0.4)
    cv.add('#a8c8e0', band(0.0, 0.62) * 0.04)
    cv.shape(gl * band(0.0, 0.62) * 0.9, '#d8dce4', bevel=0.002, gloss=0.5, shadow=0.3, outline=0.3)
    # rainforest and farm plot inside
    cv.over(vgrad('#5a4a30', '#3a2e1e', 0.6, 1.0), band(0.6, 1.1))
    for (x, b, s, k, c) in ((0.12, 0.66, 0.3, 'round', '#3a7a3a'), (0.22, 0.64, 0.36, 'palm', '#4a8a3a'), (0.3, 0.66, 0.28, 'round', '#2e6a32'),
                            (0.4, 0.66, 0.32, 'palm', '#5a8a3a'), (0.05, 0.68, 0.24, 'round', '#4a7a3a')):
        K.tree(cv, x, b, s, k, c)
    rows = Z()
    for i, y in enumerate((0.66, 0.7, 0.745)):
        rows = union(rows, line([(0.5, y), (0.95, y + 0.01)], 0.012))
    cv.shape(rows, '#6a4a2e', bevel=0.004, shadow=0.2, outline=0.4)
    for y in (0.655, 0.695, 0.74):
        for x in np.arange(0.52, 0.94, 0.04):
            pl = union(sline([(x, y), (x - 0.004, y - 0.025), (x - 0.016, y - 0.02)], 0.006), sline([(x, y), (x + 0.006, y - 0.022), (x + 0.018, y - 0.014)], 0.006))
            cv.shape(pl, '#a8a848', bevel=0.002, gloss=0.2, shadow=0.15, outline=0.4, ow=0.003)
    for (x, ex) in ((0.68, 'dazed'), (0.86, 'serene')):
        stand(cv, x, 0.73, 0.24, -1, '#c87a3a', '#d8a07a', arms=([(0.05, 0.55), (0.12, 0.35)], [(0.1, 0.55), (0.18, 0.32)]), lean=0.25,
              legc='#c87a3a', hk=dict(expr=ex, hair='short', hairc='#3a2a1a', look=(1, 1)))
    # bare concrete wall in front
    wall = rect(XMIN, 0.52, 0.52, 1.1)
    cv.shape(wall, vgrad('#a8a8a4', '#7a7a76', 0.52, 1.0), bevel=0.01, gloss=0.1, shadow=0.45, outline=0.55)
    texture(cv, wall, 0.18, 24)
    cv.mul(wall * lines([((XMIN, y), (0.52, y)) for y in (0.64, 0.78, 0.92)], 0.004), 0.25)
    cv.mul(wall * ells([(x, y, 0.007, 0.007) for x in (0.1, 0.25, 0.4) for y in (0.58, 0.71, 0.85)]), 0.5)
    cv.over(vgrad('#6a5a46', '#4a3e30', 0.92, 1.0), band(0.93, 1.1))
    # the exhausted crew member against it
    sk = '#c8946a'
    b_, h_ = sitting(cv, 0.24, 0.95, 0.62, 1, '#3a6ab0', sk, arms='knees', legc='#3a6ab0', shoe='#2a2a2e',
                     expr='dazed', hair='bun', hairc='#2a1a10', look=(1, 1), tilt=12)
    gx, gy = 0.44, 0.73
    cv.shape(ell(gx, gy, 0.045), '#3a3e44', bevel=0.008, gloss=0.6, shadow=0.35, outline=0.6)
    cv.over('#f4f2ea', ell(gx, gy, 0.036))
    cv.over('#d83a2a', arc(gx, gy, 0.03, 0.03, 140, 200, 0.008))
    cv.over('#3aa84a', arc(gx, gy, 0.03, 0.03, 260, 400, 0.008))
    cv.over('#1a1a1a', line([(gx, gy), (gx - 0.028, gy + 0.004)], 0.004))
    cv.over('#1a1a1a', ell(gx, gy, 0.005))
    cv.shape(ellp(gx - 0.01, gy + 0.035, 0.018, 0.012), sk, bevel=0.006, gloss=0.2, shadow=0.2, outline=0.5)
    return fin(cv, vig=0.35)


# ============================================================== 18. the amateur's letter and the lens
@reg
def hz_zc_poor_guys_idea():
    cv = Canvas(7118)
    K.space(cv, '#04050c', nstars=70)
    sx, sy = 0.76, 0.36
    rg = ring(sx, sy, 0.11, 0.11, 0.012)
    cv.glow(rg, '#ffc850', 0.03, 0.9)
    cv.add('#ffe8a0', rg * 0.9)
    for (a0, a1) in ((200, 250), (20, 70)):
        cv.add('#fff4d0', arc(sx, sy, 0.11, 0.11, a0, a1, 0.01) * 0.8)
    cv.glow(ell(sx, sy, 0.008), '#ffffff', 0.04, 1.0)
    cv.add('#ffffff', star(sx, sy, 0.035, 4, 0.12, rot=0.0) * 0.9)
    # the thin telescope far out, looking back at the Sun
    t0, t1 = (0.9, 0.9), (0.78, 0.62)
    dx, dy = t1[0] - t0[0], t1[1] - t0[1]
    Lt = math.hypot(dx, dy)
    ux, uy = dx / Lt, dy / Lt
    nx, ny = -uy, ux
    # solar panel wings across the base
    for sgn in (-1, 1):
        bx_, by_ = t0[0] + ux * 0.05, t0[1] + uy * 0.05
        p0 = (bx_ + nx * sgn * 0.025, by_ + ny * sgn * 0.025)
        p1 = (bx_ + nx * sgn * 0.13, by_ + ny * sgn * 0.13)
        pm = poly([(p0[0] - ux * 0.025, p0[1] - uy * 0.025), (p1[0] - ux * 0.025, p1[1] - uy * 0.025),
                   (p1[0] + ux * 0.025, p1[1] + uy * 0.025), (p0[0] + ux * 0.025, p0[1] + uy * 0.025)])
        cv.shape(pm, '#22408a', bevel=0.004, gloss=0.7, shadow=0, outline=0.6, ow=0.005)
        cv.over('#6a88d8', pm * (np.sin((XN * nx + YN * ny) * 260) > 0.6) * 0.5)
    tube = line([t0, t1], 0.04, round_caps=False)
    cv.shape(tube, '#e4e6ea', bevel=0.012, gloss=0.6, shadow=0, outline=0.6)
    cv.mul(tube * np.clip((XN - 0.84) * 14, 0, 1), 0.55)
    hood = poly([(t1[0] + nx * 0.026, t1[1] + ny * 0.026), (t1[0] - nx * 0.026, t1[1] - ny * 0.026),
                 (t1[0] - nx * 0.036 + ux * 0.05, t1[1] - ny * 0.036 + uy * 0.05), (t1[0] + nx * 0.036 + ux * 0.05, t1[1] + ny * 0.036 + uy * 0.05)])
    cv.shape(hood, '#f2f2ee', bevel=0.008, gloss=0.6, shadow=0, outline=0.6)
    cv.over('#0a0a12', ellp(t1[0] + ux * 0.05, t1[1] + uy * 0.05, 0.036, 0.012, math.degrees(math.atan2(ny, nx))))
    cv.shape(rect(t0[0] - 0.035, t0[1] - 0.02, t0[0] + 0.035, t0[1] + 0.03), '#c8a040', bevel=0.006, gloss=0.7, shadow=0, outline=0.6)
    # the desk side: a diagonal sepia panel
    left = poly([(XMIN, 0.0), (0.56, 0.0), (0.42, 1.0), (XMIN, 1.0)])
    dk = Canvas(7218)
    dk.fill(rgrad(0.16, 0.14, 0.9, '#c89a5a', '#4a2e18'))
    texture(dk, Z() + 1, 0.15, 10)
    lam = poly([(0.06, 0.06), (0.24, 0.06), (0.3, 0.16), (0.0, 0.16)])
    dk.shape(lam, '#2a5a3a', bevel=0.01, gloss=0.6, shadow=0.3, outline=0.55)
    dk.glow(line([(0.02, 0.16), (0.28, 0.16)], 0.006), '#fff0b0', 0.05, 0.9)
    letter = rot(rect(0.08, 0.24, 0.36, 0.66), 6, 0.22, 0.45)
    dk.shape(letter, '#f2e6c8', bevel=0.004, gloss=0.15, shadow=0.45, outline=0.5)
    tl_ = lines([((0.11, y), (0.11 + 0.22 * (0.6 + 0.4 * ((k * 7) % 5) / 4.0), y)) for k, y in enumerate(np.arange(0.29, 0.58, 0.022))], 0.005)
    dk.mul(rot(tl_, 6, 0.22, 0.45) * letter, 0.55)
    dk.over('#2a2a6a', rot(line([(0.22, 0.62), (0.25, 0.605), (0.27, 0.625), (0.3, 0.6), (0.33, 0.615)], 0.004), 6, 0.22, 0.45) * letter)
    page = rot(rect(0.2, 0.52, 0.48, 0.96), -8, 0.34, 0.74)
    dk.shape(page, '#e8d8b0', bevel=0.004, gloss=0.15, shadow=0.45, outline=0.5)
    cols = lines([((x, y), (x + 0.1, y)) for x in (0.23, 0.35) for y in np.arange(0.56, 0.92, 0.018) if not (0.68 < y < 0.8 and x > 0.3)], 0.0035)
    dk.mul(rot(cols, -8, 0.34, 0.74) * page, 0.45)
    diag = union(ell(0.37, 0.74, 0.008), ellp(0.41, 0.74, 0.004, 0.025), line([(0.37, 0.74), (0.41, 0.72), (0.45, 0.74)], 0.003), line([(0.37, 0.74), (0.41, 0.76), (0.45, 0.74)], 0.003))
    dk.over('#3a2a1a', rot(diag, -8, 0.34, 0.74) * page)
    dk.add('#ffe0a0', rmask(0.16, 0.18, 0.7) ** 2 * 0.3)
    cv.over(dk.img, left)
    cv.shape(sub(blur(left, 0.002), shift(left, -0.01, 0)) * 0 + line([(0.56, 0.0), (0.42, 1.0)], 0.008), '#c8a040', bevel=0.003, gloss=0.6, shadow=0.4, outline=0.5)
    return fin(cv, vig=0.35)


# ============================================================== render
if __name__ == '__main__':
    from sheet import run
    keys = [k for k in sys.argv[1:] if k in ICONS] or list(ICONS.keys())
    run('icons_r7_zc', 'r7_zc', keys=keys, procs=6)
    if _P.MODE == 'event':
        from PIL import Image, ImageDraw
        here = os.path.dirname(os.path.abspath(__file__))
        ok = [k for k in keys if os.path.exists(os.path.join(here, 'out', 'event', k + '.png'))]
        for si in range(0, len(ok), 8):
            chunk = ok[si:si + 8]
            sh = Image.new('RGB', (4 * 264 + 8, 2 * 280 + 8), (40, 40, 44))
            d = ImageDraw.Draw(sh)
            for i, k in enumerate(chunk):
                im = Image.open(os.path.join(here, 'out', 'event', k + '.png')).convert('RGB')
                x, y = 8 + (i % 4) * 264, 8 + (i // 4) * 280
                sh.paste(im, (x, y))
                d.text((x, y + 260), k[:40], fill=(220, 220, 220))
            sh.save(os.path.join(here, 'out', 'r7_zc_event_%d.png' % (si // 8 + 1)))
        print('SHEETS DONE')
