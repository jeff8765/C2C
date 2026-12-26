"""Horizons round 8 "Crescendo" - painter r8-art-threads-a: four technology threads from early history to the far
future.

    CA  the Arena  (sport and games)       7 technology emblems, 15 buildings (6 wonders)
    CS  the Stage  (theatre)               6 technology emblems, 15 buildings (6 wonders)
    CT  the Tale   (literature)            7 technology emblems, 16 buildings (6 wonders)
    CI  the Inn    (hospitality, travel)   7 technology emblems, 15 buildings (6 wonders)

Finishes (ROUND7_ART / ROUND8_ART): a technology is an emblem, fin(cv, 'azure'), on parchment before the Industrial
era and on a graded field after it; ordinary buildings 'bronze' before the Industrial era and 'steel' from it on
(the space buildings - in orbit or on the Moon - 'steel'); World Wonders fin(cv, 'gold', 'gold'), National Wonders
fin(cv, 'silver', 'silver'). A wonder is ONE scene function: in icon mode it paints the button its brief asks for,
in splash mode the 720 x 480 scene of its splash brief.

Every picture is original: shapes, light and colour in code. No text, letters or digits anywhere.

Render (from HZ\\art, at most two processes):
    python icons_r8_threads_a.py [ids]                    -> out/png, out/big; sheets out/r8_threads_a_icon_N.png
    PAINT_MODE=splash python icons_r8_threads_a.py [ids]  -> out/splash; sheets out/r8_threads_a_splash_N.png
    python icons_r8_threads_a.py --sheets                 -> only rebuild the sheets from the existing pictures
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r2_ev import rects, lines, ells, polys, rim, bez, ribbon, sag, sparkles, head, person
from icons_r2_fw_a import lattice, glowdot
from icons_r4_qz import horse as qz_horse
from icons_r4_qa import steam, cr, spoly, sline, ellp, arcpts
from icons_r7_ta import proj, box, texture, courses, plume, canopy, ridge, water
import kit_people as KP

ICONS = {}
SPLASH_IDS = []
ICON = (MODE == 'icon')
SHEET_ICONS, SHEET_SPLASH = 15, 9


def scene(f):
    ICONS[f.__name__] = f
    return f


def wonder(f):
    SPLASH_IDS.append(f.__name__)
    return scene(f)


# ============================================================== helpers
def mw(icon, other):
    """Mode-dependent size: thin things must survive the 6x reduction of an icon."""
    return icon if ICON else other


def S(cv, m, col, bv=0.012, gl=0.25, sh=0.3, ol=0.55, ow=None, depth=1.0, grad=0.18):
    cv.shape(m, col, bevel=bv, depth=depth, gloss=gl, shadow=sh, outline=ol, ow=ow if ow is not None else mw(0.012, 0.005),
             grad=grad)


def D(cv, m, col, bv=0.006, gl=0.2, ol=0.35, depth=1.0):
    """A detail lying on another shape: no drop shadow, a light outline."""
    cv.shape(m, col, bevel=bv, depth=depth, gloss=gl, shadow=0, outline=ol, ow=mw(0.008, 0.004))


def inside(cv, m, fn):
    """Run fn(cv) and keep what it painted only inside mask m (a view through a window, a picture on a screen)."""
    keep = cv.img.copy()
    fn(cv)
    a = np.clip(m, 0, 1)[..., None]
    cv.img = keep * (1 - a) + cv.img * a


def cam(pos, yaw=0.0, pitch=0.0, f=0.8, c=(0.5, 0.5)):
    """Pinhole camera: world X right, Y up, Z ahead. yaw > 0 turns right, pitch > 0 looks down. -> P(X, Y, Z)."""
    cy_, sy_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))

    def P(X_, Y_, Z_):
        x, y, z = X_ - pos[0], Y_ - pos[1], Z_ - pos[2]
        x1, z1 = x * cy_ - z * sy_, x * sy_ + z * cy_
        y2, z2 = y * cp + z1 * sp, -y * sp + z1 * cp
        z2 = max(z2, 1e-3)
        return (c[0] + f * x1 / z2, c[1] - f * y2 / z2)
    return P


def face(P, pts, soft=0.6):
    return poly([P(*p) for p in pts], soft)


def depth_of(P, X_, Y_, Z_, k=0.01):
    """Screen size of a world length k at that point (for sizing figures in perspective)."""
    a, b = P(X_, Y_, Z_), P(X_, Y_ + k, Z_)
    return abs(a[1] - b[1]) / k


def leafpts(x, y, L, Wd, ang, n=8):
    """A pointed leaf (vesica) of length L and width Wd pointing at ang degrees (clockwise from +x)."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        u, v = -L / 2 + L * t, Wd / 2 * math.sin(math.pi * t)
        pts.append((x + u * ca - v * sa, y + u * sa + v * ca))
    for i in range(n - 1, 0, -1):
        t = i / float(n)
        u, v = -L / 2 + L * t, -Wd / 2 * math.sin(math.pi * t)
        pts.append((x + u * ca - v * sa, y + u * sa + v * ca))
    return pts


def wreath(cv, cx, cy, r, leaf='#4f9a3a', stem=None, n=8, gap=60, L=None, Wd=None, sh=0.3, ry=None, berry=None):
    """Two laurel / olive branches rising round (cx, cy) from the bottom, open at the top. Returns the mask."""
    ry = ry or r
    L = L or r * 0.36
    Wd = Wd or L * 0.42
    stem = stem or darken(leaf, 0.35)
    leaves, stems, berries = [], [], []
    for side in (-1, 1):
        a0, a1 = (98.0, 270.0 - gap / 2.0) if side < 0 else (82.0, -90.0 + gap / 2.0)
        stems.append(arcpts(cx, cy, r, ry, a0, a1, 30))
        for i in range(n):
            t = (i + 0.55) / n
            a = math.radians(a0 + (a1 - a0) * t)
            px, py = cx + r * math.cos(a), cy + ry * math.sin(a)
            if side < 0:
                tang = math.degrees(math.atan2(ry * math.cos(a), -r * math.sin(a)))
            else:
                tang = math.degrees(math.atan2(-ry * math.cos(a), r * math.sin(a)))
            sc = 1.0 - 0.28 * t
            for k in (-1, 1):
                la = tang + k * 42
                lr = math.radians(la)
                leaves.append(leafpts(px + math.cos(lr) * L * 0.46 * sc, py + math.sin(lr) * L * 0.46 * sc, L * sc, Wd * sc, la))
            if berry and i % 2:
                berries.append((px, py, L * 0.16, L * 0.16))
    sm = lines(stems, max(mw(0.012, 0.004), r * 0.035))
    S(cv, sm, stem, bv=0.004, gl=0.2, sh=sh * 0.6, ol=0.5)
    lm = polys(leaves)
    S(cv, lm, leaf, bv=mw(0.008, 0.004), gl=0.35, sh=sh, ol=0.55)
    if berries:
        D(cv, ells(berries), berry, bv=0.004, gl=0.6)
    return union(sm, lm)


# ---- people
SKINS = ('#ecc4a4', '#dcaa84', '#c8926a', '#a87454', '#8a5a3c')
HAIRS = ('#2a1e16', '#4a3020', '#6a4a2a', '#1a1410', '#8a6a4a', '#c8c4bc')
HATC = {'top': '#1c1b20', 'boater': '#e6cf8a', 'bowler': '#2a2420', 'tricorn': '#1e1c1c', 'cap': '#4a4650',
        'wig': '#efebe2', 'bonnet': '#c8b8a0', 'toque': '#f6f4ee', 'basin': '#d8b048', 'feather': '#2a9a6a',
        'turban': '#e8e0cc', 'coif': '#f0ece0', 'skull': '#1a1a1a', 'futou': '#141414', 'tonsure': '#4a3020',
        'hair': '#2a1e16', 'long': '#4a3020', 'bun': '#2a1e16', 'beret': '#2a2a3a', 'veil': '#e8e4dc'}


def hat_m(hx, hy, hr, kind, d=1):
    """(mask behind the head, mask on the head) of a hat or a hairstyle."""
    if kind in KP.CLOTH and d:                       # December 2026: cloth and wigs that leave the face free
        return KP.wear_m(kind, hx, hy, hr, d)
    if kind == 'top':
        return None, union(rect(hx - hr * 0.78, hy - hr * 2.2, hx + hr * 0.78, hy - hr * 0.6), ell(hx, hy - hr * 0.62, hr * 1.35, hr * 0.22))
    if kind == 'boater':
        return None, union(rect(hx - hr * 0.92, hy - hr * 1.25, hx + hr * 0.92, hy - hr * 0.62), ell(hx, hy - hr * 0.64, hr * 1.7, hr * 0.26))
    if kind == 'bowler':
        return None, union(ell(hx, hy - hr * 0.62, hr * 0.95, hr * 0.85) * band(-1, hy - hr * 0.55), ell(hx, hy - hr * 0.55, hr * 1.35, hr * 0.2))
    if kind == 'tricorn':
        return None, poly([(hx - hr * 1.55, hy - hr * 0.42), (hx - hr * 0.95, hy - hr * 1.35), (hx, hy - hr * 1.12),
                           (hx + hr * 0.95, hy - hr * 1.35), (hx + hr * 1.55, hy - hr * 0.42), (hx, hy - hr * 0.7)])
    if kind == 'wig':
        return (union(ell(hx - d * hr * 0.15, hy + hr * 0.05, hr * 1.22, hr * 1.05), ell(hx - d * hr * 0.95, hy + hr * 0.55, hr * 0.38, hr * 0.5)),
                ell(hx - d * hr * 0.1, hy - hr * 0.45, hr * 1.06, hr * 0.7) * band(-1, hy - hr * 0.15))
    if kind == 'cap':
        return None, union(ell(hx, hy - hr * 0.5, hr * 1.1, hr * 0.65) * band(-1, hy - hr * 0.3), ell(hx + d * hr * 0.8, hy - hr * 0.35, hr * 0.6, hr * 0.16))
    if kind == 'toque':
        return None, union(rect(hx - hr * 0.85, hy - hr * 1.7, hx + hr * 0.85, hy - hr * 0.55), ell(hx, hy - hr * 1.8, hr * 1.15, hr * 0.6))
    if kind == 'basin':
        return None, union(ell(hx, hy - hr * 0.62, hr * 0.85, hr * 0.75) * band(-1, hy - hr * 0.6), ell(hx + d * hr * 0.2, hy - hr * 0.6, hr * 1.5, hr * 0.22))
    if kind == 'bonnet':
        return ell(hx - d * hr * 0.25, hy - hr * 0.1, hr * 1.28, hr * 1.22), None
    if kind == 'long':
        return (union(ell(hx - d * hr * 0.2, hy + hr * 0.3, hr * 1.12, hr * 1.38), ell(hx, hy - hr * 0.2, hr * 1.1, hr * 1.0)),
                KP.peg_hair(hx, hy, hr, d))
    if kind == 'bun':
        return ell(hx - d * hr * 0.8, hy - hr * 0.55, hr * 0.5), KP.peg_hair(hx, hy, hr, d)
    if kind == 'hair':
        return None, KP.peg_hair(hx, hy, hr, d)
    if kind == 'turban':
        return None, union(ell(hx, hy - hr * 0.7, hr * 1.15, hr * 0.75), ell(hx, hy - hr * 0.4, hr * 1.1, hr * 0.4))
    if kind == 'coif':
        return None, ell(hx - d * hr * 0.1, hy - hr * 0.3, hr * 1.1, hr * 0.95) * band(-1, hy + hr * 0.2)
    if kind == 'veil':
        return ell(hx - d * hr * 0.3, hy + hr * 0.4, hr * 1.25, hr * 1.5), ell(hx - d * hr * 0.1, hy - hr * 0.35, hr * 1.12, hr * 0.85) * band(-1, hy)
    if kind == 'skull':
        return None, ell(hx, hy - hr * 0.62, hr * 0.8, hr * 0.5) * band(-1, hy - hr * 0.45)
    if kind == 'beret':
        return None, ell(hx - d * hr * 0.15, hy - hr * 0.62, hr * 1.15, hr * 0.48)
    if kind == 'futou':
        return None, union(ell(hx, hy - hr * 0.6, hr * 0.95, hr * 0.7) * band(-1, hy - hr * 0.35),
                           rect(hx - hr * 0.5, hy - hr * 1.45, hx + hr * 0.5, hy - hr * 0.8))
    if kind == 'tonsure':
        return None, KP.tonsure_m(hx, hy, hr, d)
    if kind == 'feather':
        fan = union(*[ellp(hx + hr * 1.5 * math.cos(math.radians(a)), hy - hr * 0.5 + hr * 1.5 * math.sin(math.radians(a)), hr * 0.9, hr * 0.26, a)
                      for a in (205, 235, 265, 295, 325)])
        return fan, rect(hx - hr * 1.0, hy - hr * 0.9, hx + hr * 1.0, hy - hr * 0.45)
    return None, None


def man(cv, x, base, s, coat, d=1, skin=None, hat='hair', hatc=None, legs=None, robe=None, robec=None, arm=0, arm2=0,
        stride=0.0, lean=0.0, sh=0.25, lit=None, slim=1.0):
    """A standing person (icons_r2_ev.person) with this module's hats. Returns (front hand, mask, (hx, hy, hr))."""
    skin = skin or SKINS[1]
    hr = s * 0.08
    hx, hy = x + d * lean * s * 0.2, base - s * 0.9
    col = hatc or HATC.get(hat, HAIRS[0])
    back, top = hat_m(hx, hy, hr, hat, d) if hat else (None, None)
    if hat in KP.CLOTH and d:
        hand, m, hh = person(cv, x, base, s, coat, skin, d, arm, arm2, stride, lean, legs, robe, robec, None, '#000000', sh, 0.5, slim, lit)
        KP.wear(cv, hat, hx, hy, hr, d, (hatc or HATC.get(hat, coat)) if hat == 'hood' else col)
        return hand, m, hh
    if back is not None:
        S(cv, back, col, bv=hr * 0.4, gl=0.25, sh=sh * 0.6, ol=0.45)
    hand, m, hh = person(cv, x, base, s, coat, skin, d, arm, arm2, stride, lean, legs, robe, robec, None, '#000000', sh, 0.5, slim, lit)
    KP.under(cv, hx, hy, hr, d, skin, hat)
    if top is not None:
        S(cv, top, col, bv=hr * 0.35, gl=0.3, sh=0, ol=0.45)
    return hand, m, hh


def busts(cv, xs, y, s, coats, hats=('hair',), hatcs=None, skins=SKINS, sh=0.25, ol=0.5, dim=0.0, jit=0.12, look=0.0):
    """A row of head-and-shoulder figures (audience, crowd): shoulders near y, s = shoulder line to the top of the
    head. hats: kinds to pick from at random (see hat_m), hatcs: optional {kind: colour}. Returns the mask."""
    rng = cv.rng
    coat_m, back_m, head_m, top_m = {}, {}, {}, {}

    def acc(dct, k, m):
        dct[k] = np.maximum(dct[k], m) if k in dct else m

    for x in xs:
        x += rng.uniform(-jit, jit) * s
        yy = y + rng.uniform(-jit, jit) * s * 0.5
        c = coats[int(rng.integers(len(coats)))]
        w = s * rng.uniform(0.40, 0.50)
        acc(coat_m, c, poly([(x - w, yy + s * 1.3), (x - w, yy + s * 0.08), (x - w * 0.82, yy - s * 0.1), (x - w * 0.4, yy - s * 0.18),
                             (x + w * 0.4, yy - s * 0.18), (x + w * 0.82, yy - s * 0.1), (x + w, yy + s * 0.08), (x + w, yy + s * 1.3)]))
        hr = s * rng.uniform(0.18, 0.21)
        hx, hy = x + look * hr * 0.3, yy - s * 0.42
        acc(head_m, skins[int(rng.integers(len(skins)))], ell(hx, hy, hr * 0.92, hr))
        k = hats[int(rng.integers(len(hats)))]
        if k:
            hc = hatcs.get(k) if hatcs else None
            if hc is None:
                hc = HAIRS[int(rng.integers(5))] if k in ('hair', 'long', 'bun', 'tonsure') else HATC.get(k, '#2a2a2a')
            b, t = hat_m(hx, hy, hr, k, 1 if rng.random() < 0.5 else -1)
            if b is not None:
                acc(back_m, hc, b)
            if t is not None:
                acc(top_m, hc, t)
    allm = Z()
    for dct, bv, shd, gl in ((back_m, 0.08, sh * 0.5, 0.2), (coat_m, 0.12, sh, 0.2), (head_m, 0.1, 0, 0.25), (top_m, 0.06, 0, 0.3)):
        for c, m in dct.items():
            S(cv, m, darken(c, dim) if dim else c, bv=s * bv, gl=gl, sh=shd, ol=ol)
            allm = np.maximum(allm, m)
    return allm


def busts(cv, xs, y, s, coats, hats=('hair',), hatcs=None, skins=SKINS, sh=0.25, ol=0.5, dim=0.0, jit=0.12, look=0.0, front=None):
    """A row of head-and-shoulder figures (kit_people.busts): from behind in the lower part of the picture, else from the front."""
    return KP.busts(cv, xs, y, s, coats, hats, hatcs, skins, sh, ol, dim, jit, look, hat_m, HAIRS, HATC, front)


def jockey(cv, hz, s, silk, cap, sleeve=None, skin='#d8a47c', breeches='#f4f2ea', boot='#1c1612'):
    """A jockey crouched over a galloping qz_horse (hz = its returned dict, s = its size)."""
    M = hz['M']
    seat, knee, foot = M(0.04, 1.27), M(0.30, 1.15), M(0.20, 0.98)
    sh_, elbow, hand = M(0.40, 1.42), M(0.50, 1.26), M(0.64, 1.24)
    hc = M(0.52, 1.53)
    dx = 1 if M(1, 0)[0] > M(0, 0)[0] else -1
    lw = s * 0.085
    ow = mw(0.010, 0.005)
    cv.shape(line([seat, knee], lw * 1.1), breeches, bevel=lw * 0.4, gloss=0.25, shadow=0.25, outline=0.55, ow=ow)
    cv.shape(line([knee, foot], lw), boot, bevel=lw * 0.4, gloss=0.4, shadow=0.15, outline=0.55, ow=ow)
    cv.shape(line([seat, sh_], s * 0.17), silk, bevel=s * 0.05, gloss=0.4, shadow=0.25, outline=0.55, ow=ow)
    cv.shape(line([sh_, elbow, hand], s * 0.065), sleeve or silk, bevel=s * 0.02, gloss=0.4, shadow=0.15, outline=0.55, ow=ow)
    cv.shape(KP.hand_at(hand[0], hand[1], s * 0.035), skin, bevel=0.003, shadow=0, outline=0.5, ow=ow)
    hr = s * 0.075
    cv.shape(ell(hc[0], hc[1], hr), skin, bevel=hr * 0.4, gloss=0.2, shadow=0, outline=0.55, ow=ow)
    cm = union(ell(hc[0] - dx * hr * 0.1, hc[1] - hr * 0.3, hr * 1.08, hr * 0.85) * band(-1, hc[1] - hr * 0.05),
               ell(hc[0] + dx * hr * 0.9, hc[1] - hr * 0.2, hr * 0.6, hr * 0.18))
    cv.shape(cm, cap, bevel=hr * 0.3, gloss=0.5, shadow=0, outline=0.55, ow=ow)


def football(cv, x, y, r, ang=0.0, white='#f6f6f2', black='#16161a', sh=0.35):
    """A black-and-white football of pentagons."""
    b = ell(x, y, r)
    S(cv, b, white, bv=r * 0.45, gl=0.5, sh=sh, ol=0.6)
    ps = [regpoly(x, y, r * 0.34, 5, math.radians(ang - 90))]
    for k in range(5):
        a = math.radians(ang + 90 + 72 * k)
        ps.append(regpoly(x + r * 0.98 * math.cos(a), y + r * 0.98 * math.sin(a), r * 0.36, 5, a))
    cv.over(black, union(*ps) * b * 0.95)
    seams = []
    for k in range(5):
        a = math.radians(ang - 90 + 72 * k)
        seams.append(((x + r * 0.34 * math.cos(a), y + r * 0.34 * math.sin(a)), (x + r * 0.7 * math.cos(a), y + r * 0.7 * math.sin(a))))
    cv.over('#5a5a5e', lines(seams, mw(0.006, 0.003)) * b * 0.8)


def humanoid(cv, x, base, s, pose='kick', d=1, col='#f2f4f6', trim='#8a96a4', visor='#18202c', eye='#4ae0ff', sh=0.3):
    """A small white humanoid football robot; s = its height. pose: 'kick' or 'run'. Returns the kicking foot."""
    J = {'kick': dict(head=(0.03, 0.88), ch=(-0.02, 0.64), pel=(-0.02, 0.47), sb=(-0.13, 0.74), sf=(0.09, 0.74),
                      eb=(-0.25, 0.66), hb=(-0.33, 0.74), ef=(0.17, 0.62), hf=(0.17, 0.52),
                      kb=(-0.09, 0.26), ab=(-0.07, 0.05), kf=(0.17, 0.33), af=(0.31, 0.22)),
         'run': dict(head=(0.06, 0.88), ch=(0.02, 0.64), pel=(-0.01, 0.47), sb=(-0.09, 0.74), sf=(0.12, 0.74),
                     eb=(-0.19, 0.60), hb=(-0.16, 0.48), ef=(0.24, 0.66), hf=(0.30, 0.76),
                     kb=(-0.17, 0.27), ab=(-0.30, 0.12), kf=(0.15, 0.28), af=(0.10, 0.04))}[pose]
    T = lambda p: (x + d * p[0] * s, base - p[1] * s)
    lw, aw = s * 0.085, s * 0.065
    ow = mw(0.010, 0.004)

    def limb(a, b, c, w, dk=0.0):
        m = line([T(a), T(b), T(c)], w)
        cv.shape(m, darken(col, dk), bevel=w * 0.4, gloss=0.4, shadow=sh * 0.6, outline=0.6, ow=ow)
        cv.shape(ell(T(b)[0], T(b)[1], w * 0.42), darken(trim, dk), bevel=w * 0.2, gloss=0.4, shadow=0, outline=0.4, ow=ow)
        return m

    limb(J['sb'], J['eb'], J['hb'], aw, 0.18)
    hipb = (J['pel'][0] - 0.05, J['pel'][1])
    hipf = (J['pel'][0] + 0.05, J['pel'][1])
    limb(hipb, J['kb'], J['ab'], lw, 0.18)
    fb = T(J['ab'])
    cv.shape(rrect(fb[0] - s * 0.05, fb[1] - s * 0.03, fb[0] + s * 0.07 * d + (s * 0.05 if d < 0 else 0), fb[1] + s * 0.02, s * 0.015),
             darken(trim, 0.2), bevel=s * 0.01, gloss=0.3, shadow=sh, outline=0.6, ow=ow)
    tor = rot(rrect(T(J['ch'])[0] - s * 0.12, T(J['ch'])[1] - s * 0.13, T(J['ch'])[0] + s * 0.12, T(J['ch'])[1] + s * 0.12, s * 0.05),
              -d * 6, T(J['ch'])[0], T(J['ch'])[1])
    cv.shape(union(tor, ell(T(J['pel'])[0], T(J['pel'])[1], s * 0.09, s * 0.05)), col, bevel=s * 0.05, gloss=0.5, shadow=sh, outline=0.6, ow=ow)
    cv.shape(ell(T(J['ch'])[0], T(J['ch'])[1] + s * 0.02, s * 0.05, s * 0.06), trim, bevel=s * 0.02, gloss=0.5, shadow=0, outline=0.4, ow=ow)
    limb(hipf, J['kf'], J['af'], lw)
    ff = T(J['af'])
    cv.shape(rrect(min(ff[0], ff[0] + d * s * 0.11) - s * 0.01, ff[1] - s * 0.025, max(ff[0], ff[0] + d * s * 0.11) + s * 0.01, ff[1] + s * 0.03, s * 0.015),
             trim, bevel=s * 0.01, gloss=0.3, shadow=sh * 0.5, outline=0.6, ow=ow)
    hx, hy = T(J['head'])
    hm = rrect(hx - s * 0.075, hy - s * 0.07, hx + s * 0.075, hy + s * 0.065, s * 0.035)
    cv.shape(hm, col, bevel=s * 0.03, gloss=0.5, shadow=sh * 0.5, outline=0.6, ow=ow)
    vm = rrect(hx - s * 0.03 + d * s * 0.01, hy - s * 0.025, hx + s * 0.075 * d * 0 + s * 0.07, hy + s * 0.025, s * 0.012) if d > 0 else \
        rrect(hx - s * 0.07, hy - s * 0.025, hx + s * 0.03 - s * 0.01, hy + s * 0.025, s * 0.012)
    cv.shape(vm * hm, visor, bevel=s * 0.01, gloss=0.8, shadow=0, outline=0.3, ow=ow)
    cv.add(eye, ell(hx + d * s * 0.04, hy, s * 0.016, soft=1.0) * 0.9)
    limb(J['sf'], J['ef'], J['hf'], aw)
    return (ff[0] + d * s * 0.1, ff[1])


def card_mask(cx, cy, w, h, r=0.03):
    return rrect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, r)


def flame_s(cv, x, y, s, glow=0.7):
    """A small candle / lamp flame with its glow; (x, y) = the wick."""
    cv.glow(ell(x, y - s * 0.4, s * 0.6), '#ffb04a', s * 1.2, glow)
    cv.shape(poly(cr([(x, y + s * 0.05), (x - s * 0.22, y - s * 0.25), (x, y - s * 1.0), (x + s * 0.22, y - s * 0.25)], 6, True)),
             '#ffd25a', bevel=s * 0.1, gloss=0.4, shadow=0, outline=0.2, ow=mw(0.006, 0.003))
    cv.add('#fff8e0', ell(x, y - s * 0.2, s * 0.08, s * 0.2, soft=1.0) * 0.9)


def candle(cv, x, base, s, col='#f2ead6'):
    S(cv, rect(x - s * 0.06, base - s * 0.5, x + s * 0.06, base), col, bv=s * 0.03, gl=0.3, sh=0.2, ol=0.45)
    flame_s(cv, x, base - s * 0.52, s * 0.22)


def chandelier(cv, x, y, s, metal='#e8c060', lights='#fff0b0'):
    """A many-armed chandelier hanging from a chain; (x, y) = its body."""
    S(cv, line([(x, y - s * 1.2), (x, y - s * 0.2)], max(0.003, s * 0.03)), darken(metal, 0.3), bv=0.002, sh=0.1, ol=0.3)
    arms = [arcpts(x, y + s * 0.05, s * k, s * k * 0.28, 0, 180, 14) for k in (0.55, 0.85)]
    S(cv, lines(arms, max(0.003, s * 0.04)), metal, bv=0.003, gl=0.6, sh=0.15, ol=0.4)
    S(cv, ell(x, y + s * 0.05, s * 0.16, s * 0.28), metal, bv=s * 0.05, gl=0.7, sh=0.15, ol=0.45)
    pts = [(x + s * k * math.cos(math.radians(a)), y + s * 0.05 + s * k * 0.28 * math.sin(math.radians(a)))
           for k, n in ((0.55, 5), (0.85, 7)) for a in np.linspace(10, 170, n)]
    m = ells([(px, py - s * 0.08, s * 0.05, s * 0.07) for (px, py) in pts], soft=1.0)
    cv.glow(m, lights, s * 0.5, 0.8)
    cv.glow(ell(x, y, s * 0.6, s * 0.4), lights, s * 0.6, 0.35)
    cv.add('#ffffff', m)


def bulbs(cv, segs, col='#fff0b0', r=0.0035, gap=0.012, glow=0.6):
    """Strings of electric bulbs along polylines."""
    es = []
    for seg in segs:
        for (p, q) in zip(seg[:-1], seg[1:]):
            L = math.hypot(q[0] - p[0], q[1] - p[1])
            n = max(1, int(L / gap))
            for i in range(n):
                t = i / float(n)
                es.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, r, r))
    m = ells(es, soft=1.0)
    cv.glow(m, col, r * 4, glow)
    cv.add('#ffffff', m * 0.9)
    return m


def window_view(cv, m, fn, frame='#3a2a1c', bars=None, fw=0.012):
    """Paint fn(cv) inside window mask m, then a frame (and optional glazing bars: list of segments)."""
    inside(cv, m, fn)
    edge = np.clip(np.clip(blur(m, fw * 0.5) * 3.0, 0, 1) - np.clip(ndi.grey_erosion(m, size=(int(fw * U) + 1,) * 2), 0, 1), 0, 1)
    D(cv, edge, frame, bv=fw * 0.4, gl=0.3, ol=0.4)
    if bars:
        D(cv, lines(bars, fw * 0.5) * m, frame, bv=fw * 0.2, gl=0.3, ol=0.3)


def room(cv, back, vp, wall, floor, ceil=None, left=None, right=None, T=8.0):
    """One-point room: back wall rectangle back=(x0, y0, x1, y1), vanishing point vp; floor, ceiling and side walls run
    out to the picture edges. Colours or gradients. Returns dict of masks."""
    x0, y0, x1, y1 = back
    vx, vy = vp
    R_ = lambda p: (vx + (p[0] - vx) * T, vy + (p[1] - vy) * T)
    fl = poly([(x0, y1), (x1, y1), R_((x1, y1)), R_((x0, y1))])
    ce = poly([(x0, y0), (x1, y0), R_((x1, y0)), R_((x0, y0))])
    lw = poly([(x0, y0), (x0, y1), R_((x0, y1)), R_((x0, y0))])
    rw = poly([(x1, y0), (x1, y1), R_((x1, y1)), R_((x1, y0))])
    bw = rect(x0, y0, x1, y1)
    cv.over(left if left is not None else darken(wall, 0.15), lw)
    cv.over(right if right is not None else darken(wall, 0.25), rw)
    cv.over(ceil if ceil is not None else darken(wall, 0.35), ce)
    cv.over(floor, fl)
    cv.over(wall, bw)
    return dict(floor=fl, ceil=ce, left=lw, right=rw, back=bw, R=R_)


def planks(cv, m, vp, y0, n=14, col='#000000', a=0.25, w=None, rows=0, yb=1.05):
    """Floor boards running to the vanishing point inside mask m."""
    vx, vy = vp
    segs = []
    for i in range(-n, n + 1):
        xb = vx + i * (XMAX - XMIN) / n * 1.4
        segs.append(((vx + (xb - vx) * (y0 - vy) / (yb - vy), y0), (xb, yb)))
    cv.over(col, lines(segs, w or mw(0.008, 0.0025)) * m * a)


def cloud_band(cv, y, h, col='#ffffff', a=0.7, scale=6):
    n = noise(cv.rng, scale, 4)
    cv.over(col, np.clip((n - 0.45) * 3.0, 0, 1) * np.clip(1 - np.abs(YN - y) / h, 0, 1) * a)


# ============================================================== CA - the Arena: technologies
@scene
def hz_tech_ball_games():
    cv = Canvas(8101)
    K.parchment(cv, '#dcc28a')
    P = proj(0.13, 0.88, 0.30, 0.34)
    lime, lime_t, lime_s = '#dcc596', '#f2e4bc', '#a88f5c'
    fm, tm, sm = box(cv, P, 0.0, 0.66, 0.0, 0.34, 0.0, 0.21, lime, top=lime_t, side=lime_s, bevel=0.014)
    texture(cv, union(fm, tm, sm), 0.16, 22)
    cv.over('#6a5230', lines([(P(0.03, 0, 0.035), P(0.63, 0, 0.035)), (P(0.03, 0, 0.175), P(0.63, 0, 0.175))], 0.009) * fm * 0.7)
    rx, ry = P(0.33, 0, 0.105)
    cv.shape(ring(rx, ry, 0.072, 0.05, 0.03) * fm, '#3c9a7a', bevel=0.012, depth=-0.9, gloss=0.5, shadow=0, outline=0.55)
    for k in (-1, 1):
        cv.over('#6a5230', line([(rx + k * 0.12, ry - 0.045), (rx + k * 0.12, ry + 0.045)], 0.009) * fm * 0.6)
    bx, by, br = 0.46, 0.47, 0.19
    cv.mul(blur(ell(bx + 0.04, by + br * 0.92, br * 0.95, br * 0.2), 0.02), 0.55)
    cv.shape(ell(bx, by, br), rgrad(bx - 0.07, by - 0.08, br * 1.6, '#76523a', '#1c120c'), bevel=br * 0.5, depth=1.3, gloss=0.6,
             shadow=0.2, outline=0.6, ow=0.012)
    cv.add('#fff4e0', ellp(bx - 0.075, by - 0.085, 0.05, 0.028, -35, soft=2.0) * 0.75)
    cv.add('#f0d8a8', ell(bx + 0.11, by + 0.1, 0.05, 0.03, soft=3.0) * 0.18)
    return fin(cv, 'azure')


@scene
def hz_tech_playing_cards():
    cv = Canvas(8102)
    K.parchment(cv, '#e6d2a2')
    px, py = 0.5, 0.86
    ivory, red, gold, lapis = '#f6ecd4', '#b8242a', '#e8b83a', '#2a4aa0'
    cw, y0, y1 = 0.27, 0.16, 0.62
    cy = (y0 + y1) / 2
    for i, ang in enumerate((25, 8.5, -8.5, -25)):
        R_ = lambda m: rot(m, ang, px, py)
        card = card_mask(0.5, cy, cw, y1 - y0, 0.028)
        S(cv, R_(card), gold if i == 3 else ivory, bv=0.012, gl=0.3, sh=0.45, ol=0.65)
        inner = card_mask(0.5, cy, cw - 0.045, y1 - y0 - 0.045, 0.016)
        if i < 3:
            cv.over(red, R_(sub(inner, card_mask(0.5, cy, cw - 0.065, y1 - y0 - 0.065, 0.012))) * 0.8)
        if i == 0:      # sword
            blade_m = poly([(0.488, 0.47), (0.488, 0.26), (0.5, 0.215), (0.512, 0.26), (0.512, 0.47)])
            S(cv, R_(blade_m), '#d4dae2', bv=0.006, gl=0.7, sh=0.15, ol=0.55)
            S(cv, R_(union(rect(0.44, 0.465, 0.56, 0.488), rect(0.49, 0.488, 0.51, 0.54), ell(0.5, 0.548, 0.018))), red, bv=0.006, gl=0.5, sh=0.15, ol=0.55)
        elif i == 1:    # cup
            cup = union(ell(0.5, 0.31, 0.075, 0.07) * band(0.3, 1), rect(0.425, 0.285, 0.575, 0.31), rect(0.488, 0.37, 0.512, 0.47),
                        ell(0.5, 0.48, 0.06, 0.02), ell(0.5, 0.40, 0.022, 0.014))
            S(cv, R_(cup), gold, bv=0.012, gl=0.7, sh=0.15, ol=0.55)
        elif i == 2:    # coin
            S(cv, R_(ell(0.5, 0.38, 0.085)), gold, bv=0.016, gl=0.7, sh=0.2, ol=0.55)
            D(cv, R_(ring(0.5, 0.38, 0.06, 0.06, 0.01)), darken(gold, 0.3))
            D(cv, R_(star(0.5, 0.382, 0.045, 6, 0.45)), '#ffe9a0', gl=0.7)
        else:           # gilded court card: a crowned king on a punched gold ground
            dots = ells([(x, y, 0.006, 0.006) for x in np.arange(0.40, 0.61, 0.025) for y in np.arange(0.19, 0.60, 0.025)])
            cv.mul(R_(dots * inner), 0.25)
            cv.over(lapis, R_(sub(inner, card_mask(0.5, cy, cw - 0.06, y1 - y0 - 0.06, 0.012))) * 0.9)
            robe = poly([(0.47, 0.33), (0.53, 0.33), (0.575, 0.56), (0.425, 0.56)])
            S(cv, R_(robe), red, bv=0.01, gl=0.3, sh=0.15, ol=0.55)
            S(cv, R_(poly([(0.47, 0.34), (0.50, 0.34), (0.47, 0.56), (0.425, 0.56)])), lapis, bv=0.006, gl=0.3, sh=0, ol=0.4)
            S(cv, R_(ell(0.5, 0.30, 0.03, 0.034)), '#eec8a4', bv=0.01, gl=0.3, sh=0, ol=0.5)
            S(cv, R_(poly([(0.465, 0.275), (0.465, 0.235), (0.48, 0.255), (0.5, 0.225), (0.52, 0.255), (0.535, 0.235), (0.535, 0.275)])),
              '#ffd84a', bv=0.006, gl=0.8, sh=0, ol=0.5)
            S(cv, R_(line([(0.55, 0.50), (0.575, 0.30)], 0.012)), '#ffd84a', bv=0.004, gl=0.7, sh=0.1, ol=0.5)
    return fin(cv, 'azure')


@scene
def hz_tech_horse_racing():
    cv = Canvas(8103)
    K.parchment(cv, '#ead8a8')
    turf = rrect(0.07, 0.79, 0.93, 0.90, 0.04)
    S(cv, turf, vgrad('#40c060', '#157a38', 0.79, 0.90), bv=0.014, gl=0.25, sh=0.3)
    cv.add('#a8f0b0', lines([((x, 0.815), (x + 0.05, 0.815)) for x in np.arange(0.12, 0.86, 0.11)], 0.006) * turf * 0.5)
    cv.over('#8a6a3a', lines([((0.09, 0.74 + 0.03 * k), (0.20, 0.74 + 0.03 * k)) for k in range(3)], 0.008) * 0.35)
    hz = qz_horse(cv, 0.50, 0.835, 0.37, d=1, col='#a8501c', mane='#3e1a08', pose='gallop', tail='stream', flow=1.0, lift=0.03,
                  gloss=0.45, ol=0.65)
    jockey(cv, hz, 0.37, silk='#e4262a', cap='#f6d23a', sleeve='#f6d23a')
    return fin(cv, 'azure')


@scene
def hz_tech_sports_federations():
    cv = Canvas(8104)
    K.interior(cv, '#0c1838', '#2a4890', 0.62, 0.36)
    bx, by, br = 0.60, 0.40, 0.28
    ball = ell(bx, by, br)
    S(cv, ball, rgrad(bx - 0.10, by - 0.12, br * 1.7, '#f2c88c', '#80501e'), bv=br * 0.45, gl=0.35, sh=0.45, ol=0.65)
    seam = union(arc(bx - br * 1.25, by, br * 0.98, br * 1.25, -42, 42, 0.013), arc(bx + br * 1.25, by, br * 0.98, br * 1.25, 138, 222, 0.013),
                 arc(bx, by - br * 1.35, br * 1.25, br * 1.0, 48, 132, 0.013), arc(bx, by + br * 1.35, br * 1.25, br * 1.0, 228, 312, 0.013))
    cv.over('#4a2a0e', seam * ball * 0.8)
    slit = rrect(bx - 0.018, by - br * 0.82, bx + 0.018, by - br * 0.36, 0.012)
    D(cv, slit, '#3a2008', bv=0.004, gl=0.1)
    cv.over('#f6ead2', lines([((bx - 0.03, y), (bx + 0.03, y + 0.012)) for y in np.arange(by - br * 0.80, by - br * 0.38, 0.026)], 0.008) * 0.95)
    mx, my, mr = 0.31, 0.67, 0.15
    rib = polys([[(0.10, -0.02), (0.22, -0.02), (mx + 0.035, my - mr + 0.01), (mx - 0.04, my - mr + 0.02)]])
    rib2 = polys([[(0.44, -0.02), (0.56, -0.02), (mx + 0.04, my - mr + 0.02), (mx - 0.035, my - mr + 0.01)]])
    S(cv, rib2, '#1f50c8', bv=0.01, gl=0.3, sh=0.3, ol=0.6)
    S(cv, rib, '#2a62e0', bv=0.01, gl=0.3, sh=0.35, ol=0.6)
    cv.over('#f2c84a', polys([[(0.145, -0.02), (0.175, -0.02), (mx + 0.002, my - mr + 0.01), (mx - 0.018, my - mr + 0.015)]]) * 0.95)
    S(cv, ell(mx, my - mr - 0.005, 0.03, 0.022), '#d8a83a', bv=0.006, gl=0.6, sh=0.2, ol=0.55)
    medal = ell(mx, my, mr)
    S(cv, medal, agrad('#ffe48a', '#a8721a', 55), bv=0.03, gl=0.75, sh=0.5, ol=0.65)
    D(cv, ring(mx, my, mr * 0.76, mr * 0.76, 0.012), '#a0701a')
    D(cv, star(mx, my + 0.006, mr * 0.5, 5, 0.45), '#fff0a8', bv=0.012, gl=0.8)
    return fin(cv, 'azure')


@scene
def hz_tech_electronic_games():
    cv = Canvas(8105)
    cv.fill(vgrad('#2a2e32', '#0a0c0e'))
    cx, cy, r = 0.5, 0.45, 0.32
    S(cv, ell(cx, cy, r + 0.07), agrad('#dde1e5', '#454b52', 55), bv=0.04, gl=0.6, sh=0.5, ol=0.65)
    D(cv, ring(cx, cy, r + 0.012, r + 0.012, 0.014), '#24282c')
    scr = ell(cx, cy, r)
    cv.over(rgrad(cx, cy - 0.04, r * 1.15, '#0f4020', '#020a04'), scr)
    grid = lines([((cx - r, y), (cx + r, y)) for y in np.arange(cy - r, cy + r, 0.064)] +
                 [((x, cy - r), (x, cy + r)) for x in np.arange(cx - r, cx + r, 0.064)], 0.004)
    cv.add('#2aff6a', grid * scr * 0.10)
    G = '#4aff7a'
    gnd = cy + 0.15
    m = union(line([(cx - 0.25, gnd), (cx + 0.25, gnd)], 0.016), line([(cx, gnd), (cx, gnd - 0.10)], 0.016))
    cv.glow(m * scr, G, 0.02, 0.7)
    cv.add('#c8ffd8', m * scr)
    pts = bez((cx - 0.21, gnd - 0.03), (cx - 0.02, cy - 0.33), (cx + 0.16, gnd - 0.11), 16)
    for i, (x, y) in enumerate(pts[:-1]):
        cv.add(G, ell(x, y, 0.011, soft=1.0) * (0.12 + 0.6 * i / len(pts)) * scr)
    glowdot(cv, pts[-1][0], pts[-1][1], 0.024, G, g=3.0)
    cv.add('#ffffff', ellp(cx - 0.13, cy - 0.17, 0.12, 0.045, -32, soft=3.0) * scr * 0.2)
    for kx in (cx - 0.27, cx + 0.27):
        S(cv, ell(kx, 0.86, 0.04), '#30343a', bv=0.014, gl=0.6, sh=0.45, ol=0.65)
        D(cv, rect(kx - 0.006, 0.83, kx + 0.006, 0.86), '#c8ccd0')
    return fin(cv, 'azure')


@scene
def hz_tech_game_playing_machines():
    cv = Canvas(8106)
    cv.fill(vgrad('#04071a', '#0e1a3a'))
    cv.add('#2a5ab0', blur(ell(0.5, 0.48, 0.32, 0.36), 0.08) * 0.6)
    hy_ = 0.34
    bp = lambda u, z: (0.5 + u * 0.15 / z, hy_ + 0.68 / z)
    zs = [1.0 + k * 0.36 for k in range(7)]
    sq = {0: [], 1: []}
    for k in range(6):
        for j in range(-5, 5):
            sq[(j + k) % 2].append([bp(j, zs[k]), bp(j + 1, zs[k]), bp(j + 1, zs[k + 1]), bp(j, zs[k + 1])])
    cv.over('#d8ccb0', polys(sq[0]))
    cv.over('#121828', polys(sq[1]))
    cv.mul(band(0.55, 0.62) * np.clip((0.62 - YN) / 0.07, 0, 1), 0.5)
    tr = [[(0.15, 1.55), (0.15, 1.18), (-1.6, 1.18), (-1.6, 1.0)], [(-0.15, 1.6), (-0.15, 1.95), (-2.6, 1.95), (-2.6, 2.6)],
          [(0.3, 1.5), (2.4, 1.5), (2.4, 1.0)], [(0.25, 1.7), (1.4, 1.7), (1.4, 2.5), (3.0, 2.5)], [(0.0, 1.65), (0.0, 3.0)],
          [(-0.3, 1.45), (-3.4, 1.45), (-3.4, 1.9)]]
    tm = lines([[bp(u, z) for (u, z) in t] for t in tr], 0.013)
    pads = ells([(bp(t[-1][0], t[-1][1])[0], bp(t[-1][0], t[-1][1])[1], 0.016, 0.011) for t in tr])
    cv.glow(union(tm, pads), '#2ab0ff', 0.025, 0.9)
    cv.add('#bfeaff', union(tm, pads))
    cv.glow(ell(0.5, 0.80, 0.16, 0.04), '#3ab8ff', 0.05, 0.8)
    kx = 0.5
    king = union(ell(kx, 0.795, 0.15, 0.035), rect(kx - 0.15, 0.755, kx + 0.15, 0.795), ell(kx, 0.755, 0.14, 0.028),
                 poly([(kx - 0.12, 0.76), (kx - 0.075, 0.66), (kx - 0.052, 0.52), (kx + 0.052, 0.52), (kx + 0.075, 0.66), (kx + 0.12, 0.76)]),
                 ell(kx, 0.505, 0.095, 0.022), poly([(kx - 0.058, 0.50), (kx - 0.10, 0.34), (kx + 0.10, 0.34), (kx + 0.058, 0.50)]),
                 ell(kx, 0.34, 0.10, 0.028), ell(kx, 0.31, 0.06, 0.038),
                 rect(kx - 0.021, 0.13, kx + 0.021, 0.30), rect(kx - 0.062, 0.168, kx + 0.062, 0.206))
    S(cv, king, vgrad('#4a4a58', '#08080c', 0.13, 0.8), bv=0.04, gl=0.9, sh=0.4, ol=0.6)
    D(cv, ell(kx, 0.505, 0.095, 0.022), '#efe4c8', bv=0.008, gl=0.5)
    D(cv, ell(kx, 0.34, 0.10, 0.028) * band(0.33, 0.35), '#efe4c8', bv=0.006, gl=0.5)
    rim(cv, king, '#f4ead0', -1, -0.3, 0.75, 0.008)
    return fin(cv, 'azure')


@scene
def hz_tech_robot_leagues():
    cv = Canvas(8107)
    K.interior(cv, '#0a2c16', '#3e9e58', 0.52, 0.42)
    cv.add('#ffffff', (arc(0.5, 1.10, 0.55, 0.20, 180, 360, 0.012) + line([(0.07, 0.905), (0.93, 0.905)], 0.012)) * 0.35)
    cv.add('#e8f8e8', blur(ell(0.5, 0.18, 0.5, 0.08), 0.06) * 0.25)
    foot = humanoid(cv, 0.38, 0.89, 0.64, 'kick', 1)
    bx, by = 0.76, 0.56
    cv.over('#ffffff', lines([((foot[0] - 0.01, foot[1] - 0.04), (bx - 0.09, by + 0.03)), ((foot[0] + 0.01, foot[1] + 0.0), (bx - 0.08, by + 0.07)),
                              ((foot[0] - 0.02, foot[1] - 0.09), (bx - 0.10, by - 0.02))], 0.008) * 0.55)
    football(cv, bx, by, 0.085, ang=20)
    return fin(cv, 'azure')


# ============================================================== CA - buildings and wonders
@scene
def hz_cuju_field():
    cv = Canvas(8111)
    K.sky(cv, 'day', ground='#bca86a', horizon=0.82, clouds=0.25)
    K.hills(cv, 0.80, '#7a9a6a', 0.025)
    cv.over('#a8925a', band(0.82, 1.1) * 0.0)
    bam, bamd = '#dcc65a', '#8a7428'
    lx, rx, top, gb = 0.24, 0.76, 0.40, 0.89
    netm = rect(lx, top + 0.03, rx, 0.68)
    hole = ell(0.5, 0.52, 0.075)
    grid = lines([((x, top + 0.03), (x, 0.68)) for x in np.arange(lx + 0.02, rx, 0.036)] +
                 [((lx, y), (rx, y)) for y in np.arange(top + 0.05, 0.68, 0.036)], mw(0.007, 0.003))
    cv.mul(sub(netm, hole) * 0.0 + sub(netm, hole) * 0.12, 1.0)
    cv.over('#2a1c10', sub(grid * netm, hole) * 0.8)
    S(cv, ring(0.5, 0.52, 0.078, 0.078, 0.02), '#c8302a', bv=0.006, gl=0.4, sh=0.2, ol=0.5)
    for y in (top + 0.03, 0.68):
        S(cv, rect(lx, y - 0.012, rx, y + 0.012), bam, bv=0.006, gl=0.4, sh=0.25, ol=0.55)
    for x in (lx, rx):
        post = rect(x - 0.024, top - 0.04, x + 0.024, gb)
        S(cv, post, hgrad(lighten(bam, 0.2), bamd, x - 0.024, x + 0.024), bv=0.012, gl=0.45, sh=0.35, ol=0.6)
        cv.over(bamd, lines([((x - 0.024, y), (x + 0.024, y)) for y in np.arange(top + 0.02, gb, 0.085)], 0.010) * post * 0.9)
        S(cv, ell(x, top - 0.045, 0.026, 0.014), lighten(bam, 0.1), bv=0.006, gl=0.4, sh=0.1, ol=0.5)
        sd = -1 if x < 0.5 else 1
        rib = sline([(x, top - 0.01), (x + sd * 0.05, top + 0.02), (x + sd * 0.09, top - 0.02), (x + sd * 0.13, top + 0.03)], mw(0.022, 0.012))
        S(cv, rib, '#d8282a', bv=0.006, gl=0.5, sh=0.25, ol=0.5)
        rib2 = sline([(x, top + 0.0), (x + sd * 0.04, top + 0.06), (x + sd * 0.08, top + 0.05), (x + sd * 0.11, top + 0.10)], mw(0.016, 0.009))
        S(cv, rib2, '#f04a3a', bv=0.005, gl=0.5, sh=0.2, ol=0.5)
    bx, by, br = 0.53, 0.21, 0.095
    ball = ell(bx, by, br)
    S(cv, ball, rgrad(bx - 0.03, by - 0.04, br * 1.6, '#f0c888', '#9a6428'), bv=br * 0.45, gl=0.4, sh=0.35, ol=0.6)
    seams = [arcpts(bx + br * math.cos(math.radians(a)) * 0.0, by, br * 0.55, br, a - 60, a + 60, 10) for a in (0,)]
    cv.over('#5a3410', (lines([[(bx - br * 0.95, by), (bx + br * 0.95, by)]], mw(0.008, 0.004)) +
                        arc(bx, by, br * 0.45, br * 0.98, 0, 360, mw(0.008, 0.004)) + arc(bx, by, br * 0.98, br * 0.42, 0, 360, mw(0.008, 0.004))) * ball * 0.75)
    cv.over('#ffffff', lines([((bx - 0.05, by + 0.13), (bx - 0.03, by + 0.17)), ((bx + 0.04, by + 0.13), (bx + 0.03, by + 0.17))], mw(0.007, 0.003)) * 0.5)
    return fin(cv, 'bronze')


def _ball_ring(cv, cx, cy, rx, ry, stone, k=1.0):
    """A carved stone ring set into a wall (seen at an angle)."""
    m = sub(ell(cx, cy, rx, ry), ell(cx, cy, rx * 0.45, ry * 0.45))
    S(cv, m, stone, bv=min(rx, ry) * 0.35, gl=0.35, sh=0.45, ol=0.6)
    cv.over('#14100a', ell(cx, cy, rx * 0.45, ry * 0.45) * 0.85)
    cv.over(darken(stone, 0.45), (ring(cx, cy, rx * 0.72, ry * 0.72, mw(0.008, 0.003) * k) +
                                  lines([((cx + rx * 0.5 * math.cos(a), cy + ry * 0.5 * math.sin(a)), (cx + rx * 0.95 * math.cos(a), cy + ry * 0.95 * math.sin(a)))
                                         for a in np.linspace(0, 2 * math.pi, 13)[:-1]], mw(0.006, 0.002) * k)) * m * 0.6)


@wonder
def hz_great_ball_court():
    cv = Canvas(8112)
    lime, lime_l, lime_d = '#e8d8ae', '#f8eed6', '#b29c6c'
    jungle = '#2f6a34'
    if ICON:
        K.sky(cv, 'day', horizon=0.42, clouds=0.3)
        P = cam((0.32, 0.30, 0.0), 0, 0, 0.75, (0.66, 0.40))
        Z0, Z1 = 0.3, 14.0
        for cx, cy, r in ((0.50, 0.22, 0.10), (0.80, 0.24, 0.12), (0.95, 0.30, 0.10), (0.66, 0.30, 0.07)):
            canopy(cv, cx, cy, r, jungle, 6, 0.12)
        cv.over('#24502a', band(0.34, 0.42))
        S(cv, face(P, [(-0.5, 0, Z0), (0.5, 0, Z0), (0.5, 0, Z1), (-0.5, 0, Z1)]), vgrad('#4e9a46', '#2e7a30', 0.40, 1.0), bv=0, sh=0, ol=0.3)
        for sx, col in ((-1, lime), (1, darken(lime, 0.22))):
            S(cv, face(P, [(sx * 0.5, 0, Z0), (sx * 0.62, 0.1, Z0), (sx * 0.62, 0.1, Z1), (sx * 0.5, 0, Z1)]), lighten(col, 0.12), bv=0.004, sh=0.2, ol=0.5)
            wf = face(P, [(sx * 0.62, 0.1, Z0), (sx * 0.62, 0.62, Z0), (sx * 0.62, 0.62, Z1), (sx * 0.62, 0.1, Z1)])
            S(cv, wf, col, bv=0.006, gl=0.15, sh=0.3, ol=0.55)
            texture(cv, wf, 0.14, 18)
            cv.over(darken(col, 0.35), lines([(P(sx * 0.62, y, Z0), P(sx * 0.62, y, Z1)) for y in (0.17, 0.56)], 0.009) * wf * 0.5)
            cv.over(darken(col, 0.3), lines([(P(sx * 0.62, 0.1, z), P(sx * 0.62, 0.62, z)) for z in (0.7, 1.0, 1.4, 2.6, 3.4, 4.6)], 0.006) * wf * 0.3)
        _ball_ring(cv, 0.315, 0.375, 0.05, 0.085, lime_l)
        S(cv, rect(0.62, 0.345, 0.70, 0.40), lime_d, bv=0.004, sh=0.2, ol=0.5)
        S(cv, poly([(0.615, 0.35), (0.66, 0.32), (0.705, 0.35)]), '#a84a34', bv=0.004, sh=0.1, ol=0.5)
        S(cv, ell(0.58, 0.80, 0.045), '#2a1a12', bv=0.02, gl=0.6, sh=0.4, ol=0.6)
        return fin(cv, 'gold', 'gold')
    # ---- splash: the court at noon, looking north along the alley
    K.sky(cv, 'day', horizon=0.40, clouds=0.35)
    P = cam((0.0, 0.80, -1.8), 0, 4, 0.92, (0.5, 0.40))
    Z0, Z1 = -1.0, 11.0
    ridge(cv, 0.36, '#5f8a5a', 0.03, 9)
    for x in np.linspace(XMIN, XMAX, 22):
        canopy(cv, x + cv.rng.uniform(-0.03, 0.03), 0.335 + cv.rng.uniform(-0.01, 0.01), 0.05, '#2f6a34', 5, 0.12)
    # the north temple at the far end
    nx, ny = P(0, 0.48, Z1 + 0.6)
    S(cv, rect(nx - 0.05, ny - 0.035, nx + 0.05, ny + 0.01), lime_d, bv=0.004, sh=0.2, ol=0.5)
    S(cv, rect(nx - 0.03, ny - 0.07, nx + 0.03, ny - 0.035), lime, bv=0.004, sh=0.2, ol=0.5)
    cv.over('#24502a', poly([P(-6, 0, Z1 + 3), P(6, 0, Z1 + 3), P(6, 0, Z1), P(-6, 0, Z1)]))
    for sx in (-1, 1):   # platforms beyond the walls, with jungle
        cv.over(vgrad('#4a7a3a', '#2a5a28', 0.4, 1.0), face(P, [(sx * 0.62, 0.48, Z0), (sx * 4.0, 0.48, Z0), (sx * 4.0, 0.48, Z1), (sx * 0.62, 0.48, Z1)]))
    S(cv, face(P, [(-0.5, 0, Z0), (0.5, 0, Z0), (0.5, 0, Z1), (-0.5, 0, Z1)]), vgrad('#5aa04a', '#3a8a36', 0.40, 1.0), bv=0, sh=0, ol=0.3)
    cv.over('#e8e0b0', lines([(P(0, 0.001, Z0), P(0, 0.001, Z1))], 0.003) * 0.3)
    for sx, col in ((-1, lime), (1, darken(lime, 0.18))):
        tp = face(P, [(sx * 0.62, 0.48, Z0), (sx * 1.25, 0.48, Z0), (sx * 1.25, 0.48, Z1), (sx * 0.62, 0.48, Z1)])
        S(cv, tp, lighten(col, 0.18), bv=0.003, sh=0.2, ol=0.4)
        S(cv, face(P, [(sx * 0.5, 0, Z0), (sx * 0.62, 0.1, Z0), (sx * 0.62, 0.1, Z1), (sx * 0.5, 0, Z1)]), lighten(col, 0.1), bv=0.003, sh=0.2, ol=0.5)
        wf = face(P, [(sx * 0.62, 0.1, Z0), (sx * 0.62, 0.48, Z0), (sx * 0.62, 0.48, Z1), (sx * 0.62, 0.1, Z1)])
        S(cv, wf, col, bv=0.004, gl=0.15, sh=0.3, ol=0.55)
        texture(cv, wf, 0.12, 30)
        cv.over(darken(col, 0.4), lines([(P(sx * 0.62, y, Z0), P(sx * 0.62, y, Z1)) for y in (0.16, 0.44)] +
                                        [(P(sx * 0.62, 0.1, z), P(sx * 0.62, 0.48, z)) for z in np.arange(Z0, Z1, 0.5)], 0.0025) * wf * 0.4)
        cv.over(darken(col, 0.35), lines([(P(sx * 0.56, 0.05, z), P(sx * 0.6, 0.085, z + 0.25)) for z in np.arange(Z0, Z1, 0.18)], 0.002) * 0.35)
        rc = P(sx * 0.62, 0.36, 4.2)
        k = depth_of(P, sx * 0.62, 0.36, 4.2)
        _ball_ring(cv, rc[0] - sx * 0.004, rc[1], 0.13 * k * 0.42, 0.13 * k, lime_l, 0.5)
    # the Temple of the Jaguars on the east platform
    tz0, tz1 = -0.2, 1.0
    for (y0, y1, x0, x1) in ((0.48, 0.58, 0.70, 1.25), (0.58, 0.68, 0.76, 1.22), (0.68, 0.76, 0.82, 1.2)):
        S(cv, face(P, [(x0, y1, tz0), (x1, y1, tz0), (x1, y1, tz1), (x0, y1, tz1)]), lighten(lime, 0.15), bv=0.003, sh=0.2, ol=0.45)
        S(cv, face(P, [(x0, y0, tz0), (x0, y1, tz0), (x0, y1, tz1), (x0, y0, tz1)]), lime_d, bv=0.003, sh=0.2, ol=0.45)
    tx0 = 0.86
    S(cv, face(P, [(tx0, 0.76, tz0 + 0.1), (tx0, 1.0, tz0 + 0.1), (tx0, 1.0, tz1 - 0.1), (tx0, 0.76, tz1 - 0.1)]), lime, bv=0.004, sh=0.3, ol=0.55)
    S(cv, face(P, [(tx0 - 0.03, 1.0, tz0 + 0.05), (tx0 - 0.03, 1.12, tz0 + 0.05), (tx0 - 0.03, 1.12, tz1 - 0.05), (tx0 - 0.03, 1.0, tz1 - 0.05)]),
      '#c86a4a', bv=0.004, sh=0.2, ol=0.55)
    cv.over('#1a120c', face(P, [(tx0, 0.76, 0.12), (tx0, 0.93, 0.12), (tx0, 0.93, 0.68), (tx0, 0.76, 0.68)]) * 0.9)
    for z in (0.3, 0.5):
        S(cv, face(P, [(tx0 - 0.01, 0.76, z - 0.04), (tx0 - 0.01, 0.95, z - 0.04), (tx0 - 0.01, 0.95, z + 0.04), (tx0 - 0.01, 0.76, z + 0.04)]),
          '#d8b070', bv=0.003, sh=0.2, ol=0.5)
        hx, hy = P(tx0 - 0.04, 0.78, z)
        S(cv, ell(hx, hy, 0.012, 0.008), '#3a8a6a', bv=0.003, sh=0.1, ol=0.5)
    # nobles on the platforms, players in the alley
    rng = cv.rng
    for (X_, Z_) in ((-0.95, 1.5), (-0.85, 2.6), (-1.05, 3.4), (-0.9, 5.0), (0.95, 2.4), (1.0, 3.6), (0.85, 5.4), (-0.8, 0.6)):
        bx, by = P(X_, 0.48, Z_)
        k = depth_of(P, X_, 0.48, Z_)
        man(cv, bx, by, 0.30 * k, ['#e8e0cc', '#c8462a', '#2a8a7a', '#e8b84a'][int(rng.integers(4))], d=1 if X_ < 0 else -1,
            skin='#a86a44', hat='feather', hatc=['#2a9a6a', '#c8382a', '#e8c040'][int(rng.integers(3))], robe=0.0, sh=0.2)
    players = ((-0.18, 2.6, 1, 70), (0.22, 3.0, -1, 20), (0.05, 1.6, 1, 120), (-0.28, 4.4, 1, 30), (0.3, 5.2, -1, 60), (0.30, 0.55, -1, 110), (-0.25, 0.85, 1, 50))
    for (X_, Z_, d, a) in sorted(players, key=lambda p: -p[1]):
        bx, by = P(X_, 0.0, Z_)
        k = depth_of(P, X_, 0.0, Z_)
        s = 0.33 * k
        hand, m, (hx, hy, hr) = man(cv, bx, by, s, '#a86a44', d=d, skin='#a86a44', hat='feather', hatc='#2a9a6a', legs='#a86a44',
                                    arm=a, arm2=-30, stride=0.25, lean=0.15, sh=0.3)
        S(cv, rrect(bx - s * 0.17, by - s * 0.52, bx + s * 0.17, by - s * 0.40, s * 0.03), '#f2ead6', bv=s * 0.03, gl=0.3, sh=0.1, ol=0.5)
        S(cv, rect(bx - s * 0.12, by - s * 0.40, bx + s * 0.12, by - s * 0.30), '#c8382a', bv=s * 0.02, gl=0.2, sh=0, ol=0.4)
    bx, by = P(0.05, 0.30, 0.75)
    S(cv, ell(bx, by, 0.022), '#24160e', bv=0.01, gl=0.7, sh=0.3, ol=0.6)
    return fin(cv, 'gold', 'gold')


@scene
def hz_playing_card_maker():
    cv = Canvas(8113)
    K.interior(cv, '#3a2414', '#8a5a34', 0.45, 0.35)
    P = proj(0.0, 1.04, 0.0, 0.0)
    cv.over(vgrad('#7a4a26', '#4a2a14', 0.62, 1.0), band(0.64, 1.1))
    cv.over('#2a160a', band(0.635, 0.65) * 0.6)
    sheet = rot(rect(0.10, 0.14, 0.70, 0.72), 4, 0.40, 0.43)
    S(cv, sheet, '#f4ead2', bv=0.008, gl=0.15, sh=0.45, ol=0.6)
    for i in range(3):
        for j in range(2):
            cx, cy = 0.20 + i * 0.20, 0.285 + j * 0.29
            cm = card_mask(cx, cy, 0.165, 0.255, 0.012)
            cv.over('#1a1410', rot(sub(cm, card_mask(cx, cy, 0.145, 0.235, 0.01)), 4, 0.40, 0.43) * 0.9)
            k = (i + j) % 3
            if k == 0:
                fig_ = union(ell(cx, cy - 0.06, 0.022), poly([(cx - 0.035, cy - 0.035), (cx + 0.035, cy - 0.035), (cx + 0.05, cy + 0.08), (cx - 0.05, cy + 0.08)]))
                cv.over('#c8302a', rot(fig_, 4, 0.40, 0.43) * 0.85)
                cv.over('#1a1410', rot(lines([((cx - 0.04, cy + 0.02), (cx + 0.04, cy + 0.02)), ((cx, cy - 0.035), (cx, cy + 0.08))], 0.006), 4, 0.40, 0.43) * 0.7)
            elif k == 1:
                cv.over('#e8b830', rot(ells([(cx, cy - 0.05, 0.03, 0.03), (cx, cy + 0.05, 0.03, 0.03)]), 4, 0.40, 0.43) * 0.9)
                cv.over('#1a1410', rot(union(ring(cx, cy - 0.05, 0.03, 0.03, 0.006), ring(cx, cy + 0.05, 0.03, 0.03, 0.006)), 4, 0.40, 0.43) * 0.8)
            else:
                cv.over('#c8302a', rot(union(poly([(cx, cy - 0.07), (cx + 0.04, cy - 0.02), (cx, cy + 0.03), (cx - 0.04, cy - 0.02)]),
                                             poly([(cx, cy + 0.0), (cx + 0.03, cy + 0.045), (cx, cy + 0.085), (cx - 0.03, cy + 0.045)])), 4, 0.40, 0.43) * 0.85)
    blk = rot(rect(0.56, 0.60, 0.88, 0.80), -10, 0.72, 0.70)
    S(cv, union(blk, rot(rect(0.56, 0.80, 0.88, 0.86), -10, 0.72, 0.70)), '#9a6a3a', bv=0.02, gl=0.25, sh=0.5, ol=0.65)
    S(cv, rot(rect(0.56, 0.80, 0.88, 0.86), -10, 0.72, 0.70), '#6a4220', bv=0.01, gl=0.2, sh=0, ol=0.5)
    carve = rot(union(ell(0.66, 0.655, 0.022), poly([(0.635, 0.68), (0.685, 0.68), (0.71, 0.77), (0.61, 0.77)]),
                      star(0.80, 0.70, 0.045, 6, 0.42), sub(rect(0.585, 0.625, 0.855, 0.785), rect(0.597, 0.637, 0.843, 0.773))), -10, 0.72, 0.70)
    cv.over('#2a1608', carve * 0.75)
    cv.add('#e8c890', rot(lines([((0.58, 0.615), (0.86, 0.615))], 0.008), -10, 0.72, 0.70) * 0.4)
    return fin(cv, 'bronze')


def _tarot_card(cv, cx, cy, w, h, R_=lambda m: m, k=1.0):
    """A tall gilded tarot trump: punched gold ground, lapis border, a crowned figure in crimson."""
    gold, red, lapis = '#e8b438', '#b8202a', '#2846a8'
    cm = card_mask(cx, cy, w, h, w * 0.08)
    S(cv, R_(cm), agrad('#ffe08a', '#b07a18', 60), bv=w * 0.06, gl=0.7, sh=0.5, ol=0.65)
    inner = card_mask(cx, cy, w * 0.84, h * 0.9, w * 0.05)
    cv.over(lapis, R_(sub(cm, inner)) * 0.85)
    dots = ells([(x, y, w * 0.022, w * 0.022) for x in np.arange(cx - w * 0.4, cx + w * 0.41, w * 0.1) for y in np.arange(cy - h * 0.44, cy + h * 0.45, w * 0.1)])
    cv.mul(R_(dots * inner), 0.22)
    u = lambda a, b: (cx + a * w, cy + b * h)
    S(cv, R_(poly([u(-0.30, 0.30), u(0.30, 0.30), u(0.34, 0.38), u(-0.34, 0.38)])), '#7a4a1a', bv=w * 0.02, gl=0.3, sh=0.2, ol=0.5)
    robe = poly([u(-0.11, -0.10), u(0.11, -0.10), u(0.26, 0.31), u(-0.26, 0.31)])
    S(cv, R_(robe), red, bv=w * 0.05, gl=0.35, sh=0.25, ol=0.55)
    S(cv, R_(poly([u(-0.11, -0.08), u(-0.02, -0.08), u(-0.10, 0.31), u(-0.26, 0.31)])), lapis, bv=w * 0.03, gl=0.3, sh=0, ol=0.45)
    cv.over('#ffd860', R_(lines([(u(-0.2, 0.22), u(0.2, 0.22)), (u(-0.15, 0.06), u(0.15, 0.06))], max(0.004, w * 0.025))) * 0.7)
    S(cv, R_(ell(*u(0, -0.17), w * 0.10, w * 0.115)), '#efcaa6', bv=w * 0.04, gl=0.3, sh=0, ol=0.5)
    S(cv, R_(poly([u(-0.11, -0.22), u(-0.12, -0.30), u(-0.06, -0.26), u(0.0, -0.33), u(0.06, -0.26), u(0.12, -0.30), u(0.11, -0.22)])),
      '#ffe066', bv=w * 0.02, gl=0.8, sh=0, ol=0.5)
    S(cv, R_(line([u(0.22, 0.12), u(0.26, -0.24)], max(0.006, w * 0.035))), '#ffe066', bv=0.003, gl=0.7, sh=0.15, ol=0.5)
    S(cv, R_(ell(*u(0.265, -0.26), w * 0.05)), '#ffe066', bv=0.004, gl=0.8, sh=0.1, ol=0.5)
    S(cv, R_(ell(*u(-0.2, 0.05), w * 0.07)), '#ffe066', bv=0.004, gl=0.8, sh=0.15, ol=0.5)
    cv.glow(R_(cm), '#ffd060', w * 0.15, 0.15 * k)


@wonder
def hz_visconti_sforza_tarot():
    cv = Canvas(8114)
    if ICON:
        cv.fill(rgrad(0.56, 0.45, 0.8, '#3a3c8a', '#0e0e30'))
        cv.over('#1a1a50', noise(cv.rng, 8, 3) * 0.3)
        _tarot_card(cv, 0.555, 0.505, 0.40, 0.80)
        return fin(cv, 'gold', 'gold')
    # ---- splash: a chamber of the castle of Milan
    rm = room(cv, (0.05, 0.08, 0.95, 0.62), (0.5, 0.42), '#6a2a24', vgrad('#4a2e1e', '#2a1810', 0.62, 1.0),
              ceil='#2a1610', left='#541e1a', right='#4a1a16')
    cv.over('#8a3a30', rm['back'] * noise(cv.rng, 12, 3) * 0.25)
    for x0 in (0.08, 0.66):   # tapestries
        tm = rect(x0, 0.12, x0 + 0.26, 0.50)
        S(cv, tm, vgrad('#3a5a3a', '#24402a', 0.12, 0.5), bv=0.004, sh=0.35, ol=0.5)
        cv.over('#c8a050', (lines([((x0 + 0.02, 0.14), (x0 + 0.24, 0.14)), ((x0 + 0.02, 0.48), (x0 + 0.24, 0.48))], 0.004) +
                            ring(x0 + 0.13, 0.31, 0.06, 0.08, 0.004)) * 0.7)
        cv.over('#e8c070', ells([(x0 + 0.04 + 0.045 * i, 0.20 + 0.05 * j, 0.006, 0.006) for i in range(5) for j in range(6)]) * tm * 0.35)
    wm = union(rect(0.40, 0.10, 0.60, 0.40), ell(0.5, 0.10, 0.10, 0.06))

    def view(c):
        c.fill(vgrad('#6a9ad8', '#e8d4b0', 0.04, 0.40))
        c.over('#a8b8c8', poly([(0.40, 0.33), (0.45, 0.26), (0.48, 0.30), (0.53, 0.22), (0.57, 0.29), (0.60, 0.31), (0.60, 0.40), (0.40, 0.40)]))
        c.over('#c89a6a', rect(0.40, 0.33, 0.60, 0.40))
    window_view(cv, wm, view, '#3a2418', [((0.5, 0.04), (0.5, 0.40)), ((0.40, 0.24), (0.60, 0.24))], 0.016)
    planks(cv, rm['floor'], (0.5, 0.42), 0.62, 16, '#1a0e08', 0.35)
    # table with green cloth
    tt = poly([(0.20, 0.64), (0.80, 0.64), (0.92, 0.80), (0.08, 0.80)])
    S(cv, union(tt, rect(0.08, 0.80, 0.92, 0.90)), '#2e6a3a', bv=0.006, gl=0.2, sh=0.45, ol=0.55)
    cv.over('#1e4a28', rect(0.08, 0.80, 0.92, 0.90) * 0.6)
    cv.over('#e8c860', lines([((0.08, 0.895), (0.92, 0.895))], 0.006) * 0.6)
    # duke (left) and duchess (right), seated behind the table
    for (x, d, coat, hat, hatc, skin) in ((0.20, 1, '#8a2a3a', 'beret', '#1a1a1a', SKINS[1]), (0.80, -1, '#2a4a9a', 'veil', '#f0e8d0', SKINS[0])):
        man(cv, x, 0.98, 0.56, coat, d=d, skin=skin, hat=hat, hatc=hatc, arm=(80, 70), arm2=(60, 90), sh=0.3)
        cv.over('#e8c060', ells([(x + 0.03 * i, 0.60 + 0.03 * (i % 2), 0.004, 0.004) for i in range(-2, 3)]) * 0.8)
        # a fan of cards in the hand
        hx, hy = x + d * 0.14, 0.66
        for k, a in enumerate((-20, 0, 20)):
            _tarot_card(cv, hx, hy - 0.04, 0.045, 0.09, lambda m, a=a, hx=hx, hy=hy: rot(m, a * d, hx, hy + 0.02), 0.5)
    # cards laid on the cloth
    for (x, y, a) in ((0.42, 0.72, 8), (0.50, 0.70, -4), (0.58, 0.73, -12)):
        _tarot_card(cv, x, y, 0.05, 0.10, lambda m, a=a, x=x, y=y: rot(m, a, x, y), 1.0)
    for (x, y) in ((0.33, 0.66), (0.67, 0.66)):
        candle(cv, x, y, 0.08)
    # the painter at his side table on the right
    S(cv, poly([(1.00, 0.70), (1.20, 0.70), (1.24, 0.76), (0.98, 0.76)]), '#6a4426', bv=0.004, sh=0.35, ol=0.5)
    S(cv, rects([(1.0, 0.76, 1.015, 0.92), (1.20, 0.76, 1.215, 0.92)]), '#4a2a14', bv=0.003, sh=0.3, ol=0.5)
    hand, m, hh = man(cv, 1.12, 0.94, 0.42, '#5a4a3a', d=-1, skin=SKINS[2], hat='cap', hatc='#7a2a2a', arm=(70, 100), sh=0.3, lean=0.15)
    _tarot_card(cv, 1.06, 0.685, 0.04, 0.08, lambda m: rot(m, 70, 1.06, 0.69), 0.6)
    if hand is not None:
        S(cv, line([hand, (hand[0] - 0.04, hand[1] + 0.01)], 0.004), '#3a2a1a', bv=0.002, sh=0.1, ol=0.4)
    if WIDE:   # an attendant with a candlestick at the left
        man(cv, -0.12, 0.96, 0.46, '#4a5a3a', d=1, skin=SKINS[1], hat='hair', arm=(40, 60), sh=0.3)
        candle(cv, -0.04, 0.70, 0.07)
    cv.add('#ffcc80', blur(ell(0.5, 0.66, 0.5, 0.25), 0.1) * 0.18)
    return fin(cv, 'gold', 'gold')


@scene
def hz_racing_stables():
    cv = Canvas(8115)
    K.sky(cv, 'dawn', ground='#c4ac68', horizon=0.80, sun=(0.86, 0.70, 0.06, '#ffe0b0'), clouds=0.3)
    sb = rect(0.04, 0.34, 0.42, 0.82)
    S(cv, sb, '#b06a48', bv=0.008, gl=0.15, sh=0.3, ol=0.55)
    cv.over('#7a3e26', courses(0.04, 0.34, 0.42, 0.82, 0.04, 0.08, mw(0.006, 0.003)) * sb * 0.6)
    S(cv, poly([(0.0, 0.36), (0.23, 0.18), (0.46, 0.36)]), '#5a5a62', bv=0.012, sh=0.3, ol=0.55)
    door = rect(0.16, 0.50, 0.33, 0.82)
    S(cv, door, '#1a120c', bv=0.004, sh=0, ol=0.5, depth=-1)
    S(cv, rect(0.14, 0.48, 0.35, 0.51), '#e8dcc4', bv=0.004, sh=0.2, ol=0.5)
    S(cv, rect(0.335, 0.62, 0.40, 0.82), '#6a3e1e', bv=0.004, sh=0.2, ol=0.5)
    cv.over('#e8c860', ells([(x, 0.83 + 0.02 * math.sin(x * 40), 0.03, 0.01) for x in np.arange(0.06, 0.48, 0.035)], soft=1.0) * 0.6)
    hz = qz_horse(cv, 0.53, 0.88, 0.32, d=1, col='#9a4a1c', mane='#3a1a0a', pose='tap', neck=-4, tail='hang', gloss=0.45, ol=0.6)
    M = hz['M']
    rug = spoly([M(0.38, 1.05), M(0.10, 0.99), M(-0.30, 1.05), M(-0.50, 0.99), M(-0.53, 0.70), M(-0.20, 0.63), M(0.20, 0.63), M(0.42, 0.72)])
    S(cv, rug, '#efe6d0', bv=0.012, gl=0.25, sh=0.2, ol=0.55)
    cv.over('#2a4a9a', sub(rug, shift(rug, 0, -0.022)) * 0.95)
    cv.over('#2a4a9a', line([M(0.30, 1.03), M(0.30, 0.66)], mw(0.012, 0.005)) * rug * 0.8)
    bridle = M(0.93, 1.12)
    hand, m, hh = man(cv, 0.875, 0.89, 0.27, '#3a5a8a', d=-1, skin=SKINS[1], hat='cap', hatc='#5a4030', legs='#e8e0cc',
                      arm=(70, 55), sh=0.3)
    if hand is not None:
        S(cv, line([hand, bridle], mw(0.008, 0.003)), '#3a2214', bv=0.002, sh=0.1, ol=0.4)
    return fin(cv, 'bronze')


def _shield_pts(cx, top, w, h):
    pts = [(cx - w / 2, top), (cx + w / 2, top), (cx + w / 2, top + h * 0.45)]
    pts += bez((cx + w / 2, top + h * 0.45), (cx + w / 2, top + h * 0.85), (cx, top + h), 10)[1:]
    pts += bez((cx, top + h), (cx - w / 2, top + h * 0.85), (cx - w / 2, top + h * 0.45), 10)[1:]
    return pts


@wonder
def hz_jockey_club():
    cv = Canvas(8116)
    green, gold = '#0e5a34', '#e8b83a'
    if ICON:
        cv.fill(rgrad(0.5, 0.5, 0.75, '#2a3a30', '#0a120e'))
        wreath(cv, 0.5, 0.57, 0.33, leaf='#6aa040', n=7, gap=70, sh=0.35, berry='#e8c050')
        sm = poly(_shield_pts(0.5, 0.23, 0.42, 0.60))
        S(cv, sm, agrad('#ffe28a', '#a87418', 50), bv=0.02, gl=0.7, sh=0.5, ol=0.65)
        inner = poly(_shield_pts(0.5, 0.255, 0.37, 0.545))
        S(cv, inner, vgrad('#1a7a48', '#08401f', 0.25, 0.8), bv=0.012, gl=0.3, sh=0, ol=0.4)
        whips = lines([((0.37, 0.75), (0.63, 0.58)), ((0.63, 0.75), (0.37, 0.58))], 0.022)
        S(cv, whips, '#141210', bv=0.006, gl=0.6, sh=0.35, ol=0.5)
        S(cv, ells([(0.37, 0.75, 0.022, 0.022), (0.63, 0.75, 0.022, 0.022)]), gold, bv=0.006, gl=0.7, sh=0.2, ol=0.5)
        hz = qz_horse(cv, 0.505, 0.555, 0.15, d=1, col=gold, mane='#a87418', pose='gallop', tail='stream', flow=1.0, gloss=0.8,
                      eye=False, ol=0.6, far=0.2, hoofc='#a87418', sh=0.35)
        return fin(cv, 'silver', 'silver')
    # ---- splash: the Jockey Club Rooms at Newmarket
    rm = room(cv, (-0.05, 0.06, 0.62, 0.66), (0.30, 0.42), '#2e4a36', vgrad('#5a3420', '#2a160c', 0.66, 1.0),
              ceil='#e8dcc0', left='#24402c', right='#2a4430')
    cv.over('#1a2e20', rm['back'] * band(0.44, 0.66) * 0.6)
    cv.over('#c8a050', lines([((-0.05, 0.44), (0.62, 0.44))], 0.004) * 0.8)
    planks(cv, rm['floor'], (0.30, 0.42), 0.66, 18, '#140a04', 0.4)
    for x0 in (0.0, 0.32):   # framed racing pictures
        S(cv, rect(x0 + 0.04, 0.14, x0 + 0.24, 0.32), '#c8a050', bv=0.004, sh=0.35, ol=0.5)
        cv.over(vgrad('#8ab0d0', '#6a9a4a', 0.15, 0.31), rect(x0 + 0.055, 0.155, x0 + 0.225, 0.305))
        qz_horse(cv, x0 + 0.14, 0.29, 0.05, d=1, col='#6a3a1a', pose='gallop', tail='stream', eye=False, sh=0.1, ol=0.4)
    # the great bay window on the right, onto the heath
    bw = poly([(0.70, 0.08), (1.30, 0.08), (1.30, 0.70), (0.70, 0.70)])

    def heath(c):
        c.fill(vgrad('#8ab4e0', '#f4e8cc', 0.08, 0.50))
        c.over(vgrad('#7aa858', '#4a7a34', 0.50, 0.70), band(0.50, 0.75))
        c.over('#c8c0a8', lines([((0.70, 0.56), (1.30, 0.555))], 0.004) * 0.7)
        qz_horse(c, 0.98, 0.64, 0.10, d=-1, col='#5a2e14', mane='#1a0e06', pose='tap', tail='hang', sh=0.15, ol=0.5)
        man(c, 0.88, 0.645, 0.15, '#3a5a3a', d=-1, hat='tricorn', legs='#e8e0cc', arm=(60, 40), sh=0.15)
    window_view(cv, bw, heath, '#e8e2d4', [((0.90, 0.08), (0.90, 0.70)), ((1.10, 0.08), (1.10, 0.70)), ((0.70, 0.36), (1.30, 0.36))], 0.018)
    S(cv, rect(0.66, 0.70, XMAX + 0.1, 0.76), '#e8e2d4', bv=0.006, sh=0.4, ol=0.5)
    # the table with the open racing calendar
    S(cv, poly([(0.22, 0.70), (0.56, 0.70), (0.60, 0.78), (0.18, 0.78)]), '#1e6a3a', bv=0.004, sh=0.45, ol=0.5)
    S(cv, rect(0.18, 0.78, 0.60, 0.82), '#5a2e14', bv=0.004, sh=0.3, ol=0.5)
    S(cv, rects([(0.20, 0.82, 0.22, 0.98), (0.56, 0.82, 0.58, 0.98)]), '#4a2410', bv=0.003, sh=0.3, ol=0.5)
    X.book(cv, 0.39, 0.735, 0.16, cover='#5a1a1a')
    # gentlemen in riding coats and tricorns
    for (x, b, s, d, coat, a) in ((0.08, 0.98, 0.50, 1, '#6a2a24', (60, 80)), (0.30, 0.94, 0.44, 1, '#2a3a5a', 10),
                                  (0.50, 0.95, 0.46, -1, '#4a5a2a', (70, 90)), (0.66, 0.99, 0.50, -1, '#5a3a20', (100, 60))):
        man(cv, x, b, s, coat, d=d, skin=SKINS[int(cv.rng.integers(3))], hat='tricorn', legs='#e8e0cc', arm=a, sh=0.35)
    # the weighing scales and a jockey in silks stepping on
    sx = 1.02
    S(cv, rect(sx - 0.012, 0.36, sx + 0.012, 0.92), '#3a2a1a', bv=0.004, sh=0.35, ol=0.5)
    S(cv, rect(sx - 0.16, 0.355, sx + 0.16, 0.375), '#c8a050', bv=0.004, gl=0.6, sh=0.3, ol=0.5)
    S(cv, lines([((sx - 0.15, 0.37), (sx - 0.18, 0.62)), ((sx - 0.15, 0.37), (sx - 0.09, 0.62))], 0.003), '#8a7a5a', bv=0.001, sh=0.1, ol=0.3)
    S(cv, rect(sx - 0.20, 0.62, sx - 0.06, 0.64), '#c8a050', bv=0.004, gl=0.6, sh=0.3, ol=0.5)
    S(cv, lines([((sx + 0.15, 0.37), (sx + 0.15, 0.70))], 0.003), '#8a7a5a', bv=0.001, sh=0.1, ol=0.3)
    S(cv, ell(sx + 0.15, 0.71, 0.05, 0.012), '#c8a050', bv=0.004, gl=0.6, sh=0.3, ol=0.5)
    S(cv, rects([(sx + 0.12, 0.68, sx + 0.14, 0.70), (sx + 0.16, 0.685, sx + 0.18, 0.70)]), '#5a5a62', bv=0.002, sh=0.1, ol=0.4)
    hand, m, hh = man(cv, sx - 0.13, 0.62, 0.30, '#e8262a', d=1, skin=SKINS[1], hat='cap', hatc='#f6d23a', legs='#f4f2ea',
                      arm=(80, 30), stride=0.2, sh=0.3)
    cv.add('#fff0d0', blur(poly([(0.70, 0.08), (1.30, 0.08), (0.9, 1.0), (0.3, 1.0)]), 0.05) * 0.08)
    return fin(cv, 'silver', 'silver')


@scene
def hz_sports_club():
    cv = Canvas(8117)
    K.sky(cv, 'day', ground='#4f9a3e', horizon=0.72, clouds=0.3)
    K.tree(cv, 0.10, 0.70, 0.22)
    K.tree(cv, 0.92, 0.71, 0.20)
    P = proj(0.16, 0.70, 0.18, 0.18)
    box(cv, P, 0.0, 0.68, 0.0, 0.25, 0.0, 0.26, '#f4f2ea', top='#b02a2a', side='#d8d4cc', bevel=0.008, ow=mw(0.012, 0.005))
    S(cv, poly([P(-0.03, 0, 0.26), P(0.71, 0, 0.26), P(0.71 - 0.0, 0.25, 0.40), P(-0.03, 0.25, 0.40)]), '#b02a2a', bv=0.008, gl=0.3, sh=0.3, ol=0.55)
    S(cv, poly([P(0.24, 0, 0.26), P(0.34, 0, 0.42), P(0.44, 0, 0.26)]), '#f4f2ea', bv=0.006, sh=0.2, ol=0.55)
    cv.over('#b02a2a', line([P(0.24, 0, 0.262), P(0.34, 0, 0.42), P(0.44, 0, 0.262)], mw(0.012, 0.005)) * 0.9)
    for u in np.arange(0.06, 0.66, 0.11):   # veranda posts and dark windows
        S(cv, rect(P(u, 0, 0)[0] - 0.008, P(u, 0, 0.22)[1], P(u, 0, 0)[0] + 0.008, P(u, 0, 0)[1]), '#ffffff', bv=0.003, sh=0.2, ol=0.45)
    cv.over('#2a3a4a', rects([(P(u, 0, 0)[0] + 0.02, P(0, 0, 0.18)[1], P(u, 0, 0)[0] + 0.07, P(0, 0, 0.07)[1]) for u in np.arange(0.06, 0.6, 0.11)]) * 0.8)
    fx = P(0.34, 0.12, 0.40)
    S(cv, line([fx, (fx[0], fx[1] - 0.24)], mw(0.012, 0.005)), '#e8e4dc', bv=0.003, sh=0.25, ol=0.5)
    S(cv, poly([(fx[0], fx[1] - 0.235), (fx[0] + 0.16, fx[1] - 0.205), (fx[0], fx[1] - 0.17)]), '#d8282a', bv=0.006, gl=0.4, sh=0.25, ol=0.55)
    rail = union(rect(0.04, 0.765, 0.96, 0.785), rects([(x, 0.765, x + 0.016, 0.90) for x in (0.06, 0.48, 0.90)]))
    S(cv, rail, '#f4f2ea', bv=0.006, gl=0.3, sh=0.35, ol=0.55)
    for x in (0.26, 0.38):
        S(cv, line([(x, 0.78), (x, 0.84)], mw(0.008, 0.004)), '#8a6a3a', bv=0.002, sh=0.2, ol=0.4)
        S(cv, ring(x, 0.875, 0.035, 0.035, mw(0.014, 0.006)), '#c8a060', bv=0.004, gl=0.5, sh=0.3, ol=0.55)
    bx, by, br = 0.68, 0.86, 0.06
    S(cv, ell(bx, by, br), rgrad(bx - 0.02, by - 0.02, br * 1.7, '#e8b878', '#8a5a24'), bv=br * 0.45, gl=0.4, sh=0.4, ol=0.6)
    cv.over('#4a2a0e', (arc(bx - br * 1.2, by, br, br * 1.2, -40, 40, mw(0.007, 0.003)) + arc(bx + br * 1.2, by, br, br * 1.2, 140, 220, mw(0.007, 0.003))) * ell(bx, by, br) * 0.8)
    return fin(cv, 'steel')


def _stadium(P, ri=0.5, ro=1.05, L=3.2, y0=0.04, y1=0.36, n=24):
    """Track inner edge and outer rim of a horseshoe stadium (open toward -Z, closed by a half circle at Z = L)."""
    def ring_pts(r, y):
        pts = [(-r, y, -0.6), (-r, y, L)]
        pts += [(-r * math.cos(math.radians(a)), y, L + r * math.sin(math.radians(a))) for a in np.linspace(0, 180, n)]
        pts += [(r, y, L), (r, y, -0.6)]
        return pts
    return ring_pts


@wonder
def hz_panathenaic_stadium():
    cv = Canvas(8118)
    marble, track = '#f4f2ea', '#c87a48'
    L, ri, ro = 2.6, 0.5, 1.06
    if ICON:
        K.sky(cv, 'day', horizon=0.30, clouds=0.25)
        P = cam((0.0, 2.4, -0.4), 0, 48, 0.85, (0.5, 0.50))
    else:
        K.sky(cv, 'day', horizon=0.30, clouds=0.3)
        P = cam((0.0, 1.9, -1.2), 0, 34, 0.9, (0.5, 0.48))
    hy_ = P(0, 1.3, 400)[1]
    ridge(cv, hy_ + 0.05, '#8a9a7a', 0.05, 5, phase=1.0)
    cv.over(vgrad('#7a8a4a', '#5a6a30', hy_, 1.0), band(hy_ + 0.03, 1.1))
    # Ardettos hill behind the curved end, dark with pines
    hx_, hy2 = P(0, 0.36, L + ro)
    hill = poly([(XMIN, hy2 + 0.06)] + [(x, hy2 - 0.14 * math.exp(-((x - hx_) / 0.45) ** 2) - 0.03) for x in np.linspace(XMIN, XMAX, 40)] + [(XMAX, hy2 + 0.06)])
    S(cv, hill, vgrad('#3a5a2a', '#24401c', hy2 - 0.18, hy2 + 0.06), bv=0.004, sh=0.1, ol=0.3)
    texture(cv, hill, 0.3, mw(30, 60))
    rp = _stadium(P, ri, ro, L)
    inner, outer = rp(ri, 0.04), rp(ro, 0.36)
    seat = face(P, outer + inner[::-1])
    S(cv, seat, vgrad(marble, '#d8d4c8', 0.2, 1.0), bv=0.006, gl=0.2, sh=0.4, ol=0.55)
    rows = [rp(ri + (ro - ri) * t, 0.04 + 0.32 * t) for t in np.linspace(0.08, 0.95, mw(6, 16))]
    cv.over('#9a968a', lines([[P(*p) for p in r_] for r_ in rows], mw(0.006, 0.002)) * seat * 0.6)
    aisles = []
    for z in np.linspace(-0.4, L, mw(5, 12)):
        for sx in (-1, 1):
            aisles.append((P(sx * ri, 0.04, z), P(sx * ro, 0.36, z)))
    for a in np.linspace(15, 165, mw(4, 9)):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        aisles.append((P(-ri * ca, 0.04, L + ri * sa), P(-ro * ca, 0.36, L + ro * sa)))
    cv.over('#b8b4a8', lines(aisles, mw(0.006, 0.0025)) * seat * 0.6)
    tr = face(P, inner)
    S(cv, tr, vgrad('#d08a58', '#b06a3a', 0.3, 1.0), bv=0.003, gl=0.1, sh=0.3, ol=0.45)
    lanes = [rp(r, 0.04) for r in (0.32, 0.40)]
    cv.over('#f4e8d8', lines([[P(*p) for p in l_] for l_ in lanes], mw(0.005, 0.002)) * tr * 0.6)
    cv.over('#e8e4d8', face(P, rp(0.24, 0.041)) * 0.0)
    S(cv, face(P, rp(0.24, 0.04)), '#8aa65a', bv=0.003, gl=0.1, sh=0.2, ol=0.4)
    rim_pts = [P(*p) for p in outer]
    if not ICON:
        rng = cv.rng
        cols = {'#2a2a30': [], '#e8d090': [], '#4a4038': [], '#f0ece0': [], '#5a5a6a': []}
        keys = list(cols)
        for t in np.linspace(0.06, 0.97, 22):
            r_ = rp(ri + (ro - ri) * t, 0.04 + 0.32 * t + 0.01)
            pts = [P(*p) for p in r_]
            for (p, q) in zip(pts[:-1], pts[1:]):
                Ln = math.hypot(q[0] - p[0], q[1] - p[1])
                k = depth_of(P, 0, 0.2, 1.0) * 0.0
                for i in range(max(1, int(Ln / 0.0065))):
                    u = rng.random()
                    x, y = p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u
                    rr = 0.0022 + 0.004 * max(0.0, (y - 0.25)) / 0.6
                    cols[keys[int(rng.integers(len(keys)))]].append((x, y - rr, rr, rr * 1.1))
        for c, es in cols.items():
            cv.over(c, ells(es, soft=0.5) * 0.95)
        cv.add('#ffffff', seat * 0.05)
        pen = []
        cols_f = ['#c8302a', '#f2f2ee', '#2a5ab0', '#e8c040', '#3a8a4a']
        for i, (x, y) in enumerate(rim_pts[1:-1:1]):
            if i % 1 == 0 and XMIN < x < XMAX:
                c = cols_f[i % len(cols_f)]
                S(cv, line([(x, y), (x, y - 0.05)], 0.002), '#5a4a3a', bv=0.001, sh=0.1, ol=0.3)
                S(cv, poly([(x, y - 0.05), (x + 0.022, y - 0.042), (x, y - 0.034)]), c, bv=0.002, gl=0.3, sh=0.1, ol=0.4)
        for i, z in enumerate(np.linspace(0.2, 2.2, 9)):
            for xx in (-0.06, 0.06):
                bx, by = P(xx + (0.0 if i % 2 else 0.02), 0.04, z)
                k = depth_of(P, xx, 0.04, z)
                man(cv, bx, by, 0.12 * k, '#f6f4ee', d=1, skin=SKINS[2], hat='hair', legs='#f6f4ee', stride=0.15, sh=0.25)
    return fin(cv, 'gold', 'gold')


@wonder
def hz_capstone_arena():
    cv = Canvas(8119)
    if ICON:
        cv.fill(rgrad(0.5, 0.48, 0.75, '#1e4a5a', '#081a22'))
        wreath(cv, 0.5, 0.56, 0.33, leaf='#5aa040', n=8, gap=64, sh=0.35)
        tx = 0.5
        S(cv, poly([(tx - 0.03, 0.40), (tx + 0.03, 0.40), (tx + 0.045, 0.27), (tx - 0.045, 0.27)]), agrad('#ffe08a', '#a87418', 40), bv=0.01, gl=0.7, sh=0.35, ol=0.6)
        S(cv, ell(tx, 0.27, 0.06, 0.018), '#e8b83a', bv=0.006, gl=0.6, sh=0.1, ol=0.55)
        K.flame(cv, tx, 0.27, 0.16)
        sc = union(rrect(0.24, 0.45, 0.76, 0.66, 0.02))
        S(cv, sc, vgrad('#fbf2d8', '#d8c49a', 0.45, 0.66), bv=0.02, gl=0.25, sh=0.5, ol=0.6)
        for x in (0.24, 0.76):
            S(cv, ell(x, 0.555, 0.045, 0.115), '#e8d4a6', bv=0.02, gl=0.3, sh=0.3, ol=0.6)
            D(cv, ell(x, 0.555, 0.02, 0.06), '#b89a66')
        cv.over('#a08860', lines([((0.32, y), (0.68, y)) for y in (0.50, 0.535, 0.57, 0.605)], 0.008) * 0.45)
        rib = union(rect(0.47, 0.44, 0.53, 0.67))
        S(cv, rib, '#d8a82a', bv=0.008, gl=0.6, sh=0.25, ol=0.55)
        S(cv, union(poly([(0.5, 0.56), (0.40, 0.72), (0.45, 0.73), (0.5, 0.60)]), poly([(0.5, 0.56), (0.60, 0.72), (0.55, 0.73), (0.5, 0.60)])),
          '#e8b83a', bv=0.006, gl=0.6, sh=0.3, ol=0.55)
        S(cv, ell(0.5, 0.555, 0.035, 0.03), '#f2c84a', bv=0.008, gl=0.7, sh=0.2, ol=0.55)
        return fin(cv, 'silver', 'silver')
    # ---- splash: the great amphitheatre of the Sorbonne, June 1894
    cv.fill(vgrad('#3a2a1e', '#1a120c'))
    wall = rect(XMIN, 0.04, XMAX, 0.52)
    cv.over(vgrad('#d8c8a4', '#b8a47e', 0.04, 0.52), wall)
    for x in np.arange(-0.2, 1.25, 0.24):   # high windows with sunlight
        wm = union(rect(x, 0.06, x + 0.10, 0.16), ell(x + 0.05, 0.06, 0.05, 0.03))
        cv.over('#fff4d8', wm)
        cv.add('#fff0c8', blur(poly([(x, 0.10), (x + 0.10, 0.10), (x + 0.30, 0.90), (x + 0.14, 0.90)]), 0.02) * 0.10)
    fr = rect(0.02, 0.20, 0.98, 0.44)
    S(cv, fr, vgrad('#b8c8a8', '#a8b890', 0.2, 0.44), bv=0.004, gl=0.1, sh=0.3, ol=0.5)

    def mural(c):
        c.fill(vgrad('#c8d4c0', '#a4b48c', 0.2, 0.44))
        c.over('#8a9a6a', poly([(0.02, 0.44)] + [(x, 0.37 - 0.03 * math.sin(x * 9)) for x in np.linspace(0.02, 0.98, 30)] + [(0.98, 0.44)]))
        for x in np.arange(0.06, 0.96, 0.07):
            c.over('#e8e0cc', union(ell(x, 0.30, 0.010, 0.012), poly([(x - 0.014, 0.315), (x + 0.014, 0.315), (x + 0.02, 0.41), (x - 0.02, 0.41)])) * 0.7)
        for x in (0.15, 0.45, 0.8):
            c.over('#6a7a5a', union(rect(x - 0.004, 0.22, x + 0.004, 0.40), ell(x, 0.24, 0.04, 0.03)) * 0.7)
    inside(cv, fr, mural)
    S(cv, sub(rect(0.0, 0.18, 1.0, 0.46), fr), '#c8a050', bv=0.004, gl=0.5, sh=0.2, ol=0.5)
    for x in np.arange(XMIN, XMAX, 0.16):
        S(cv, rect(x, 0.04, x + 0.03, 0.52) * (1 - fr), '#e0d2b0', bv=0.006, sh=0.2, ol=0.4)
    # rostrum and speaker
    S(cv, rect(XMIN, 0.52, XMAX, 0.56), '#5a3a22', bv=0.004, sh=0.3, ol=0.5)
    hand, m, hh = man(cv, 0.5, 0.66, 0.24, '#1a1a20', d=1, skin=SKINS[1], hat='hair', hatc='#2a1a10', arm=(140, 120), sh=0.3)
    cv.over('#2a1a10', ell(hh[0] + 0.006, hh[1] + hh[2] * 0.45, hh[2] * 0.9, hh[2] * 0.3) * band(hh[1] + hh[2] * 0.3, 1))
    S(cv, poly([(0.40, 0.58), (0.60, 0.58), (0.62, 0.70), (0.38, 0.70)]), '#6a4226', bv=0.006, gl=0.3, sh=0.4, ol=0.55)
    S(cv, rect(0.37, 0.565, 0.63, 0.59), '#8a5a34', bv=0.004, gl=0.3, sh=0.2, ol=0.5)
    # curved benches of delegates (seen from the back of the hall)
    coats = ['#1a1a20', '#24242c', '#2e2a26', '#1e2230', '#3a3430']
    for j, (y, s, rx) in enumerate(((0.64, 0.05, 0.62), (0.70, 0.06, 0.70), (0.77, 0.075, 0.80), (0.85, 0.09, 0.92), (0.94, 0.11, 1.06))):
        xs = [0.5 + rx * math.sin(t) for t in np.linspace(-1.35, 1.35, int(2.2 * rx / (s * 0.85)))]
        ys = [y - 0.10 * (1 - math.cos(t)) for t in np.linspace(-1.35, 1.35, len(xs))]
        cv.over('#4a2e1a', sub(poly([(0.5 + rx * math.sin(t), y - 0.10 * (1 - math.cos(t)) + s * 0.25) for t in np.linspace(-1.4, 1.4, 30)] +
                                    [(0.5 + rx * math.sin(t), y - 0.10 * (1 - math.cos(t)) + s * 0.55) for t in np.linspace(1.4, -1.4, 30)]), Z()) * 0.9)
        for k in range(0, len(xs), 6):
            busts(cv, xs[k:k + 6], ys[k] if k < len(ys) else y, s, coats, hats=('top', 'top', 'hair', 'bowler', 'hair'), dim=0.1 * (4 - j) / 4, front=False)
    return fin(cv, 'silver', 'silver')


@scene
def hz_game_studio():
    cv = Canvas(8120)
    K.interior(cv, '#14161c', '#3a3e4a', 0.5, 0.35)
    S(cv, rect(XMIN, 0.70, XMAX, 1.1), vgrad('#4a4e56', '#26282e', 0.70, 1.0), bv=0.004, gl=0.2, sh=0.3, ol=0.5)
    S(cv, rect(0.46, 0.60, 0.54, 0.71), '#2a2c32', bv=0.006, sh=0.3, ol=0.5)
    S(cv, rect(0.36, 0.69, 0.64, 0.72), '#2a2c32', bv=0.006, sh=0.3, ol=0.5)
    mon = rrect(0.14, 0.12, 0.86, 0.62, 0.02)
    S(cv, mon, '#26282e', bv=0.012, gl=0.4, sh=0.45, ol=0.6)
    scr = rect(0.18, 0.16, 0.82, 0.58)

    def pix(c):
        n = 16
        cw_ = 0.64 / n
        c.fill(vgrad('#3a7af0', '#9ad0ff', 0.16, 0.45))
        cells = {}
        for i in range(n):
            x = 0.18 + i * cw_
            hh = 0.42 - 0.08 * math.sin(i * 0.55) - 0.04 * math.sin(i * 1.7)
            for y in np.arange(round(hh / cw_) * cw_, 0.6, cw_):
                col = '#3ac04a' if y < hh + cw_ * 1.5 else '#8a5a2a'
                cells.setdefault(col, []).append((x, y, x + cw_, y + cw_))
        for col, rs in cells.items():
            c.over(col, rects(rs, soft=0.2))
        c.over('#ffe03a', rects([(0.66, 0.20, 0.74, 0.28)], soft=0.2))
        c.over('#f04a3a', rects([(0.34, 0.30, 0.38, 0.34), (0.33, 0.34, 0.39, 0.38)], soft=0.2))
        c.over('#ffffff', rects([(0.26, 0.20, 0.36, 0.22), (0.24, 0.22, 0.40, 0.24)], soft=0.2) * 0.9)
    inside(cv, scr, pix)
    cv.mul(lines([((0.18, y), (0.82, y)) for y in np.arange(0.16, 0.58, 0.04)], 0.004) * scr, 0.15)
    cv.add('#7ab8ff', blur(scr, 0.03) * 0.15)
    pad = rot(rect(0.60, 0.73, 0.90, 0.95), -8, 0.75, 0.84)
    S(cv, pad, '#f6f4ee', bv=0.006, gl=0.15, sh=0.45, ol=0.6)
    doodle = rot(union(ring(0.68, 0.79, 0.022, 0.022, mw(0.008, 0.003)), line([(0.68, 0.81), (0.68, 0.86), (0.66, 0.90)], mw(0.008, 0.003)),
                       line([(0.68, 0.86), (0.70, 0.90)], mw(0.008, 0.003)), ring(0.80, 0.80, 0.026, 0.026, mw(0.008, 0.003)),
                       line([(0.80, 0.826), (0.80, 0.87)], mw(0.008, 0.003)), line([(0.77, 0.84), (0.83, 0.84)], mw(0.008, 0.003))), -8, 0.75, 0.84)
    cv.over('#2a2a30', doodle * 0.8)
    ctl = union(rrect(0.16, 0.76, 0.50, 0.88, 0.05), ell(0.20, 0.87, 0.06, 0.05), ell(0.46, 0.87, 0.06, 0.05))
    ctl = rot(ctl, 6, 0.33, 0.82)
    S(cv, ctl, vgrad('#8a8e98', '#4a4e58', 0.76, 0.92), bv=0.025, gl=0.5, sh=0.5, ol=0.65)
    S(cv, rot(union(rect(0.205, 0.795, 0.215, 0.835), rect(0.19, 0.81, 0.23, 0.82)), 6, 0.33, 0.82), '#1a1a1e', bv=0.004, sh=0, ol=0.3)
    for (bx, by, c) in ((0.43, 0.80, '#f0c030'), (0.46, 0.82, '#e8382a'), (0.40, 0.82, '#3ac04a'), (0.43, 0.84, '#3a7af0')):
        p = rot(ell(bx, by, 0.014), 6, 0.33, 0.82)
        D(cv, p, c, bv=0.005, gl=0.7)
    return fin(cv, 'steel')


def _osc_cart(cv, x, base, s, glow=1.0):
    """The Tennis for Two cart: a grey rack of electronics with the little round screen on top. Returns screen (x, y, r)."""
    grey, dark = '#9aa2aa', '#3a4046'
    w, h = s * 0.62, s * 0.62
    body = rect(x - w / 2, base - h, x + w / 2, base - s * 0.08)
    S(cv, body, vgrad(lighten(grey, 0.1), darken(grey, 0.2), base - h, base), bv=s * 0.03, gl=0.35, sh=0.45, ol=0.6)
    cv.over(dark, lines([((x - w / 2, base - h + s * k), (x + w / 2, base - h + s * k)) for k in (0.2, 0.36)], max(0.003, s * 0.012)) * 0.7)
    for i in range(5):
        for j in range(2):
            kx, ky = x - w * 0.36 + i * w * 0.18, base - h + s * (0.27 + 0.16 * j)
            D(cv, ell(kx, ky, s * 0.025), '#2a2e34', bv=s * 0.01, gl=0.6)
    for sx in (-1, 1):
        S(cv, ell(x + sx * w * 0.38, base - s * 0.04, s * 0.04), '#2a2a2e', bv=s * 0.012, gl=0.4, sh=0.3, ol=0.6)
    S(cv, rect(x - w * 0.42, base - h - s * 0.32, x + w * 0.42, base - h), '#7a828a', bv=s * 0.03, gl=0.35, sh=0.4, ol=0.6)
    sx_, sy_, sr = x - w * 0.05, base - h - s * 0.16, s * 0.12
    S(cv, ell(sx_, sy_, sr * 1.25), '#2a2e34', bv=sr * 0.3, gl=0.5, sh=0.2, ol=0.6)
    scr = ell(sx_, sy_, sr)
    cv.over(rgrad(sx_, sy_, sr * 1.2, '#0e4a1e', '#031006'), scr)
    G = '#5aff86'
    m = union(line([(sx_ - sr * 0.75, sy_ + sr * 0.45), (sx_ + sr * 0.75, sy_ + sr * 0.45)], max(0.004, sr * 0.08)),
              line([(sx_, sy_ + sr * 0.45), (sx_, sy_ + sr * 0.1)], max(0.004, sr * 0.08)))
    cv.glow(m * scr, G, sr * 0.2, 0.7 * glow)
    cv.add('#c8ffd8', m * scr * glow)
    pts = bez((sx_ - sr * 0.6, sy_ + sr * 0.35), (sx_ - sr * 0.1, sy_ - sr * 0.9), (sx_ + sr * 0.35, sy_ - sr * 0.05), 10)
    for i, (px, py) in enumerate(pts[:-1]):
        cv.add(G, ell(px, py, max(0.003, sr * 0.06), soft=1.0) * (0.2 + 0.6 * i / len(pts)) * scr * glow)
    glowdot(cv, pts[-1][0], pts[-1][1], max(0.005, sr * 0.11), G, g=3.0, strength=0.9 * glow)
    for k in range(3):
        D(cv, ell(x + w * 0.22, base - h - s * (0.25 - 0.08 * k), s * 0.022), '#2a2e34', bv=s * 0.008, gl=0.6)
    return sx_, sy_, sr


def _ctl_box(cv, x, y, s, cable_to):
    S(cv, sline([(x, y), ((x + cable_to[0]) / 2, max(y, cable_to[1]) + s * 0.4), cable_to], max(0.004, s * 0.06)), '#1a1a1e', bv=0.002, sh=0.2, ol=0.4)
    S(cv, rrect(x - s * 0.5, y - s * 0.32, x + s * 0.5, y + s * 0.32, s * 0.08), '#5a6068', bv=s * 0.12, gl=0.4, sh=0.4, ol=0.6)
    D(cv, ell(x - s * 0.18, y, s * 0.16), '#c8ccd0', bv=s * 0.05, gl=0.6)
    D(cv, ell(x + s * 0.24, y, s * 0.11), '#d8382a', bv=s * 0.04, gl=0.7)


@wonder
def hz_tennis_for_two():
    cv = Canvas(8121)
    if ICON:
        K.interior(cv, '#5a4a36', '#b8a07a', 0.55, 0.4)
        cv.over(vgrad('#8a6a44', '#5a4026', 0.82, 1.0), band(0.82, 1.1))
        sx, sy, sr = _osc_cart(cv, 0.58, 0.86, 0.62)
        _ctl_box(cv, 0.20, 0.80, 0.11, (0.40, 0.66))
        _ctl_box(cv, 0.86, 0.84, 0.11, (0.78, 0.70))
        return fin(cv, 'gold', 'gold')
    # ---- splash: the Brookhaven gymnasium, October 1958
    rm = room(cv, (-0.15, 0.06, 1.15, 0.56), (0.5, 0.40), '#c8b48a', vgrad('#b88a54', '#7a5430', 0.56, 1.0), ceil='#e0d4b8')
    for x in np.arange(-0.10, 1.15, 0.22):
        cv.over('#f4ecd4', rect(x, 0.09, x + 0.14, 0.20))
        cv.over('#7a6a50', lines([((x + 0.07, 0.09), (x + 0.07, 0.20))], 0.003) * 0.6)
    for (x0, c) in ((-0.12, '#3a6a9a'), (0.14, '#9a3a2a'), (0.72, '#3a7a4a'), (0.98, '#7a5a9a')):
        S(cv, rect(x0, 0.26, x0 + 0.18, 0.46), '#f4f0e4', bv=0.004, sh=0.35, ol=0.5)
        cv.over(c, union(rect(x0 + 0.02, 0.28, x0 + 0.16, 0.31),
                         rects([(x0 + 0.03 + 0.032 * i, 0.44 - hh_, x0 + 0.05 + 0.032 * i, 0.44) for i, hh_ in enumerate((0.03, 0.06, 0.045, 0.08))]),
                         line([(x0 + 0.02 + t * 0.14, 0.345 + 0.012 * math.sin(t * 13)) for t in np.linspace(0, 1, 18)], 0.004)) * 0.75)
    planks(cv, rm['floor'], (0.5, 0.40), 0.56, 24, '#5a3418', 0.25)
    cv.over('#f4f0e4', lines([((-0.3, 0.80), (1.3, 0.80))], 0.003) * 0.4)
    coats = ['#5a4a3a', '#3a4a5a', '#7a3a2a', '#4a5a3a', '#8a6a4a', '#2a2a30', '#9a8a6a']
    busts(cv, np.arange(-0.24, 1.26, 0.045), 0.56, 0.07, coats, hats=('bowler', 'hair', 'hair', 'long', 'cap'), hatcs={'bowler': '#3a3430'})
    busts(cv, np.concatenate([np.arange(-0.24, 0.30, 0.055), np.arange(0.72, 1.26, 0.055)]), 0.62, 0.085, coats,
          hats=('bowler', 'hair', 'long', 'bun', 'hair'), front=True)
    _osc_cart(cv, 0.5, 0.86, 0.46)
    for (x, d, coat, hat) in ((0.24, 1, '#3a4a6a', 'hair'), (0.76, -1, '#6a4a2a', 'bowler')):
        hand, m, hh = man(cv, x, 0.92, 0.38, coat, d=d, skin=SKINS[1], hat=hat, legs='#2a2a30', arm=(70, 90), sh=0.35)
        if hand is not None:
            _ctl_box(cv, hand[0], hand[1] + 0.01, 0.045, (0.5 - d * 0.10, 0.72))
    busts(cv, np.arange(-0.24, 1.26, 0.07), 0.93, 0.11, coats, hats=('bowler', 'hair', 'long', 'cap', 'bun', 'hair'), dim=0.25)
    for x in (0.08, 0.92):
        busts(cv, [x], 0.97, 0.07, ['#c84a3a', '#3a7ab8'], hats=('hair',), dim=0.1)
    return fin(cv, 'gold', 'gold')


def knight_mask(x, base, s, d=1):
    """A chess knight: round base and a horse's head with a mane notch, facing d."""
    T = lambda u, v: (x + d * u * s, base - v * s)
    m = union(ell(x, base - s * 0.04, s * 0.30, s * 0.07), rect(x - s * 0.30, base - s * 0.12, x + s * 0.30, base - s * 0.04),
              ell(x, base - s * 0.12, s * 0.27, s * 0.06),
              poly(cr([T(-0.22, 0.14), T(-0.20, 0.45), T(-0.16, 0.70), T(-0.06, 0.92), T(0.02, 1.00), T(0.07, 0.94), T(0.20, 0.86),
                       T(0.33, 0.70), T(0.35, 0.62), T(0.26, 0.58), T(0.12, 0.62), T(0.06, 0.55), T(0.16, 0.38), T(0.22, 0.14)], 4, True)))
    return m


@scene
def hz_mind_sports_academy():
    cv = Canvas(8122)
    K.interior(cv, '#10141e', '#2a3448', 0.5, 0.3)
    lap = poly([(0.20, 0.10), (0.80, 0.10), (0.83, 0.52), (0.17, 0.52)])
    S(cv, lap, '#2a2e36', bv=0.012, gl=0.4, sh=0.4, ol=0.6)
    scr = poly([(0.23, 0.13), (0.77, 0.13), (0.795, 0.49), (0.205, 0.49)])

    def screen(c):
        c.fill(vgrad('#1a4a9a', '#0a1a4a', 0.13, 0.49))
        c.add('#7ac8ff', lines([((x, 0.16), (x, 0.46)) for x in np.arange(0.28, 0.75, 0.045)] + [((0.25, y), (0.77, y)) for y in np.arange(0.17, 0.47, 0.04)], 0.004) * 0.35)
        c.add('#bfe8ff', ells([(0.40, 0.25, 0.012, 0.012), (0.58, 0.33, 0.012, 0.012), (0.49, 0.41, 0.012, 0.012)]) * 0.9)
    inside(cv, scr, screen)
    cv.glow(scr, '#3a8aff', 0.05, 0.35)
    cv.over(vgrad('#3a3e48', '#1a1c22', 0.5, 0.6), poly([(0.12, 0.52), (0.88, 0.52), (0.98, 0.62), (0.02, 0.62)]))
    P = proj(0.10, 0.94, 0.30, 0.30)
    fm, tm, sm = box(cv, P, 0.0, 0.52, 0.0, 0.42, 0.0, 0.06, '#c88a48', top='#e6b06a', side='#9a6230', bevel=0.01)
    gl_ = []
    for k in range(1, 6):
        t = k / 6.0
        gl_ += [(P(0.52 * t, 0.02, 0.06), P(0.52 * t, 0.40, 0.06)), (P(0.02, 0.42 * t, 0.06), P(0.50, 0.42 * t, 0.06))]
    cv.over('#4a2a10', lines(gl_, mw(0.006, 0.003)) * tm * 0.8)
    st = {'#141418': [(1, 1), (2, 3), (4, 2), (3, 4)], '#f4f4f0': [(2, 2), (3, 1), (1, 4), (4, 4)]}
    for col, pts in st.items():
        for (i, j) in pts:
            x, y = P(0.52 * i / 6.0, 0.42 * j / 6.0, 0.06)
            S(cv, ell(x, y, 0.034, 0.022), col, bv=0.012, gl=0.7, sh=0.4, ol=0.6)
    km = knight_mask(0.80, 0.90, 0.42, d=-1)
    S(cv, km, vgrad('#3a3a44', '#0a0a0e', 0.48, 0.9), bv=0.03, gl=0.8, sh=0.45, ol=0.65)
    rim(cv, km, '#b8d4ff', -1, -0.4, 0.6, 0.008)
    D(cv, ell(0.80 - 0.42 * 0.12 * -1 - 0.06, 0.90 - 0.42 * 0.80, 0.012), '#f4f4f0', bv=0.004, gl=0.6)
    return fin(cv, 'steel')


@scene
def hz_robot_football_pitch():
    cv = Canvas(8123)
    cv.fill(vgrad('#1a3a2a', '#0e2418', 0.0, 0.3))
    P = cam((0.0, 1.6, -1.8), 0, 34, 1.0, (0.5, 0.40))
    pitch = face(P, [(-2, 0, -1), (2, 0, -1), (2, 0, 6), (-2, 0, 6)])
    cv.over(vgrad('#3a9a3a', '#2a8a30', 0.0, 1.0), pitch)
    st = []
    for z in np.arange(-1.0, 6.0, 0.5):
        st.append(face(P, [(-2, 0, z), (2, 0, z), (2, 0, z + 0.25), (-2, 0, z + 0.25)]))
    cv.over('#4aaa48', union(*st) * 0.5)
    ln = [[P(-1.4, 0, -1), P(-1.4, 0, 5.5), P(1.4, 0, 5.5), P(1.4, 0, -1)], [P(-1.4, 0, 1.6), P(1.4, 0, 1.6)],
          [P(0.5 * math.cos(a), 0, 1.6 + 0.5 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40)]]
    cv.over('#f4f4f0', lines(ln, mw(0.012, 0.004)) * 0.85)
    gx = [P(-0.35, 0, 5.5), P(-0.35, 0.3, 5.5), P(0.35, 0.3, 5.5), P(0.35, 0, 5.5)]
    S(cv, lines([gx], mw(0.012, 0.004)), '#f4f4f0', bv=0.003, sh=0.25, ol=0.5)
    cv.over('#ffffff', lines([[P(x, 0.3, 5.5), P(x, 0, 5.9)] for x in np.linspace(-0.35, 0.35, 6)], mw(0.004, 0.0015)) * 0.4)
    bx, by = 0.55, 0.80
    for (x, y, s, d) in ((0.30, 0.86, 0.40, 1), (0.78, 0.74, 0.32, -1)):
        cv.mul(blur(ell(x + 0.02, y, s * 0.25, s * 0.05), 0.01), 0.45)
        humanoid(cv, x, y, s, 'run', d, trim='#f08a2a')
    cv.mul(blur(ell(bx + 0.01, by + 0.03, 0.045, 0.014), 0.008), 0.5)
    S(cv, ell(bx, by, 0.05), rgrad(bx - 0.015, by - 0.015, 0.08, '#ffb060', '#d8501a'), bv=0.02, gl=0.6, sh=0.3, ol=0.6)
    return fin(cv, 'steel')


@scene
def hz_free_flyer_league():
    cv = Canvas(8124)
    cx, cy = 0.5, 0.48
    cv.fill(rgrad(cx, cy, 0.75, '#d8e0e8', '#6a7684'))
    for k, r in enumerate((0.70, 0.52, 0.38, 0.28, 0.21)):
        cv.over(darken('#c8d0da', 0.08 * k), ell(cx, cy, r, r * 0.92) * 0.6)
        S(cv, ring(cx, cy, r, r * 0.92, mw(0.012, 0.004)), '#8a96a4', bv=0.003, gl=0.3, sh=0.1, ol=0.35)
    spokes = [((cx + 0.17 * math.cos(a), cy + 0.155 * math.sin(a)), (cx + 0.72 * math.cos(a), cy + 0.66 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]
    cv.over('#7a8694', lines(spokes, mw(0.008, 0.003)) * 0.55)
    rails = [arcpts(cx, cy, r, r * 0.92, a - 14, a + 14, 6) for r in (0.42, 0.62) for a in (200, 340)]
    S(cv, lines(rails, mw(0.018, 0.007)), '#f2c230', bv=0.004, gl=0.5, sh=0.25, ol=0.5)
    hatch = ell(cx, cy, 0.15, 0.14)
    S(cv, hatch, '#3a4652', bv=0.02, gl=0.3, sh=0.2, ol=0.6, depth=-1)
    cv.add('#9ab8d8', ell(cx, cy, 0.10, 0.09) * 0.25)
    rx_, ry_ = 0.47, 0.52
    for (dx, dy, a) in ((-1, 0.2, 200), (1, -0.3, -20)):
        jx, jy = rx_ + dx * 0.15, ry_ + dy * 0.1
        cone = poly([(jx, jy - 0.012), (jx + dx * 0.13, jy - 0.05 + dy * 0.02), (jx + dx * 0.14, jy + 0.05 + dy * 0.02), (jx, jy + 0.012)])
        cv.over('#ffffff', blur(cone, 0.012) * 0.75)
    rob = regpoly(rx_, ry_, 0.15, 8, math.radians(22.5))
    S(cv, rob, vgrad('#7aa0c8', '#3a5a82', ry_ - 0.15, ry_ + 0.15), bv=0.02, gl=0.6, sh=0.45, ol=0.65)
    facets = regpoly(rx_, ry_, 0.085, 8, math.radians(22.5))
    D(cv, facets, '#9ab8dc', bv=0.01, gl=0.6)
    cv.over('#2a4060', lines([((rx_ + 0.085 * math.cos(math.radians(22.5 + 45 * k)), ry_ + 0.085 * math.sin(math.radians(22.5 + 45 * k))),
                               (rx_ + 0.15 * math.cos(math.radians(22.5 + 45 * k)), ry_ + 0.15 * math.sin(math.radians(22.5 + 45 * k)))) for k in range(8)], mw(0.007, 0.003)) * rob * 0.7)
    D(cv, rect(rx_ - 0.035, ry_ - 0.035, rx_ + 0.035, ry_ + 0.035), '#f2c230', bv=0.008, gl=0.6)
    glowdot(cv, rx_ + 0.06, ry_ - 0.06, 0.012, '#7aff9a', g=2.5)
    return fin(cv, 'steel')


@scene
def hz_regolith_robot_arena():
    cv = Canvas(8125)
    K.surface(cv, 'moon', 0.24, sky_body='earth', sky_pos=(0.80, 0.12, 0.075))
    P = cam((0.0, 0.9, -0.3), 0, 28, 0.9, (0.5, 0.40))
    ar = [(-1.0, 0, 0.4), (1.0, 0, 0.4), (1.0, 0, 2.6), (-1.0, 0, 2.6)]
    cv.over('#9a9a9e', face(P, ar) * 0.5)
    for (a, b) in ((0, 1), (1, 2), (2, 3), (3, 0)):
        p0, p1 = ar[a], ar[b]
        wall = face(P, [p0, p1, (p1[0], 0.18, p1[2]), (p0[0], 0.18, p0[2])])
        S(cv, wall, '#a8584a' if a in (1, 3) else '#c26a50', bv=0.004, gl=0.2, sh=0.3, ol=0.55)
        cv.over('#f2f2f0', face(P, [(p0[0], 0.15, p0[2]), (p1[0], 0.15, p1[2]), (p1[0], 0.18, p1[2]), (p0[0], 0.18, p0[2])]) * 0.85)
    texture(cv, face(P, ar), 0.25, 40)
    x, y = 0.42, 0.70
    s = 0.40
    for (dx, dy) in ((-0.12, 0.0), (0.12, 0.0)):
        S(cv, ell(x + dx * s * 2.0, y - 0.04, 0.05, 0.05), '#3a3a40', bv=0.015, gl=0.3, sh=0.4, ol=0.6)
        D(cv, ell(x + dx * s * 2.0, y - 0.04, 0.02, 0.02), '#9a9aa2')
    S(cv, rrect(x - 0.16, y - 0.17, x + 0.10, y - 0.06, 0.015), '#f2f2ee', bv=0.015, gl=0.4, sh=0.4, ol=0.6)
    S(cv, rect(x - 0.10, y - 0.21, x - 0.02, y - 0.17), '#d0d4d8', bv=0.008, gl=0.4, sh=0.2, ol=0.55)
    D(cv, rect(x - 0.13, y - 0.14, x + 0.07, y - 0.12), '#c8582a', bv=0.004)
    dx_ = x + 0.17
    drum = ell(dx_, y - 0.08, 0.075, 0.075)
    S(cv, drum, '#b84a2a', bv=0.025, gl=0.4, sh=0.4, ol=0.6)
    cv.over('#5a2010', lines([((dx_ + 0.075 * math.cos(a), y - 0.08 + 0.075 * math.sin(a)), (dx_ + 0.045 * math.cos(a + 0.4), y - 0.08 + 0.045 * math.sin(a + 0.4)))
                              for a in np.linspace(0, 2 * math.pi, 9)[:-1]], mw(0.012, 0.005)) * drum * 0.8)
    D(cv, ell(dx_, y - 0.08, 0.02), '#e8e8e4')
    S(cv, line([(x + 0.06, y - 0.12), (dx_, y - 0.08)], mw(0.02, 0.008)), '#c8ccd0', bv=0.004, sh=0.2, ol=0.5)
    for (px, py, r) in ((dx_ + 0.10, y - 0.16, 0.05), (dx_ + 0.17, y - 0.22, 0.04), (dx_ + 0.05, y - 0.20, 0.035), (dx_ + 0.22, y - 0.14, 0.03)):
        cv.over('#c8c8c4', blur(ell(px, py, r), 0.01) * 0.7)
    return fin(cv, 'steel')


# ============================================================== CS - the Stage: technologies
@scene
def hz_tech_ritual_masks():
    cv = Canvas(8201)
    K.parchment(cv, '#5a4230')
    cv.add('#d8a070', blur(ell(0.5, 0.48, 0.30, 0.40), 0.08) * 0.22)
    mx = 0.5
    mask = spoly([(mx, 0.11), (mx + 0.20, 0.15), (mx + 0.27, 0.30), (mx + 0.26, 0.50), (mx + 0.20, 0.70), (mx + 0.10, 0.85), (mx, 0.89),
                  (mx - 0.10, 0.85), (mx - 0.20, 0.70), (mx - 0.26, 0.50), (mx - 0.27, 0.30), (mx - 0.20, 0.15)], 6)
    S(cv, mask, vgrad('#f2e8d2', '#c4b28e', 0.11, 0.89), bv=0.08, depth=1.3, gl=0.3, sh=0.55, ol=0.65)
    texture(cv, mask, 0.14, 18)
    cv.over('#b8402a', union(rect(mx - 0.24, 0.235, mx + 0.24, 0.265), lines([((mx - 0.20, 0.56), (mx - 0.13, 0.70)), ((mx + 0.20, 0.56), (mx + 0.13, 0.70)),
                                                                             ((mx - 0.16, 0.30), (mx - 0.23, 0.42)), ((mx + 0.16, 0.30), (mx + 0.23, 0.42))], 0.022)) * mask * 0.75)
    D(cv, poly([(mx - 0.018, 0.40), (mx + 0.018, 0.40), (mx + 0.05, 0.60), (mx - 0.05, 0.60)]), '#e4d8bc', bv=0.02, gl=0.3)
    for ex in (mx - 0.11, mx + 0.11):
        cv.shape(ell(ex, 0.44, 0.058, 0.052), '#1a120c', bevel=0.02, depth=-1.2, gloss=0.0, shadow=0, outline=0.6, ow=0.012)
    mo = ell(mx, 0.70, 0.075, 0.034)
    cv.shape(mo, '#1a120c', bevel=0.012, depth=-1.0, gloss=0.0, shadow=0, outline=0.6, ow=0.012)
    cv.over('#efe6d0', rects([(mx - 0.055 + 0.03 * k, 0.672, mx - 0.04 + 0.03 * k, 0.69) for k in range(4)]) * mo)
    holes = ells([(mx + 0.235 * math.cos(a), 0.50 + 0.345 * math.sin(a), 0.011, 0.011) for a in np.linspace(0, 2 * math.pi, 15)[:-1]])
    cv.over('#2a1a10', holes * mask * 0.9)
    return fin(cv, 'azure')


def _puppet_mask(x, base, s, d=-1):
    """A flat leather shadow puppet in profile (wayang style), facing d. Returns (body mask, front hand)."""
    T = lambda u, v: (x + d * u * s, base - v * s)
    crown = poly(cr([T(-0.12, 0.88), T(-0.10, 1.00), T(0.0, 1.06), T(0.09, 1.02), T(0.10, 0.93), T(-0.02, 0.90), T(-0.20, 0.86), T(-0.30, 0.92),
                     T(-0.24, 0.80)], 5, True))
    head = poly(cr([T(-0.09, 0.93), T(0.06, 0.93), T(0.11, 0.88), T(0.135, 0.83), T(0.115, 0.81), T(0.125, 0.775), T(0.09, 0.72), T(-0.04, 0.70),
                    T(-0.11, 0.79)], 4, True))
    neck = poly([T(-0.05, 0.73), T(0.03, 0.73), T(0.03, 0.66), T(-0.06, 0.66)])
    torso = poly([T(-0.11, 0.68), T(0.07, 0.68), T(0.04, 0.47), T(-0.07, 0.45)])
    skirt = poly([T(-0.09, 0.49), T(0.06, 0.49), T(0.19, 0.18), T(0.06, 0.06), T(-0.17, 0.06), T(-0.24, 0.22)])
    legs = union(line([T(-0.06, 0.10), T(-0.12, 0.0)], s * 0.045), line([T(0.02, 0.10), T(0.13, 0.0)], s * 0.045))
    arm_b = line([T(-0.09, 0.64), T(-0.18, 0.44), T(-0.10, 0.24)], s * 0.04)
    hand = T(0.44, 0.44)
    arm_f = line([T(0.04, 0.64), T(0.27, 0.56), hand], s * 0.04)
    return union(crown, head, neck, torso, skirt, legs, arm_b, arm_f), hand


def lace_dots(x0, y0, x1, y1, step, r):
    """A diamond grid of small holes (the punched lace of a shadow puppet)."""
    return ells([(x + (step / 2 if int(round((y - y0) / step)) % 2 else 0), y, r, r * 1.4)
                 for x in np.arange(x0, x1, step) for y in np.arange(y0, y1, step)])


@scene
def hz_tech_puppetry():
    cv = Canvas(8202)
    cv.fill(rgrad(0.46, 0.40, 0.85, '#ffe4a0', '#a0480e'))
    cv.add('#fff4d0', blur(ell(0.42, 0.36, 0.22, 0.25), 0.06) * 0.35)
    x, b, s = 0.53, 0.88, 0.78
    T = lambda u, v: (x - u * s, b - v * s)
    body, hand = _puppet_mask(x, b, s, d=-1)
    lace = lace_dots(0.30, 0.42, 0.80, 0.86, 0.034, 0.008) * poly([T(-0.12, 0.66), T(0.08, 0.66), T(0.17, 0.18), T(0.06, 0.08), T(-0.16, 0.08), T(-0.22, 0.22)])
    S(cv, line([T(-0.02, 1.0), (T(0, 0)[0] + 0.01, 0.99)], 0.026), '#c89040', bv=0.008, gl=0.6, sh=0.4, ol=0.6)
    S(cv, line([hand, (hand[0] + 0.06, 0.99)], 0.014), '#c89040', bv=0.004, gl=0.6, sh=0.3, ol=0.55)
    S(cv, sub(body, lace), vgrad('#7a4420', '#3a1e0c', 0.2, 0.9), bv=0.012, gl=0.35, sh=0.45, ol=0.65)
    face_ = poly(cr([T(-0.09, 0.93), T(0.06, 0.93), T(0.11, 0.88), T(0.135, 0.83), T(0.115, 0.81), T(0.125, 0.775), T(0.09, 0.72), T(-0.04, 0.70),
                     T(-0.11, 0.79)], 4, True))
    cv.over('#f0d49a', face_ * 0.95)
    cv.over('#f2c040', lines([(T(-0.11, 0.66), T(0.07, 0.66)), (T(-0.09, 0.48), T(0.06, 0.48)), (T(-0.17, 0.07), T(0.07, 0.07))], 0.014) * body * 0.9)
    cv.over('#c8302a', poly(cr([T(-0.12, 0.88), T(-0.10, 1.00), T(0.0, 1.06), T(0.09, 1.02), T(0.10, 0.93), T(-0.02, 0.90)], 4, True)) * body * 0.85)
    cv.over('#f2c040', lines([(T(-0.11, 0.92), T(0.10, 0.94))], 0.012) * body * 0.9)
    cv.over('#1a0e06', union(ell(*T(0.06, 0.85), 0.012, 0.008), line([T(0.03, 0.875), T(0.09, 0.87)], 0.006)))
    return fin(cv, 'azure')


def _wagon(cv, cx, base, s, upper='heaven', lower='stage', wood='#6a4226', red='#b82a26', gold='#e8b83a'):
    """A medieval pageant wagon: big wheels, a stage below, a Heaven (or a canopy) above. s = width."""
    w = s
    x0, x1 = cx - w / 2, cx + w / 2
    deck = base - s * 0.22
    for wx in (x0 + w * 0.2, x1 - w * 0.2):
        r_ = s * 0.17
        S(cv, ring(wx, base - r_, r_, r_, s * 0.035), wood, bv=s * 0.012, gl=0.3, sh=0.4, ol=0.6)
        S(cv, lines([((wx + r_ * math.cos(a), base - r_ + r_ * math.sin(a)), (wx - r_ * math.cos(a), base - r_ - r_ * math.sin(a)))
                     for a in np.linspace(0, math.pi, 5)[:-1]], max(0.004, s * 0.022)), wood, bv=0.003, gl=0.3, sh=0.2, ol=0.5)
        S(cv, ell(wx, base - r_, s * 0.035), darken(wood, 0.3), bv=0.004, sh=0.1, ol=0.5)
    S(cv, rect(x0, deck - s * 0.04, x1, deck + s * 0.03), wood, bv=s * 0.012, gl=0.25, sh=0.4, ol=0.6)
    cv.over(gold, rect(x0, deck - s * 0.012, x1, deck + s * 0.0) * 0.8)
    sy0, sy1 = deck - s * 0.42, deck - s * 0.04
    stage = rect(x0 + s * 0.04, sy0, x1 - s * 0.04, sy1)
    if lower == 'stage':
        S(cv, stage, '#2a1610', bv=s * 0.01, sh=0, ol=0.5, depth=-1)
        for sx in (-1, 1):
            cv.over(red, poly([(cx + sx * (w / 2 - s * 0.04), sy0), (cx + sx * (w / 2 - s * 0.04), sy1), (cx + sx * w * 0.32, sy1),
                               (cx + sx * w * 0.36, sy0 + s * 0.12), (cx + sx * w * 0.30, sy0)]) * 0.95)
    for px in (x0 + s * 0.04, x1 - s * 0.04):
        S(cv, rect(px - s * 0.025, deck - s * 0.86, px + s * 0.025, deck - s * 0.03), gold, bv=s * 0.01, gl=0.6, sh=0.3, ol=0.55)
    hy0, hy1 = deck - s * 0.84, deck - s * 0.44
    S(cv, rect(x0, hy1, x1, hy1 + s * 0.04), wood, bv=s * 0.01, gl=0.3, sh=0.3, ol=0.55)
    if upper == 'heaven':
        hv = rect(x0 + s * 0.06, hy0, x1 - s * 0.06, hy1)
        S(cv, hv, vgrad('#2a4ab8', '#14286a', hy0, hy1), bv=s * 0.01, gl=0.3, sh=0.2, ol=0.5)
        st = union(*[star(x0 + s * 0.06 + (x1 - x0 - s * 0.12) * u, hy0 + (hy1 - hy0) * v, s * 0.04, 5, 0.42)
                     for (u, v) in ((0.15, 0.25), (0.45, 0.2), (0.78, 0.3), (0.3, 0.62), (0.62, 0.68), (0.9, 0.7), (0.1, 0.8))])
        D(cv, st * hv, '#ffd84a', bv=0.003, gl=0.7)
        cv.add('#ffe8a0', blur(hv, 0.02) * 0.1)
    scal = poly([(x0 - s * 0.05, hy0 - s * 0.02)] + [(x0 - s * 0.05 + (w + s * 0.1) * t, hy0 + s * (0.05 if i % 2 else 0.02)) for i, t in enumerate(np.linspace(0, 1, 13))] +
                [(x1 + s * 0.05, hy0 - s * 0.02), (cx, hy0 - s * 0.18)])
    S(cv, scal, red, bv=s * 0.02, gl=0.35, sh=0.35, ol=0.6)
    cv.over(gold, line([(x0 - s * 0.03, hy0 - s * 0.01), (cx, hy0 - s * 0.16), (x1 + s * 0.03, hy0 - s * 0.01)], max(0.005, s * 0.02)) * 0.8)
    return (x0 + s * 0.04, sy0, x1 - s * 0.04, sy1)


@scene
def hz_tech_mystery_plays():
    cv = Canvas(8203)
    K.parchment(cv, '#e2cc98')
    cv.mul(blur(ell(0.5, 0.88, 0.40, 0.04), 0.02), 0.4)
    _wagon(cv, 0.5, 0.89, 0.74)
    return fin(cv, 'azure')


def _street_scene(c, x0, y0, x1, y1, vx, vy, sky=('#7ab0e0', '#f0dcb0'), wall='#d8c8a8', dark='#a89878', floor='#b8a888'):
    """A street of facades in steep perspective inside the box (x0, y0)-(x1, y1), running to (vx, vy)."""
    c.fill(vgrad(sky[0], sky[1], y0, vy))
    c.over(floor, poly([(x0 - 0.2, y1 + 0.05), (x1 + 0.2, y1 + 0.05), (vx + 0.01, vy), (vx - 0.01, vy)]))
    c.over(darken(floor, 0.2), lines([((vx, vy), (vx + (x - vx) * 3, y1 + 0.3)) for x in np.linspace(x0, x1, 7)], mw(0.006, 0.002)) * 0.4)
    for sx in (-1, 1):
        ex = x0 if sx < 0 else x1
        n = 5
        for k in range(n):
            t0, t1 = k / float(n), (k + 1) / float(n)
            f0, f1 = 1 - t0 * 0.85, 1 - t1 * 0.85
            xa, xb = vx + (ex - vx) * f0, vx + (ex - vx) * f1
            top_a, top_b = vy + (y0 + 0.02 * k - vy) * f0, vy + (y0 + 0.02 * k - vy) * f1
            bot_a, bot_b = vy + (y1 - vy) * f0, vy + (y1 - vy) * f1
            col = wall if k % 2 == 0 else dark
            c.over(col, poly([(xa, top_a), (xb, top_b), (xb, bot_b), (xa, bot_a)]))
            c.over(darken(col, 0.4), line([(xb, top_b), (xb, bot_b)], mw(0.006, 0.002)) * 0.6)
            for wy in (0.35, 0.65):
                p0 = (xa + (xb - xa) * 0.3, top_a + (bot_a - top_a) * wy)
                p1 = (xa + (xb - xa) * 0.7, top_b + (bot_b - top_b) * wy)
                c.over('#3a2a1e', line([p0, p1], max(0.003, abs(bot_a - top_a) * 0.12)) * 0.7)


@scene
def hz_tech_stagecraft():
    cv = Canvas(8204)
    K.parchment(cv, '#d8c49a')
    gold = '#e8b438'
    op = union(rect(0.20, 0.34, 0.80, 0.90), ell(0.5, 0.34, 0.30, 0.16))
    inside(cv, op, lambda c: _street_scene(c, 0.20, 0.22, 0.80, 0.90, 0.5, 0.58, wall='#c8c0b0', dark='#9a948a', floor='#a8a090'))
    fr = sub(union(rect(0.10, 0.12, 0.90, 0.93), ell(0.5, 0.20, 0.42, 0.14)), op)
    S(cv, fr, agrad('#ffe08a', '#9a6a14', 60), bv=0.035, gl=0.7, sh=0.5, ol=0.65)
    D(cv, sub(union(rect(0.17, 0.32, 0.83, 0.92), ell(0.5, 0.32, 0.33, 0.18)), op), '#b07a18', bv=0.01, gl=0.5)
    red = '#c01e26'
    val = poly([(0.18, 0.16)] + [(0.18 + 0.64 * t, 0.30 + (0.035 if i % 2 else 0.0) - 0.08 * math.sin(math.pi * t)) for i, t in enumerate(np.linspace(0, 1, 9))] + [(0.82, 0.16)])
    S(cv, val * op + val * 0, red, bv=0.02, gl=0.4, sh=0.45, ol=0.6)
    for sx in (-1, 1):
        cur = poly(cr([(0.5 + sx * 0.32, 0.18), (0.5 + sx * 0.32, 0.86), (0.5 + sx * 0.25, 0.86), (0.5 + sx * 0.24, 0.55), (0.5 + sx * 0.17, 0.26)], 5, True))
        S(cv, cur * op, vgrad('#e0343a', '#7a0e14', 0.2, 0.9), bv=0.02, gl=0.35, sh=0.45, ol=0.6)
        cv.mul(lines([((0.5 + sx * (0.30 - 0.025 * k), 0.24), (0.5 + sx * (0.30 - 0.02 * k), 0.84)) for k in range(3)], 0.008) * cur * op, 0.35)
        S(cv, ell(0.5 + sx * 0.25, 0.55, 0.03, 0.02), gold, bv=0.006, gl=0.7, sh=0.3, ol=0.5)
    S(cv, poly([(0.43, 0.10), (0.57, 0.10), (0.54, 0.05), (0.5, 0.025), (0.46, 0.05)]), gold, bv=0.012, gl=0.7, sh=0.3, ol=0.6)
    return fin(cv, 'azure')


@scene
def hz_tech_variety_theatre():
    cv = Canvas(8205)
    folds = (np.sin(XN * 34) * 0.5 + 0.5)[..., None]
    cv.fill(np.clip(vgrad('#8a1a1e', '#3a080a', 0.0, 0.75) * (0.75 + 0.45 * folds), 0, 1))
    S(cv, rect(XMIN, 0.70, XMAX, 1.1), vgrad('#7a4a2a', '#3a2010', 0.70, 1.0), bv=0.004, gl=0.2, sh=0.4, ol=0.5)
    cv.over('#2a1608', lines([((x, 0.70), (x * 1.3 - 0.15, 1.0)) for x in np.arange(0.0, 1.05, 0.1)], 0.006) * band(0.70, 1.1) * 0.5)
    S(cv, rect(XMIN, 0.78, XMAX, 0.82), '#e8b838', bv=0.008, gl=0.6, sh=0.3, ol=0.55)
    for x in np.arange(0.10, 0.95, 0.12):
        cv.glow(ell(x, 0.775, 0.03, 0.02), '#ffd890', 0.06, 0.8)
        S(cv, ell(x, 0.79, 0.045, 0.03) * band(-1, 0.79), '#2a2a2e', bv=0.008, gl=0.4, sh=0.2, ol=0.55)
        cv.add('#fff4d0', ell(x, 0.775, 0.022, 0.01, soft=1.0))
    cv.add('#ffd890', blur(rect(XMIN, 0.30, XMAX, 0.78), 0.06) * np.clip((YN - 0.3) / 0.48, 0, 1) * 0.35)
    for x0 in (0.0, 0.88):
        S(cv, rect(x0, 0.0, x0 + 0.12, 0.70), agrad('#ffe08a', '#9a6a14', 60), bv=0.02, gl=0.6, sh=0.4, ol=0.6)
    pts = [(0.31, 0.47), (0.50, 0.25), (0.69, 0.47)]
    cv.add('#ffffff', lines([arcpts(0.5, 0.52, 0.19, 0.27, 205, 335, 12)], 0.006) * 0.25)
    for (x, y), c in zip(pts, ('#e8282a', '#f2c82a', '#f4f4ee')):
        S(cv, ell(x, y, 0.072), rgrad(x - 0.025, y - 0.03, 0.12, lighten(c, 0.35), darken(c, 0.3)), bv=0.03, gl=0.7, sh=0.4, ol=0.6)
    return fin(cv, 'azure')


@scene
def hz_tech_immersive_cinema():
    cv = Canvas(8206)
    cv.fill(vgrad('#04081c', '#0e1838'))
    top = lambda x: 0.12 + 0.10 * (1 - ((x - 0.5) / 0.55) ** 2)
    bot = lambda x: 0.70 - 0.12 * (1 - ((x - 0.5) / 0.55) ** 2)
    xs = np.linspace(-0.08, 1.08, 40)
    scr = poly([(x, top(x) - 0.12 * ((x - 0.5) / 0.55) ** 2) for x in xs] + [(x, bot(x) + 0.12 * ((x - 0.5) / 0.55) ** 2) for x in xs[::-1]])

    def land(c):
        c.fill(vgrad('#3a8ae8', '#c8e4fa', 0.0, 0.5))
        c.over('#8a9ab8', poly([(XMIN, 0.52)] + [(x, 0.40 - 0.10 * abs(math.sin(x * 7.0)) - 0.05 * math.sin(x * 17)) for x in np.linspace(XMIN, XMAX, 50)] + [(XMAX, 0.52)]))
        c.over('#f4f8fc', poly([(XMIN, 0.52)] + [(x, 0.40 - 0.10 * abs(math.sin(x * 7.0)) - 0.05 * math.sin(x * 17)) for x in np.linspace(XMIN, XMAX, 50)] + [(XMAX, 0.52)]) *
               np.clip((0.40 - YN) / 0.05, 0, 1))
        c.over(vgrad('#5aa04a', '#2a6a2a', 0.48, 0.8), band(0.50, 1.0))
        c.over('#3a8ac8', poly([(0.30, 0.80), (0.46, 0.52), (0.54, 0.52), (0.72, 0.80)]))
    inside(cv, scr, land)
    cv.glow(scr, '#bfe0ff', 0.06, 0.5)
    S(cv, sub(blur(scr, 0.004) * 0 + np.clip(blur(scr, 0.01) * 2.5, 0, 1), scr), '#1a2030', bv=0.004, sh=0, ol=0.4)
    for k, (y, h) in enumerate(((0.70, 0.08), (0.78, 0.10), (0.88, 0.12))):
        n = 7 + k
        w = 1.2 / n
        seats = rrects = [(XMIN + 0.02 + i * w + (w * 0.5 if k % 2 else 0), y, XMIN + 0.02 + (i + 0.82) * w + (w * 0.5 if k % 2 else 0), y + h) for i in range(n + 2)]
        m = Z()
        for (a, b, c_, d_) in seats:
            m = union(m, rrect(a, b, c_, d_, 0.02))
        S(cv, m, vgrad('#c0242a', '#5a0c10', y, y + h), bv=0.02, gl=0.35, sh=0.45, ol=0.65)
        cv.add('#bfe0ff', m * np.clip((y + 0.03 - YN) / 0.03, 0, 1) * 0.35)
    return fin(cv, 'azure')


# ============================================================== CS - buildings and wonders
@scene
def hz_mask_dance_ground():
    cv = Canvas(8211)
    K.sky(cv, 'dusk', ground='#5a3a22', horizon=0.86, clouds=0.25)
    cv.glow(ell(0.5, 0.95, 0.4, 0.1), '#ff8a2a', 0.12, 0.6)
    fx = 0.5
    fan = []
    cols = ['#1a1a1a', '#f2eee6', '#c8302a', '#1a1a1a', '#f2eee6', '#c8302a', '#1a1a1a']
    for i, a in enumerate(np.linspace(-150, -30, 7)):
        r_ = math.radians(a)
        p0 = (fx + 0.05 * math.cos(r_), 0.25 + 0.05 * math.sin(r_))
        fan.append((leafpts(fx + 0.17 * math.cos(r_), 0.25 + 0.17 * math.sin(r_), 0.22, 0.07, a), cols[i]))
    for pts, c in fan:
        S(cv, poly(pts), c, bv=0.012, gl=0.3, sh=0.35, ol=0.6)
    fr = []
    for x in np.linspace(fx - 0.16, fx + 0.16, 15):
        fr.append([(x, 0.66), (x + (x - fx) * 0.45, 0.92)])
    S(cv, lines(fr, 0.026), '#e2c068', bv=0.006, gl=0.3, sh=0.4, ol=0.55)
    cv.over('#9a7a2a', lines([[(x + 0.006, 0.68), (x + 0.006 + (x - fx) * 0.45, 0.92)] for x in np.linspace(fx - 0.16, fx + 0.16, 15)], 0.006) * 0.6)
    m = spoly([(fx, 0.17), (fx + 0.12, 0.21), (fx + 0.14, 0.40), (fx + 0.11, 0.60), (fx + 0.05, 0.72), (fx, 0.74), (fx - 0.05, 0.72),
               (fx - 0.11, 0.60), (fx - 0.14, 0.40), (fx - 0.12, 0.21)], 6)
    S(cv, m, vgrad('#5a3a22', '#2a1a0e', 0.17, 0.74), bv=0.05, depth=1.4, gl=0.45, sh=0.5, ol=0.65)
    cv.over('#f4f0e6', union(rect(fx - 0.11, 0.255, fx + 0.11, 0.285), poly([(fx - 0.014, 0.30), (fx + 0.014, 0.30), (fx + 0.022, 0.55), (fx - 0.022, 0.55)]),
                            lines([((fx - 0.10, 0.48), (fx - 0.04, 0.58)), ((fx + 0.10, 0.48), (fx + 0.04, 0.58))], 0.014)) * m * 0.9)
    for ex in (fx - 0.06, fx + 0.06):
        cv.over('#f4f0e6', ellp(ex, 0.39, 0.05, 0.03, 0) * 0.9)
        cv.shape(ellp(ex, 0.39, 0.032, 0.012, 0), '#0e0a06', bevel=0.004, depth=-1, gloss=0, shadow=0, outline=0.5, ow=0.008)
    cv.shape(ell(fx, 0.645, 0.03, 0.02), '#0e0a06', bevel=0.004, depth=-1, gloss=0, shadow=0, outline=0.5, ow=0.008)
    return fin(cv, 'bronze')


@scene
def hz_shadow_theatre():
    cv = Canvas(8212)
    cv.fill(vgrad('#120c08', '#2a1a0e'))
    scr = rect(0.12, 0.10, 0.88, 0.70)
    cv.over(rgrad(0.52, 0.42, 0.55, '#fff8e8', '#e8c890'), scr)
    body, hand = _puppet_mask(0.47, 0.70, 0.58, d=1)
    lace = lace_dots(0.30, 0.40, 0.75, 0.70, 0.03, 0.007) * rect(0.0, 0.42, 1.0, 0.70)
    sm = blur(sub(body, lace * 0.9), 0.004)
    cv.over('#0e0a08', sm * scr * 0.95)
    cv.over('#0e0a08', line([(0.46, 0.16), (0.465, 0.74)], 0.012) * scr * 0.9)
    S(cv, sub(rect(0.09, 0.07, 0.91, 0.73), scr), '#6a1e14', bv=0.012, gl=0.3, sh=0.4, ol=0.6)
    cv.over('#e8b83a', sub(rect(0.105, 0.085, 0.895, 0.715), rect(0.115, 0.095, 0.885, 0.705)) * 0.8)
    S(cv, rrect(0.06, 0.70, 0.94, 0.78, 0.035), '#6a7a3a', bv=0.02, gl=0.3, sh=0.4, ol=0.6)
    cv.over('#4a5a24', lines([((x, 0.71), (x + 0.03, 0.77)) for x in np.arange(0.08, 0.92, 0.06)], 0.006) * 0.5)
    lx, ly = 0.66, 0.86
    S(cv, poly([(lx - 0.06, ly), (lx + 0.06, ly), (lx + 0.03, ly + 0.05), (lx - 0.03, ly + 0.05)]), '#c8902a', bv=0.01, gl=0.6, sh=0.4, ol=0.6)
    S(cv, ell(lx, ly, 0.065, 0.02), '#e8b83a', bv=0.008, gl=0.7, sh=0.2, ol=0.55)
    flame_s(cv, lx + 0.04, ly - 0.01, 0.10, glow=0.9)
    return fin(cv, 'bronze')


@scene
def hz_water_puppet_pavilion():
    cv = Canvas(8213)
    K.sky(cv, 'dusk', horizon=0.62, clouds=0.25)
    K.sea(cv, '#2a7a5a', 0.62, waves=0.35)
    red, gold = '#b82a22', '#e8b83a'
    P = proj(0.30, 0.66, 0.0, 0.0)
    S(cv, rect(0.26, 0.58, 0.96, 0.66), '#7a4a2a', bv=0.006, sh=0.3, ol=0.55)
    S(cv, rects([(x, 0.60, x + 0.02, 0.68) for x in (0.30, 0.50, 0.70, 0.90)]), '#4a2a14', bv=0.003, sh=0.2, ol=0.5)
    scr = rect(0.33, 0.36, 0.90, 0.58)
    S(cv, scr, '#d8b860', bv=0.006, gl=0.2, sh=0.3, ol=0.55)
    cv.over('#8a6a28', lines([((x, 0.36), (x, 0.58)) for x in np.arange(0.345, 0.90, 0.022)], mw(0.006, 0.0025)) * 0.7)
    S(cv, rects([(0.31, 0.34, 0.345, 0.60), (0.885, 0.34, 0.92, 0.60)]), red, bv=0.008, gl=0.4, sh=0.3, ol=0.55)
    for (y0, y1, x0, x1) in ((0.26, 0.36, 0.22, 1.02), (0.12, 0.22, 0.36, 0.86)):
        roof = poly(cr([(x0, y1), (x0 + 0.04, y1 - 0.03), (x0 + 0.12, y0 + 0.03), (x1 - 0.12, y0 + 0.03), (x1 - 0.04, y1 - 0.03), (x1, y1),
                        (x1 - 0.03, y1 + 0.02), (x0 + 0.03, y1 + 0.02)], 4, True))
        S(cv, roof, vgrad('#c8342a', '#7a1a14', y0, y1), bv=0.02, gl=0.4, sh=0.4, ol=0.6)
        cv.over('#5a0e0a', lines([((x, y0 + 0.04), (x - 0.01, y1)) for x in np.arange(x0 + 0.1, x1 - 0.08, 0.035)], 0.004) * roof * 0.4)
        S(cv, rect(x0 + 0.12, y0 + 0.01, x1 - 0.12, y0 + 0.035), gold, bv=0.006, gl=0.6, sh=0.2, ol=0.5)
    S(cv, rect(0.40, 0.22, 0.82, 0.26), red, bv=0.006, gl=0.3, sh=0.3, ol=0.5)
    for x in (0.38, 0.84):
        S(cv, poly([(x - 0.03, 0.13), (x, 0.06), (x + 0.03, 0.13)]), gold, bv=0.006, gl=0.6, sh=0.2, ol=0.5)
    # the laughing boy puppet rising from the water
    px_, pb = 0.20, 0.80
    cv.add('#c8f0e0', (ring(px_, pb, 0.13, 0.03, 0.008) + ring(px_, pb, 0.19, 0.045, 0.006)) * 0.45)
    S(cv, poly([(px_ - 0.09, pb), (px_ - 0.08, pb - 0.20), (px_ + 0.08, pb - 0.20), (px_ + 0.09, pb)]), '#f0b070', bv=0.03, gl=0.6, sh=0.35, ol=0.6)
    S(cv, ell(px_, pb - 0.08, 0.075, 0.07), '#f4c080', bv=0.03, gl=0.6, sh=0, ol=0.5)
    S(cv, rect(px_ - 0.09, pb - 0.05, px_ + 0.09, pb), red, bv=0.01, gl=0.5, sh=0, ol=0.5)
    for sx in (-1, 1):
        S(cv, line([(px_ + sx * 0.07, pb - 0.18), (px_ + sx * 0.14, pb - 0.24)], 0.04), '#f0b070', bv=0.01, gl=0.6, sh=0.3, ol=0.6)
    hx, hy = px_, pb - 0.29
    S(cv, ell(hx, hy, 0.085, 0.08), '#f6c88a', bv=0.03, gl=0.7, sh=0.3, ol=0.6)
    S(cv, ell(hx, hy - 0.085, 0.022, 0.02), '#1a1210', bv=0.006, gl=0.6, sh=0, ol=0.5)
    cv.over('#1a1210', union(arc(hx - 0.03, hy - 0.01, 0.018, 0.012, 200, 340, 0.008), arc(hx + 0.03, hy - 0.01, 0.018, 0.012, 200, 340, 0.008)))
    cv.over('#7a1a14', ell(hx, hy + 0.03, 0.035, 0.022) * band(hy + 0.025, 1))
    cv.over('#ff8a7a', ells([(hx - 0.05, hy + 0.02, 0.016, 0.01), (hx + 0.05, hy + 0.02, 0.016, 0.01)]) * 0.5)
    return fin(cv, 'bronze')


@scene
def hz_pageant_house():
    cv = Canvas(8214)
    K.sky(cv, 'day', ground='#8a8478', horizon=0.86, clouds=0.4)
    oak, oakd = '#9a8264', '#6a5640'
    body = rect(0.18, 0.30, 0.82, 0.88)
    S(cv, body, oak, bv=0.008, gl=0.15, sh=0.35, ol=0.6)
    cv.over(oakd, lines([((x, 0.30), (x, 0.88)) for x in np.arange(0.20, 0.82, 0.04)], mw(0.006, 0.0025)) * body * 0.7)
    texture(cv, body, 0.15, 30)
    S(cv, poly([(0.12, 0.32), (0.5, 0.06), (0.88, 0.32)]), '#5a4a3e', bv=0.02, gl=0.2, sh=0.35, ol=0.6)
    cv.over('#3a2e24', lines([((0.5, 0.07), (0.5 + k * 0.08, 0.32)) for k in range(-4, 5)], 0.004) * 0.3)
    door = rect(0.30, 0.40, 0.70, 0.88)
    cv.over('#140c08', door)
    _wagon(cv, 0.5, 0.92, 0.36)
    cv.mul(door * vgrad('#000000', '#000000') [..., 0] * 0.0 + door * np.clip((0.70 - YN) / 0.3, 0, 1) * 0.4, 1.0)
    for sx in (-1, 1):
        lf = poly([(0.5 + sx * 0.20, 0.40), (0.5 + sx * 0.33, 0.43), (0.5 + sx * 0.33, 0.90), (0.5 + sx * 0.20, 0.88)])
        S(cv, lf, oak, bv=0.008, gl=0.2, sh=0.35, ol=0.6)
        cv.over(oakd, lines([((0.5 + sx * (0.20 + 0.13 * t), 0.40 + 0.03 * t), (0.5 + sx * (0.20 + 0.13 * t), 0.88 + 0.02 * t)) for t in np.linspace(0.2, 0.8, 4)], mw(0.006, 0.0025)) * lf * 0.7)
        S(cv, line([(0.5 + sx * 0.21, 0.52), (0.5 + sx * 0.32, 0.545)], mw(0.014, 0.006)), '#2a2420', bv=0.003, gl=0.4, sh=0.1, ol=0.4)
    return fin(cv, 'bronze')


@scene
def hz_noh_stage():
    cv = Canvas(8215)
    cv.fill(vgrad('#2a3a3a', '#141c1c'))
    K.hills(cv, 0.42, '#1e3a2a', 0.05)
    cv.over(vgrad('#e8e4d8', '#b8b4a8', 0.80, 1.0), band(0.82, 1.1))
    cv.over('#9a968a', ells([(x, y, 0.004, 0.003) for x in np.arange(0.0, 1.0, 0.02) for y in np.arange(0.84, 1.0, 0.025)]) * 0.5)
    cyp, cypd = '#e6cc98', '#b8985c'
    S(cv, rect(0.20, 0.30, 0.86, 0.70), '#d8bc86', bv=0.006, sh=0.3, ol=0.55)

    def pine_wall(c):
        c.fill(vgrad('#e8d2a0', '#d4b880', 0.3, 0.7))
        tr = sline([(0.52, 0.70), (0.50, 0.55), (0.56, 0.42)], 0.05)
        c.over('#6a4a2a', tr)
        for (x, y, w) in ((0.40, 0.42, 0.18), (0.62, 0.38, 0.20), (0.50, 0.34, 0.16), (0.72, 0.48, 0.12), (0.32, 0.52, 0.12)):
            c.over('#2e6a34', ell(x, y, w, w * 0.32))
            c.over('#4a8a44', ell(x - 0.02, y - 0.01, w * 0.8, w * 0.18) * 0.8)
    inside(cv, rect(0.21, 0.31, 0.85, 0.69), pine_wall)
    S(cv, poly([(0.10, 0.70), (0.92, 0.70), (0.96, 0.78), (0.06, 0.78)]), vgrad('#f2dcac', '#d8bc86', 0.70, 0.78), bv=0.006, gl=0.3, sh=0.4, ol=0.6)
    S(cv, rect(0.06, 0.78, 0.96, 0.82), cypd, bv=0.004, sh=0.3, ol=0.55)
    cv.over('#1a1410', rect(0.06, 0.82, 0.96, 0.84) * 0.6)
    S(cv, poly([(-0.1, 0.60), (0.12, 0.62), (0.12, 0.66), (-0.1, 0.64)]), cyp, bv=0.004, sh=0.3, ol=0.5)
    S(cv, lines([((-0.1, 0.56), (0.12, 0.58))], mw(0.01, 0.004)), cypd, bv=0.003, sh=0.2, ol=0.5)
    for x in (0.12, 0.90):
        S(cv, rect(x - 0.016, 0.30, x + 0.016, 0.79), cyp, bv=0.008, gl=0.3, sh=0.35, ol=0.6)
    for x in (0.24, 0.80):
        S(cv, rect(x - 0.012, 0.30, x + 0.012, 0.71), darken(cyp, 0.1), bv=0.006, gl=0.3, sh=0.3, ol=0.55)
    roof = poly(cr([(0.0, 0.33), (0.08, 0.27), (0.24, 0.18), (0.5, 0.08), (0.76, 0.18), (0.92, 0.27), (1.0, 0.33), (0.94, 0.34), (0.5, 0.30), (0.06, 0.34)], 4, True))
    S(cv, roof, vgrad('#4a4440', '#262220', 0.08, 0.34), bv=0.025, gl=0.3, sh=0.45, ol=0.65)
    cv.over('#5a544e', lines([((0.5 + k * 0.06, 0.10), (0.5 + k * 0.12, 0.32)) for k in range(-7, 8)], 0.004) * roof * 0.5)
    S(cv, poly([(0.40, 0.25), (0.5, 0.13), (0.60, 0.25)]), '#f2ecd8', bv=0.008, gl=0.3, sh=0.2, ol=0.55)
    cv.over('#c8a040', ring(0.5, 0.21, 0.022, 0.022, 0.008) * 0.9)
    S(cv, rect(0.10, 0.30, 0.92, 0.33), cypd, bv=0.006, gl=0.3, sh=0.3, ol=0.55)
    return fin(cv, 'bronze')


@scene
def hz_scene_painters_loft():
    cv = Canvas(8216)
    K.interior(cv, '#2a1c12', '#6a4a2e', 0.5, 0.3)
    beams = lines([((XMIN, 0.06), (XMAX, 0.06)), ((0.0, 0.02), (0.3, 0.32)), ((1.0, 0.02), (0.7, 0.32))], 0.04)
    S(cv, beams, '#4a2e18', bv=0.01, gl=0.2, sh=0.3, ol=0.55)
    cloth = rect(0.10, 0.14, 0.90, 0.74)

    def paint(c):
        _street_scene(c, 0.10, 0.10, 0.90, 0.78, 0.46, 0.44, sky=('#6aa4e0', '#e8dcc0'), wall='#d8a85a', dark='#b88a48', floor='#a89070')
        c.over('#efe6d2', poly([(0.62, 0.74), (0.90, 0.42), (0.90, 0.74)]))
        c.over('#c8b898', lines([((0.62, 0.74), (0.90, 0.42))], 0.006) * 0.6)
    inside(cv, cloth, paint)
    S(cv, sub(rect(0.07, 0.11, 0.93, 0.77), cloth), '#7a5230', bv=0.01, gl=0.2, sh=0.45, ol=0.6)
    S(cv, rects([(0.07, 0.11, 0.10, 0.96), (0.90, 0.11, 0.93, 0.96)]), '#7a5230', bv=0.01, gl=0.2, sh=0.4, ol=0.6)
    cv.over(vgrad('#5a3a22', '#3a2414', 0.77, 1.0), rect(0.10, 0.77, 0.90, 1.1))
    pot = union(rect(0.22, 0.80, 0.38, 0.92), ell(0.30, 0.92, 0.08, 0.025))
    S(cv, pot, '#8a8a90', bv=0.02, gl=0.5, sh=0.45, ol=0.6)
    S(cv, ell(0.30, 0.80, 0.08, 0.025), '#d89a3a', bv=0.006, gl=0.5, sh=0, ol=0.5)
    cv.over('#d89a3a', poly([(0.24, 0.80), (0.26, 0.86), (0.28, 0.80)]) * 0.9)
    S(cv, line([(0.44, 0.96), (0.80, 0.40)], 0.022), '#c89a5a', bv=0.006, gl=0.4, sh=0.45, ol=0.6)
    S(cv, poly([(0.78, 0.43), (0.83, 0.36), (0.86, 0.38), (0.81, 0.45)]), '#c8a070', bv=0.006, gl=0.3, sh=0.3, ol=0.55)
    S(cv, poly([(0.83, 0.36), (0.89, 0.28), (0.92, 0.30), (0.86, 0.38)]), '#d89a3a', bv=0.008, gl=0.3, sh=0.3, ol=0.55)
    return fin(cv, 'bronze')


def _olimpico_front(cv, x0, x1, y0, y1, k=1.0, statues=True):
    """The sculpted scaenae frons of the Teatro Olimpico between x0..x1, y0 (top) .. y1 (stage). Returns arch masks."""
    stone, stucco, gold = '#d8b888', '#f2ead8', '#e0b040'
    w = x1 - x0
    S(cv, rect(x0, y0, x1, y1), vgrad('#e2c698', '#c8a474', y0, y1), bv=0.004, gl=0.1, sh=0.3, ol=0.5)
    h = y1 - y0
    ys = [y0, y0 + h * 0.10, y0 + h * 0.42, y0 + h * 0.50, y1]
    for (ya, yb) in ((ys[0], ys[1]), (ys[2], ys[3])):
        S(cv, rect(x0 - w * 0.01, ya, x1 + w * 0.01, yb), stucco, bv=0.004 * k, gl=0.3, sh=0.25, ol=0.5)
        cv.over(gold, lines([((x0, ya + (yb - ya) * 0.75), (x1, ya + (yb - ya) * 0.75))], max(0.003, h * 0.008)) * 0.6)
    cxs = [x0 + w * t for t in (0.06, 0.14, 0.30, 0.38, 0.62, 0.70, 0.86, 0.94)]
    archs = []
    for (ya, yb, cw_) in ((ys[3], ys[4], w * 0.025), (ys[1], ys[2], w * 0.02)):
        for cx in cxs:
            S(cv, rect(cx - cw_, ya, cx + cw_, yb), stucco, bv=cw_ * 0.6, gl=0.35, sh=0.25, ol=0.5)
            cv.over(darken(stucco, 0.25), lines([((cx - cw_ * 0.4, ya + 0.004), (cx - cw_ * 0.4, yb - 0.004)), ((cx + cw_ * 0.4, ya + 0.004), (cx + cw_ * 0.4, yb - 0.004))],
                                                max(0.002, cw_ * 0.15)) * 0.5)
            S(cv, rect(cx - cw_ * 1.5, ya, cx + cw_ * 1.5, ya + (yb - ya) * 0.06), gold, bv=0.003, gl=0.6, sh=0.1, ol=0.4)
        for (a, b) in ((cxs[0], cxs[1]), (cxs[2], cxs[3]), (cxs[4], cxs[5]), (cxs[6], cxs[7])):
            pass
        nis = [((cxs[1] + cxs[2]) / 2, (ya + yb) / 2 - (yb - ya) * 0.05), ((cxs[5] + cxs[6]) / 2, (ya + yb) / 2 - (yb - ya) * 0.05)]
        if ya == ys[1]:
            nis += [((cxs[3] + cxs[4]) / 2, (ya + yb) / 2 - (yb - ya) * 0.05)]
        for (nx, ny) in nis:
            nh, nw = (yb - ya) * 0.36, w * 0.045
            nm = union(rect(nx - nw, ny - nh * 0.4, nx + nw, ny + nh), ell(nx, ny - nh * 0.4, nw, nw))
            S(cv, nm, '#8a6a46', bv=0.004, sh=0, ol=0.45, depth=-1)
            if statues:
                S(cv, X.figure(nx, ny + nh, nh * 1.25, arm='out' if nx < 0.5 else None), stucco, bv=0.004 * k, gl=0.4, sh=0.3, ol=0.45)
    ax, aw = (x0 + x1) / 2, w * 0.10
    arch = union(rect(ax - aw, ys[3] + (ys[4] - ys[3]) * 0.25, ax + aw, ys[4]), ell(ax, ys[3] + (ys[4] - ys[3]) * 0.25, aw, aw * 0.95))
    archs.append((arch, ax, ys[3] + (ys[4] - ys[3]) * 0.25, ys[4]))
    for sx in (-1, 1):
        dx = ax + sx * w * 0.34
        dm = union(rect(dx - aw * 0.45, ys[3] + (ys[4] - ys[3]) * 0.45, dx + aw * 0.45, ys[4]), ell(dx, ys[3] + (ys[4] - ys[3]) * 0.45, aw * 0.45, aw * 0.45))
        archs.append((dm, dx, ys[3] + (ys[4] - ys[3]) * 0.45, ys[4]))
    return archs


@wonder
def hz_teatro_olimpico():
    cv = Canvas(8217)
    if ICON:
        cv.fill(vgrad('#3a2a1c', '#1e140c'))
        archs = _olimpico_front(cv, 0.06, 0.94, 0.07, 0.92)
        for (m, ax, ya, yb) in archs[:1]:
            inside(cv, m, lambda c: _street_scene(c, ax - 0.09, ya - 0.08, ax + 0.09, yb, ax, ya + (yb - ya) * 0.45,
                                                  sky=('#6a8ab8', '#e8d4a8'), wall='#e8d0a0', dark='#c0a070', floor='#b09068'))
            S(cv, sub(blur(m, 0.004) * 0 + np.clip(blur(m, 0.008) * 2.4, 0, 1), m), '#f2ead8', bv=0.006, gl=0.4, sh=0.2, ol=0.5)
        for (m, ax, ya, yb) in archs[1:]:
            cv.over('#3a2414', m)
        return fin(cv, 'gold', 'gold')
    # ---- splash: inside the Teatro Olimpico, 1585
    cv.fill(vgrad('#2a1c12', '#140c06'))
    ceil = rect(XMIN, 0.0, XMAX, 0.10)
    cv.over(vgrad('#7aa6d8', '#c8dcf0', 0.0, 0.10), ceil)
    cloud_band(cv, 0.05, 0.06, '#ffffff', 0.6, 9)
    archs = _olimpico_front(cv, -0.08, 1.08, 0.12, 0.72, k=0.5)
    for (m, ax, ya, yb) in archs:
        wdt = 0.12 if m is archs[0][0] else 0.06
        inside(cv, m, lambda c, ax=ax, ya=ya, yb=yb, wdt=wdt: _street_scene(c, ax - wdt, ya - 0.1, ax + wdt, yb, ax, ya + (yb - ya) * 0.58,
                                                                         sky=('#7a9ad0', '#f0dcb0'), wall='#f0dcb4', dark='#c0a070', floor='#a88a60'))
        lamps = [(ax + (wdt * 0.8) * sx * t, ya + (yb - ya) * (0.5 + 0.4 * t)) for t in (0.3, 0.55, 0.8) for sx in (-1, 1)]
        bulbs(cv, [[p, (p[0] + 0.001, p[1])] for p in lamps], '#ffd890', 0.003, 0.01, 0.8)
    cv.add('#ffcc80', blur(rect(XMIN, 0.12, XMAX, 0.72), 0.05) * 0.06)
    S(cv, poly([(XMIN, 0.72), (XMAX, 0.72), (XMAX, 0.80), (XMIN, 0.80)]), vgrad('#8a6038', '#5a3a1e', 0.72, 0.80), bv=0.004, gl=0.2, sh=0.4, ol=0.5)
    bulbs(cv, [[(XMIN, 0.725), (XMAX, 0.725)]], '#ffd890', 0.0035, 0.05, 0.8)
    for (x, coat, hat, d, a) in ((0.20, '#6a2a5a', 'skull', 1, (100, 120)), (0.32, '#c8a040', 'hair', 1, (60, 40)), (0.50, '#8a1a2a', 'hair', 1, (150, 130)),
                                 (0.68, '#f2ead8', 'long', -1, (140, 120)), (0.80, '#3a5a8a', 'hair', -1, 20)):
        man(cv, x, 0.735, 0.16, coat, d=d, skin=SKINS[1], hat=hat, robe=0.0, arm=a, sh=0.3)
    for sx in (-1, 1):
        for j, y in enumerate((0.84, 0.92, 1.0)):
            x0 = 0.5 + sx * (0.52 + 0.05 * j)
            tier = poly([(x0, y - 0.04), (x0 + sx * 0.8, y - 0.06), (x0 + sx * 0.8, y + 0.04), (x0, y + 0.02)])
            S(cv, tier, '#7a5232', bv=0.004, sh=0.4, ol=0.5)
            busts(cv, np.arange(x0 + sx * 0.06, x0 + sx * 0.75, sx * 0.07), y - 0.05, 0.07, ['#1a1a1e', '#3a2a2a', '#2a2a3a', '#4a3a2a'],
                  hats=('beret', 'hair', 'skull'), dim=0.15)
    return fin(cv, 'gold', 'gold')


def _theatre_masks(cv, cx, cy, s):
    """Comedy (gold, laughing) and tragedy (pale, weeping) masks overlapping."""
    for (dx, ang, col, happy) in ((-0.13, 12, '#f2f0ea', False), (0.13, -12, '#f2c83a', True)):
        x, y = cx + dx * s, cy + (0.02 if happy else -0.02) * s
        m = spoly([(x, y - 0.30 * s), (x + 0.18 * s, y - 0.24 * s), (x + 0.21 * s, y - 0.02 * s), (x + 0.14 * s, y + 0.22 * s), (x, y + 0.30 * s),
                   (x - 0.14 * s, y + 0.22 * s), (x - 0.21 * s, y - 0.02 * s), (x - 0.18 * s, y - 0.24 * s)], 6)
        holes = Z()
        for ex in (-0.08, 0.08):
            if happy:
                holes = union(holes, ellp(x + ex * s, y - 0.06 * s, 0.055 * s, 0.03 * s, 0) * band(-1, y - 0.055 * s))
            else:
                holes = union(holes, ellp(x + ex * s, y - 0.06 * s, 0.05 * s, 0.03 * s, 0) * band(y - 0.075 * s, 1))
        mouth = (arc(x, y + 0.06 * s, 0.10 * s, 0.07 * s, 20, 160, 0.045 * s) if happy else arc(x, y + 0.17 * s, 0.09 * s, 0.06 * s, 200, 340, 0.045 * s))
        mm = rot(sub(m, union(holes, mouth)), ang, x, y)
        S(cv, mm, agrad(lighten(col, 0.25), darken(col, 0.25), 50), bv=0.03 * s / 0.5, gl=0.7, sh=0.5, ol=0.65)
        if not happy:
            cv.over('#7a8aa0', rot(lines([((x - 0.09 * s, y + 0.0), (x - 0.10 * s, y + 0.08 * s)), ((x + 0.09 * s, y + 0.0), (x + 0.10 * s, y + 0.08 * s))], max(0.004, 0.012 * s)), ang, x, y) * 0.6)
        S(cv, rot(sline([(x + 0.19 * s, y - 0.1 * s), (x + 0.3 * s, y - 0.2 * s), (x + 0.36 * s, y - 0.12 * s)], max(0.005, 0.02 * s)), ang, x, y),
          '#c8302a' if happy else '#2a4a9a', bv=0.003, gl=0.4, sh=0.2, ol=0.5)


@wonder
def hz_capstone_stage():
    cv = Canvas(8218)
    if ICON:
        folds = (np.sin(XN * 30) * 0.5 + 0.5)[..., None]
        cv.fill(np.clip(rgrad(0.5, 0.5, 0.75, '#a01820', '#3a0408') * (0.8 + 0.35 * folds), 0, 1))
        wreath(cv, 0.5, 0.58, 0.32, leaf='#e8b83a', stem='#a87418', n=8, gap=74, sh=0.35)
        _theatre_masks(cv, 0.5, 0.60, 0.54)
        cr_ = union(rect(0.38, 0.25, 0.62, 0.30), poly([(0.38, 0.26), (0.36, 0.14), (0.43, 0.20), (0.5, 0.11), (0.57, 0.20), (0.64, 0.14), (0.62, 0.26)]))
        S(cv, cr_, agrad('#ffe48a', '#a87418', 50), bv=0.014, gl=0.8, sh=0.45, ol=0.6)
        D(cv, ells([(0.36, 0.135, 0.016, 0.016), (0.5, 0.105, 0.018, 0.018), (0.64, 0.135, 0.016, 0.016)]), '#ffe9a0', gl=0.8)
        D(cv, ells([(0.44, 0.275, 0.012, 0.01), (0.5, 0.275, 0.012, 0.01), (0.56, 0.275, 0.012, 0.01)]), '#c8302a', gl=0.8)
        return fin(cv, 'silver', 'silver')
    # ---- splash: the Salle Richelieu seen from the stage
    cv.fill(vgrad('#2a0a0c', '#120406'))
    dome = ell(0.5, 0.0, 0.85, 0.22)
    cv.over(vgrad('#c8a070', '#8a5a34', 0.0, 0.22), dome)
    cv.over('#e8c890', lines([((0.5, 0.0), (0.5 + 0.85 * math.cos(a), 0.22 * math.sin(a))) for a in np.linspace(0.15, math.pi - 0.15, 9)], 0.003) * dome * 0.6)
    tiers = [(0.22, 0.10), (0.33, 0.10), (0.44, 0.10), (0.55, 0.11)]
    for i, (y, h) in enumerate(tiers):
        rx, ry = 0.95 - i * 0.03, 0.26
        band_m = sub(ell(0.5, y - ry + h, rx, ry), ell(0.5, y - ry, rx, ry)) * band(y - 0.15, 1.0)
        boxes = []
        for t in np.linspace(-1.15, 1.15, 17):
            bx = 0.5 + rx * math.sin(t)
            by = y + ry * (1 - math.cos(t)) * 0.0 + h * 0.15 - 0.1 * (1 - math.cos(t))
            boxes.append((bx, by))
        fr_pts = [(0.5 + rx * math.sin(t), y + h - 0.1 * (1 - math.cos(t))) for t in np.linspace(-1.3, 1.3, 40)]
        top_pts = [(0.5 + rx * math.sin(t), y - 0.1 * (1 - math.cos(t))) for t in np.linspace(-1.3, 1.3, 40)]
        tier_m = poly(top_pts + fr_pts[::-1])
        cv.over('#2a0c0e', tier_m)
        busts(cv, [b[0] for b in boxes], y + h * 0.55 - 0.0, 0.035, ['#1a1a1e', '#f2ead8', '#5a1a2a', '#2a2a3a'], hats=('hair', 'bun', 'long'),
              dim=0.2, jit=0.3)
        cv.over('#140406', tier_m * 0.0)
        fm = poly([(x, yy - 0.025) for (x, yy) in fr_pts] + [(x, yy) for (x, yy) in fr_pts[::-1]])
        S(cv, fm, vgrad('#c82a30', '#7a1018', 0.2, 0.7), bv=0.004, gl=0.3, sh=0.3, ol=0.45)
        cv.over('#f0c050', lines([[(x, yy - 0.027) for (x, yy) in fr_pts]], 0.003) * 0.9)
        for t in np.linspace(-1.15, 1.15, 17):
            px = 0.5 + rx * math.sin(t)
            py0 = y - 0.1 * (1 - math.cos(t))
            S(cv, rect(px - 0.004, py0, px + 0.004, py0 + h - 0.02), '#e8b84a', bv=0.002, gl=0.6, sh=0.1, ol=0.3)
    chandelier(cv, 0.5, 0.17, 0.09)
    busts(cv, np.arange(-0.24, 1.26, 0.04), 0.70, 0.05, ['#1a1a1e', '#202028', '#f2ead8', '#3a1a2a'], hats=('hair', 'bun', 'hair'), dim=0.15, front=True)
    busts(cv, np.arange(-0.22, 1.26, 0.045), 0.75, 0.055, ['#1a1a1e', '#202028', '#e8dcc8', '#3a1a2a'], hats=('hair', 'bun', 'long'), dim=0.1, front=True)
    cv.add('#ffcc80', blur(rect(XMIN, 0.62, XMAX, 0.80), 0.04) * 0.12)
    S(cv, rect(XMIN, 0.80, XMAX, 1.1), vgrad('#7a5030', '#4a2e18', 0.80, 1.0), bv=0.003, gl=0.2, sh=0.3, ol=0.5)
    planks(cv, rect(XMIN, 0.80, XMAX, 1.1), (0.5, 0.40), 0.80, 20, '#2a160a', 0.3)
    bulbs(cv, [[(XMIN, 0.805), (XMAX, 0.805)]], '#ffe0a0', 0.004, 0.035, 0.8)
    for (x, coat, hat, d, a, robe) in ((0.12, '#7a1a2a', 'wig', 1, (120, 140), None), (0.30, '#e8c060', 'wig', 1, (100, 90), None),
                                       (0.70, '#3a4a8a', 'bun', 1, (110, 100), 0.0), (0.86, '#6a2a5a', 'wig', 1, (130, 120), None)):
        man(cv, x, 1.02, 0.34, coat, d=-1 if x > 0.5 else 1, skin=SKINS[1], hat=hat, hatc='#3a2a1a' if hat == 'wig' and x == 0.86 else None,
            legs='#e8e0cc', robe=robe, robec=coat, arm=a, lean=0.35, sh=0.3)
    bx = 1.08
    S(cv, rect(bx - 0.05, 0.72, bx + 0.05, 0.98), '#c8bcaa', bv=0.006, gl=0.3, sh=0.4, ol=0.5)
    S(cv, union(ell(bx, 0.60, 0.035, 0.045), poly([(bx - 0.06, 0.72), (bx - 0.05, 0.66), (bx + 0.05, 0.66), (bx + 0.06, 0.72)]),
                ell(bx - 0.005, 0.585, 0.045, 0.04) * band(-1, 0.6)), '#f2eee6', bv=0.012, gl=0.4, sh=0.4, ol=0.55)
    return fin(cv, 'silver', 'silver')


def _timber_house(cv, x0, x1, base, h, jetty=0.02, plaster='#efe6d2', beam='#2a1e18', roof='#5a4a40', d=1):
    """A jettied timber-framed house front (black beams on white plaster) between x0 and x1."""
    w = x1 - x0
    S(cv, rect(x0, base - h * 0.5, x1, base), plaster, bv=0.003, gl=0.1, sh=0.3, ol=0.5)
    S(cv, rect(x0 - jetty * d * 0.5, base - h, x1 + jetty * 0.5, base - h * 0.5), plaster, bv=0.003, gl=0.1, sh=0.35, ol=0.5)
    segs = [((x0, base - h * 0.5), (x1, base - h * 0.5)), ((x0, base - h), (x1, base - h))]
    for t in np.linspace(0, 1, 5):
        segs.append(((x0 + w * t, base - h), (x0 + w * t, base)))
    segs += [((x0, base - h * 0.5), (x0 + w * 0.25, base - h)), ((x1, base - h * 0.5), (x1 - w * 0.25, base - h))]
    cv.over(beam, lines(segs, max(0.003, w * 0.05)) * 0.9)
    S(cv, poly([(x0 - 0.01, base - h), ((x0 + x1) / 2, base - h - w * 0.55), (x1 + 0.01, base - h)]), roof, bv=0.004, gl=0.2, sh=0.3, ol=0.5)


@wonder
def hz_york_mystery_plays():
    cv = Canvas(8219)
    if ICON:
        K.sky(cv, 'dawn', horizon=0.6, clouds=0.2)
        cv.over('#8a8270', band(0.80, 1.1))
        for sx in (-1, 1):
            for k, (xa, xb, b, h) in enumerate(((0.0, 0.10, 0.86, 0.50), (0.10, 0.20, 0.80, 0.40), (0.20, 0.28, 0.75, 0.30))):
                x0, x1 = (xa, xb) if sx < 0 else (1 - xb, 1 - xa)
                _timber_house(cv, x0, x1, b, h, d=sx)
        sx0, sy0, sx1, sy1 = _wagon(cv, 0.5, 0.92, 0.50, upper='canopy', lower='hell')
        mouth = ell(0.5, (sy0 + sy1) / 2 + 0.01, 0.17, 0.12)
        S(cv, mouth, '#3a8a3a', bv=0.025, gl=0.4, sh=0.3, ol=0.6)
        jaw = ell(0.5, (sy0 + sy1) / 2 + 0.03, 0.12, 0.07)
        cv.over('#1a0606', jaw)
        cv.glow(jaw, '#ff5a1a', 0.03, 0.7)
        cv.add('#ff7a2a', ell(0.5, (sy0 + sy1) / 2 + 0.06, 0.08, 0.03) * 0.8)
        teeth = polys([[(x - 0.015, (sy0 + sy1) / 2 - 0.035), (x + 0.015, (sy0 + sy1) / 2 - 0.035), (x, (sy0 + sy1) / 2 - 0.005)] for x in np.arange(0.42, 0.59, 0.04)] +
                      [[(x - 0.015, (sy0 + sy1) / 2 + 0.095), (x + 0.015, (sy0 + sy1) / 2 + 0.095), (x, (sy0 + sy1) / 2 + 0.065)] for x in np.arange(0.44, 0.58, 0.04)])
        S(cv, teeth, '#f4f0e0', bv=0.004, gl=0.4, sh=0.1, ol=0.5)
        for ex in (0.42, 0.58):
            S(cv, ell(ex, sy0 + 0.02, 0.022), '#f2c83a', bv=0.006, gl=0.6, sh=0.1, ol=0.55)
            D(cv, ell(ex, sy0 + 0.02, 0.008, 0.016), '#1a0a06')
        return fin(cv, 'gold', 'gold')
    # ---- splash: Corpus Christi morning in a York street
    K.sky(cv, 'dawn', horizon=0.62, clouds=0.25)
    mx = 0.62
    for (x, w, h) in ((mx - 0.12, 0.07, 0.40), (mx + 0.12, 0.07, 0.40), (mx, 0.09, 0.32)):
        S(cv, rect(x - w / 2, 0.42 - h, x + w / 2, 0.45), '#d8ccb0', bv=0.004, gl=0.2, sh=0.2, ol=0.45)
        for k in (-1, 0, 1):
            S(cv, poly([(x + k * w * 0.4 - 0.008, 0.42 - h), (x + k * w * 0.4, 0.42 - h - 0.05), (x + k * w * 0.4 + 0.008, 0.42 - h)]), '#c8bc9e', bv=0.002, sh=0.1, ol=0.4)
        cv.over('#8a7e66', lines([((x - w * 0.25, 0.42 - h * 0.85), (x - w * 0.25, 0.42 - h * 0.45)), ((x + w * 0.25, 0.42 - h * 0.85), (x + w * 0.25, 0.42 - h * 0.45))], 0.004) * 0.7)
    S(cv, rect(mx - 0.16, 0.20, mx + 0.16, 0.45), '#d8ccb0', bv=0.004, sh=0.2, ol=0.45)
    S(cv, union(rect(mx - 0.03, 0.26, mx + 0.03, 0.40), ell(mx, 0.26, 0.03)), '#5a5a72', bv=0.003, sh=0, ol=0.4)
    cv.over('#8a7e66', band(0.45, 1.1))
    houses = [(-0.30, -0.12, 0.95, 0.62), (-0.12, 0.04, 0.86, 0.50), (0.04, 0.16, 0.78, 0.40), (0.16, 0.24, 0.72, 0.30),
              (1.0, 1.18, 0.95, 0.62), (0.88, 1.0, 0.86, 0.50), (0.80, 0.88, 0.78, 0.40), (0.74, 0.80, 0.72, 0.30)]
    for (x0, x1, b, h) in houses:
        _timber_house(cv, x0, x1, b, h, d=-1 if x0 < 0.5 else 1)
    for (x0, x1, b, h) in houses[:3] + houses[4:7]:
        wy = b - h * 0.78
        wx = (x0 + x1) / 2
        S(cv, rect(wx - (x1 - x0) * 0.22, wy - 0.04, wx + (x1 - x0) * 0.22, wy + 0.04), '#2a1e18', bv=0.002, sh=0, ol=0.4, depth=-1)
        busts(cv, [wx - (x1 - x0) * 0.08, wx + (x1 - x0) * 0.1], wy + 0.03, 0.045, ['#7a3a2a', '#3a5a3a', '#5a4a6a'], hats=('coif', 'hair', 'hood'), jit=0.05)
    S(cv, line([(0.86, 0.50), (0.86, 0.95)], 0.006), '#5a3a1e', bv=0.002, sh=0.3, ol=0.4)
    S(cv, rect(0.86, 0.50, 0.95, 0.62), '#c01e26', bv=0.004, gl=0.3, sh=0.3, ol=0.5)
    cv.over('#e8c040', sub(rect(0.865, 0.505, 0.945, 0.615), rect(0.873, 0.513, 0.937, 0.607)) * 0.9)
    sx0, sy0, sx1, sy1 = _wagon(cv, 0.40, 0.92, 0.44)
    for (x, coat, hat, a) in ((0.33, '#f2f0e8', 'hair', (150, 130)), (0.40, '#e8b83a', 'hair', (120, 150)), (0.47, '#f2f0e8', 'long', (150, 140))):
        man(cv, x, sy1, 0.13, coat, d=1, skin='#ffd860' if coat == '#e8b83a' else SKINS[1], hat=hat, hatc='#e8c040' if coat == '#e8b83a' else None,
            robe=0.0, arm=a, sh=0.25)
    cv.glow(ell(0.40, sy1 - 0.08, 0.03), '#ffe8a0', 0.04, 0.7)
    coats = ['#6a3a2a', '#3a4a5a', '#7a6a3a', '#4a5a3a', '#5a3a4a', '#8a5a3a']
    busts(cv, np.arange(-0.24, 1.26, 0.06), 0.84, 0.08, coats, hats=('hood', 'coif', 'hair', 'cap', 'veil'), hatcs={'hood': '#5a4a3a', 'cap': '#7a2a2a'})
    busts(cv, np.arange(-0.22, 1.26, 0.075), 0.93, 0.11, coats, hats=('hood', 'coif', 'hair', 'cap', 'veil'), hatcs={'hood': '#4a3a2a', 'cap': '#3a4a6a'}, dim=0.15)
    return fin(cv, 'gold', 'gold')


@scene
def hz_music_hall():
    cv = Canvas(8220)
    cv.fill(vgrad('#2a1410', '#140a08'))
    stage_back = rect(0.10, 0.10, 0.90, 0.70)
    cv.over(rgrad(0.5, 0.45, 0.45, '#8a5a3a', '#3a2016'), stage_back)
    cv.add('#ffe8a0', blur(ell(0.5, 0.55, 0.3, 0.25), 0.05) * 0.25)
    S(cv, rect(0.10, 0.64, 0.90, 0.72), vgrad('#8a5a34', '#5a3a1e', 0.64, 0.72), bv=0.004, gl=0.2, sh=0.3, ol=0.5)
    for x in np.arange(0.16, 0.86, 0.1):
        cv.glow(ell(x, 0.70, 0.02, 0.012), '#ffd870', 0.04, 0.8)
        cv.add('#fff4c0', ell(x, 0.70, 0.012, 0.008, soft=1.0))
    hand, m, hh = man(cv, 0.52, 0.66, 0.42, '#1a1a20', d=-1, skin=SKINS[0], hat='top', legs='#14141a', arm=(120, 100), arm2=(20, 30), sh=0.35)
    cv.over('#f4f2ec', poly([(0.50, 0.33), (0.54, 0.33), (0.52, 0.42)]) * 0.9)
    for sx in (-1, 1):
        cur = poly(cr([(0.5 + sx * 0.42, 0.08), (0.5 + sx * 0.42, 0.72), (0.5 + sx * 0.34, 0.72), (0.5 + sx * 0.31, 0.40), (0.5 + sx * 0.20, 0.14)], 5, True))
        S(cv, cur, vgrad('#d82a30', '#6a0a10', 0.1, 0.72), bv=0.02, gl=0.35, sh=0.45, ol=0.6)
        S(cv, ell(0.5 + sx * 0.33, 0.42, 0.025, 0.015), '#e8b83a', bv=0.006, gl=0.7, sh=0.2, ol=0.5)
    val = poly([(0.06, 0.06)] + [(0.06 + 0.88 * t, 0.16 + (0.03 if i % 2 else 0.0)) for i, t in enumerate(np.linspace(0, 1, 11))] + [(0.94, 0.06)])
    S(cv, val, '#c8222a', bv=0.012, gl=0.35, sh=0.4, ol=0.6)
    S(cv, rect(0.05, 0.05, 0.95, 0.08), '#e8b83a', bv=0.006, gl=0.6, sh=0.3, ol=0.55)
    S(cv, sub(rect(0.04, 0.04, 0.96, 0.74), rect(0.09, 0.08, 0.91, 0.74)), agrad('#ffe08a', '#9a6a14', 60), bv=0.015, gl=0.6, sh=0.4, ol=0.6)
    S(cv, poly([(0.14, 0.78), (0.86, 0.78), (0.94, 0.86), (0.06, 0.86)]), '#5a2e16', bv=0.006, gl=0.35, sh=0.5, ol=0.6)
    S(cv, rect(0.06, 0.86, 0.94, 0.94), '#3a1c0c', bv=0.006, gl=0.2, sh=0.3, ol=0.55)
    S(cv, line([(0.58, 0.82), (0.70, 0.80)], 0.016), '#c8945a', bv=0.004, gl=0.5, sh=0.3, ol=0.55)
    S(cv, rrect(0.68, 0.775, 0.75, 0.815, 0.008), '#a8703a', bv=0.008, gl=0.5, sh=0.3, ol=0.6)
    S(cv, union(rect(0.30, 0.75, 0.34, 0.82), ell(0.32, 0.75, 0.02, 0.006)), '#d8e8e8', bv=0.006, gl=0.8, sh=0.3, ol=0.5)
    return fin(cv, 'steel')


@scene
def hz_big_top():
    cv = Canvas(8221)
    K.sky(cv, 'dusk', ground='#8a7a50', horizon=0.82, clouds=0.25)
    red, white, gold = '#d02a2a', '#f6f2ea', '#e8b83a'
    xs = np.linspace(0.08, 0.92, 15)
    drum = poly([(0.08, 0.56), (0.92, 0.56), (0.92, 0.82), (0.08, 0.82)])
    S(cv, drum, white, bv=0.006, gl=0.2, sh=0.4, ol=0.55)
    cv.over(red, union(*[rect(xs[i], 0.56, xs[i + 1], 0.82) for i in range(0, 14, 2)]) * drum * 0.95)
    for p in (0.36, 0.64):
        S(cv, rect(p - 0.01, 0.10, p + 0.01, 0.30), '#8a6a3a', bv=0.003, sh=0.2, ol=0.5)
    roof = poly(cr([(0.04, 0.58), (0.20, 0.42), (0.36, 0.22), (0.50, 0.27), (0.64, 0.22), (0.80, 0.42), (0.96, 0.58), (0.5, 0.62)], 5, True))
    S(cv, roof, white, bv=0.02, gl=0.35, sh=0.4, ol=0.6)
    rays = Z()
    for i, t in enumerate(np.linspace(0.04, 0.96, 13)):
        if i % 2 == 0:
            apex = 0.36 if t < 0.5 else 0.64
            rays = union(rays, poly([(apex, 0.22), (t, 0.60), (t + 0.075, 0.60)]))
    cv.over(red, rays * roof * 0.95)
    S(cv, rect(0.04, 0.55, 0.96, 0.59), gold, bv=0.006, gl=0.6, sh=0.3, ol=0.55)
    cv.over('#1a0e0a', union(rect(0.44, 0.64, 0.56, 0.82), ell(0.5, 0.64, 0.06, 0.03)))
    for p, c in ((0.36, gold), (0.64, red)):
        S(cv, poly([(p, 0.10), (p + 0.12, 0.125), (p, 0.15)]), c, bv=0.006, gl=0.4, sh=0.25, ol=0.55)
        S(cv, ell(p, 0.10, 0.012), gold, bv=0.004, gl=0.7, sh=0.1, ol=0.5)
    hz = qz_horse(cv, 0.24, 0.93, 0.21, d=1, col='#f4f2ec', mane='#d8d4cc', pose='rear', tail='swish', gloss=0.5, ol=0.65)
    M = hz['M']
    S(cv, spoly([M(0.30, 1.05), M(-0.05, 0.98), M(-0.30, 1.03), M(-0.25, 0.75), M(0.25, 0.72)]), red, bv=0.008, gl=0.4, sh=0.15, ol=0.55)
    cv.over(gold, line([M(0.30, 1.0), M(-0.28, 0.98)], mw(0.012, 0.004)) * 0.9)
    px, py = hz['poll']
    S(cv, union(ell(px, py - 0.03, 0.016, 0.035), ell(px + 0.01, py - 0.06, 0.012, 0.02)), '#e83a6a', bv=0.006, gl=0.4, sh=0.2, ol=0.55)
    return fin(cv, 'steel')


def _cat_mask(x, base, s, d=1):
    """A black cat sitting upright in profile, facing d; s = height."""
    T = lambda u, v: (x + d * u * s, base - v * s)
    body = spoly([T(-0.20, 0.0), T(-0.26, 0.18), T(-0.20, 0.42), T(-0.06, 0.58), T(0.06, 0.70), T(0.12, 0.62), T(0.12, 0.40), T(0.18, 0.15),
                  T(0.20, 0.0)], 6)
    head = spoly([T(0.02, 0.66), T(0.04, 0.80), T(0.07, 0.86), T(0.09, 0.96), T(0.13, 0.88), T(0.20, 0.88), T(0.24, 0.98), T(0.25, 0.84),
                  T(0.30, 0.76), T(0.27, 0.70), T(0.16, 0.65)], 5)
    tail = sline([T(-0.18, 0.04), T(-0.38, 0.06), T(-0.46, 0.18), T(-0.40, 0.30)], s * 0.065)
    legs = union(line([T(0.12, 0.30), T(0.15, 0.0)], s * 0.07), ell(*T(0.18, 0.01), s * 0.05, s * 0.025))
    return union(body, head, tail, legs), T(0.21, 0.80)


@wonder
def hz_le_chat_noir():
    cv = Canvas(8222)
    if ICON:
        cv.fill(vgrad('#f4e6c4', '#e2c896'))
        cv.over('#3a2a20', noise(cv.rng, 30, 2) * 0.0)
        S(cv, ell(0.58, 0.44, 0.30), rgrad(0.54, 0.40, 0.36, '#ffb040', '#e2601a'), bv=0.03, gl=0.25, sh=0.3, ol=0.5)
        cv.over('#f0a040', ell(0.66, 0.36, 0.06, 0.04) * 0.4)
        roof = poly([(XMIN, 0.84), (0.20, 0.80), (0.86, 0.80), (XMAX, 0.84), (XMAX, 1.1), (XMIN, 1.1)])
        S(cv, roof, '#14100e', bv=0.004, sh=0.2, ol=0.5)
        S(cv, rect(0.80, 0.64, 0.86, 0.80), '#14100e', bv=0.004, sh=0.2, ol=0.5)
        cm, eye = _cat_mask(0.46, 0.81, 0.60, d=1)
        S(cv, cm, '#141014', bv=0.02, gl=0.6, sh=0.4, ol=0.6)
        rim(cv, cm, '#ffb050', 1, -0.2, 0.55, 0.008)
        S(cv, ellp(eye[0], eye[1], 0.022, 0.012, -15), '#e8e840', bv=0.004, gl=0.6, sh=0, ol=0.4)
        cv.over('#141014', ellp(eye[0] + 0.004, eye[1], 0.004, 0.011, 0))
        return fin(cv, 'gold', 'gold')
    # ---- splash: the cabaret in Montmartre, 1880s
    cv.fill(vgrad('#2a1810', '#140c08'))
    cv.over('#3a2216', lines([((x, 0.0), (x, 1.0)) for x in np.arange(XMIN, XMAX, 0.12)], 0.006) * 0.6)
    cv.over('#4a2c1c', band(0.48, 0.52) * 0.8)
    rng = cv.rng
    for (x, y, w, h) in ((-0.18, 0.08, 0.12, 0.16), (-0.02, 0.06, 0.10, 0.12), (0.84, 0.06, 0.12, 0.14), (1.04, 0.10, 0.14, 0.18),
                         (-0.20, 0.30, 0.10, 0.12), (1.08, 0.32, 0.10, 0.10), (0.06, 0.24, 0.08, 0.10), (0.88, 0.26, 0.08, 0.10)):
        S(cv, rect(x, y, x + w, y + h), '#c8a040', bv=0.004, gl=0.6, sh=0.4, ol=0.5)
        c = ['#5a6a4a', '#7a4a3a', '#4a5a7a', '#8a7a4a'][int(rng.integers(4))]
        cv.over(vgrad(lighten(c, 0.2), darken(c, 0.2), y, y + h), rect(x + 0.008, y + 0.008, x + w - 0.008, y + h - 0.008))
    sc = rect(0.20, 0.06, 0.80, 0.36)
    S(cv, rect(0.18, 0.04, 0.82, 0.38), '#3a2414', bv=0.006, gl=0.3, sh=0.5, ol=0.6)

    def shadows(c):
        c.fill(vgrad('#2a5ab0', '#f08a3a', 0.06, 0.36))
        c.add('#ffe0a0', blur(ell(0.5, 0.36, 0.3, 0.08), 0.05) * 0.5)
        c.over('#0e0a0a', poly([(0.18, 0.36), (0.18, 0.31)] + [(x, 0.31 - 0.01 * math.sin(x * 30)) for x in np.linspace(0.2, 0.8, 20)] + [(0.82, 0.31), (0.82, 0.36)]))
        for i, x in enumerate(np.arange(0.24, 0.78, 0.045)):
            b = 0.315
            c.over('#0e0a0a', union(ell(x, b - 0.075, 0.008), rect(x - 0.008, b - 0.105, x + 0.008, b - 0.082), poly([(x - 0.012, b - 0.068), (x + 0.012, b - 0.068), (x + 0.01, b - 0.03), (x - 0.01, b - 0.03)]),
                                    line([(x - 0.004, b - 0.032), (x - 0.012 + 0.008 * (i % 2), b)], 0.006), line([(x + 0.004, b - 0.032), (x + 0.012 - 0.008 * (i % 2), b)], 0.006),
                                    line([(x + 0.012, b - 0.06), (x + 0.02, b - 0.13)], 0.0035)))
        c.over('#0e0a0a', union(ell(0.70, 0.22, 0.02, 0.02), poly([(0.66, 0.24), (0.74, 0.24), (0.72, 0.29), (0.68, 0.29)])) * 0.0)
    inside(cv, sc, shadows)
    cv.add('#ffd8a0', blur(rect(0.2, 0.06, 0.8, 0.36), 0.06) * 0.12)
    tables = [(0.10, 0.70), (0.34, 0.66), (0.62, 0.66), (0.88, 0.70), (-0.14, 0.74), (1.12, 0.74)]
    for (tx, ty) in tables:
        busts(cv, [tx - 0.07, tx + 0.07], ty - 0.02, 0.09, ['#1a1a1e', '#2a2a30', '#3a2a24', '#5a2a2a'], hats=('top', 'hair', 'bowler', 'bun'), dim=0.1)
        S(cv, ell(tx, ty + 0.03, 0.08, 0.02), '#7a5a3a', bv=0.004, gl=0.3, sh=0.4, ol=0.5)
        for gx in (tx - 0.02, tx + 0.03):
            S(cv, union(rect(gx - 0.006, ty - 0.01, gx + 0.006, ty + 0.025), ell(gx, ty - 0.01, 0.01, 0.004)), '#d8e8e0', bv=0.003, gl=0.8, sh=0.2, ol=0.4)
    for (x, y) in ((0.00, 0.58), (0.20, 0.55), (0.46, 0.56), (0.74, 0.55), (0.98, 0.58)):
        S(cv, line([(x, y + 0.06), (x + 0.02, y)], 0.012), '#2a2a30', bv=0.003, sh=0.2, ol=0.45)
        S(cv, union(rect(x + 0.014, y - 0.03, x + 0.03, y + 0.0), ell(x + 0.022, y - 0.03, 0.012, 0.004)), '#e8d8a0', bv=0.003, gl=0.8, sh=0.2, ol=0.4)
    busts(cv, np.arange(-0.24, 1.26, 0.08), 0.92, 0.13, ['#1a1a1e', '#24242a', '#3a2a24', '#4a1e22', '#2a2e3a'], hats=('top', 'hair', 'bowler', 'bun', 'hair'), dim=0.3)
    man(cv, 0.50, 1.0, 0.42, '#141418', d=1, skin=SKINS[0], hat='hair', legs='#101014', arm=(100, 140), arm2=(20, 40), sh=0.35)
    cv.add('#ffcc80', blur(ell(0.5, 0.6, 0.6, 0.3), 0.1) * 0.08)
    return fin(cv, 'gold', 'gold')


@scene
def hz_giant_screen_cinema():
    cv = Canvas(8223)
    cv.fill(vgrad('#020410', '#0a1028'))
    scr = rect(0.10, 0.06, 0.90, 0.76)

    def launch(c):
        c.fill(vgrad('#0a1440', '#3a4a8a', 0.06, 0.70))
        K.stars(c, 25, region=lambda x, y: y < 0.4)
        c.over('#2a2a3a', rect(0.30, 0.42, 0.33, 0.76))
        c.over('#2a2a3a', lines([((0.30, y), (0.42, y + 0.02)) for y in np.arange(0.44, 0.74, 0.05)], 0.006))
        c.glow(ell(0.52, 0.56, 0.12, 0.10), '#ffa040', 0.12, 1.0)
        plume(c, [(0.44, 0.70, 0.09), (0.56, 0.70, 0.10), (0.66, 0.72, 0.08), (0.36, 0.73, 0.07), (0.50, 0.66, 0.07), (0.76, 0.74, 0.06), (0.24, 0.75, 0.06)],
              '#f2e8dc', 0.2)
        c.add('#ff9a3a', blur(ell(0.52, 0.66, 0.15, 0.06), 0.03) * 0.6)
        K.flame(c, 0.52, 0.66, 0.24)
        c.add('#ffffff', ell(0.52, 0.60, 0.03, 0.06, soft=2.0) * 0.9)
        K.rocket(c, 0.52, 0.54, 0.40, col='#f4f4f0', trim='#3a3a44')
    inside(cv, scr, launch)
    cv.glow(scr, '#a8c0ff', 0.04, 0.3)
    S(cv, sub(rect(0.08, 0.04, 0.92, 0.78), scr), '#1a1c28', bv=0.006, sh=0, ol=0.5)
    cv.add('#ffc080', blur(ell(0.5, 0.86, 0.45, 0.08), 0.04) * 0.25)
    busts(cv, np.arange(0.06, 0.96, 0.05), 0.86, 0.06, ['#0e0e14', '#14141c', '#1a1a24'], hats=('hair', 'hair', 'long'), hatcs={'hair': '#0a0a0e', 'long': '#0a0a0e'},
          skins=('#1a1418', '#141014'))
    busts(cv, np.arange(0.04, 0.98, 0.06), 0.94, 0.075, ['#0a0a10', '#101018'], hats=('hair', 'long', 'bun'), hatcs={'hair': '#08080c', 'long': '#08080c', 'bun': '#08080c'},
          skins=('#141014', '#100c10'))
    return fin(cv, 'steel')


def _maze_lines(x0, y0, x1, y1, n=5):
    """Segments of a square labyrinth outline drawn in the box."""
    segs = []
    for k in range(n):
        f = k / float(n) * 0.5
        a, b, c, d = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, x1 - (x1 - x0) * f, y1 - (y1 - y0) * f
        gap = (c - a) * 0.18
        if k % 2 == 0:
            segs.append([(a + gap, b), (a, b), (a, d), (c, d), (c, b), (a + gap * 2.2, b)])
        else:
            segs.append([(c - gap, d), (c, d), (c, b), (a, b), (a, d), (c - gap * 2.2, d)])
    return segs


@wonder
def hz_labyrinth_pavilion():
    cv = Canvas(8224)
    if ICON:
        cv.fill(vgrad('#0a1028', '#1e2a4a'))
        K.stars(cv, 25, region=lambda x, y: y < 0.4)
        cv.over('#1a2030', band(0.84, 1.1))
        facets = [([(0.10, 0.84), (0.10, 0.40), (0.30, 0.28), (0.36, 0.84)], '#3a3e48'), ([(0.36, 0.84), (0.30, 0.28), (0.58, 0.22), (0.62, 0.84)], '#2a2e36'),
                  ([(0.62, 0.84), (0.58, 0.22), (0.90, 0.36), (0.90, 0.84)], '#202430')]
        for pts, c in facets:
            S(cv, poly(pts), vgrad(lighten(c, 0.1), darken(c, 0.2), 0.2, 0.84), bv=0.006, gl=0.3, sh=0.4, ol=0.6)
        mz = lines(_maze_lines(0.66, 0.42, 0.86, 0.72, 4), 0.010)
        cv.glow(mz, '#3a9aff', 0.02, 0.8)
        cv.add('#9ad4ff', mz)
        mz2 = lines(_maze_lines(0.15, 0.48, 0.32, 0.74, 3), 0.009)
        cv.glow(mz2, '#3a9aff', 0.02, 0.6)
        cv.add('#7abcff', mz2 * 0.8)
        slit = poly([(0.46, 0.84), (0.47, 0.40), (0.50, 0.40), (0.51, 0.84)])
        cv.glow(slit, '#ffffff', 0.04, 1.0)
        cv.over('#ffffff', slit)
        cv.add('#e8f0ff', blur(poly([(0.46, 0.84), (0.51, 0.84), (0.66, 0.98), (0.30, 0.98)]), 0.02) * 0.6)
        S(cv, line([(0.30, 0.28), (0.58, 0.22), (0.90, 0.36)], 0.008), '#8a9ab0', bv=0.002, sh=0, ol=0.3)
        return fin(cv, 'gold', 'gold')
    # ---- splash: the first chamber of the Labyrinth, Expo 67
    cv.fill(vgrad('#0a0c12', '#141820'))
    ws = poly([(0.18, 0.02), (0.82, 0.02), (0.78, 0.56), (0.22, 0.56)])

    def wall_film(c):
        c.fill(vgrad('#5aa0e8', '#fff0c0', 0.02, 0.36))
        c.glow(ell(0.68, 0.14, 0.04), '#fffbe0', 0.08, 1.0)
        c.over('#e8c860', poly([(0.1, 0.40), (0.9, 0.36), (0.9, 0.6), (0.1, 0.6)]))
        c.over('#8ab04a', poly([(0.1, 0.36), (0.45, 0.30), (0.9, 0.34), (0.9, 0.42), (0.1, 0.44)]))
        c.over('#5a8a3a', ells([(x, 0.33, 0.03, 0.015) for x in np.arange(0.24, 0.80, 0.07)]))
    inside(cv, ws, wall_film)
    fs = poly([(0.26, 0.74), (0.74, 0.74), (0.92, 1.02), (0.08, 1.02)])

    def floor_film(c):
        c.fill(vgrad('#c8a040', '#7a9a3a', 0.74, 1.0))
        c.over('#e8d070', poly([(0.3, 0.74), (0.5, 0.74), (0.4, 1.02), (0.1, 1.02)]) * 0.7)
        c.over('#3a7ac8', sline([(0.6, 0.74), (0.55, 0.85), (0.66, 1.02)], 0.03))
    inside(cv, fs, floor_film)
    cv.glow(union(ws, fs), '#ffe8a0', 0.08, 0.35)
    for sx in (-1, 1):
        for k, y in enumerate((0.14, 0.30, 0.46, 0.62)):
            xin = 0.5 + sx * (0.30 + 0.02 * k)
            gal = poly([(xin, y), (0.5 + sx * 0.95, y - 0.02), (0.5 + sx * 0.95, y + 0.05), (xin, y + 0.04)])
            S(cv, gal, '#2a2e36', bv=0.003, gl=0.2, sh=0.4, ol=0.5)
            busts(cv, np.arange(xin + sx * 0.03, 0.5 + sx * 0.85, sx * 0.05), y - 0.005, 0.045,
                  ['#c84a2a', '#3a6ab0', '#e8c040', '#2a2a30', '#5a8a3a', '#f2ece0'], hats=('hair', 'long', 'bun', 'hair'),
                  hatcs={'long': '#c8903a'}, dim=0.25 - 0.05 * k, look=-sx)
            cv.add('#ffe8a0', gal * np.clip(1 - np.abs(XN - xin) / 0.4, 0, 1) * 0.12)
            S(cv, line([(xin, y - 0.01), (0.5 + sx * 0.95, y - 0.03)], 0.004), '#9aa4b0', bv=0.001, gl=0.5, sh=0.1, ol=0.3)
    return fin(cv, 'gold', 'gold')


def _film_strip(cv, pts, w, col='#241a12', frame='#e0b878', holes=True):
    """A strip of film along pts (polyline), w wide, with frames and sprocket holes."""
    m = sline(pts, w, 6)
    S(cv, m, col, bv=w * 0.2, gl=0.5, sh=0.4, ol=0.6)
    P_ = cr(pts, 6)
    fr = []
    for i in range(1, len(P_) - 1, 2):
        (x0, y0), (x1, y1) = P_[i - 1], P_[i + 1]
        L = math.hypot(x1 - x0, y1 - y0) or 1e-6
        nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        cx, cy = P_[i]
        fr.append([(cx + nx * w * 0.3, cy + ny * w * 0.3), (cx - nx * w * 0.3, cy - ny * w * 0.3)])
    cv.over(frame, lines(fr, w * 0.45) * m * 0.85)
    if holes:
        hs = []
        for i in range(0, len(P_), 2):
            (cx, cy) = P_[i]
            (x1, y1) = P_[min(i + 1, len(P_) - 1)]
            L = math.hypot(x1 - cx, y1 - cy) or 1e-6
            nx, ny = -(y1 - cy) / L, (x1 - cx) / L
            for k in (-0.42, 0.42):
                hs.append((cx + nx * w * k, cy + ny * w * k, w * 0.06, w * 0.06))
        cv.over('#f4ecd8', ells(hs) * m * 0.95)


@wonder
def hz_cinematheque_francaise():
    cv = Canvas(8225)
    if ICON:
        cv.fill(vgrad('#c8ccd2', '#e8e4dc', 0.0, 0.5))
        roofs = [(0.02, 0.30, 0.42), (0.26, 0.24, 0.40), (0.52, 0.28, 0.38), (0.74, 0.22, 0.44)]
        for (x, top, w) in roofs:
            S(cv, poly([(x, 0.62), (x, top + 0.08), (x + 0.04, top), (x + w - 0.04, top), (x + w, top + 0.08), (x + w, 0.62)]), '#8a96a4', bv=0.006, gl=0.3, sh=0.3, ol=0.55)
            cv.over('#5a6672', lines([((xx, top + 0.01), (xx, top + 0.08)) for xx in np.arange(x + 0.05, x + w - 0.03, 0.03)], 0.004) * 0.5)
            S(cv, rects([(xx - 0.015, top + 0.03, xx + 0.015, top + 0.08) for xx in (x + w * 0.3, x + w * 0.7)]), '#e8e4dc', bv=0.004, sh=0.2, ol=0.5)
            S(cv, rects([(x + w * 0.15, top - 0.06, x + w * 0.22, top), (x + w * 0.78, top - 0.05, x + w * 0.85, top)]), '#b06a4a', bv=0.004, sh=0.2, ol=0.5)
        cv.over('#d8d0c0', band(0.60, 1.1))
        cx, cy = 0.44, 0.78
        S(cv, ell(cx, cy, 0.34, 0.13), '#9aa2ac', bv=0.02, gl=0.6, sh=0.5, ol=0.65)
        S(cv, ell(cx, cy - 0.02, 0.30, 0.10), '#5a626c', bv=0.012, gl=0.4, sh=0, ol=0.5, depth=-1)
        S(cv, ell(cx, cy - 0.03, 0.24, 0.08), '#3a2a1c', bv=0.02, gl=0.5, sh=0.3, ol=0.6)
        S(cv, ell(cx, cy - 0.035, 0.07, 0.025), '#c8ccd2', bv=0.006, gl=0.6, sh=0, ol=0.5)
        for a in range(0, 360, 60):
            r_ = math.radians(a)
            D(cv, ell(cx + 0.15 * math.cos(r_), cy - 0.035 + 0.05 * math.sin(r_), 0.03, 0.012), '#2a1e14')
        _film_strip(cv, [(0.58, 0.74), (0.68, 0.62), (0.69, 0.46), (0.77, 0.32), (0.88, 0.20)], 0.085)
        lid = rot(ell(0.82, 0.70, 0.11, 0.17), -10, 0.82, 0.70)
        S(cv, lid, '#b8c0c8', bv=0.02, gl=0.7, sh=0.45, ol=0.6)
        return fin(cv, 'silver', 'silver')
    # ---- splash: a screening room of the Cinematheque, 1950s
    cv.fill(vgrad('#141416', '#0a0a0c'))
    scr = rect(0.20, 0.08, 0.80, 0.46)

    def silent(c):
        c.fill(vgrad('#d8d0c0', '#8a8478', 0.08, 0.46))
        c.over('#4a4640', poly([(0.20, 0.46), (0.20, 0.36), (0.45, 0.30), (0.80, 0.34), (0.80, 0.46)]))
        c.over('#2a2826', union(rect(0.52, 0.22, 0.70, 0.34), rect(0.62, 0.16, 0.66, 0.22), ell(0.56, 0.34, 0.03), ell(0.66, 0.34, 0.03)))
        c.over('#e8e4dc', blur(ell(0.66, 0.12, 0.05, 0.03), 0.01) * 0.8)
        c.over('#2a2826', union(ell(0.34, 0.27, 0.015), poly([(0.32, 0.29), (0.36, 0.29), (0.365, 0.36), (0.315, 0.36)])))
        c.mul(noise(c.rng, 90, 1) * 0.25, 1.0)
    inside(cv, scr, silent)
    S(cv, sub(rect(0.18, 0.06, 0.82, 0.48), scr), '#1a1a1c', bv=0.004, sh=0, ol=0.5)
    cv.add('#f4f0e8', blur(poly([(0.20, 0.08), (0.80, 0.08), (0.80, 0.46), (0.20, 0.46)]), 0.03) * 0.05)
    cv.add('#e8e8f0', blur(poly([(1.14, 0.20), (1.16, 0.24), (0.80, 0.46), (0.20, 0.08)]), 0.02) * 0.14)
    coats = ['#3a3a40', '#5a5446', '#2a2a30', '#6a5a48', '#4a4a52', '#7a6a50']
    for j, (y, s) in enumerate(((0.56, 0.07), (0.64, 0.085), (0.74, 0.10), (0.86, 0.12), (0.99, 0.14))):
        busts(cv, np.arange(-0.24 + 0.03 * j, 1.0, s * 0.85), y, s, coats, hats=('hair', 'beret', 'hair', 'long', 'bun'), dim=0.35 - 0.05 * j,
              look=1, jit=0.15, front=False)
        cv.add('#e8e8f0', band(y - s * 0.9, y - s * 0.6) * 0.0)
    for (x, y0, n) in ((1.0, 0.92, 7), (1.08, 0.92, 9), (1.18, 0.92, 6), (0.94, 0.92, 4)):
        for k in range(n):
            S(cv, ell(x, y0 - k * 0.035, 0.05, 0.016), '#8a8e96', bv=0.006, gl=0.6, sh=0.3, ol=0.55)
    man(cv, 1.10, 0.82, 0.40, '#1a1a1e', d=-1, skin=SKINS[1], hat='hair', legs='#141418', arm=(20, 10), slim=1.35, sh=0.35)
    return fin(cv, 'silver', 'silver')


# ============================================================== CT - the Tale: technologies
def open_book(cv, cx, cy, s, cover='#7a2a2a', pages='#f2e8cf', sh=0.45):
    """An open book seen from the front (like kit_extra.book, without its ruled lines). Returns (left, right) page masks."""
    S(cv, poly([(cx - s * 0.52, cy - s * 0.26), (cx, cy - s * 0.2), (cx + s * 0.52, cy - s * 0.26), (cx + s * 0.52, cy + s * 0.3), (cx, cy + s * 0.36),
                (cx - s * 0.52, cy + s * 0.3)]), cover, bv=0.014, gl=0.3, sh=sh, ol=0.6)
    out = []
    for sgn in (-1, 1):
        pm = poly([(cx, cy - s * 0.2), (cx + sgn * s * 0.47, cy - s * 0.27), (cx + sgn * s * 0.47, cy + s * 0.25), (cx, cy + s * 0.31)])
        S(cv, pm, pages, bv=0.02, depth=0.8, gl=0.1, sh=0.15, ol=0.5)
        out.append(pm)
    cv.mul(rect(cx - 0.006, cy - s * 0.2, cx + 0.006, cy + s * 0.33), 0.4)
    cv.mul(blur(rect(cx - s * 0.06, cy - s * 0.2, cx + s * 0.06, cy + s * 0.32), s * 0.04) * union(*out), 0.25)
    return out


def script_arabic(cx, cy, s, sgn, rows=5, rng=None, w=None):
    """Flowing right-to-left script on a page: horizontal strokes with loops and dots (no real letters)."""
    w = w or mw(0.008, 0.003)
    segs, dots = [], []
    for k in range(rows):
        y = cy - s * 0.12 + k * s * 0.085
        x0, x1 = cx + sgn * s * 0.07, cx + sgn * s * 0.42
        pts = []
        n = 18
        for i in range(n + 1):
            t = i / float(n)
            x = x0 + (x1 - x0) * t
            pts.append((x, y - s * 0.012 * (1 if i % 4 == 1 else 0) - s * 0.03 * (1 if i % 7 == 3 else 0) + (sgn * s * 0.004 * t)))
        segs.append(pts)
        for i in (3, 9, 14):
            t = i / float(n)
            dots.append((x0 + (x1 - x0) * t, y + (s * 0.025 if i % 2 else -s * 0.035), w * 0.8, w * 0.8))
    return union(lines(segs, w), ells(dots))


def script_latin(cx, cy, s, sgn, rows=5, w=None):
    """Rows of upright minim strokes grouped in words (suggests a Latin book hand, no real letters)."""
    w = w or mw(0.007, 0.0028)
    segs = []
    for k in range(rows):
        y = cy - s * 0.12 + k * s * 0.085
        x = cx + sgn * s * 0.07
        end = cx + sgn * s * 0.42
        i = 0
        while (x - end) * sgn < 0:
            segs.append(((x, y - s * 0.025), (x, y + s * 0.01)))
            x += sgn * s * 0.022
            i += 1
            if i % 4 == 0:
                x += sgn * s * 0.03
    return lines(segs, w)


@scene
def hz_tech_epic_poetry():
    cv = Canvas(8301)
    K.parchment(cv, '#c4a476')
    tab = sub(rrect(0.17, 0.13, 0.83, 0.88, 0.07), poly([(0.66, 0.06), (0.95, 0.06), (0.95, 0.40), (0.84, 0.34), (0.79, 0.25), (0.73, 0.21), (0.70, 0.13)]))
    S(cv, tab, vgrad('#d8a868', '#946234', 0.13, 0.88), bv=0.05, gl=0.25, sh=0.55, ol=0.65)
    texture(cv, tab, 0.18, 26)
    wd = []
    rng = cv.rng
    for y in np.arange(0.22, 0.83, 0.075):
        x = 0.25
        while x < 0.76:
            if rng.random() < 0.75:
                wd.append([(x, y - 0.014), (x + 0.032, y), (x, y + 0.014)])
                wd.append([(x + 0.03, y - 0.004), (x + 0.058, y - 0.004), (x + 0.058, y + 0.004), (x + 0.03, y + 0.004)])
            else:
                wd.append([(x + 0.01, y - 0.025), (x + 0.03, y - 0.025), (x + 0.02, y + 0.0)])
                wd.append([(x + 0.017, y - 0.005), (x + 0.023, y - 0.005), (x + 0.023, y + 0.022), (x + 0.017, y + 0.022)])
            x += rng.uniform(0.06, 0.085)
    cv.mul(polys(wd) * tab, 0.55)
    cv.add('#ffe0a8', shift(polys(wd), 0.004, 0.006) * tab * 0.2)
    cv.over('#2a160a', lines([[(0.73, 0.22), (0.66, 0.34), (0.69, 0.42), (0.60, 0.55), (0.63, 0.66)]], 0.012) * tab * 0.8)
    rim(cv, tab, '#ffd890', -1, -1, 0.7, 0.012)
    return fin(cv, 'azure')


@scene
def hz_tech_historiography():
    cv = Canvas(8302)
    K.parchment(cv, '#cdb488')
    sh_ = rect(0.17, 0.27, 0.83, 0.73)
    S(cv, sh_, vgrad('#f4e6c0', '#dcc898', 0.27, 0.73), bv=0.01, gl=0.15, sh=0.5, ol=0.6)
    cv.over('#b8a070', lines([((0.17, y), (0.83, y)) for y in np.arange(0.29, 0.73, 0.02)], 0.004) * sh_ * 0.25)
    rng = cv.rng
    segs = []
    for cx in (0.23, 0.42, 0.61):
        for y in np.arange(0.33, 0.69, 0.045):
            segs.append(((cx, y), (cx + rng.uniform(0.09, 0.15), y)))
    cv.over('#3a2414', lines(segs, 0.012) * 0.85)
    for x in (0.135, 0.865):
        S(cv, rrect(x - 0.05, 0.23, x + 0.05, 0.77, 0.04), vgrad('#e8d4a8', '#b49866', 0.23, 0.77), bv=0.03, gl=0.3, sh=0.4, ol=0.6)
        for y in (0.23, 0.77):
            S(cv, ell(x, y, 0.05, 0.02), '#d8c090', bv=0.008, gl=0.3, sh=0.1, ol=0.5)
            D(cv, ring(x, y, 0.025, 0.01, 0.006), '#8a6a3a')
    reed = line([(0.30, 0.90), (0.80, 0.42)], 0.028)
    S(cv, reed, vgrad('#e2c070', '#a0782e', 0.4, 0.9), bv=0.008, gl=0.5, sh=0.5, ol=0.6)
    cv.over('#7a5a20', lines([((0.44 + 0.1 * k, 0.77 - 0.096 * k), (0.455 + 0.1 * k, 0.785 - 0.096 * k)) for k in range(3)], 0.03) * reed * 0.6)
    S(cv, poly([(0.79, 0.43), (0.86, 0.36), (0.81, 0.44)]), '#3a2414', bv=0.003, sh=0.2, ol=0.5)
    return fin(cv, 'azure')


@scene
def hz_tech_translation_movement():
    cv = Canvas(8303)
    K.parchment(cv, '#2c4080')
    cv.add('#6a8ad8', blur(ell(0.5, 0.5, 0.4, 0.3), 0.06) * 0.25)
    lp, rp_ = open_book(cv, 0.5, 0.53, 0.86, cover='#1a2a62', pages='#f4e8c8')
    cv.over('#1a1a40', script_arabic(0.5, 0.53, 0.86, -1) * lp * 0.9)
    cv.over('#3a1a14', script_latin(0.5, 0.53, 0.86, 1) * rp_ * 0.85)
    cv.over('#b8242a', rects([(0.62, 0.395, 0.655, 0.43)]) * 0.0)
    g = sline([(0.29, 0.44), (0.42, 0.36), (0.58, 0.36), (0.71, 0.44)], 0.012)
    cv.glow(g, '#ffd860', 0.02, 0.8)
    S(cv, g, '#ffd860', bv=0.003, gl=0.8, sh=0, ol=0.3)
    D(cv, ells([(0.29, 0.44, 0.014, 0.014), (0.71, 0.44, 0.014, 0.014)]), '#ffe9a0', gl=0.8)
    return fin(cv, 'azure')


@scene
def hz_tech_the_novel():
    cv = Canvas(8304)
    K.parchment(cv, '#e2cc9e')
    cx, cy, s = 0.5, 0.45, 0.78
    cv.mul(blur(ell(cx + 0.02, cy + s * 0.42, s * 0.54, s * 0.07), 0.03), 0.45)
    cov = poly([(cx - s * 0.53, cy - s * 0.15), (cx, cy - s * 0.09), (cx + s * 0.53, cy - s * 0.15), (cx + s * 0.55, cy + s * 0.37), (cx, cy + s * 0.45),
                (cx - s * 0.55, cy + s * 0.37)])
    S(cv, cov, vgrad('#9a5228', '#5a2a10', cy - s * 0.2, cy + s * 0.45), bv=0.014, gl=0.35, sh=0.5, ol=0.65)
    t = s * 0.11
    for sg in (-1, 1):
        edge = poly([(cx, cy + s * 0.24), (cx + sg * s * 0.24, cy + s * 0.215), (cx + sg * s * 0.48, cy + s * 0.20), (cx + sg * s * 0.48, cy + s * 0.20 + t),
                     (cx + sg * s * 0.24, cy + s * 0.215 + t), (cx, cy + s * 0.24 + t * 0.8)])
        S(cv, edge, '#e8dcc0', bv=0.006, gl=0.1, sh=0.2, ol=0.55)
        cv.over('#a89470', lines([[(cx, cy + s * 0.24 + t * f * 0.8), (cx + sg * s * 0.24, cy + s * 0.215 + t * f), (cx + sg * s * 0.48, cy + s * 0.20 + t * f)]
                                  for f in (0.2, 0.4, 0.6, 0.8)], 0.005) * edge * 0.7)
        top = poly(cr([(cx, cy - s * 0.09), (cx + sg * s * 0.12, cy - s * 0.15), (cx + sg * s * 0.30, cy - s * 0.18), (cx + sg * s * 0.47, cy - s * 0.17),
                       (cx + sg * s * 0.48, cy + s * 0.20), (cx + sg * s * 0.24, cy + s * 0.215), (cx, cy + s * 0.24), (cx - sg * s * 0.004, cy + s * 0.08)], 4, True))
        S(cv, top, '#f6eedc', bv=0.02, depth=0.8, gl=0.1, sh=0.15, ol=0.5)
        cv.over('#b8a888', lines([((cx + sg * s * 0.08, cy - s * 0.08 + k * s * 0.06), (cx + sg * s * 0.42, cy - s * 0.11 + k * s * 0.06)) for k in range(5)], 0.006) * top * 0.45)
    cv.mul(blur(rect(cx - s * 0.05, cy - s * 0.1, cx + s * 0.05, cy + s * 0.26), s * 0.03) * band(cy - s * 0.12, cy + s * 0.25), 0.3)
    rib = ribbon([(cx + s * 0.02, cy - s * 0.09), (cx + s * 0.04, cy + s * 0.08), (cx + s * 0.07, cy + s * 0.22), (cx + s * 0.075, cy + s * 0.30),
                  (cx + s * 0.07, cy + s * 0.42)], s * 0.05, s * 0.05)
    S(cv, rib, '#c01828', bv=0.008, gl=0.55, sh=0.35, ol=0.6)
    tx, ty = cx + s * 0.07, cy + s * 0.42
    S(cv, poly([(tx - s * 0.025, ty - 0.01), (tx + s * 0.025, ty - 0.01), (tx + s * 0.028, ty + s * 0.07), (tx, ty + s * 0.045), (tx - s * 0.028, ty + s * 0.07)]),
      '#c01828', bv=0.006, gl=0.5, sh=0.3, ol=0.6)
    cv.over('#e8c050', lines([((cx - s * 0.51, cy + s * 0.33), (cx, cy + s * 0.41), (cx + s * 0.51, cy + s * 0.33))], 0.008) * cov * 0.0)
    return fin(cv, 'azure')


def birch_twig(cv, pts, n_leaves=5, leaf='#5ac040', w=None, sh=0.4):
    """A thin birch twig through pts with small serrated heart-shaped leaves."""
    w = w or mw(0.014, 0.006)
    S(cv, sline(pts, w), '#6a4a3a', bv=0.003, gl=0.3, sh=sh * 0.6, ol=0.55)
    P_ = cr(pts, 8)
    lv = []
    for k in range(n_leaves):
        i = int((k + 0.6) / n_leaves * (len(P_) - 2))
        (x0, y0), (x1, y1) = P_[i], P_[i + 1]
        a = math.degrees(math.atan2(y1 - y0, x1 - x0)) + (55 if k % 2 else -55)
        L = mw(0.12, 0.06) * (1.0 - 0.1 * (k % 3))
        r_ = math.radians(a)
        lx, ly = x0 + math.cos(r_) * L * 0.55, y0 + math.sin(r_) * L * 0.55
        pts_ = leafpts(lx, ly, L, L * 0.72, a, 10)
        lv.append([(px + 0.004 * math.sin(j * 2.1), py + 0.004 * math.cos(j * 1.7)) for j, (px, py) in enumerate(pts_)])
    m = polys(lv)
    S(cv, m, leaf, bv=mw(0.012, 0.005), gl=0.45, sh=sh, ol=0.6)
    return m


@scene
def hz_tech_folklore_studies():
    cv = Canvas(8305)
    K.parchment(cv, '#b8986a')
    R_ = lambda m: rot(m, 7, 0.5, 0.5)
    S(cv, R_(rect(0.12, 0.18, 0.88, 0.84)), '#3a4a3a', bv=0.012, gl=0.3, sh=0.5, ol=0.65)
    pgs = [R_(rect(0.15, 0.20, 0.495, 0.82)), R_(rect(0.505, 0.20, 0.85, 0.82))]
    for pm in pgs:
        S(cv, pm, '#f6efdc', bv=0.01, depth=0.8, gl=0.1, sh=0.15, ol=0.5)
    cv.over('#9ab0c8', R_(lines([((0.17, y), (0.83, y)) for y in np.arange(0.27, 0.80, 0.055)], 0.004)) * union(*pgs) * 0.5)
    rng = cv.rng
    segs = []
    for x0 in (0.18, 0.54):
        for k, y in enumerate(np.arange(0.27, 0.78, 0.055)):
            L = rng.uniform(0.14, 0.27) if k % 5 != 4 else 0.0
            if L:
                segs.append([(x0 + t * L, y - 0.008 - 0.01 * math.sin(t * 40 + k)) for t in np.linspace(0, 1, 10)])
    cv.over('#141418', R_(lines(segs, 0.009)) * 0.85)
    cv.mul(R_(rect(0.493, 0.20, 0.507, 0.82)), 0.35)
    birch_twig(cv, [(0.20, 0.86), (0.36, 0.68), (0.55, 0.54), (0.80, 0.30), (0.88, 0.16)], 6)
    cv.over('#f2eee6', lines([((0.40, 0.64), (0.42, 0.62)), ((0.62, 0.47), (0.64, 0.45)), ((0.78, 0.33), (0.80, 0.31))], 0.01) * 0.8)
    return fin(cv, 'azure')


@scene
def hz_tech_science_fiction():
    cv = Canvas(8306)
    cv.fill(vgrad('#081236', '#1e3a8a'))
    K.stars(cv, 45, region=lambda x, y: y < 0.75)
    cv.add('#3a6ad8', blur(ell(0.5, 0.75, 0.4, 0.2), 0.06) * 0.4)
    S(cv, poly([(0.06, 0.80), (0.5, 0.88), (0.94, 0.80), (0.90, 0.95), (0.5, 1.0), (0.10, 0.95)]), '#f6d21a', bv=0.012, gl=0.4, sh=0.5, ol=0.65)
    for sgn in (-1, 1):
        S(cv, poly([(0.5, 0.86), (0.5 + sgn * 0.40, 0.78), (0.5 + sgn * 0.38, 0.91), (0.5, 0.97)]), '#f6efdc', bv=0.01, gl=0.15, sh=0.2, ol=0.5)
        cv.over('#7a7a8a', lines([((0.5 + sgn * 0.06, 0.88 + 0.015 * k), (0.5 + sgn * 0.33, 0.83 + 0.015 * k)) for k in range(4)], 0.006) * 0.5)
    cv.glow(ell(0.5, 0.80, 0.08, 0.04), '#ffb040', 0.06, 0.9)
    plume(cv, [(0.44, 0.84, 0.05), (0.56, 0.84, 0.05), (0.5, 0.80, 0.045)], '#f4ecdc', 0.15)
    K.flame(cv, 0.5, 0.82, 0.16)
    K.rocket(cv, 0.5, 0.74, 0.60, col='#dfe5ec', trim='#2a4ab0')
    cv.add('#ffffff', lines([((0.40, 0.70), (0.40, 0.56)), ((0.62, 0.66), (0.62, 0.52))], 0.008) * 0.35)
    return fin(cv, 'azure')


def glass_disc(cv, cx, cy, rx, ry, ang=0.0, glow=1.0, n_rings=6, edge='#bfe8ff'):
    """A thin disc of clear quartz glass with glowing rings of microscopic dots."""
    R_ = lambda m: rot(m, ang, cx, cy)
    d = R_(ell(cx, cy, rx, ry))
    cv.add('#3ac8ff', blur(d, 0.03) * 0.25 * glow)
    S(cv, R_(ell(cx, cy + ry * 0.06, rx, ry)), '#8ab8d0', bv=0.006, gl=0.6, sh=0.4, ol=0.5)
    cv.over('#cfe8f4', d * 0.35)
    es = []
    for k in range(n_rings):
        f = 0.3 + 0.62 * k / max(1, n_rings - 1)
        n = int(24 + 40 * f)
        for i in range(n):
            a = 2 * math.pi * i / n
            es.append((cx + rx * f * math.cos(a), cy + ry * f * math.sin(a), max(0.002, rx * 0.012), max(0.002, ry * 0.012)))
    dm = R_(ells(es, soft=0.8))
    cv.glow(dm, '#3ad8ff', max(0.004, rx * 0.04), 0.9 * glow)
    cv.add('#c8f8ff', dm * glow)
    cv.add('#ffffff', R_(ellp(cx - rx * 0.35, cy - ry * 0.4, rx * 0.35, ry * 0.12, -10, soft=2.0)) * 0.45)
    S(cv, R_(ring(cx, cy, rx, ry, max(0.006, rx * 0.03))), edge, bv=0.003, gl=0.8, sh=0, ol=0.4)
    return d


@scene
def hz_tech_deep_time_archives():
    cv = Canvas(8307)
    cv.fill(rgrad(0.5, 0.48, 0.8, '#162a52', '#03061a'))
    K.stars(cv, 20)
    glass_disc(cv, 0.5, 0.50, 0.37, 0.25, ang=18, n_rings=6)
    return fin(cv, 'azure')


# ============================================================== CT - buildings and wonders
@scene
def hz_rhapsodes_hall():
    cv = Canvas(8311)
    cv.fill(vgrad('#d0703e', '#a8502a'))
    texture(cv, rect(XMIN, 0, XMAX, 1), 0.1, 10)
    mb = rect(XMIN, 0.89, XMAX, 0.96)
    cv.over('#1a120c', mb)
    key = []
    for x in np.arange(-0.02, 1.0, 0.08):
        key.append([(x, 0.945), (x, 0.905), (x + 0.05, 0.905), (x + 0.05, 0.93), (x + 0.025, 0.93), (x + 0.025, 0.918)])
    cv.over('#d0703e', lines(key, mw(0.009, 0.004)) * 0.95)
    for (pts, sd) in (([(0.02, 0.86), (0.08, 0.60), (0.06, 0.30), (0.14, 0.12)], 1), ([(0.98, 0.86), (0.92, 0.62), (0.95, 0.34), (0.88, 0.14)], -1)):
        S(cv, sline(pts, mw(0.012, 0.005)), '#4a3a1e', bv=0.003, sh=0.2, ol=0.5)
        P_ = cr(pts, 6)
        lv = [leafpts(P_[i][0] + sd * 0.03 * (1 if i % 2 else -1), P_[i][1], mw(0.07, 0.04), mw(0.022, 0.012), 90 + sd * (40 if i % 2 else -40)) for i in range(1, len(P_), 2)]
        S(cv, polys(lv), '#7a8a3a', bv=0.006, gl=0.3, sh=0.3, ol=0.55)
    S(cv, rect(0.26, 0.80, 0.74, 0.88), '#e8e2d4', bv=0.01, gl=0.25, sh=0.45, ol=0.6)
    S(cv, line([(0.33, 0.20), (0.35, 0.81)], mw(0.016, 0.006)), '#5a3a1e', bv=0.004, gl=0.4, sh=0.3, ol=0.55)
    hand, m, (hx, hy, hr) = man(cv, 0.48, 0.80, 0.64, '#f4f0e6', d=1, skin='#c8885a', hat='hair', hatc='#2a1a10', robe=0.0,
                                arm=(150, 160), arm2=(30, -30), sh=0.4)
    cv.over('#c8c0b0', lines([((0.43, 0.36), (0.40, 0.78)), ((0.50, 0.38), (0.53, 0.78)), ((0.46, 0.45), (0.46, 0.78))], mw(0.007, 0.003)) * m * 0.5)
    S(cv, ell(hx + 0.02, hy + hr * 0.75, hr * 0.7, hr * 0.55) * band(hy + hr * 0.3, 1), '#2a1a10', bv=0.004, sh=0, ol=0.4)
    return fin(cv, 'bronze')


@scene
def hz_annals_office():
    cv = Canvas(8312)
    cv.fill(vgrad('#c8b08a', '#9a8460'))
    cv.over('#7a6446', courses(XMIN, 0.0, XMAX, 0.84, 0.09, 0.22, mw(0.008, 0.003), cv.rng, 0.15) * 0.6)
    texture(cv, rect(XMIN, 0, XMAX, 0.84), 0.15, 14)
    S(cv, rect(XMIN, 0.84, XMAX, 1.1), vgrad('#8a7a62', '#5a4c3a', 0.84, 1.0), bv=0.004, gl=0.1, sh=0.3, ol=0.5)
    R_ = lambda m: rot(m, -5, 0.5, 0.86)
    S(cv, R_(rect(0.16, 0.10, 0.84, 0.86)), '#6a4a2a', bv=0.012, gl=0.3, sh=0.55, ol=0.65)
    bd = R_(rect(0.19, 0.13, 0.81, 0.83))
    S(cv, bd, vgrad('#fbf8f0', '#e8e2d2', 0.13, 0.83), bv=0.008, gl=0.15, sh=0, ol=0.4)
    rng = cv.rng
    segs, dots = [], []
    for x0 in (0.23, 0.53):
        for y in np.arange(0.18, 0.80, 0.052):
            segs.append(((x0, y), (x0 + rng.uniform(0.10, 0.16), y)))
            dots.append(((x0 + 0.20, y), (x0 + 0.20 + rng.uniform(0.03, 0.06), y)))
    cv.over('#141210', R_(lines(segs + dots, 0.011)) * bd * 0.9)
    cv.over('#a82a1e', R_(lines([((0.23, 0.155), (0.77, 0.155))], 0.012)) * 0.9)
    S(cv, ell(0.80, 0.88, 0.07, 0.04), '#8a7a62', bv=0.02, gl=0.2, sh=0.4, ol=0.6)
    return fin(cv, 'bronze')


def bamboo_bundle(cv, x0, x1, cy, h, col='#e2c264', cord='#c8282a', end='right'):
    """A rolled bundle of bamboo slips lying on its side, tied with red cords."""
    body = rrect(x0, cy - h / 2, x1, cy + h / 2, h * 0.25)
    S(cv, body, vgrad(lighten(col, 0.15), darken(col, 0.3), cy - h / 2, cy + h / 2), bv=h * 0.25, gl=0.35, sh=0.45, ol=0.6)
    cv.over(darken(col, 0.4), lines([((x, cy - h / 2), (x, cy + h / 2)) for x in np.arange(x0 + 0.02, x1, max(0.012, h * 0.16))], mw(0.005, 0.002)) * body * 0.5)
    ex = x1 if end == 'right' else x0
    S(cv, ell(ex, cy, h * 0.28, h * 0.5), lighten(col, 0.1), bv=h * 0.12, gl=0.3, sh=0.1, ol=0.55)
    cv.over(darken(col, 0.45), union(*[ring(ex, cy, h * 0.28 * f, h * 0.5 * f, mw(0.006, 0.0022)) for f in (0.3, 0.55, 0.8)]) * 0.7)
    for t in (0.28, 0.72):
        x = x0 + (x1 - x0) * t
        D(cv, rect(x - h * 0.06, cy - h / 2 - 0.004, x + h * 0.06, cy + h / 2 + 0.004), cord, bv=0.004, gl=0.4)


@wonder
def hz_grand_historian():
    cv = Canvas(8313)
    if ICON:
        cv.fill(rgrad(0.55, 0.5, 0.8, '#7a1e16', '#2a0806'))
        texture(cv, rect(0, 0, 1, 1), 0.12, 12)
        for (x0, x1, cy) in ((0.16, 0.76, 0.80), (0.24, 0.86, 0.67), (0.18, 0.78, 0.54), (0.28, 0.84, 0.41)):
            bamboo_bundle(cv, x0, x1, cy, 0.125)
        brush = line([(0.32, 0.31), (0.88, 0.22)], 0.022)
        S(cv, brush, '#2a1a12', bv=0.006, gl=0.7, sh=0.45, ol=0.6)
        S(cv, poly([(0.32, 0.29), (0.32, 0.33), (0.22, 0.335), (0.17, 0.33)]), '#141010', bv=0.006, gl=0.3, sh=0.35, ol=0.6)
        S(cv, rect(0.31, 0.29, 0.34, 0.335), '#c8a050', bv=0.003, gl=0.6, sh=0.1, ol=0.5)
        return fin(cv, 'gold', 'gold')
    # ---- splash: the archive hall of a Han palace in Chang'an
    rm = room(cv, (-0.10, 0.04, 1.10, 0.66), (0.5, 0.42), '#3a1a12', vgrad('#4a2a18', '#24120a', 0.66, 1.0), ceil='#1a0a06', left='#2a120c', right='#2a120c')
    for x in np.arange(-0.10, 1.12, 0.24):
        S(cv, rect(x, 0.04, x + 0.045, 0.66), vgrad('#b02a20', '#6a120c', 0.04, 0.66), bv=0.01, gl=0.35, sh=0.4, ol=0.55)
    for x in np.arange(-0.04, 1.06, 0.24):
        for y in (0.16, 0.30, 0.44, 0.58):
            S(cv, rect(x, y, x + 0.17, y + 0.012), '#1a1414', bv=0.003, gl=0.5, sh=0.3, ol=0.5)
            for k in range(6):
                bx = x + 0.015 + k * 0.026
                S(cv, ell(bx, y - 0.025, 0.012, 0.024), '#d8b860' if k % 3 else '#c8c0a8', bv=0.004, gl=0.3, sh=0.2, ol=0.5)
                if k % 3 == 0:
                    D(cv, rect(bx - 0.012, y - 0.03, bx + 0.012, y - 0.022), '#c8282a', bv=0.002)
    planks(cv, rm['floor'], (0.5, 0.42), 0.66, 16, '#120804', 0.4)
    ax, ay = 1.02, 0.56
    S(cv, rect(ax - 0.01, ay, ax + 0.01, 0.80), '#6a4a2a', bv=0.003, sh=0.3, ol=0.5)
    S(cv, poly([(ax - 0.06, 0.82), (ax + 0.06, 0.82), (ax + 0.03, 0.78), (ax - 0.03, 0.78)]), '#7a5a2a', bv=0.004, sh=0.3, ol=0.5)
    for (rx_, ry_, a) in ((0.10, 0.10, 0), (0.10, 0.035, 25), (0.10, 0.04, -40), (0.035, 0.10, 0)):
        S(cv, rot(ring(ax, ay - 0.06, rx_, ry_, 0.007), a, ax, ay - 0.06), '#b88a3a', bv=0.003, gl=0.7, sh=0.25, ol=0.5)
    D(cv, ell(ax, ay - 0.06, 0.012), '#e8c060', gl=0.8)
    hand, m, hh = man(cv, 0.50, 0.97, 0.56, '#24242a', d=1, skin=SKINS[1], hat='futou', robe=0.0, arm=(80, 100), arm2=(60, 80), sh=0.35)
    cv.over('#2a1a10', ell(hh[0] + 0.012, hh[1] + hh[2] * 0.8, hh[2] * 0.55, hh[2] * 0.6) * band(hh[1] + hh[2] * 0.4, 1))
    tt = poly([(0.30, 0.74), (0.80, 0.74), (0.86, 0.82), (0.24, 0.82)])
    S(cv, tt, '#1a1010', bv=0.006, gl=0.6, sh=0.5, ol=0.55)
    S(cv, rect(0.24, 0.82, 0.86, 0.86), '#2a1414', bv=0.004, gl=0.4, sh=0.3, ol=0.5)
    sl = poly([(0.46, 0.755), (0.70, 0.755), (0.72, 0.80), (0.44, 0.80)])
    S(cv, sl, '#e8c870', bv=0.003, gl=0.3, sh=0.25, ol=0.45)
    cv.over('#8a6a2a', lines([((x, 0.755), (x + 0.004, 0.80)) for x in np.arange(0.465, 0.71, 0.012)], 0.002) * sl * 0.7)
    cv.over('#1a1410', lines([((x, 0.765), (x + 0.002, 0.79)) for x in np.arange(0.47, 0.60, 0.012)], 0.003) * sl * 0.6)
    for (x0, x1, cy) in ((0.30, 0.42, 0.765), (0.31, 0.41, 0.735)):
        bamboo_bundle(cv, x0, x1, cy, 0.03)
    lx, ly = 0.78, 0.74
    S(cv, union(rect(lx - 0.008, ly - 0.07, lx + 0.008, ly), ell(lx, ly, 0.03, 0.01), ell(lx, ly - 0.07, 0.03, 0.01)), '#a8783a', bv=0.004, gl=0.6, sh=0.3, ol=0.5)
    flame_s(cv, lx, ly - 0.075, 0.04, glow=0.9)
    cv.add('#ffc870', blur(ell(lx, ly - 0.1, 0.35, 0.3), 0.08) * 0.25)
    return fin(cv, 'gold', 'gold')


def sleeve_arm(cv, pts, w0, w1, cloth, cuff=None, skin='#e0b088', hand=True, sh=0.45):
    """An arm in a sleeve along pts (shoulder side first), tapering w0 -> w1, ending in a hand. Returns the hand point."""
    m = ribbon(cr(pts, 6), w0, w1)
    S(cv, m, cloth, bv=w1 * 0.4, gl=0.35, sh=sh, ol=0.6)
    hx, hy = pts[-1]
    if cuff:
        (ax, ay), (bx, by) = pts[-2], pts[-1]
        L = math.hypot(bx - ax, by - ay) or 1e-6
        ux, uy = (bx - ax) / L, (by - ay) / L
        S(cv, line([(hx - ux * w1 * 0.35, hy - uy * w1 * 0.35), (hx - ux * w1 * 0.05, hy - uy * w1 * 0.05)], w1 * 1.15), cuff, bv=w1 * 0.2, gl=0.3, sh=0.2, ol=0.55)
    if hand:
        (ax, ay), (bx, by) = pts[-2], pts[-1]
        L = math.hypot(bx - ax, by - ay) or 1e-6
        ux, uy = (bx - ax) / L, (by - ay) / L
        hm = union(ell(hx + ux * w1 * 0.45, hy + uy * w1 * 0.45, w1 * 0.55, w1 * 0.42),
                   line([(hx + ux * w1 * 0.5, hy + uy * w1 * 0.5), (hx + ux * w1 * 1.1, hy + uy * w1 * 1.1 + w1 * 0.1)], w1 * 0.32))
        S(cv, hm, skin, bv=w1 * 0.2, gl=0.3, sh=0.25, ol=0.55)
        return (hx + ux * w1 * 0.9, hy + uy * w1 * 0.9)
    return (hx, hy)


@scene
def hz_house_of_interpreters():
    cv = Canvas(8314)
    K.interior(cv, '#2a1c14', '#5a4430', 0.5, 0.3)
    S(cv, poly([(XMIN, 0.50), (XMAX, 0.50), (XMAX, 1.1), (XMIN, 1.1)]), vgrad('#a8723e', '#6a4220', 0.5, 1.0), bv=0.004, gl=0.2, sh=0.3, ol=0.5)
    cv.over('#5a3a1a', lines([((XMIN, y), (XMAX, y)) for y in (0.62, 0.78, 0.94)], 0.006) * 0.3)
    sleeve_arm(cv, [(-0.05, 0.40), (0.18, 0.50), (0.38, 0.58)], 0.30, 0.12, '#24408a', cuff='#e8e0cc', skin='#e8bc90')
    cv.over('#e8c860', (ring(0.10, 0.46, 0.05, 0.05, 0.008) + ring(0.22, 0.52, 0.035, 0.035, 0.008)) * 0.7)
    cv.over('#e8c860', ribbon(cr([(-0.05, 0.40), (0.18, 0.50), (0.38, 0.58)], 6), 0.30, 0.12) * 0.0)
    sleeve_arm(cv, [(1.05, 0.44), (0.82, 0.54), (0.64, 0.60)], 0.18, 0.10, '#7a1a22', cuff='#f4f0e6', skin='#f0c8a4')
    cv.over('#f4ece0', lines([((0.86, 0.48), (0.84, 0.58)), ((0.94, 0.45), (0.92, 0.55))], 0.014) * 0.9)
    lt = rot(rect(0.40, 0.52, 0.64, 0.68), -6, 0.52, 0.60)
    S(cv, lt, '#f6eedc', bv=0.008, gl=0.2, sh=0.5, ol=0.6)
    cv.over('#c8b898', rot(lines([((0.40, 0.52), (0.52, 0.60)), ((0.64, 0.52), (0.52, 0.60))], 0.006), -6, 0.52, 0.60) * 0.8)
    S(cv, ell(0.52, 0.61, 0.045), '#c01e22', bv=0.014, gl=0.6, sh=0.3, ol=0.6)
    D(cv, star(0.52, 0.61, 0.025, 6, 0.5), '#8a0e12', bv=0.004)
    return fin(cv, 'bronze')


def toledo_cathedral(cv, cx, base, s, stone='#e0c088', shade='#b08a50'):
    """Toledo cathedral from the west: the tall Gothic tower with its spiked spire, the nave and the domed chapel tower."""
    T = lambda u, v: (cx + u * s, base - v * s)
    S(cv, poly([T(-0.30, 0), T(-0.30, 0.42), T(0.0, 0.62), T(0.30, 0.42), T(0.30, 0)]), stone, bv=0.006, gl=0.2, sh=0.35, ol=0.55)
    cv.over(shade, poly([T(0.0, 0.62), T(0.30, 0.42), T(0.30, 0)]) * 0.0)
    S(cv, union(rect(*T(-0.10, 0.28), *T(0.10, 0.0)), ell(*T(0, 0.28), 0.10 * s, 0.10 * s)), '#5a3a26', bv=0.004, sh=0, ol=0.45, depth=-1)
    S(cv, ring(*T(0, 0.40), 0.07 * s, 0.07 * s, max(0.004, 0.02 * s)), '#8a6a3a', bv=0.003, sh=0, ol=0.4)
    tx = -0.42
    S(cv, rect(*T(tx - 0.10, 1.05), *T(tx + 0.10, 0.0)), stone, bv=0.008, gl=0.25, sh=0.4, ol=0.6)
    cv.over(shade, rect(*T(tx + 0.03, 1.05), *T(tx + 0.10, 0.0)) * 0.45)
    S(cv, rect(*T(tx - 0.075, 1.38), *T(tx + 0.075, 1.05)), stone, bv=0.006, gl=0.25, sh=0.35, ol=0.6)
    for v in (0.35, 0.70, 1.15):
        S(cv, union(rect(*T(tx - 0.03, v + 0.14), *T(tx + 0.03, v)), ell(*T(tx, v + 0.14), 0.03 * s, 0.03 * s)), '#4a3020', bv=0.002, sh=0, ol=0.4, depth=-1)
    sp = poly([T(tx - 0.07, 1.38), T(tx, 1.95), T(tx + 0.07, 1.38)])
    S(cv, sp, stone, bv=0.006, gl=0.3, sh=0.35, ol=0.6)
    for (v, w) in ((1.48, 0.075), (1.62, 0.055), (1.76, 0.035)):
        S(cv, polys([[T(tx + u - 0.012, v), T(tx + u, v + 0.07), T(tx + u + 0.012, v)] for u in np.linspace(-w, w, 4)]), '#3a3434', bv=0.002, gl=0.4, sh=0.2, ol=0.5)
        S(cv, rect(*T(tx - w, v + 0.012), *T(tx + w, v)), '#3a3434', bv=0.002, sh=0.1, ol=0.45)
    dx = 0.42
    S(cv, rect(*T(dx - 0.09, 0.72), *T(dx + 0.09, 0.0)), stone, bv=0.006, gl=0.25, sh=0.4, ol=0.6)
    cv.over(shade, rect(*T(dx + 0.03, 0.72), *T(dx + 0.09, 0.0)) * 0.45)
    S(cv, rect(*T(dx - 0.075, 0.84), *T(dx + 0.075, 0.72)), stone, bv=0.005, gl=0.25, sh=0.3, ol=0.55)
    S(cv, ell(*T(dx, 0.84), 0.075 * s, 0.075 * s) * band(-1, T(0, 0.84)[1]), '#4a5a5a', bv=0.02 * s, gl=0.5, sh=0.3, ol=0.6)
    S(cv, line([T(dx, 0.91), T(dx, 1.0)], max(0.004, 0.012 * s)), '#3a3434', bv=0.002, sh=0.1, ol=0.4)


@wonder
def hz_toledo_translators():
    cv = Canvas(8315)
    if ICON:
        K.sky(cv, 'day', horizon=0.62, clouds=0.25)
        cv.over(vgrad('#c8a060', '#9a7440', 0.52, 0.66), poly([(XMIN, 0.66), (0.0, 0.56), (0.4, 0.54), (0.8, 0.55), (XMAX, 0.6), (XMAX, 0.7), (XMIN, 0.7)]))
        toledo_cathedral(cv, 0.62, 0.58, 0.25)
        lp, rp_ = open_book(cv, 0.5, 0.80, 0.80, cover='#2a3a7a', pages='#f4e8c8')
        cv.over('#1a1a40', script_arabic(0.5, 0.80, 0.80, -1, rows=4) * lp * 0.9)
        cv.over('#3a1a14', script_latin(0.5, 0.80, 0.80, 1, rows=4) * rp_ * 0.85)
        return fin(cv, 'gold', 'gold')
    # ---- splash: the scriptorium beside the cathedral, twelfth century
    cv.fill(vgrad('#8a6a44', '#4a3420'))
    for x in np.arange(-0.25, 1.3, 0.30):
        S(cv, arc(x + 0.15, 0.40, 0.15, 0.36, 180, 360, 0.02), '#c8a470', bv=0.006, gl=0.3, sh=0.3, ol=0.5)
        S(cv, rect(x - 0.012, 0.40, x + 0.012, 0.70), '#c8a470', bv=0.006, gl=0.3, sh=0.3, ol=0.5)
    cv.over('#d8b884', rect(XMIN, 0.40, XMAX, 0.70) * 0.35)
    cv.over(vgrad('#6a4a2a', '#3a2614', 0.70, 1.0), band(0.70, 1.1))
    wx, wy = 0.98, 0.42
    hs = union(ell(wx, wy, 0.15, 0.17) * band(-1, wy + 0.06), rect(wx - 0.12, wy, wx + 0.12, 0.68))

    def gorge(c):
        c.fill(vgrad('#7aaee0', '#f0dcb0', 0.2, 0.55))
        c.over('#b89060', poly([(0.80, 0.68), (0.82, 0.42), (0.90, 0.36), (1.0, 0.40), (1.1, 0.36), (1.16, 0.44), (1.16, 0.68)]))
        c.over('#d8b880', rects([(x, 0.37 - 0.02 * math.sin(x * 50), x + 0.02, 0.42) for x in np.arange(0.84, 1.14, 0.03)]))
        c.over('#7a5a34', poly([(0.80, 0.68), (0.86, 0.54), (0.94, 0.58), (1.02, 0.52), (1.12, 0.56), (1.16, 0.68)]))
        c.over('#3a7aa8', poly([(0.84, 0.68), (0.92, 0.60), (1.06, 0.60), (1.14, 0.68)]))
    window_view(cv, hs, gorge, '#c8a470', None, 0.02)
    S(cv, sub(ell(wx, wy, 0.17, 0.19) * band(-1, wy + 0.06), ell(wx, wy, 0.15, 0.17)), '#e0c48c', bv=0.004, gl=0.3, sh=0.3, ol=0.5)
    # tables with codices and astrolabes
    S(cv, poly([(-0.20, 0.72), (0.86, 0.72), (0.92, 0.80), (-0.24, 0.80)]), '#7a4a26', bv=0.004, gl=0.3, sh=0.4, ol=0.5)
    S(cv, rect(-0.24, 0.80, 0.92, 0.84), '#5a3418', bv=0.003, sh=0.3, ol=0.5)
    for (x, c) in ((-0.16, '#7a2a2a'), (-0.13, '#2a4a7a'), (0.80, '#3a5a2a')):
        for k in range(3):
            S(cv, rect(x - 0.04, 0.715 - k * 0.018, x + 0.04, 0.73 - k * 0.018), [c, '#8a5a2a', '#5a3a6a'][k], bv=0.003, gl=0.3, sh=0.25, ol=0.5)
    for (x, y, r) in ((0.06, 0.70, 0.045), (0.72, 0.69, 0.04)):
        S(cv, ell(x, y, r), '#d8a838', bv=0.006, gl=0.7, sh=0.35, ol=0.55)
        cv.over('#7a5a1a', (ring(x, y, r * 0.75, r * 0.75, 0.003) + lines([((x - r, y), (x + r, y)), ((x, y - r), (x, y + r))], 0.003)) * 0.7)
        S(cv, line([(x - r * 0.9, y + r * 0.3), (x + r * 0.9, y - r * 0.3)], 0.004), '#5a3a10', bv=0.001, sh=0.1, ol=0.3)
    man(cv, 0.12, 0.98, 0.52, '#2a3a6a', d=1, skin=SKINS[2], hat='turban', hatc='#e8e0cc', robe=0.0, arm=(70, 90), arm2=(60, 100), sh=0.35)
    lp, rp_ = open_book(cv, 0.24, 0.62, 0.16, cover='#5a2a1a', pages='#f2e6c4', sh=0.3)
    cv.over('#1a1a40', script_arabic(0.24, 0.62, 0.16, -1, 4, w=0.0025) * lp)
    cv.over('#1a1a40', script_arabic(0.24, 0.62, 0.16, 1, 4, w=0.0025) * rp_)
    S(cv, poly([(0.38, 0.62), (0.58, 0.58), (0.60, 0.72), (0.40, 0.74)]), '#6a4426', bv=0.004, gl=0.3, sh=0.4, ol=0.5)
    S(cv, rect(0.47, 0.72, 0.49, 0.98), '#4a2a14', bv=0.003, sh=0.3, ol=0.5)
    hand, m, hh = man(cv, 0.56, 0.98, 0.50, '#6a4a2e', d=-1, skin=SKINS[1], hat='tonsure', robe=0.0, arm=(60, 80), sh=0.35, lean=0.1)
    pg = poly([(0.41, 0.615), (0.56, 0.585), (0.575, 0.69), (0.425, 0.715)])
    S(cv, pg, '#f2e6c4', bv=0.003, gl=0.1, sh=0.2, ol=0.45)
    cv.over('#3a1a14', script_latin(0.40, 0.66, 0.14, 1, 4, w=0.0025) * pg * 0.8)
    hand, m, hh = man(cv, 0.80, 0.97, 0.46, '#a8302a', d=-1, skin=SKINS[0], hat='hair', hatc='#4a3020', legs='#3a4a6a', arm=(90, 60), sh=0.35)
    if hand is not None:
        dg = rect(hand[0] - 0.09, hand[1] - 0.06, hand[0] + 0.01, hand[1] + 0.03)
        S(cv, dg, '#f2e6c4', bv=0.003, gl=0.1, sh=0.3, ol=0.5)
        cv.over('#2a3a7a', (ring(hand[0] - 0.04, hand[1] - 0.015, 0.03, 0.03, 0.003) + ell(hand[0] - 0.04, hand[1] - 0.015, 0.005)) * 0.8)
    cv.add('#ffe0b0', blur(hs, 0.08) * 0.15)
    return fin(cv, 'gold', 'gold')


def marble_tex(rng, c1, c2):
    n = noise(rng, 18, 4)
    v = (np.sin((XN * 20 + YN * 60) + n * 9) * 0.5 + 0.5)[..., None]
    return C(c1) * (1 - v) + C(c2) * v


@scene
def hz_circulating_library():
    cv = Canvas(8316)
    cv.fill(vgrad('#3a2414', '#1e120a'))
    rng = cv.rng
    for (y0, y1) in ((0.08, 0.46), (0.52, 0.90)):
        S(cv, rect(XMIN, y1, XMAX, y1 + 0.04), '#6a4226', bv=0.006, gl=0.3, sh=0.5, ol=0.6)
        x = 0.07
        k = 0
        sets = [('#b8343a', '#e86a5a'), ('#2a4a9a', '#6a8ad8'), ('#7a2a6a', '#c86ab0'), ('#2a6a5a', '#6ab09a'), ('#b8343a', '#e8b06a')]
        while x < 0.92:
            c1, c2 = sets[k % len(sets)]
            tex = marble_tex(rng, c1, c2)
            hh = rng.uniform(0.30, 0.36)
            for j in range(3):
                w = 0.07
                bk = rect(x, y1 - hh, x + w, y1)
                S(cv, bk, tex, bv=0.01, gl=0.3, sh=0.35, ol=0.6)
                S(cv, rect(x + 0.012, y1 - hh, x + w - 0.012, y1), '#6a3a1a', bv=0.008, gl=0.45, sh=0.0, ol=0.4)
                D(cv, rect(x + 0.016, y1 - hh * 0.80, x + w - 0.016, y1 - hh * 0.66), '#f2e8cc', bv=0.003)
                cv.over('#e8c050', lines([((x + 0.012, y1 - hh * 0.9), (x + w - 0.012, y1 - hh * 0.9)), ((x + 0.012, y1 - hh * 0.2), (x + w - 0.012, y1 - hh * 0.2))], mw(0.008, 0.003)) * 0.85)
                x += w + 0.004
            x += 0.02
            k += 1
    tx, ty = 0.425, 0.76
    S(cv, line([(tx, 0.70), (tx + 0.01, ty)], mw(0.006, 0.003)), '#e8e0cc', bv=0.002, sh=0.1, ol=0.4)
    S(cv, rot(rect(tx - 0.035, ty, tx + 0.045, ty + 0.10), -10, tx, ty), '#fbf6e8', bv=0.006, gl=0.2, sh=0.45, ol=0.6)
    cv.over('#3a3a40', rot(lines([((tx - 0.02, ty + 0.03 + 0.02 * k), (tx + 0.03, ty + 0.03 + 0.02 * k)) for k in range(3)], mw(0.006, 0.0025)), -10, tx, ty) * 0.7)
    return fin(cv, 'bronze')


@scene
def hz_gazette_office():
    cv = Canvas(8317)
    cv.fill(vgrad('#4a2e1a', '#2a180c'))
    texture(cv, rect(XMIN, 0, XMAX, 1), 0.2, 8)
    R_ = lambda m: rot(m, 5, 0.46, 0.5)
    pg = R_(rect(0.12, 0.10, 0.80, 0.90))
    S(cv, pg, vgrad('#f6eedc', '#e2d6b8', 0.1, 0.9), bv=0.008, gl=0.1, sh=0.55, ol=0.6)
    tb = R_(rect(0.16, 0.14, 0.76, 0.27))
    cv.over('#141210', tb * 0.95)
    D(cv, R_(star(0.46, 0.205, 0.045, 8, 0.5)), '#f2e8cc', bv=0.004)
    cv.over('#f2e8cc', R_(lines([((0.21, 0.205), (0.36, 0.205)), ((0.56, 0.205), (0.71, 0.205))], 0.018)) * 0.85)
    cv.over('#c01e22', R_(rect(0.16, 0.285, 0.76, 0.298)) * 0.95)
    rng = cv.rng
    segs = []
    for x0 in (0.17, 0.48):
        for y in np.arange(0.33, 0.86, 0.026):
            segs.append(((x0, y), (x0 + rng.uniform(0.22, 0.27), y)))
    cv.over('#2a2420', R_(lines(segs, mw(0.008, 0.003))) * 0.75)
    cv.over('#2a2420', R_(rect(0.455, 0.32, 0.46, 0.86)) * 0.6)
    cv.mul(R_(blur(rect(0.455, 0.10, 0.475, 0.90), 0.01)), 0.15)
    qm = poly(leafpts(0.80, 0.40, 0.40, 0.10, -62, 12))
    S(cv, qm, '#f8f6f0', bv=0.012, gl=0.4, sh=0.5, ol=0.6)
    cv.over('#b8b4aa', line([(0.70, 0.58), (0.89, 0.22)], mw(0.006, 0.003)) * qm * 0.7)
    S(cv, line([(0.70, 0.58), (0.67, 0.66)], mw(0.012, 0.005)), '#d8d0b8', bv=0.003, gl=0.4, sh=0.3, ol=0.5)
    return fin(cv, 'bronze')


def quixote_group(cv, x, base, s, col='#141012', knight='#141012', armour=None, basin=None, charge=False, donkey_x=None, sancho=None, lance_to=None):
    """Don Quixote on Rocinante (and optionally Sancho on his donkey). col: horse colour; s = withers height of the horse."""
    hz = qz_horse(cv, x, base, s, d=1, col=col, mane=None, pose='gallop' if charge else 'tap', neck=(-10 if charge else 6),
                  tail='stream' if charge else 'hang', gloss=0.3, ol=0.65, eye=False, sh=0.35)
    M = hz['M']
    seat, knee, foot = M(-0.02, 1.18), M(0.20, 1.02), M(0.16, 0.70)
    shl, hc = M(0.02, 1.80), M(0.04, 2.02)
    arm = armour or knight
    cv.shape(line([seat, knee, foot], s * 0.08), arm, bevel=s * 0.03, gloss=0.5, shadow=0.25, outline=0.6, ow=mw(0.01, 0.004))
    cv.shape(line([seat, shl], s * 0.16), arm, bevel=s * 0.05, gloss=0.5, shadow=0.25, outline=0.6, ow=mw(0.01, 0.004))
    hr = s * 0.10
    cv.shape(ell(hc[0], hc[1], hr * 0.9, hr * 1.05), arm if armour is None else '#d8b08a', bevel=hr * 0.4, gloss=0.3, shadow=0, outline=0.6, ow=mw(0.01, 0.004))
    bm = union(ell(hc[0], hc[1] - hr * 0.55, hr * 0.95, hr * 0.7) * band(-1, hc[1] - hr * 0.5), ell(hc[0] + hr * 0.2, hc[1] - hr * 0.5, hr * 1.5, hr * 0.22))
    cv.shape(bm, basin or arm, bevel=hr * 0.3, gloss=0.7, shadow=0, outline=0.6, ow=mw(0.01, 0.004))
    hand = M(0.30, 1.55)
    cv.shape(line([M(0.04, 1.72), M(0.18, 1.55), hand], s * 0.06), arm, bevel=s * 0.02, gloss=0.5, shadow=0.15, outline=0.6, ow=mw(0.01, 0.004))
    if armour is not None:
        cv.shape(ell(hc[0] + hr * 0.2, hc[1] + hr * 1.0, hr * 0.35, hr * 0.6), '#c8c0b0', bevel=hr * 0.2, gloss=0.2, shadow=0, outline=0.4, ow=mw(0.008, 0.003))
    lt = lance_to or (hand[0] + s * 1.2, hand[1] - s * 1.6)
    lb = (hand[0] - (lt[0] - hand[0]) * 0.25, hand[1] - (lt[1] - hand[1]) * 0.25)
    S(cv, line([lb, lt], max(mw(0.012, 0.004), s * 0.035)), knight if armour is None else '#7a5a3a', bv=0.003, gl=0.4, sh=0.3, ol=0.6)
    S(cv, line([M(-0.02, 1.62), M(-0.06, 1.25)], s * 0.2), arm, bv=s * 0.04, gl=0.5, sh=0.1, ol=0.6) if armour is None else None
    if donkey_x is not None:
        ds = s * 0.68
        dc = sancho[0] if sancho else col
        dz = qz_horse(cv, donkey_x, base, ds, d=1, col=dc, mane=None, pose='tap', neck=-14, tail='hang', gloss=0.3, ol=0.65, eye=False, sh=0.35)
        D_ = dz['M']
        px, py = dz['poll']
        for k in (0, 1):
            cv.shape(leafpts(px - ds * 0.05 * k, py - ds * 0.18, ds * 0.32, ds * 0.11, -100 + 25 * k) and poly(leafpts(px - ds * 0.05 * k, py - ds * 0.16, ds * 0.32, ds * 0.11, -100 + 25 * k)),
                     dc, bevel=ds * 0.03, gloss=0.3, shadow=0.1, outline=0.6, ow=mw(0.01, 0.004))
        coat = sancho[1] if sancho else col
        sk = sancho[2] if sancho else col
        body_c = D_(-0.05, 1.45)
        cv.shape(ell(body_c[0], body_c[1], ds * 0.34, ds * 0.40), coat, bevel=ds * 0.12, gloss=0.4, shadow=0.25, outline=0.6, ow=mw(0.01, 0.004))
        cv.shape(line([D_(-0.05, 1.2), D_(0.18, 1.0), D_(0.15, 0.62)], ds * 0.12), coat, bevel=ds * 0.04, gloss=0.4, shadow=0.2, outline=0.6, ow=mw(0.01, 0.004))
        hx_, hy_ = D_(0.0, 1.98)
        cv.shape(ell(hx_, hy_, ds * 0.15), sk, bevel=ds * 0.05, gloss=0.3, shadow=0, outline=0.6, ow=mw(0.01, 0.004))
        if sancho:
            cv.shape(union(ell(hx_, hy_ - ds * 0.10, ds * 0.17, ds * 0.08) * band(-1, hy_ - ds * 0.06), ell(hx_, hy_ - ds * 0.07, ds * 0.26, ds * 0.04)),
                     '#6a4a2a', bevel=ds * 0.02, gloss=0.3, shadow=0, outline=0.5, ow=mw(0.008, 0.003))
        arms_up = sancho is not None
        for sgn in (-1, 1):
            a0 = D_(-0.05 + sgn * 0.18, 1.70)
            a1 = D_(-0.05 + sgn * 0.42, 2.05) if arms_up else D_(-0.05 + sgn * 0.25, 1.35)
            cv.shape(line([a0, a1], ds * 0.09), coat, bevel=ds * 0.03, gloss=0.4, shadow=0.15, outline=0.6, ow=mw(0.01, 0.004))
            cv.shape(ell(a1[0], a1[1], ds * 0.06), sk, bevel=ds * 0.02, gloss=0.3, shadow=0, outline=0.5, ow=mw(0.008, 0.003))
    return hz


def la_mancha_mill(cv, x, base, s, ang=20, white='#f4f0e6', cap='#4a3a32', sail='#7a5a3a'):
    """A white La Mancha windmill: round tower, conical cap, four lattice sails."""
    S(cv, poly([(x - s * 0.16, base), (x - s * 0.13, base - s * 0.62), (x + s * 0.13, base - s * 0.62), (x + s * 0.16, base)]), white, bv=s * 0.05, gl=0.3, sh=0.35, ol=0.55)
    cv.over('#1a1410', union(rect(x - s * 0.04, base - s * 0.18, x + s * 0.04, base), rect(x - s * 0.03, base - s * 0.45, x + s * 0.03, base - s * 0.38)) * 0.85)
    S(cv, poly([(x - s * 0.15, base - s * 0.60), (x, base - s * 0.86), (x + s * 0.15, base - s * 0.60)]), cap, bv=s * 0.04, gl=0.3, sh=0.3, ol=0.55)
    hx, hy = x - s * 0.02, base - s * 0.66
    sm = Z()
    for k in range(4):
        a = math.radians(ang + 90 * k)
        ca, sa = math.cos(a), math.sin(a)
        p0 = (hx + ca * s * 0.08, hy + sa * s * 0.08)
        p1 = (hx + ca * s * 0.62, hy + sa * s * 0.62)
        nx, ny = -sa, ca
        q = [p0, p1, (p1[0] + nx * s * 0.10, p1[1] + ny * s * 0.10), (p0[0] + nx * s * 0.10, p0[1] + ny * s * 0.10)]
        sm = union(sm, line([(hx, hy), p1], max(0.003, s * 0.025)))
        sm = union(sm, poly(q) - poly([(p0[0] + nx * s * 0.025 + ca * s * 0.02, p0[1] + ny * s * 0.025 + sa * s * 0.02), (p1[0] + nx * s * 0.025 - ca * s * 0.02, p1[1] + ny * s * 0.025 - sa * s * 0.02),
                                         (p1[0] + nx * s * 0.075 - ca * s * 0.02, p1[1] + ny * s * 0.075 - sa * s * 0.02), (p0[0] + nx * s * 0.075 + ca * s * 0.02, p0[1] + ny * s * 0.075 + sa * s * 0.02)]) * 0.75)
    S(cv, np.clip(sm, 0, 1), sail, bv=0.002, gl=0.3, sh=0.25, ol=0.5)
    S(cv, ell(hx, hy, s * 0.03), '#3a2a20', bv=0.002, sh=0, ol=0.4)


@wonder
def hz_don_quixote():
    cv = Canvas(8318)
    if ICON:
        cv.fill(vgrad('#f6c860', '#e07a2a', 0.0, 0.86))
        cv.add('#fff0b0', blur(ell(0.30, 0.66, 0.25, 0.12), 0.05) * 0.5)
        cv.over('#1a1210', poly([(XMIN, 0.86), (0.3, 0.83), (0.7, 0.85), (XMAX, 0.82), (XMAX, 1.1), (XMIN, 1.1)]))
        quixote_group(cv, 0.40, 0.855, 0.24, lance_to=(0.80, 0.10), donkey_x=0.75)
        return fin(cv, 'gold', 'gold')
    # ---- splash: the plain of La Mancha at evening
    cv.fill(vgrad('#c84a2a', '#f8d070', 0.0, 0.62))
    cloud_band(cv, 0.18, 0.12, '#f0904a', 0.5, 5)
    cloud_band(cv, 0.30, 0.08, '#ffd890', 0.4, 7)
    cv.add('#fff4c0', blur(ell(0.15, 0.56, 0.12, 0.06), 0.05) * 0.8)
    rdg = poly([(XMIN, 0.60)] + [(x, 0.56 - 0.07 * math.exp(-((x - 0.85) / 0.35) ** 2) + 0.01 * math.sin(x * 9)) for x in np.linspace(XMIN, XMAX, 40)] + [(XMAX, 0.62), (XMAX, 0.66), (XMIN, 0.66)])
    S(cv, rdg, vgrad('#b8925a', '#9a7444', 0.48, 0.66), bv=0.004, gl=0.1, sh=0.2, ol=0.4)
    for (x, s, a) in ((0.60, 0.20, 10), (0.76, 0.24, 35), (0.93, 0.26, 20), (1.10, 0.22, 5)):
        la_mancha_mill(cv, x, 0.56 - 0.07 * math.exp(-((x - 0.85) / 0.35) ** 2) + 0.012, s, a)
    cv.over(vgrad('#d8b060', '#9a7038', 0.62, 1.0), band(0.63, 1.1))
    cv.over('#7a5428', lines([((x, y), (x + 0.004, y - 0.012)) for x in np.arange(XMIN, XMAX, 0.011) for y in np.arange(0.66, 1.0, 0.03)], 0.002) * 0.35)
    quixote_group(cv, 0.26, 0.90, 0.26, col='#9a8a7a', knight='#4a4a52', armour='#a8b0b8', basin='#e8c050', charge=True, lance_to=(0.64, 0.62),
                  donkey_x=-0.06, sancho=('#8a8a8e', '#6a4a2e', SKINS[1]))
    return fin(cv, 'gold', 'gold')


@wonder
def hz_capstone_tale():
    cv = Canvas(8319)
    if ICON:
        cv.fill(rgrad(0.5, 0.45, 0.8, '#2a5a3a', '#0a1e12'))
        texture(cv, rect(0, 0, 1, 1), 0.1, 10)
        lp, rp_ = open_book(cv, 0.5, 0.68, 0.82, cover='#1a3a24', pages='#f6ecd2')
        cv.over('#4a4030', lines([((0.5 + sg * 0.05, y), (0.5 + sg * 0.17, y)) for sg in (-1, 1) for y in np.arange(0.60, 0.84, 0.03)] +
                                  [((0.5 + sg * 0.21, y), (0.5 + sg * 0.36, y)) for sg in (-1, 1) for y in np.arange(0.60, 0.84, 0.03)], 0.006) * union(lp, rp_) * 0.6)
        qm = poly(leafpts(0.52, 0.34, 0.56, 0.12, -40, 12))
        S(cv, qm, '#f6f4ee', bv=0.012, gl=0.4, sh=0.45, ol=0.6)
        cv.over('#b8b4aa', line([(0.31, 0.52), (0.73, 0.16)], 0.006) * qm * 0.7)
        S(cv, line([(0.31, 0.52), (0.26, 0.58)], 0.012), '#d8d0b8', bv=0.003, gl=0.4, sh=0.3, ol=0.5)
        pts = [(0.74, 0.56), (0.58, 0.40), (0.40, 0.28), (0.26, 0.22)]
        S(cv, sline(pts, 0.016), '#c8a040', bv=0.004, gl=0.6, sh=0.3, ol=0.55)
        P_ = cr(pts, 5)
        lv = [leafpts(P_[i][0] + 0.035 * (1 if i % 2 else -1), P_[i][1] + 0.025 * (1 if i % 2 else -1), 0.12, 0.04, -40 + (60 if i % 2 else -60) + 180)
              for i in range(1, len(P_) - 1, 2)]
        lm = polys(lv)
        S(cv, lm, '#3a8a3a', bv=0.008, gl=0.4, sh=0.35, ol=0.6)
        cv.over('#ffd860', np.clip(lm - np.clip(ndi.grey_erosion(lm, size=(5, 5)), 0, 1), 0, 1) * 0.9)
        return fin(cv, 'silver', 'silver')
    # ---- splash: the domed hall of the Institut de France
    cv.fill(vgrad('#c8b894', '#8a7a5a'))
    dome = ell(0.5, 0.42, 0.72, 0.40) * band(-1, 0.42)
    cv.over(vgrad('#f2e8d0', '#c8b88e', 0.02, 0.42), dome)
    for k, r in enumerate((0.70, 0.58, 0.46, 0.34)):
        cv.over('#a8966e', arc(0.5, 0.42, r, r * 0.56, 180, 360, 0.004) * 0.7)
        for a in np.linspace(195, 345, 9 + 2 * (3 - k)):
            x, y = 0.5 + (r - 0.05) * math.cos(math.radians(a)), 0.42 + (r - 0.05) * 0.56 * math.sin(math.radians(a))
            cv.over('#b8a67c', ell(x, y, 0.018 * r / 0.7, 0.014 * r / 0.7) * 0.7)
    cv.over('#fffbe8', ell(0.5, 0.06, 0.10, 0.04))
    cv.add('#fff8e0', blur(poly([(0.44, 0.06), (0.56, 0.06), (0.66, 0.80), (0.34, 0.80)]), 0.04) * 0.15)
    S(cv, rect(XMIN, 0.42, XMAX, 0.46), '#d8c8a0', bv=0.004, gl=0.3, sh=0.3, ol=0.5)
    cv.over('#e0d0aa', rect(XMIN, 0.46, XMAX, 0.62) * 0.8)
    for x in np.arange(-0.2, 1.25, 0.14):
        S(cv, rect(x, 0.46, x + 0.03, 0.62), '#ece0c4', bv=0.006, gl=0.3, sh=0.3, ol=0.45)
    green = ['#1e4a2a', '#24502e', '#1a4024', '#2a5a34']
    for j, (y, s, rx) in enumerate(((0.62, 0.05, 0.72), (0.68, 0.06, 0.80), (0.75, 0.07, 0.90), (0.83, 0.085, 1.0), (0.93, 0.10, 1.12))):
        xs = [0.5 + rx * math.sin(t) for t in np.linspace(-1.3, 1.3, int(2.4 * rx / (s * 0.8)))]
        xs = [x for x in xs if abs(x - 0.5) > 0.14 or j < 2]
        m = busts(cv, xs, y - 0.02, s, green, hats=('hair', 'hair', 'bald' if False else 'hair'), hatcs={'hair': '#c8c4bc'} if j % 2 else None, dim=0.1 * (4 - j) / 4, front=j < 3)
        cv.over('#e8c050', m * (noise(cv.rng, 120, 1) > 0.86) * band(y - s * 0.1, y + s * 0.4) * 0.6)
    man(cv, 0.5, 0.80, 0.30, '#1e4a2a', d=1, skin=SKINS[1], hat='hair', hatc='#c8c4bc', legs='#1a1a1e', arm=(80, 60), sh=0.35)
    S(cv, poly([(0.32, 0.80), (0.68, 0.80), (0.74, 0.88), (0.26, 0.88)]), '#3a5a3a', bv=0.004, gl=0.2, sh=0.45, ol=0.5)
    S(cv, rect(0.26, 0.88, 0.74, 0.96), '#5a3a1e', bv=0.004, sh=0.3, ol=0.5)
    open_book(cv, 0.5, 0.835, 0.30, cover='#3a2414', pages='#f6ecd2', sh=0.3)
    return fin(cv, 'silver', 'silver')


@scene
def hz_folk_tale_archive():
    cv = Canvas(8320)
    cv.fill(vgrad('#3a4048', '#1e2228'))
    for i in range(4):
        for j in range(3):
            x0, y0 = 0.08 + i * 0.215, 0.06 + j * 0.13
            S(cv, rect(x0, y0, x0 + 0.20, y0 + 0.12), '#8a9298', bv=0.006, gl=0.3, sh=0.25, ol=0.55)
            D(cv, rect(x0 + 0.08, y0 + 0.05, x0 + 0.12, y0 + 0.07), '#c8b070', gl=0.6)
    P = proj(0.20, 0.96, 0.28, 0.62)
    box(cv, P, 0.0, 0.60, 0.0, 0.60, 0.0, 0.14, '#8e969c', top='#3a3e44', side='#6a7278', bevel=0.008)
    rng = cv.rng
    for v in np.arange(0.52, 0.04, -0.06):
        cd = poly([P(0.03, v, 0.06), P(0.57, v, 0.06), P(0.57, v, 0.21 + 0.01 * math.sin(v * 40)), P(0.03, v, 0.21 + 0.01 * math.sin(v * 40))])
        S(cv, cd, '#f2ead6', bv=0.003, gl=0.1, sh=0.25, ol=0.45)
        cv.over('#b8a888', lines([(P(0.05, v, h), P(0.55, v, h)) for h in (0.17, 0.13, 0.09)], mw(0.004, 0.0018)) * cd * 0.5)
    fc = poly([P(0.03, 0.02, 0.06), P(0.57, 0.02, 0.06), P(0.57, 0.02, 0.24), P(0.03, 0.02, 0.24)])
    S(cv, fc, '#f6efdc', bv=0.004, gl=0.1, sh=0.3, ol=0.5)
    cv.over('#2a2a3a', lines([[P(0.06 + t * rng.uniform(0.3, 0.45), 0.02, h + 0.004 * math.sin(t * 30)) for t in np.linspace(0, 1, 8)] for h in (0.20, 0.16, 0.12)], mw(0.007, 0.003)) * fc * 0.8)
    S(cv, poly([P(0, 0, 0), P(0.60, 0, 0), P(0.60, 0, 0.18), P(0, 0, 0.18)]), '#9aa2a8', bv=0.008, gl=0.3, sh=0.4, ol=0.6)
    D(cv, rrect(P(0.24, 0, 0.12)[0], P(0, 0, 0.12)[1], P(0.36, 0, 0.12)[0], P(0, 0, 0.06)[1], 0.01), '#c8b070', gl=0.6)
    cx_, cy_ = P(0.30, 0.30, 0.26)
    cyl = rot(rrect(cx_ - 0.13, cy_ - 0.045, cx_ + 0.13, cy_ + 0.045, 0.03), 12, cx_, cy_)
    S(cv, cyl, hgrad('#f0b048', '#9a5a14', cx_ - 0.13, cx_ + 0.13), bv=0.03, gl=0.6, sh=0.5, ol=0.6)
    cv.over('#7a4a10', rot(lines([((x, cy_ - 0.045), (x, cy_ + 0.045)) for x in np.arange(cx_ - 0.1, cx_ + 0.12, 0.025)], mw(0.004, 0.0015)), 12, cx_, cy_) * cyl * 0.5)
    S(cv, rot(ell(cx_ + 0.13, cy_, 0.018, 0.045), 12, cx_, cy_), '#c88a2a', bv=0.006, gl=0.5, sh=0, ol=0.55)
    return fin(cv, 'bronze')


def kantele(cv, cx, cy, s, ang=-14, wood='#d8a868', top='#e8c088'):
    """A five-stringed Finnish kantele seen from above, rotated ang degrees."""
    R_ = lambda m: rot(m, ang, cx, cy)
    body = poly(cr([(cx - s * 0.50, cy - s * 0.05), (cx + s * 0.40, cy - s * 0.10), (cx + s * 0.50, cy - s * 0.06), (cx + s * 0.50, cy + s * 0.12),
                    (cx + s * 0.40, cy + s * 0.15), (cx - s * 0.50, cy + s * 0.05), (cx - s * 0.56, cy + s * 0.02), (cx - s * 0.60, cy - s * 0.06),
                    (cx - s * 0.54, cy - s * 0.08)], 4, True))
    S(cv, R_(body), vgrad(top, wood, cy - s * 0.1, cy + s * 0.15), bv=s * 0.04, gl=0.35, sh=0.5, ol=0.65)
    cv.over(darken(wood, 0.25), R_(lines([((cx - s * 0.45, cy - s * 0.02 + s * 0.012 * k), (cx + s * 0.45, cy - s * 0.05 + s * 0.03 * k)) for k in range(0, 5)], max(0.002, s * 0.004))) * 0.0)
    D(cv, R_(ring(cx + s * 0.05, cy + s * 0.02, s * 0.06, s * 0.05, max(0.004, s * 0.012))), '#5a3418', bv=0.003)
    strs = [((cx - s * 0.46, cy - s * 0.035 + s * 0.016 * k), (cx + s * 0.40, cy - s * 0.07 + s * 0.045 * k)) for k in range(5)]
    cv.over('#f4f0e6', R_(lines(strs, max(mw(0.006, 0.003), s * 0.006))) * 0.9)
    D(cv, R_(ells([(cx + s * 0.44, cy - s * 0.07 + s * 0.045 * k, s * 0.018, s * 0.018) for k in range(5)])), '#2a1a10', bv=0.003, gl=0.5)
    D(cv, R_(rect(cx - s * 0.48, cy - s * 0.05, cx - s * 0.45, cy + s * 0.05)), '#5a3418', bv=0.003)


def birch_trunk(cv, x, y0, y1, w):
    S(cv, rect(x - w / 2, y0, x + w / 2, y1), hgrad('#f6f4ee', '#c4c0b8', x - w / 2, x + w / 2), bv=w * 0.3, gl=0.3, sh=0.3, ol=0.55)
    rng = cv.rng
    marks = []
    y = y0 + rng.uniform(0.01, 0.05)
    while y < y1:
        x0_ = x - w / 2 + max(0.0, rng.uniform(-0.2, 0.55)) * w
        marks.append((x0_, y, min(x + w / 2, x0_ + rng.uniform(0.2, 0.8) * w), y + rng.uniform(0.005, 0.018)))
        y += rng.uniform(0.03, 0.11)
    cv.over('#1a1614', rects(marks) * 0.85)


@wonder
def hz_finnish_literature_society():
    cv = Canvas(8321)
    if ICON:
        cv.fill(rgrad(0.5, 0.45, 0.8, '#2a4a9a', '#0c1a44'))
        for (x, w) in ((0.11, 0.06), (0.90, 0.07)):
            birch_trunk(cv, x, -0.02, 1.02, w)
        kantele(cv, 0.53, 0.63, 0.72, ang=-12)
        bk = rot(rect(0.34, 0.30, 0.62, 0.50), 8, 0.48, 0.40)
        S(cv, rot(rect(0.345, 0.47, 0.625, 0.52), 8, 0.48, 0.40), '#f2e8cc', bv=0.006, gl=0.1, sh=0.4, ol=0.55)
        S(cv, bk, vgrad('#8a5a32', '#5a3418', 0.30, 0.5), bv=0.014, gl=0.35, sh=0.45, ol=0.65)
        D(cv, rot(rect(0.38, 0.34, 0.58, 0.46), 8, 0.48, 0.40), '#7a4a26', bv=0.006)
        cv.over('#e8c070', rot(lines([((0.40, 0.37), (0.56, 0.37)), ((0.40, 0.43), (0.56, 0.43))], 0.006), 8, 0.48, 0.40) * 0.7)
        return fin(cv, 'silver', 'silver')
    # ---- splash: a Helsinki study in the 1830s
    rm = room(cv, (-0.05, 0.06, 1.05, 0.62), (0.5, 0.40), '#e6e0d2', vgrad('#8a6a4a', '#5a4430', 0.62, 1.0), ceil='#d8d2c4', left='#d0c8b8', right='#c8c0b0')
    wm = rect(0.66, 0.12, 0.90, 0.48)

    def snow(c):
        c.fill(vgrad('#1a2a5a', '#4a6aa0', 0.12, 0.48))
        c.over('#e8eef8', poly([(0.66, 0.48), (0.66, 0.42), (0.78, 0.40), (0.90, 0.43), (0.90, 0.48)]))
        sparkles(c, 40, 0.66, 0.12, 0.90, 0.46, '#ffffff', 0.002, 0.004, 0.9, 0.2)
    window_view(cv, wm, snow, '#f4f0e8', [((0.78, 0.12), (0.78, 0.48)), ((0.66, 0.30), (0.90, 0.30))], 0.014)
    cv.over('#ffffff', rect(0.66, 0.465, 0.90, 0.48) * 0.9)
    kantele(cv, 0.22, 0.26, 0.24, ang=0)
    S(cv, line([(0.12, 0.22), (0.22, 0.12), (0.32, 0.22)], 0.002), '#5a4a3a', bv=0.001, sh=0.1, ol=0.3)
    planks(cv, rm['floor'], (0.5, 0.40), 0.62, 16, '#3a2a1a', 0.35)
    coats = ['#1e2230', '#2a2a30', '#2e2a26', '#24283a']
    for (x, d, a) in ((0.18, 1, (40, 60)), (0.82, -1, (70, 90)), (1.02, -1, 20)):
        man(cv, x, 0.98, 0.50, coats[int(cv.rng.integers(4))], d=d, skin=SKINS[0], hat='hair', legs='#1a1a20', arm=a, sh=0.35)
    tt = poly([(0.24, 0.70), (0.76, 0.70), (0.82, 0.78), (0.18, 0.78)])
    hand, m, hh = man(cv, 0.50, 0.98, 0.52, '#1a1e2a', d=-1, skin=SKINS[1], hat='hair', hatc='#5a3a20', legs='#14141a', arm=(80, 100), arm2=(60, 80),
                      slim=0.8, sh=0.35)
    S(cv, tt, '#7a5230', bv=0.004, gl=0.3, sh=0.45, ol=0.5)
    S(cv, rect(0.18, 0.78, 0.82, 0.82), '#5a3a1e', bv=0.004, sh=0.3, ol=0.5)
    for (x, y, a) in ((0.38, 0.73, -6), (0.42, 0.745, 10), (0.60, 0.73, 4)):
        S(cv, rot(rect(x - 0.03, y - 0.02, x + 0.03, y + 0.02), a, x, y), '#f4ecd8', bv=0.003, gl=0.1, sh=0.25, ol=0.45)
    S(cv, rot(rect(0.47, 0.61, 0.55, 0.66), 8, 0.51, 0.635), '#f6efdc', bv=0.004, gl=0.1, sh=0.3, ol=0.5)
    candle(cv, 0.66, 0.73, 0.10)
    cv.add('#ffcc80', blur(ell(0.66, 0.66, 0.3, 0.22), 0.06) * 0.25)
    busts(cv, [0.30, 0.68], 0.80, 0.11, coats, hats=('hair',), dim=0.1)
    return fin(cv, 'silver', 'silver')


@scene
def hz_pulp_magazine_press():
    cv = Canvas(8322)
    cv.fill(rgrad(0.5, 0.4, 0.85, '#d8602a', '#5a1a0a'))
    texture(cv, rect(0, 0, 1, 1), 0.15, 10)
    rng = cv.rng
    cols = ['#e83a2a', '#3ab04a', '#2a6ad8', '#f2c81a', '#c83aa8', '#e8762a']
    y = 0.90
    for k in range(6):
        a = rng.uniform(-6, 6)
        m = rot(rect(0.14, y - 0.05, 0.86, y), a, 0.5, y - 0.025)
        S(cv, m, cols[k % len(cols)], bv=0.008, gl=0.3, sh=0.45, ol=0.6)
        cv.over('#f2ead6', rot(rect(0.14, y - 0.012, 0.86, y), a, 0.5, y - 0.025) * 0.6)
        y -= 0.055
    top = rot(rect(0.16, 0.10, 0.84, 0.60), -4, 0.5, 0.35)
    S(cv, top, vgrad('#ffe23a', '#f0a81a', 0.1, 0.6), bv=0.012, gl=0.35, sh=0.5, ol=0.65)
    cv.over('#d81e1e', rot(rect(0.18, 0.12, 0.82, 0.20), -4, 0.5, 0.35) * 0.95)
    cv.over('#ffe23a', rot(lines([((0.24, 0.16), (0.44, 0.16)), ((0.56, 0.16), (0.76, 0.16))], 0.02), -4, 0.5, 0.35) * 0.0)
    S(cv, ell(0.62, 0.45, 0.13), rgrad(0.58, 0.41, 0.17, '#ff6a3a', '#9a1a0a'), bv=0.04, gl=0.4, sh=0.3, ol=0.6)
    cv.over('#c8301a', (arc(0.62, 0.40, 0.12, 0.03, 0, 360, 0.01) + arc(0.62, 0.48, 0.12, 0.03, 0, 360, 0.01)) * ell(0.62, 0.45, 0.13) * 0.6)
    sparkles(cv, 10, 0.20, 0.24, 0.80, 0.55, '#ffffff', 0.004, 0.008, 0.9, 0.3)
    rk = rot(union(ell(0.38, 0.40, 0.035, 0.12), poly([(0.345, 0.46), (0.31, 0.53), (0.35, 0.50)]), poly([(0.415, 0.46), (0.45, 0.53), (0.41, 0.50)])), -35, 0.38, 0.40)
    S(cv, rk, '#dfe5ec', bv=0.02, gl=0.8, sh=0.4, ol=0.6)
    cv.add('#ffe08a', rot(blur(poly([(0.36, 0.52), (0.40, 0.52), (0.38, 0.64)]), 0.01), -35, 0.38, 0.40) * 0.9)
    return fin(cv, 'steel')


@wonder
def hz_villa_diodati():
    cv = Canvas(8323)
    if ICON:
        cv.fill(vgrad('#1a2034', '#4a5468', 0.0, 0.6))
        cloud_band(cv, 0.18, 0.18, '#7a8296', 0.6, 5)
        bolt_pts = [(0.86, 0.06), (0.80, 0.20), (0.85, 0.22), (0.76, 0.40)]
        bm = lines([bolt_pts], 0.012)
        cv.glow(bm, '#c8d8ff', 0.04, 0.9)
        cv.add('#ffffff', bm)
        cv.over(vgrad('#24304a', '#0e1422', 0.60, 1.0), poly([(XMIN, 0.62), (XMAX, 0.62), (XMAX, 1.1), (XMIN, 1.1)]))
        cv.add('#c8d8ff', blur(line([(0.76, 0.66), (0.78, 0.96)], 0.01), 0.01) * 0.6)
        hill = poly([(XMIN, 0.50), (0.2, 0.52), (0.5, 0.62), (0.75, 0.80), (0.9, 1.1), (XMIN, 1.1)])
        S(cv, hill, vgrad('#24341e', '#0e160a', 0.5, 1.0), bv=0.006, gl=0.1, sh=0.3, ol=0.5)
        for (x, y) in ((0.10, 0.52), (0.18, 0.54), (0.62, 0.72)):
            S(cv, poly([(x - 0.04, y + 0.02), (x, y - 0.10), (x + 0.04, y + 0.02)]), '#1a2a14', bv=0.006, sh=0.2, ol=0.5)
        S(cv, rect(0.26, 0.36, 0.62, 0.66), '#e8dcb0', bv=0.01, gl=0.25, sh=0.45, ol=0.6)
        S(cv, poly([(0.22, 0.37), (0.44, 0.24), (0.66, 0.37)]), '#5a4a46', bv=0.01, gl=0.25, sh=0.4, ol=0.6)
        for x in (0.32, 0.44, 0.56):
            D(cv, rect(x - 0.025, 0.40, x + 0.025, 0.47), '#2a2e3a')
        cv.over('#ffd860', rect(0.415, 0.40, 0.465, 0.47))
        cv.glow(rect(0.415, 0.40, 0.465, 0.47), '#ffd060', 0.03, 0.8)
        S(cv, rect(0.24, 0.50, 0.64, 0.525), '#f2ead0', bv=0.004, gl=0.3, sh=0.35, ol=0.55)
        for x in np.arange(0.27, 0.63, 0.06):
            S(cv, rect(x - 0.008, 0.525, x + 0.008, 0.62), '#f6f0dc', bv=0.004, gl=0.3, sh=0.3, ol=0.5)
        cv.over('#1a1e2a', rect(0.26, 0.525, 0.62, 0.62) * 0.35)
        return fin(cv, 'gold', 'gold')
    # ---- splash: a stormy night in June 1816
    rm = room(cv, (-0.12, 0.06, 1.12, 0.66), (0.42, 0.42), '#1e3038', vgrad('#4a3022', '#24160c', 0.66, 1.0), ceil='#141c22', left='#1a2a30', right='#18262c')
    for x0 in (0.52, 0.86):
        wm = union(rect(x0, 0.12, x0 + 0.20, 0.60), ell(x0 + 0.10, 0.12, 0.10, 0.05))

        def storm(c, x0=x0):
            c.fill(vgrad('#1a2440', '#5a6a8a', 0.06, 0.45))
            c.over('#2a3450', poly([(x0 - 0.1, 0.48), (x0 + 0.02, 0.36), (x0 + 0.10, 0.42), (x0 + 0.18, 0.33), (x0 + 0.32, 0.46), (x0 + 0.32, 0.6), (x0 - 0.1, 0.6)]))
            c.over('#3a5a8a', band(0.48, 0.62))
            bp = [(x0 + 0.13, 0.08), (x0 + 0.09, 0.20), (x0 + 0.13, 0.22), (x0 + 0.07, 0.36)]
            c.glow(lines([bp], 0.004), '#e8f0ff', 0.03, 1.0)
            c.add('#ffffff', lines([bp], 0.004))
            c.add('#c8d8ff', blur(ell(x0 + 0.1, 0.3, 0.2, 0.2), 0.05) * 0.4)
        window_view(cv, wm, storm, '#e8e0cc', [((x0 + 0.10, 0.07), (x0 + 0.10, 0.60)), ((x0, 0.34), (x0 + 0.20, 0.34))], 0.014)
    planks(cv, rm['floor'], (0.42, 0.42), 0.66, 18, '#120a04', 0.35)
    fp = rect(-0.16, 0.34, 0.20, 0.70)
    S(cv, fp, '#d8d0bc', bv=0.006, gl=0.3, sh=0.45, ol=0.55)
    S(cv, rect(-0.08, 0.44, 0.12, 0.70), '#1a0e08', bv=0.004, sh=0, ol=0.5, depth=-1)
    K.flame(cv, 0.02, 0.69, 0.20)
    cv.add('#ff9a3a', blur(ell(0.02, 0.62, 0.45, 0.35), 0.08) * 0.35)
    S(cv, rect(-0.19, 0.32, 0.23, 0.35), '#e8e0cc', bv=0.004, gl=0.3, sh=0.4, ol=0.5)
    candle(cv, -0.12, 0.32, 0.08)
    candle(cv, 0.16, 0.32, 0.08)
    S(cv, ell(0.46, 0.80, 0.16, 0.04), '#5a3418', bv=0.006, gl=0.4, sh=0.45, ol=0.5)
    candle(cv, 0.42, 0.79, 0.09)
    candle(cv, 0.50, 0.79, 0.07)
    figs = ((0.20, '#f2ece0', 'bun', '#5a3a20', 1, (70, 50), 0.0), (0.32, '#2a2a34', 'hair', '#2a1a10', 1, (90, 110), None),
            (0.62, '#1e2430', 'hair', '#1a1210', -1, (80, 100), None), (0.76, '#f4eee2', 'long', '#8a6a3a', -1, (40, 60), 0.0),
            (0.90, '#3a2a24', 'hair', '#4a3020', -1, (20, 30), None))
    for (x, coat, hat, hc, d, a, robe) in figs:
        man(cv, x, 0.98, 0.50, coat, d=d, skin=SKINS[0], hat=hat, hatc=hc, legs='#1a1a20', arm=a, robe=robe, sh=0.35, lit=('#ffb060', -1, 0.0, 0.35))
    X.book(cv, 0.355, 0.63, 0.07, cover='#3a1a14')
    cv.add('#ffb060', blur(rect(XMIN, 0.4, 0.4, 1.0), 0.1) * 0.12)
    return fin(cv, 'gold', 'gold')


def gloved_hand(cv, x, y, s, col='#7a9ab8', cuff='#eef2f6'):
    """A gloved hand seen from the front, fingertips at y, holding something up at (x, y); s = width of the hand."""
    palm = ell(x, y + s * 0.66, s * 0.50, s * 0.42)
    wrist = rect(x - s * 0.36, y + s * 0.72, x + s * 0.36, y + s * 1.7)
    fingers = [line([(x + dx * s, y + s * 0.48), (x + dx * s * 1.05, y + s * 0.06)], s * 0.21) for dx in (-0.28, -0.095, 0.095, 0.28)]
    thumb = line([(x - s * 0.40, y + s * 0.78), (x - s * 0.60, y + s * 0.46), (x - s * 0.50, y + s * 0.20)], s * 0.23)
    S(cv, rect(x - s * 0.38, y + s * 1.12, x + s * 0.38, y + s * 1.8), cuff, bv=s * 0.08, gl=0.3, sh=0.4, ol=0.6)
    S(cv, union(wrist * band(-1, y + s * 1.14), palm), vgrad(lighten(col, 0.12), darken(col, 0.2), y, y + s * 1.2), bv=s * 0.12, gl=0.45, sh=0.45, ol=0.6)
    for fm_ in fingers:
        S(cv, fm_, lighten(col, 0.08), bv=s * 0.07, gl=0.5, sh=0.25, ol=0.6)
    S(cv, thumb, col, bv=s * 0.08, gl=0.5, sh=0.3, ol=0.6)


@scene
def hz_glass_memory_vault():
    cv = Canvas(8324)
    cv.fill(rgrad(0.5, 0.40, 0.85, '#e6eef4', '#7a8a98'))
    cv.over('#b8c4cc', lines([((x, 0.0), (x, 0.62)) for x in np.arange(0.0, 1.0, 0.125)], 0.004) * 0.4)
    S(cv, rect(XMIN, 0.74, XMAX, 1.1), vgrad('#d8dee4', '#9aa4ae', 0.74, 1.0), bv=0.004, gl=0.3, sh=0.3, ol=0.5)
    cv.add('#3ac8ff', blur(ell(0.5, 0.36, 0.3, 0.3), 0.05) * 0.2)
    glass_disc(cv, 0.50, 0.35, 0.25, 0.25, ang=0, n_rings=5, edge='#e8f8ff')
    gloved_hand(cv, 0.50, 0.565, 0.26)
    return fin(cv, 'steel')


@scene
def hz_orbital_memory_vault():
    cv = Canvas(8325)
    cv.fill(vgrad('#1a2028', '#0a0e14'))
    for k, r in enumerate((0.95, 0.80, 0.66)):
        S(cv, arc(0.5, 1.30, r * 1.05, r * 1.15, 200, 340, mw(0.03, 0.012)), '#4a5664', bv=0.006, gl=0.4, sh=0.3, ol=0.5)
    cv.over('#2a323c', lines([((x, 0.0), (x * 1.2 - 0.1, 1.0)) for x in np.arange(-0.1, 1.15, 0.12)], mw(0.008, 0.003)) * 0.5)
    pw = ell(0.86, 0.18, 0.07)
    window_view(cv, pw, lambda c: (K.space(c, '#020410', nstars=60), K.planet(c, 0.88, 0.22, 0.05, 'earth')), '#5a6674', None, 0.016)
    x0, x1, y0, y1 = 0.24, 0.76, 0.16, 0.88
    drum = union(rect(x0, y0, x1, y1), ell(0.5, y0, 0.26, 0.05), ell(0.5, y1, 0.26, 0.05))
    S(cv, drum, hgrad('#6a7684', '#262c34', x0, x1), bv=0.04, gl=0.5, sh=0.5, ol=0.65)
    S(cv, ell(0.5, y0, 0.26, 0.05), '#8a96a4', bv=0.01, gl=0.5, sh=0, ol=0.55)
    for y in (0.30, 0.74):
        cv.over('#1a1e24', arc(0.5, y, 0.26, 0.05, 0, 180, mw(0.012, 0.005)) * 0.7)
    win = rrect(0.33, 0.24, 0.67, 0.80, 0.03)
    S(cv, win, '#050a10', bv=0.01, gl=0.0, sh=0, ol=0.6, depth=-1)
    es = []
    for y in np.arange(0.31, 0.78, 0.075):
        S(cv, rect(0.34, y + 0.025, 0.66, y + 0.032), '#4a5664', bv=0.002, gl=0.4, sh=0.2, ol=0.4)
        for x in np.arange(0.36, 0.65, 0.028):
            es.append((x, y, mw(0.010, 0.006), 0.026))
    dm = ells(es) * win
    cv.glow(dm, '#3ad8ff', 0.02, 0.9)
    cv.add('#bff4ff', dm)
    cv.add('#3ad8ff', blur(win, 0.03) * 0.15)
    return fin(cv, 'steel')


@scene
def hz_lunar_archive():
    cv = Canvas(8326)
    K.surface(cv, 'moon', 0.46, sky_body='earth', sky_pos=(0.80, 0.15, 0.09))
    hill = poly([(XMIN, 0.62), (0.0, 0.50), (0.25, 0.34), (0.55, 0.28), (0.80, 0.36), (1.0, 0.46), (XMAX, 0.52), (XMAX, 0.80), (XMIN, 0.80)])
    S(cv, hill, vgrad('#a8a8aa', '#5a5a60', 0.28, 0.8), bv=0.01, gl=0.1, sh=0.3, ol=0.5)
    texture(cv, hill, 0.3, 30)
    cv.over('#3a3a40', ells([(0.20, 0.52, 0.04, 0.012), (0.80, 0.50, 0.05, 0.014), (0.66, 0.40, 0.03, 0.01)]) * 0.5)
    op = rect(0.34, 0.46, 0.66, 0.80)
    cv.over('#06060a', op)
    S(cv, sub(rect(0.31, 0.43, 0.69, 0.82), op), '#c8ccd2', bv=0.012, gl=0.5, sh=0.45, ol=0.6)
    sh_ = poly([(0.34, 0.46), (0.46, 0.46), (0.66, 0.80), (0.50, 0.80)])
    cv.add('#fffbe8', blur(sh_, 0.01) * op * 0.35)
    for k, y in enumerate((0.56, 0.64, 0.72)):
        for x in np.arange(0.37, 0.64, 0.035):
            lit = 1.0 if (x - 0.34) / 0.32 < (y - 0.46) / 0.34 * 0.6 + 0.35 else 0.35
            S(cv, ell(x, y, 0.014, 0.03) * op, mix('#2a2a30', '#e8ecf0', lit), bv=0.004, gl=0.7, sh=0.2, ol=0.4)
        S(cv, rect(0.35, y + 0.032, 0.65, y + 0.04) * op, '#5a5e66', bv=0.002, sh=0.1, ol=0.4)
    S(cv, ell(0.80, 0.66, 0.08, 0.15), '#d8dce2', bv=0.02, gl=0.6, sh=0.45, ol=0.6)
    D(cv, ring(0.80, 0.66, 0.05, 0.10, 0.012), '#8a929c')
    cv.over('#a8a8aa', band(0.80, 1.1))
    cv.mul(blur(rect(0.3, 0.80, 0.85, 0.84), 0.02), 0.3)
    return fin(cv, 'steel')


# ============================================================== CI - the Inn: technologies
def colosseum(cv, cx, cy, w, h, stone='#d8a860', shade='#a87438', sky=None, k=1.0):
    """The Colosseum seen from slightly above: elliptical drum with tiers of arches, its outer ring broken on the right."""
    top = ell(cx, cy - h * 0.30, w * 0.50, h * 0.22)
    drum = union(rect(cx - w * 0.5, cy - h * 0.30, cx + w * 0.5, cy + h * 0.32), ell(cx, cy + h * 0.32, w * 0.5, h * 0.18), top)
    brk = poly([(cx + w * 0.18, cy - h * 0.6), (cx + w * 0.6, cy - h * 0.6), (cx + w * 0.6, cy + h * 0.10), (cx + w * 0.42, cy + h * 0.02),
                (cx + w * 0.36, cy - h * 0.12), (cx + w * 0.26, cy - h * 0.18), (cx + w * 0.22, cy - h * 0.34)])
    body = sub(drum, brk)
    S(cv, body, vgrad(lighten(stone, 0.1), shade, cy - h * 0.5, cy + h * 0.5), bv=max(0.004, w * 0.02 * k), gl=0.2, sh=0.4, ol=0.55)
    cv.over(darken(shade, 0.3), ell(cx, cy - h * 0.28, w * 0.40, h * 0.15) * body * 0.85)
    arches = []
    rows = (cy - h * 0.12, cy + h * 0.08, cy + h * 0.28)
    for j, ry in enumerate(rows):
        n = 9
        for i in range(n):
            t = (i + 0.5) / n
            ax = cx - w * 0.46 + w * 0.92 * t
            aw = w * 0.032 * (0.6 + 0.4 * math.sin(math.pi * t))
            arches.append((ax - aw, ry - h * 0.06, ax + aw, ry + h * 0.06))
    am = rects(arches)
    cv.over(darken(shade, 0.55), am * body * 0.85)
    cv.over(lighten(stone, 0.2), lines([((cx - w * 0.5, r_ - h * 0.09), (cx + w * 0.5, r_ - h * 0.09)) for r_ in rows], max(0.002, h * 0.02)) * body * 0.6)
    return body


@scene
def hz_tech_public_baths():
    cv = Canvas(8401)
    K.parchment(cv, '#bcd4d4')
    steam(cv, 0.30, 0.50, 0.42, n=3, w=0.022, a=0.55, spread=0.08, phase=0.5)
    steam(cv, 0.70, 0.46, 0.38, n=2, w=0.022, a=0.5, spread=0.08, phase=2.0)
    bronze = '#c08a3a'
    blade_pts = [(0.36, 0.64), (0.44, 0.40), (0.56, 0.22), (0.70, 0.18), (0.78, 0.26)]
    bl = sline(blade_pts, 0.085)
    S(cv, bl, agrad('#f0c070', '#8a5a1e', 50), bv=0.03, gl=0.7, sh=0.5, ol=0.65)
    cv.mul(sline([(0.37, 0.62), (0.45, 0.40), (0.56, 0.24), (0.69, 0.205), (0.765, 0.26)], 0.03), 0.4)
    S(cv, line([(0.20, 0.86), (0.37, 0.63)], 0.06), '#9a6a2a', bv=0.02, gl=0.6, sh=0.45, ol=0.65)
    S(cv, ell(0.20, 0.86, 0.04), '#9a6a2a', bv=0.012, gl=0.6, sh=0.3, ol=0.6)
    cv.over('#6a4418', lines([((0.24, 0.80), (0.27, 0.82)), ((0.28, 0.75), (0.31, 0.77))], 0.008) * 0.6)
    links = [(0.25, 0.79), (0.33, 0.83), (0.42, 0.84), (0.50, 0.80)]
    for (x, y) in links:
        S(cv, ring(x, y, 0.022, 0.016, 0.009), '#7a5a2a', bv=0.003, gl=0.6, sh=0.3, ol=0.55)
    fx, fy = 0.62, 0.70
    S(cv, union(ell(fx, fy, 0.14, 0.13), rect(fx - 0.03, fy - 0.20, fx + 0.03, fy - 0.10), ell(fx, fy - 0.20, 0.06, 0.02)),
      rgrad(fx - 0.05, fy - 0.05, 0.2, '#e89a5a', '#9a4a1e'), bv=0.04, gl=0.5, sh=0.5, ol=0.65)
    cv.over('#2a1810', union(rect(fx - 0.14, fy - 0.03, fx + 0.14, fy - 0.0), lines([((fx - 0.10, fy + 0.04), (fx - 0.06, fy + 0.08)), ((fx - 0.02, fy + 0.05), (fx + 0.02, fy + 0.09)),
                                                                                          ((fx + 0.06, fy + 0.04), (fx + 0.10, fy + 0.08))], 0.012)) * ell(fx, fy, 0.14, 0.13) * 0.8)
    S(cv, sline([(fx - 0.03, fy - 0.17), (fx - 0.09, fy - 0.14), (fx - 0.10, fy - 0.06)], 0.014), '#e08a4a', bv=0.004, gl=0.4, sh=0.3, ol=0.55)
    return fin(cv, 'azure')


@scene
def hz_tech_merchant_inns():
    cv = Canvas(8402)
    K.parchment(cv, '#dcc494')
    bale = rrect(0.08, 0.24, 0.92, 0.88, 0.07)
    S(cv, bale, vgrad('#b8925a', '#7a5a30', 0.24, 0.88), bv=0.05, gl=0.15, sh=0.5, ol=0.65)
    tx = noise(cv.rng, 60, 2)
    cv.mul(bale * np.clip(tx - 0.4, 0, 1), 0.35)
    cv.over('#5a3e1e', lines([((0.08, y), (0.92, y)) for y in np.arange(0.27, 0.88, 0.02)], 0.003) * bale * 0.25)
    cords = lines([((0.08, 0.56), (0.92, 0.56)), ((0.30, 0.24), (0.30, 0.88)), ((0.74, 0.24), (0.74, 0.88))], 0.026)
    S(cv, cords, '#e2c890', bv=0.006, gl=0.3, sh=0.35, ol=0.6)
    cv.over('#8a6a3a', lines([((x, 0.545), (x + 0.02, 0.575)) for x in np.arange(0.09, 0.92, 0.03)], 0.006) * cords * 0.6)
    mk = union(line([(0.20, 0.36), (0.20, 0.50)], 0.016), line([(0.14, 0.43), (0.26, 0.43)], 0.016), line([(0.20, 0.36), (0.25, 0.31)], 0.014),
               line([(0.20, 0.36), (0.15, 0.31)], 0.014), ring(0.20, 0.50, 0.028, 0.028, 0.014))
    cv.over('#1a120a', mk * 0.9)
    S(cv, line([(0.74, 0.56), (0.80, 0.70)], 0.008), '#e2c890', bv=0.003, sh=0.2, ol=0.5)
    S(cv, ell(0.81, 0.73, 0.05, 0.045), '#c01e1e', bv=0.016, gl=0.6, sh=0.4, ol=0.6)
    D(cv, star(0.81, 0.73, 0.026, 6, 0.5), '#8a0e0e')
    iron = '#4a4e56'
    S(cv, ring(0.52, 0.17, 0.05, 0.05, 0.016), iron, bv=0.006, gl=0.6, sh=0.4, ol=0.6)
    bow = sub(union(ell(0.52, 0.33, 0.09), ell(0.44, 0.33, 0.04), ell(0.60, 0.33, 0.04), ell(0.52, 0.25, 0.04)), ell(0.52, 0.33, 0.05))
    shaft = rect(0.505, 0.40, 0.535, 0.80)
    bit = union(rect(0.535, 0.66, 0.63, 0.70), rect(0.535, 0.74, 0.63, 0.78), rect(0.59, 0.66, 0.63, 0.78))
    S(cv, union(bow, shaft, bit, rect(0.49, 0.41, 0.55, 0.43)), agrad('#8a909a', '#2a2e34', 50), bv=0.014, gl=0.75, sh=0.55, ol=0.65)
    return fin(cv, 'azure')


@scene
def hz_tech_grand_tour():
    cv = Canvas(8403)
    K.parchment(cv, '#e2cc98')
    P = proj(0.16, 0.88, 0.30, 0.28)
    lea, lead = '#8a4a22', '#5a2e12'
    U_, V_ = 0.62, 0.30
    fm, tm, sm = box(cv, P, 0.0, U_, 0.0, V_, 0.0, 0.26, lea, top=lea, side=lead, bevel=0.012)
    lid = poly([P(0, 0, 0.26), P(U_, 0, 0.26)] + [P(U_, V_ * (1 - math.cos(a)) / 2, 0.26 + 0.09 * math.sin(a)) for a in np.linspace(0, math.pi, 10)] +
               [P(0, V_, 0.26)] + [P(0, V_ * (1 + math.cos(a)) / 2, 0.26 + 0.09 * math.sin(a)) for a in np.linspace(0, math.pi, 10)][::-1])
    S(cv, lid, vgrad('#a8602e', '#6a3818', 0.3, 0.6), bv=0.03, gl=0.4, sh=0.3, ol=0.6)
    brass = '#e8c050'
    for (u, v, h) in ((0, 0, 0), (U_, 0, 0), (0, 0, 0.26), (U_, 0, 0.26)):
        x, y = P(u, v, h)
        D(cv, ell(x, y, 0.03), brass, bv=0.008, gl=0.8)
    for u in (0.12, 0.50):
        S(cv, poly([P(u, 0, 0), P(u + 0.05, 0, 0), P(u + 0.05, 0, 0.30), P(u, 0, 0.30)]), '#3a2010', bv=0.004, gl=0.3, sh=0.2, ol=0.5)
    D(cv, rect(P(0.28, 0, 0.22)[0], P(0, 0, 0.22)[1], P(0.34, 0, 0.22)[0], P(0, 0, 0.14)[1]), brass, bv=0.006, gl=0.8)
    rx0, rx1 = P(0.04, 0.10, 0.36), P(0.60, 0.10, 0.36)
    S(cv, line([rx0, rx1], 0.07), vgrad('#f4ead0', '#c8b48a', rx0[1] - 0.04, rx0[1] + 0.04), bv=0.03, gl=0.3, sh=0.4, ol=0.6)
    for p in (rx0, rx1):
        S(cv, ell(p[0], p[1], 0.016, 0.035), '#e8dcc0', bv=0.006, gl=0.3, sh=0.1, ol=0.55)
    cvs = poly([(rx0[0] + 0.04, rx0[1] + 0.03), (rx1[0] - 0.04, rx1[1] + 0.03), (rx1[0] - 0.06, rx1[1] + 0.27), (rx0[0] + 0.02, rx0[1] + 0.27)])
    S(cv, cvs, '#f0e6cc', bv=0.006, gl=0.15, sh=0.45, ol=0.6)

    def painting(c):
        c.fill(vgrad('#8ab4e0', '#f0dcb0', rx0[1], rx0[1] + 0.27))
        colosseum(c, (rx0[0] + rx1[0]) / 2, rx0[1] + 0.17, 0.36, 0.16, k=0.6)
    inside(cv, sub(cvs, rect(0, 0, 1, rx0[1] + 0.05) * 0.0) * poly([(rx0[0] + 0.06, rx0[1] + 0.05), (rx1[0] - 0.06, rx1[1] + 0.05), (rx1[0] - 0.075, rx1[1] + 0.25),
                                                                    (rx0[0] + 0.035, rx0[1] + 0.25)]), painting)
    for u in (0.12, 0.50):
        a, b = P(u, 0.10, 0.40), P(u + 0.05, 0.10, 0.40)
        S(cv, poly([a, b, (b[0] - 0.01, b[1] + 0.06), (a[0] - 0.01, a[1] + 0.06)]), '#3a2010', bv=0.004, gl=0.3, sh=0.2, ol=0.5)
        D(cv, rect(a[0] + 0.005, a[1] + 0.005, b[0] - 0.005, a[1] + 0.025), brass, bv=0.003, gl=0.8)
    return fin(cv, 'azure')


def locomotive_m(x, base, s, d=1):
    """Silhouette mask of a small steam locomotive facing d; s = length."""
    T = lambda u, v: (x + d * u * s, base - v * s)
    m = union(poly([T(-0.42, 0.12), T(0.30, 0.12), T(0.30, 0.36), T(-0.42, 0.36)]), poly([T(-0.50, 0.12), T(-0.22, 0.12), T(-0.22, 0.58), T(-0.50, 0.58)]),
              poly([T(-0.54, 0.58), T(-0.18, 0.58), T(-0.18, 0.64), T(-0.54, 0.64)]), poly([T(0.14, 0.36), T(0.24, 0.36), T(0.26, 0.62), T(0.12, 0.62)]),
              poly([T(0.10, 0.62), T(0.28, 0.62), T(0.28, 0.67), T(0.10, 0.67)]), ell(*T(-0.02, 0.38), s * 0.05, s * 0.05),
              poly([T(0.30, 0.04), T(0.44, 0.04), T(0.30, 0.20)]))
    for u in (-0.36, -0.12, 0.12):
        m = union(m, ell(*T(u, 0.09), s * 0.09))
    return m


@scene
def hz_tech_package_tours():
    cv = Canvas(8404)
    K.interior(cv, '#1c3044', '#4a6a84', 0.5, 0.42)
    R_ = lambda m: rot(m, 8, 0.5, 0.5)
    tk = sub(rrect(0.12, 0.28, 0.88, 0.72, 0.03), poly([(0.80, 0.26), (0.90, 0.26), (0.90, 0.38)]))
    tk = sub(tk, ell(0.22, 0.38, 0.03))
    S(cv, R_(tk), vgrad('#f8eed4', '#e2d2ac', 0.28, 0.72), bv=0.014, gl=0.2, sh=0.55, ol=0.65)
    cv.over('#c81e24', R_(rect(0.12, 0.32, 0.88, 0.38) * tk) * 0.95)
    cv.over('#c81e24', R_(rect(0.12, 0.62, 0.88, 0.66) * tk) * 0.95)
    cv.over('#141210', R_(locomotive_m(0.42, 0.57, 0.30, 1)) * 0.92)
    cv.over('#141210', R_(lines([((0.18, 0.575), (0.82, 0.575))], 0.006)) * 0.8)
    cv.over('#5a5450', R_(lines([((0.58, 0.44), (0.82, 0.44)), ((0.60, 0.48), (0.80, 0.48)), ((0.62, 0.52), (0.80, 0.52))], 0.012)) * 0.75)
    cv.add('#ffffff', R_(blur(rect(0.14, 0.30, 0.86, 0.33), 0.01)) * 0.15)
    return fin(cv, 'azure')


def bathing_machine(cv, x, base, s, red='#d02a2a', white='#f6f2ea', d=1):
    """A wooden bathing machine on four big wheels, red-and-white striped; s = height."""
    w = s * 0.62
    body = rect(x - w / 2, base - s * 0.86, x + w / 2, base - s * 0.30)
    S(cv, body, white, bv=s * 0.02, gl=0.25, sh=0.4, ol=0.6)
    xs = np.linspace(x - w / 2, x + w / 2, 7)
    cv.over(red, union(*[rect(xs[i], base - s * 0.86, xs[i + 1], base - s * 0.30) for i in range(0, 6, 2)]) * body * 0.95)
    S(cv, poly([(x - w * 0.6, base - s * 0.84), (x, base - s * 1.04), (x + w * 0.6, base - s * 0.84)]), red, bv=s * 0.02, gl=0.3, sh=0.35, ol=0.6)
    dx = x + d * w * 0.18
    S(cv, union(rect(dx - w * 0.13, base - s * 0.70, dx + w * 0.13, base - s * 0.30), ell(dx, base - s * 0.70, w * 0.13, w * 0.1)), '#3a2416', bv=s * 0.01, sh=0, ol=0.5)
    S(cv, ell(x - d * w * 0.25, base - s * 0.70, w * 0.07), '#7ab0d8', bv=s * 0.01, gl=0.6, sh=0, ol=0.5)
    S(cv, poly([(dx - w * 0.14, base - s * 0.30), (dx + w * 0.14, base - s * 0.30), (dx + w * 0.22 * d + w * 0.0, base - s * 0.02), (dx - w * 0.06 + w * 0.2 * d, base - s * 0.02)]),
      '#8a5a30', bv=s * 0.01, gl=0.3, sh=0.3, ol=0.55)
    S(cv, rect(x - w * 0.52, base - s * 0.32, x + w * 0.52, base - s * 0.27), '#6a4224', bv=s * 0.01, gl=0.3, sh=0.3, ol=0.55)
    for wx in (x - w * 0.32, x + w * 0.32):
        r_ = s * 0.16
        S(cv, ring(wx, base - r_, r_, r_, s * 0.035), '#5a3a1e', bv=s * 0.012, gl=0.3, sh=0.4, ol=0.6)
        S(cv, lines([((wx + r_ * math.cos(a), base - r_ + r_ * math.sin(a)), (wx - r_ * math.cos(a), base - r_ - r_ * math.sin(a))) for a in np.linspace(0, math.pi, 4)[:-1]],
                    max(0.004, s * 0.02)), '#5a3a1e', bv=0.002, gl=0.3, sh=0.2, ol=0.5)


@scene
def hz_tech_seaside_resorts():
    cv = Canvas(8405)
    cv.fill(vgrad('#6aaee8', '#d8eef8', 0.0, 0.50))
    K.sea(cv, '#2a7ab8', 0.50, waves=0.4)
    sand = poly([(XMIN, 0.70), (0.3, 0.66), (0.7, 0.72), (XMAX, 0.70), (XMAX, 1.1), (XMIN, 1.1)])
    S(cv, sand, vgrad('#f0d8a0', '#d8b878', 0.66, 1.0), bv=0.006, gl=0.1, sh=0.2, ol=0.4)
    cv.add('#ffffff', (sline([(XMIN, 0.70), (0.3, 0.67), (0.7, 0.73), (XMAX, 0.71)], 0.016) + sline([(XMIN, 0.66), (0.4, 0.63), (XMAX, 0.66)], 0.008)) * 0.75)
    bathing_machine(cv, 0.50, 0.88, 0.70)
    return fin(cv, 'azure')


@scene
def hz_tech_theme_parks():
    cv = Canvas(8406)
    cv.fill(vgrad('#3a4aa8', '#f0b8c8', 0.0, 0.95))
    K.stars(cv, 20, region=lambda x, y: y < 0.3)
    stone, gold = '#f2ece0', '#f2c230'
    S(cv, rect(0.15, 0.70, 0.29, 0.96), stone, bv=0.02, gl=0.3, sh=0.4, ol=0.6)
    S(cv, poly([(0.13, 0.71), (0.22, 0.50), (0.31, 0.71)]), '#3a5ad8', bv=0.016, gl=0.4, sh=0.35, ol=0.6)
    tx = 0.55
    tw = rect(tx - 0.12, 0.44, tx + 0.12, 0.98)
    S(cv, tw, hgrad('#fbf8f0', '#c8c0b0', tx - 0.12, tx + 0.12), bv=0.04, gl=0.35, sh=0.5, ol=0.65)
    S(cv, rect(tx - 0.155, 0.45, tx + 0.155, 0.51), stone, bv=0.012, gl=0.3, sh=0.4, ol=0.6)
    cv.over('#c8c0b0', lines([((tx - 0.15, 0.50), (tx + 0.15, 0.50))], 0.006) * 0.5)
    for (y, w) in ((0.58, 0.035), (0.75, 0.04)):
        S(cv, union(rect(tx - w * 0.6, y, tx + w * 0.6, y + 0.08), ell(tx, y, w * 0.6, w * 0.5)), '#2a3a8a', bv=0.006, gl=0.6, sh=0, ol=0.5, depth=-1)
    roof = poly([(tx - 0.18, 0.47), (tx, 0.17), (tx + 0.18, 0.47)])
    S(cv, roof, hgrad('#4a6aff', '#1a2a9a', tx - 0.18, tx + 0.18), bv=0.03, gl=0.6, sh=0.45, ol=0.65)
    S(cv, line([(tx, 0.18), (tx, 0.11)], 0.012), gold, bv=0.003, gl=0.7, sh=0.2, ol=0.5)
    pen = poly([(tx, 0.115), (tx + 0.10, 0.13), (tx + 0.19, 0.115), (tx + 0.27, 0.14), (tx + 0.19, 0.16), (tx + 0.10, 0.17), (tx, 0.158)])
    S(cv, pen, gold, bv=0.008, gl=0.6, sh=0.3, ol=0.6)
    S(cv, ell(tx, 0.105, 0.016), gold, bv=0.006, gl=0.8, sh=0.2, ol=0.5)
    return fin(cv, 'azure')


@scene
def hz_tech_world_heritage():
    cv = Canvas(8407)
    cv.fill(vgrad('#c8dcec', '#f4e2b8', 0.0, 1.0))
    cv.over('#e0c48a', poly([(XMIN, 0.92), (0.3, 0.88), (0.7, 0.90), (XMAX, 0.87), (XMAX, 1.1), (XMIN, 1.1)]))
    steel = '#7a8290'
    S(cv, line([(0.5, -0.02), (0.5, 0.12)], 0.016), '#3a3e46', bv=0.004, gl=0.5, sh=0.3, ol=0.55)
    S(cv, rrect(0.44, 0.10, 0.56, 0.17, 0.02), steel, bv=0.012, gl=0.6, sh=0.4, ol=0.6)
    S(cv, union(arc(0.5, 0.21, 0.04, 0.04, 0, 200, 0.018)), steel, bv=0.006, gl=0.6, sh=0.4, ol=0.6)
    S(cv, lines([((0.48, 0.23), (0.30, 0.37)), ((0.52, 0.23), (0.70, 0.37))], 0.012), '#3a3e46', bv=0.003, gl=0.5, sh=0.35, ol=0.55)
    sand, sandd = '#dcb070', '#b0844a'
    blk = poly([(0.20, 0.38), (0.80, 0.37), (0.82, 0.93), (0.18, 0.94)])
    S(cv, blk, vgrad('#e4bc80', '#b8864a', 0.37, 0.94), bv=0.02, gl=0.15, sh=0.5, ol=0.65)
    texture(cv, blk, 0.18, 22)
    nem = poly([(0.26, 0.62), (0.32, 0.44), (0.50, 0.38), (0.68, 0.44), (0.74, 0.62), (0.72, 0.90), (0.62, 0.90), (0.62, 0.62), (0.38, 0.62),
                (0.38, 0.90), (0.28, 0.90)])
    S(cv, nem, vgrad('#e8c48a', '#c09050', 0.38, 0.9), bv=0.012, gl=0.2, sh=0.25, ol=0.5)
    cv.over(sandd, lines([((0.26, y), (0.74, y)) for y in np.arange(0.47, 0.90, 0.045)], 0.012) * sub(nem, rect(0.38, 0.44, 0.62, 0.95)) * 0.8)
    fc = poly(cr([(0.38, 0.47), (0.62, 0.47), (0.63, 0.62), (0.58, 0.78), (0.50, 0.82), (0.42, 0.78), (0.37, 0.62)], 5, True))
    S(cv, fc, vgrad('#f0cc90', '#c89a5a', 0.47, 0.82), bv=0.02, gl=0.2, sh=0.3, ol=0.55)
    for ex in (0.44, 0.56):
        S(cv, poly(leafpts(ex, 0.575, 0.075, 0.03, 0, 8)), '#5a3a1e', bv=0.004, gl=0.2, sh=0, ol=0.5, depth=-1)
        cv.over('#5a3a1e', line([(ex - 0.04, 0.545), (ex + 0.04, 0.54)], 0.008) * 0.7)
    D(cv, poly([(0.49, 0.58), (0.51, 0.58), (0.53, 0.68), (0.47, 0.68)]), '#e8c088', bv=0.008, gl=0.3)
    cv.over('#7a4a26', ell(0.50, 0.725, 0.04, 0.012) * 0.9)
    S(cv, rrect(0.47, 0.80, 0.53, 0.92, 0.01), '#c8965a', bv=0.006, gl=0.2, sh=0.3, ol=0.55)
    cv.over(sandd, lines([((0.47, y), (0.53, y)) for y in np.arange(0.82, 0.92, 0.02)], 0.005) * 0.6)
    for x in (0.30, 0.70):
        S(cv, ring(x, 0.375, 0.018, 0.018, 0.009), steel, bv=0.003, gl=0.6, sh=0.2, ol=0.5)
    cv.over('#6a4a2a', lines([((0.20, 0.66), (0.26, 0.66)), ((0.74, 0.64), (0.80, 0.64))], 0.006) * 0.6)
    return fin(cv, 'azure')


# ============================================================== CI - buildings and wonders
@scene
def hz_thermopolium():
    cv = Canvas(8411)
    cv.fill(vgrad('#a82a20', '#7a1a14', 0.0, 0.62))
    cv.over('#1a1210', rect(XMIN, 0.0, XMAX, 0.07) + rect(XMIN, 0.50, XMAX, 0.62))
    for (x0, x1) in ((0.06, 0.30), (0.40, 0.62), (0.72, 0.96)):
        D(cv, rect(x0, 0.12, x1, 0.44), '#c8402a', bv=0.004)
        cv.over('#e8c070', sub(rect(x0 + 0.01, 0.13, x1 - 0.01, 0.43), rect(x0 + 0.02, 0.14, x1 - 0.02, 0.42)) * 0.7)
    S(cv, union(ell(0.51, 0.24, 0.025), poly([(0.49, 0.26), (0.53, 0.26), (0.55, 0.36), (0.47, 0.36)])), '#e8d8b0', bv=0.004, gl=0.2, sh=0.2, ol=0.4)
    cv.over(vgrad('#9a9080', '#6a6458', 0.62, 1.0), band(0.62, 1.1))
    P = proj(0.08, 0.92, 0.30, 0.30)
    fm, tm, sm = box(cv, P, 0.0, 0.70, 0.0, 0.34, 0.0, 0.30, '#e8a040', top='#f2ece0', side='#c8802a', bevel=0.01)
    cv.over('#a82a20', union(rect(P(0.04, 0, 0)[0], P(0, 0, 0.25)[1], P(0.30, 0, 0)[0], P(0, 0, 0.06)[1]),
                             rect(P(0.38, 0, 0)[0], P(0, 0, 0.25)[1], P(0.66, 0, 0)[0], P(0, 0, 0.06)[1])) * fm * 0.85)
    cv.over('#2a7a4a', lines([(P(0.08, 0, 0.10), P(0.26, 0, 0.21)), (P(0.42, 0, 0.21), P(0.62, 0, 0.10))], 0.012) * fm * 0.6)
    for (u, v) in ((0.16, 0.17), (0.36, 0.17), (0.56, 0.17)):
        x, y = P(u, v, 0.30)
        S(cv, ell(x, y, 0.07, 0.035), '#c86a3a', bv=0.012, gl=0.4, sh=0.2, ol=0.6)
        S(cv, ell(x, y + 0.003, 0.045, 0.022), '#1a0e08', bv=0.006, gl=0.0, sh=0, ol=0.4, depth=-1)
    lx, ly = P(0.62, 0.10, 0.30)
    S(cv, line([(lx - 0.20, ly - 0.02), (lx - 0.02, ly - 0.06)], 0.016), '#c8903a', bv=0.004, gl=0.6, sh=0.4, ol=0.55)
    S(cv, ell(lx - 0.22, ly - 0.01, 0.04, 0.026), '#c8903a', bv=0.01, gl=0.6, sh=0.4, ol=0.55)
    return fin(cv, 'bronze')


@wonder
def hz_aquae_sulis():
    cv = Canvas(8412)
    honey, honeyd = '#e2b870', '#a87c42'
    if ICON:
        cv.fill(vgrad('#8aa0b0', '#c8d0d0', 0.0, 0.3))
        P = cam((0.0, 1.9, -2.2), 0, 30, 0.95, (0.5, 0.42))
        S(cv, rect(XMIN, -0.02, XMAX, 0.15), vgrad(honey, honeyd, 0.0, 0.15), bv=0.004, gl=0.1, sh=0.3, ol=0.5)
        cv.over('#4a3a2a', rects([(x, 0.03, x + 0.03, 0.10) for x in np.arange(0.30, 0.95, 0.09)]) * 0.6)
        cv.over(vgrad(honey, honeyd, 0.1, 1.0), face(P, [(-3, 0.3, -1), (3, 0.3, -1), (3, 0.3, 6), (-3, 0.3, 6)]))
        S(cv, face(P, [(-1.2, 0.3, -0.6), (1.2, 0.3, -0.6), (1.2, 0.3, 3.4), (-1.2, 0.3, 3.4)]), '#d8b070', bv=0.004, sh=0.2, ol=0.4)
        pool = face(P, [(-0.8, 0.0, 0.0), (0.8, 0.0, 0.0), (0.8, 0.0, 2.6), (-0.8, 0.0, 2.6)])
        for k in range(3):
            e = 0.1 * k
            S(cv, face(P, [(-0.8 - e - 0.1, 0.1 * k + 0.1, -e - 0.1), (0.8 + e + 0.1, 0.1 * k + 0.1, -e - 0.1), (0.8 + e + 0.1, 0.1 * k + 0.1, 2.6 + e + 0.1),
                                (-0.8 - e - 0.1, 0.1 * k + 0.1, 2.6 + e + 0.1)]) * 0 + face(P, [(-0.8 - e - 0.1, 0.1 * k + 0.1, -e - 0.1), (0.8 + e + 0.1, 0.1 * k + 0.1, -e - 0.1),
                                                                                                   (0.8 + e + 0.1, 0.1 * k + 0.1, 2.6 + e + 0.1), (-0.8 - e - 0.1, 0.1 * k + 0.1, 2.6 + e + 0.1)]),
              lighten(honey, 0.05 * (2 - k)), bv=0.003, gl=0.2, sh=0.3, ol=0.5) if k == 2 else None
        S(cv, face(P, [(-0.9, 0.1, -0.1), (0.9, 0.1, -0.1), (0.9, 0.1, 2.7), (-0.9, 0.1, 2.7)]), lighten(honey, 0.12), bv=0.003, gl=0.2, sh=0.3, ol=0.5)
        S(cv, pool, vgrad('#4aa080', '#1e6a52', 0.3, 0.9), bv=0.004, gl=0.4, sh=0.3, ol=0.5)
        cv.add('#bff0d8', lines([(P(x, 0.0, 0.3 + 0.4 * k), P(x + 0.4, 0.0, 0.32 + 0.4 * k)) for k in range(6) for x in (-0.6, 0.1)], 0.006) * pool * 0.3)
        for sx in (-1, 1):
            for z in np.linspace(-0.2, 2.8, 6):
                b = P(sx * 1.05, 0.3, z)
                t = P(sx * 1.05, 0.62, z)
                S(cv, rect(b[0] - 0.018, t[1], b[0] + 0.018, b[1]), honey, bv=0.008, gl=0.3, sh=0.35, ol=0.55)
        for x in np.linspace(-1.0, 1.0, 7):
            b = P(x, 0.62, 3.2)
            S(cv, union(ell(b[0], b[1] - 0.055, 0.012), rect(b[0] - 0.014, b[1] - 0.045, b[0] + 0.014, b[1])), '#c8b89a', bv=0.004, gl=0.3, sh=0.3, ol=0.5)
        S(cv, face(P, [(-1.2, 0.62, 3.2), (1.2, 0.62, 3.2), (1.2, 0.55, 3.2), (-1.2, 0.55, 3.2)]), honeyd, bv=0.003, sh=0.2, ol=0.45)
        for (x, y) in ((0.36, 0.62), (0.50, 0.58), (0.64, 0.62), (0.44, 0.50), (0.58, 0.50)):
            steam(cv, x, y, 0.22, n=2, w=0.02, a=0.45, spread=0.04, phase=x * 10)
        return fin(cv, 'gold', 'gold')
    # ---- splash: the Great Bath in the second century
    cv.fill(vgrad('#3a2a1c', '#1a120a'))
    vault = ell(0.5, 0.62, 1.05, 0.62) * band(-1, 0.62)
    cv.over(vgrad('#6a5034', '#2a1e14', 0.0, 0.62), vault)
    for k, (rx, ry) in enumerate(((1.05, 0.62), (0.80, 0.50), (0.58, 0.40))):
        S(cv, arc(0.5, 0.62, rx, ry, 180, 360, 0.012), '#8a6a44', bv=0.004, gl=0.3, sh=0.2, ol=0.45)
    cv.over('#7a5a3a', lines([((0.5 + 1.05 * math.cos(math.radians(a)), 0.62 + 0.62 * math.sin(math.radians(a))),
                               (0.5 + 0.58 * math.cos(math.radians(a)), 0.62 + 0.40 * math.sin(math.radians(a)))) for a in np.linspace(190, 350, 11)], 0.004) * 0.6)
    am = union(rect(0.38, 0.26, 0.62, 0.62), ell(0.5, 0.26, 0.12, 0.10))

    def temple(c):
        c.fill(vgrad('#8ab0d8', '#f0dcb0', 0.16, 0.62))
        c.over('#e8d0a0', poly([(0.40, 0.40), (0.5, 0.33), (0.60, 0.40)]))
        c.over('#e8d0a0', rect(0.41, 0.40, 0.59, 0.43))
        c.over('#f0dcb0', rects([(x, 0.43, x + 0.018, 0.60) for x in np.arange(0.415, 0.585, 0.04)]))
        c.over('#2a2014', rect(0.47, 0.45, 0.53, 0.60))
    inside(cv, am, temple)
    S(cv, sub(union(rect(0.36, 0.24, 0.64, 0.62), ell(0.5, 0.24, 0.14, 0.12)), am), honey, bv=0.006, gl=0.3, sh=0.3, ol=0.5)
    S(cv, rect(0.48, 0.52, 0.52, 0.60), '#c8b08a', bv=0.003, gl=0.3, sh=0.2, ol=0.45)
    S(cv, ell(0.5, 0.49, 0.026, 0.032), '#ffd040', bv=0.008, gl=0.9, sh=0.2, ol=0.5)
    cv.glow(ell(0.5, 0.49, 0.03), '#ffd860', 0.04, 0.8)
    for x in np.arange(-0.20, 1.25, 0.20):
        if abs(x - 0.5) > 0.15:
            S(cv, rect(x - 0.025, 0.40, x + 0.025, 0.66), honey, bv=0.01, gl=0.3, sh=0.4, ol=0.5)
    S(cv, rect(XMIN, 0.62, XMAX, 0.68), lighten(honey, 0.1), bv=0.004, gl=0.2, sh=0.3, ol=0.45)
    for k, y in enumerate((0.68, 0.71, 0.74)):
        S(cv, rect(XMIN, y, XMAX, y + 0.03), lighten(honey, 0.05 * (2 - k)), bv=0.003, gl=0.2, sh=0.3, ol=0.45)
    pool = rect(XMIN, 0.77, XMAX, 1.1)
    water(cv, pool, '#5ab090', '#1e5a48', 0.77, 1.0, '#e0fff0', 0.3, 80)
    cv.add('#fff4c8', blur(ell(0.5, 0.80, 0.2, 0.03), 0.02) * 0.4)
    for (x, y) in ((0.10, 0.84), (0.30, 0.88), (0.55, 0.85), (0.80, 0.88), (1.0, 0.84), (-0.12, 0.86)):
        steam(cv, x, y, 0.30, n=3, w=0.012, a=0.35, spread=0.05, phase=x * 7)
    figs = ((0.06, 0.72, '#e8e0cc', (90, 60), 1), (0.22, 0.75, '#c8a070', (40, 30), 1), (0.70, 0.72, '#e8d8c0', (70, 20), -1), (0.86, 0.75, '#b85a3a', 20, -1))
    for (x, b, coat, a, d) in figs:
        man(cv, x, b, 0.20, coat, d=d, skin=SKINS[2], hat='hair', legs=SKINS[2], arm=a, sh=0.3)
    hand, m, hh = man(cv, -0.12, 0.72, 0.22, '#f2ece0', d=1, skin=SKINS[3], hat='hair', legs=SKINS[3], arm=(80, 90), sh=0.3)
    if hand is not None:
        S(cv, rrect(hand[0] - 0.03, hand[1] - 0.035, hand[0] + 0.035, hand[1] + 0.01, 0.01), '#f8f6f0', bv=0.006, gl=0.2, sh=0.3, ol=0.5)
    hand, m, hh = man(cv, 1.08, 0.72, 0.21, '#7a6a5a', d=-1, skin=SKINS[1], hat='hood', hatc='#6a5a4a', robe=0.0, arm=(120, 60), sh=0.3, lean=0.2)
    if hand is not None:
        S(cv, rect(hand[0] - 0.01, hand[1], hand[0] + 0.006, hand[1] + 0.02), '#9aa0a8', bv=0.002, gl=0.6, sh=0.1, ol=0.4)
        S(cv, rect(hand[0] - 0.03, hand[1] + 0.06, hand[0] - 0.016, hand[1] + 0.08), '#9aa0a8', bv=0.002, gl=0.6, sh=0.1, ol=0.4)
    for (x, b) in ((0.38, 0.83), (0.62, 0.84)):
        man(cv, x, b + 0.06, 0.18, '#e8e0cc', d=1 if x < 0.5 else -1, skin=SKINS[2], hat='hair', arm=(150, 120), sh=0.2)
        cv.over('#2a7a62', rect(x - 0.06, b - 0.01, x + 0.06, b + 0.1) * 0.85)
    return fin(cv, 'gold', 'gold')


@scene
def hz_funduq():
    cv = Canvas(8413)
    K.sky(cv, 'noon', horizon=0.88, clouds=0.2)
    sand, sandd = '#e2c48a', '#b8945a'
    fac = rect(0.04, 0.16, 0.96, 0.90)
    S(cv, fac, vgrad(sand, sandd, 0.16, 0.9), bv=0.008, gl=0.15, sh=0.4, ol=0.55)
    texture(cv, fac, 0.12, 18)
    S(cv, rect(0.02, 0.12, 0.98, 0.17), sandd, bv=0.006, gl=0.2, sh=0.3, ol=0.55)
    cv.over(lighten(sand, 0.15), polys([[(x, 0.12), (x + 0.03, 0.08), (x + 0.06, 0.12)] for x in np.arange(0.03, 0.95, 0.07)]) * 0.9)
    for x in (0.14, 0.28, 0.72, 0.86):
        wm = union(rect(x - 0.04, 0.24, x + 0.04, 0.38), ell(x, 0.24, 0.04, 0.04))
        S(cv, wm, '#6a4426', bv=0.004, gl=0.3, sh=0.2, ol=0.5)
        cv.over('#3a2414', lines([((x - 0.04, y), (x + 0.04, y)) for y in np.arange(0.22, 0.38, 0.025)] + [((xx, 0.20), (xx, 0.38)) for xx in np.arange(x - 0.03, x + 0.04, 0.02)],
                                 mw(0.005, 0.002)) * wm * 0.8)
    S(cv, rect(0.04, 0.44, 0.96, 0.47), sandd, bv=0.004, gl=0.2, sh=0.3, ol=0.5)
    ax, aw, ay = 0.50, 0.17, 0.52
    arch_o = union(rect(ax - aw - 0.05, ay - 0.02, ax + aw + 0.05, 0.90), ell(ax, ay, aw + 0.05, aw + 0.07))
    S(cv, arch_o, '#d8b478', bv=0.012, gl=0.25, sh=0.35, ol=0.55)
    cv.over('#4a6ab0', sub(ell(ax, ay, aw + 0.04, aw + 0.06), ell(ax, ay, aw + 0.012, aw + 0.03)) * band(-1, ay + 0.02) * 0.8)
    opening = union(rect(ax - aw, ay, ax + aw, 0.90), ell(ax, ay, aw, aw + 0.02) * band(-1, ay + 0.01))
    cv.over('#2a1a10', opening)
    for sx in (-1, 1):
        dr = poly([(ax + sx * aw, 0.90), (ax + sx * aw, ay - 0.02), (ax + sx * aw * 0.45, ay + 0.05), (ax + sx * aw * 0.45, 0.92)])
        S(cv, dr, '#7a4a26', bv=0.008, gl=0.3, sh=0.3, ol=0.55)
        cv.over('#3a2010', ells([(ax + sx * aw * t, y, 0.006, 0.006) for t in (0.6, 0.85) for y in np.arange(ay + 0.06, 0.88, 0.06)]) * dr * 0.9)
    S(cv, rrect(0.10, 0.80, 0.30, 0.93, 0.03), '#2a3a8a', bv=0.02, gl=0.35, sh=0.45, ol=0.6)
    cv.over('#5a6ac8', lines([((0.12, 0.84), (0.28, 0.84)), ((0.12, 0.89), (0.28, 0.89))], 0.008) * 0.6)
    S(cv, lines([((0.18, 0.80), (0.18, 0.93)), ((0.24, 0.80), (0.24, 0.93))], 0.008), '#c8a060', bv=0.003, sh=0.2, ol=0.5)
    sad = union(ell(0.80, 0.86, 0.12, 0.06) * band(-1, 0.88), rect(0.68, 0.86, 0.92, 0.90))
    S(cv, sad, '#a83a2a', bv=0.02, gl=0.35, sh=0.45, ol=0.6)
    S(cv, lines([((0.70, 0.88), (0.74, 0.76), (0.78, 0.86)), ((0.82, 0.86), (0.86, 0.76), (0.90, 0.88))], 0.016), '#6a4226', bv=0.004, gl=0.3, sh=0.3, ol=0.55)
    return fin(cv, 'bronze')


def fondaco_front(cv, cx, base, w, h, frescoes=True):
    """The canal front of the Fondaco dei Tedeschi: four storeys, a five-arched water portico, merlons on top."""
    x0, x1 = cx - w / 2, cx + w / 2
    wall = rect(x0, base - h, x1, base)
    S(cv, wall, vgrad('#c8705a', '#a85240', base - h, base), bv=0.006, gl=0.15, sh=0.4, ol=0.55)
    texture(cv, wall, 0.15, 20)
    if frescoes:
        for (fx, fy, fw) in ((0.18, 0.30, 0.10), (0.46, 0.26, 0.09), (0.74, 0.30, 0.11)):
            px, py = x0 + w * fx, base - h + h * fy
            cv.over('#e8b07a', blur(ell(px, py, w * fw, h * 0.08), 0.01) * 0.5)
            cv.over('#c8402a', union(ell(px - w * 0.02, py - h * 0.04, w * 0.012, h * 0.016), poly([(px - w * 0.035, py - h * 0.02), (px - w * 0.005, py - h * 0.02), (px, py + h * 0.06), (px - w * 0.04, py + h * 0.06)]),
                                     ell(px + w * 0.03, py - h * 0.03, w * 0.011, h * 0.015), poly([(px + w * 0.015, py - h * 0.01), (px + w * 0.045, py - h * 0.01), (px + w * 0.05, py + h * 0.06), (px + w * 0.012, py + h * 0.06)])) * 0.55)
    for j in range(3):
        y = base - h + h * (0.16 + 0.20 * j)
        for i in range(9):
            x = x0 + w * (0.08 + 0.105 * i)
            wm = union(rect(x - w * 0.022, y, x + w * 0.022, y + h * 0.10), ell(x, y, w * 0.022, w * 0.022))
            S(cv, wm, '#2a2a34', bv=0.002, gl=0.3, sh=0, ol=0.4)
    cv.over('#f2ead8', lines([((x0, base - h + h * (0.13 + 0.20 * j)), (x1, base - h + h * (0.13 + 0.20 * j))) for j in range(4)], max(0.003, h * 0.012)) * 0.8)
    S(cv, rect(x0, base - h * 0.30, x1, base), '#f0e8d4', bv=0.006, gl=0.2, sh=0.3, ol=0.55)
    for i in range(5):
        ax = x0 + w * (0.1 + 0.2 * i)
        am = union(rect(ax - w * 0.075, base - h * 0.17, ax + w * 0.075, base), ell(ax, base - h * 0.17, w * 0.075, w * 0.075))
        S(cv, am, '#14181a', bv=0.003, sh=0, ol=0.45, depth=-1)
    mer = polys([[(x, base - h), (x, base - h - h * 0.05), (x + w * 0.025, base - h - h * 0.08), (x + w * 0.05, base - h - h * 0.05), (x + w * 0.05, base - h)]
                 for x in np.arange(x0 + w * 0.01, x1 - w * 0.04, w * 0.07)])
    S(cv, mer, '#f0e8d4', bv=0.003, gl=0.2, sh=0.3, ol=0.5)
    for sx in (x0, x1 - w * 0.12):
        S(cv, rect(sx, base - h - h * 0.10, sx + w * 0.12, base - h * 0.30), vgrad('#c8705a', '#a85240', base - h, base), bv=0.006, gl=0.2, sh=0.35, ol=0.55)


def gondola(cv, x, y, s, d=1, col='#141418'):
    m = poly(cr([(x - d * s * 0.5, y - s * 0.12), (x - d * s * 0.3, y + s * 0.02), (x + d * s * 0.3, y + s * 0.02), (x + d * s * 0.5, y - s * 0.16),
                 (x + d * s * 0.45, y - s * 0.05), (x - d * s * 0.42, y - s * 0.02)], 5, True))
    S(cv, m, col, bv=s * 0.04, gl=0.6, sh=0.3, ol=0.55)
    S(cv, poly([(x + d * s * 0.46, y - s * 0.14), (x + d * s * 0.52, y - s * 0.24), (x + d * s * 0.55, y - s * 0.22), (x + d * s * 0.50, y - s * 0.12)]),
      '#d8dce0', bv=s * 0.01, gl=0.7, sh=0.1, ol=0.5)
    return m


@wonder
def hz_fondaco_dei_tedeschi():
    cv = Canvas(8414)
    if ICON:
        K.sky(cv, 'day', horizon=0.72, clouds=0.25)
        S(cv, rect(-0.1, 0.28, 0.08, 0.72), '#d8b890', bv=0.004, sh=0.3, ol=0.5)
        S(cv, rect(0.92, 0.32, 1.1, 0.72), '#c89a7a', bv=0.004, sh=0.3, ol=0.5)
        fondaco_front(cv, 0.5, 0.74, 0.80, 0.56)
        water(cv, band(0.74, 1.1), '#3a8a6a', '#1a4a3a', 0.74, 1.0, '#d8fff0', 0.3, 90)
        cv.over('#c8705a', blur(rect(0.10, 0.76, 0.90, 0.86), 0.01) * 0.25)
        gondola(cv, 0.66, 0.90, 0.36, d=1)
        S(cv, line([(0.56, 0.86), (0.52, 0.72)], mw(0.008, 0.003)), '#5a3a1e', bv=0.002, sh=0.1, ol=0.4)
        return fin(cv, 'gold', 'gold')
    # ---- splash: the courtyard in 1510
    cv.fill(vgrad('#7aaee0', '#e8dcc0', 0.0, 0.18))
    P = cam((0.0, 0.35, -1.6), 0, -6, 0.9, (0.5, 0.52))
    Wd, Dp, Hh = 1.3, 2.6, 1.15
    for (pts, col) in (([(-Wd, 0, 0), (-Wd, 0, Dp), (-Wd, Hh, Dp), (-Wd, Hh, 0)], '#e8dcc4'), ([(Wd, 0, 0), (Wd, 0, Dp), (Wd, Hh, Dp), (Wd, Hh, 0)], '#d8ccb4'),
                       ([(-Wd, 0, Dp), (Wd, 0, Dp), (Wd, Hh, Dp), (-Wd, Hh, Dp)], '#f0e6d0')):
        S(cv, face(P, pts), col, bv=0.003, gl=0.15, sh=0.3, ol=0.45)
    floors = [0.0, 0.34, 0.60, 0.84, Hh]
    for k in range(4):
        y0, y1 = floors[k], floors[k + 1]
        n = (5, 9, 9, 9)[k]
        for (side, xs) in (('back', None), ('left', -Wd), ('right', Wd)):
            for i in range(n):
                t0, t1 = (i + 0.12) / n, (i + 0.88) / n
                if side == 'back':
                    a0, a1 = -Wd + 2 * Wd * t0, -Wd + 2 * Wd * t1
                    pts = [(a0, y0, Dp - 0.001), (a1, y0, Dp - 0.001), (a1, y0 + (y1 - y0) * 0.70, Dp - 0.001), ((a0 + a1) / 2, y0 + (y1 - y0) * 0.86, Dp - 0.001),
                           (a0, y0 + (y1 - y0) * 0.70, Dp - 0.001)]
                else:
                    z0, z1 = Dp * t0, Dp * t1
                    pts = [(xs, y0, z0), (xs, y0, z1), (xs, y0 + (y1 - y0) * 0.70, z1), (xs, y0 + (y1 - y0) * 0.86, (z0 + z1) / 2), (xs, y0 + (y1 - y0) * 0.70, z0)]
                cv.over('#3a2a20', face(P, pts) * 0.85)
        if k:
            for xs_ in (-Wd, Wd):
                cv.over('#c8b898', lines([(P(xs_, y0 + 0.08, 0), P(xs_, y0 + 0.08, Dp))], 0.003) * 0.8)
            cv.over('#c8b898', lines([(P(-Wd, y0 + 0.08, Dp), P(Wd, y0 + 0.08, Dp))], 0.003) * 0.8)
    for (x0, y0) in ((-0.9, 0.86), (-0.2, 0.88), (0.5, 0.86)):
        a, b = P(x0, y0, Dp - 0.002), P(x0 + 0.5, y0 + 0.26, Dp - 0.002)
        cv.over('#d8402a', blur(rect(a[0], b[1], b[0], a[1]), 0.004) * 0.45)
        cv.over('#f0b040', union(ell((a[0] + b[0]) / 2 - 0.01, b[1] + 0.02, 0.008), rect((a[0] + b[0]) / 2 - 0.016, b[1] + 0.028, (a[0] + b[0]) / 2 - 0.002, a[1] - 0.005)) * 0.6)
    S(cv, face(P, [(-Wd, 0, -0.5), (Wd, 0, -0.5), (Wd, 0, Dp), (-Wd, 0, Dp)]), vgrad('#c8b8a0', '#9a8a72', 0.5, 1.0), bv=0.002, gl=0.1, sh=0.2, ol=0.3)
    cv.over('#8a7a62', lines([(P(x, 0, -0.5), P(x, 0, Dp)) for x in np.linspace(-Wd, Wd, 9)] + [(P(-Wd, 0, z), P(Wd, 0, z)) for z in np.linspace(-0.5, Dp, 8)], 0.002) * 0.4)
    gx, gy = P(0.0, 0.0, Dp - 0.01)
    gw = P(0.28, 0, Dp)[0] - gx
    inside(cv, rect(gx - gw * 0.6, gy - 0.10, gx + gw * 0.6, gy), lambda c: water(c, band(0, 2), '#3a8a6a', '#1a4a3a', 0.4, 0.8, '#d8fff0', 0.3, 90))
    gondola(cv, gx, gy - 0.01, 0.16)
    rng = cv.rng
    for (X_, Z_, kind) in ((-0.8, 1.6, 'bale'), (-0.6, 1.2, 'barrel'), (0.7, 1.8, 'bale'), (0.9, 1.0, 'barrel'), (0.4, 0.6, 'barrel'), (-0.3, 0.4, 'bale')):
        x, y = P(X_, 0, Z_)
        k = depth_of(P, X_, 0, Z_)
        if kind == 'bale':
            S(cv, rrect(x - 0.20 * k, y - 0.22 * k, x + 0.20 * k, y, 0.03 * k), '#c8a070', bv=0.01 * k, gl=0.2, sh=0.4, ol=0.5)
            cv.over('#6a4a2a', lines([((x - 0.2 * k, y - 0.11 * k), (x + 0.2 * k, y - 0.11 * k)), ((x, y - 0.22 * k), (x, y))], 0.012 * k) * 0.8)
        else:
            S(cv, rrect(x - 0.13 * k, y - 0.30 * k, x + 0.13 * k, y, 0.04 * k), '#8a5a30', bv=0.03 * k, gl=0.4, sh=0.4, ol=0.5)
            cv.over('#3a2a1a', lines([((x - 0.13 * k, y - h_ * k), (x + 0.13 * k, y - h_ * k)) for h_ in (0.06, 0.24)], 0.012 * k) * 0.9)
    figs = ((-0.55, 1.4, '#5a3a2a', 'cap', '#2a2a2a', (70, 40), 0.0), (-0.15, 1.9, '#3a3a5a', 'cap', '#3a2a2a', (30, 20), 0.0),
            (0.55, 1.4, '#6a2a2a', 'cap', '#1a1a1a', (80, 60), 0.0), (0.25, 0.9, '#b8222a', 'skull', '#b8222a', (70, 90), 0.0),
            (0.15, 2.3, '#8a7a5a', 'hair', None, (160, 150), None), (-0.95, 0.8, '#4a5a3a', 'cap', '#4a2a2a', (20, 40), 0.0))
    for (X_, Z_, coat, hat, hc, a, robe) in sorted(figs, key=lambda f: -f[1]):
        x, y = P(X_, 0, Z_)
        k = depth_of(P, X_, 0, Z_)
        hand, m, hh = man(cv, x, y, 0.62 * k, coat, d=1 if X_ < 0 else -1, skin=SKINS[int(rng.integers(3))], hat=hat, hatc=hc, robe=robe, robec=coat, arm=a, sh=0.3)
        if robe is not None:
            cv.over('#e8dcc4', ell(x, y - 0.62 * k * 0.74, 0.62 * k * 0.13, 0.62 * k * 0.05) * 0.9)
        if X_ == 0.25 and hand is not None:
            S(cv, rect(hand[0] - 0.025, hand[1] - 0.02, hand[0] + 0.02, hand[1] + 0.012), '#4a2a14', bv=0.003, gl=0.3, sh=0.3, ol=0.5)
    S(cv, line([P(0.15, 1.12, 2.3), P(0.15, 0.25, 2.3)], 0.003), '#5a4a3a', bv=0.001, sh=0.1, ol=0.3)
    S(cv, rrect(P(0.15, 0.25, 2.3)[0] - 0.02, P(0.15, 0.25, 2.3)[1], P(0.15, 0.25, 2.3)[0] + 0.02, P(0.15, 0.25, 2.3)[1] + 0.03, 0.005), '#c8a070', bv=0.004, gl=0.2, sh=0.3, ol=0.5)
    return fin(cv, 'gold', 'gold')


@scene
def hz_souvenir_workshop():
    cv = Canvas(8415)
    cv.fill(rgrad(0.5, 0.45, 0.8, '#5a1a24', '#1e060a'))
    texture(cv, rect(0, 0, 1, 1), 0.15, 30)
    cx, cy = 0.5, 0.5
    S(cv, ell(cx, cy, 0.42), agrad('#ffe48a', '#9a6a14', 50), bv=0.04, gl=0.8, sh=0.55, ol=0.65)
    cv.over('#8a5a10', ring(cx, cy, 0.40, 0.40, 0.02) * 0.0)
    rope = Z()
    for a in np.linspace(0, 2 * math.pi, 48, endpoint=False):
        rope = union(rope, ellp(cx + 0.39 * math.cos(a), cy + 0.39 * math.sin(a), 0.016, 0.008, math.degrees(a) + 50))
    cv.over('#a87418', rope * 0.7)
    mos = ell(cx, cy, 0.31)

    def mosaic(c):
        c.fill(vgrad('#5a9ad8', '#d0e4f2', cy - 0.31, cy + 0.05))
        c.over(vgrad('#6a9a4a', '#4a7a34', cy + 0.12, cy + 0.31), band(cy + 0.12, 1.1))
        colosseum(c, cx, cy + 0.04, 0.48, 0.26, k=1.0)
        grid = lines([((cx - 0.31, y), (cx + 0.31, y)) for y in np.arange(cy - 0.31, cy + 0.31, 0.014)] +
                     [((x, cy - 0.31), (x, cy + 0.31)) for x in np.arange(cx - 0.31, cx + 0.31, 0.014)], 0.003)
        c.mul(grid, 0.22)
    inside(cv, mos, mosaic)
    S(cv, ring(cx, cy, 0.315, 0.315, 0.02), '#d8a83a', bv=0.006, gl=0.7, sh=0.25, ol=0.55)
    cv.add('#ffffff', ellp(cx - 0.14, cy - 0.17, 0.10, 0.04, -40, soft=3.0) * mos * 0.25)
    return fin(cv, 'bronze')


def ionic_capital(cv, cx, top, w, marble='#f2eee6'):
    """An Ionic column capital: abacus, echinus and the two spiral volutes, on a fluted shaft stump."""
    h = w * 0.40
    S(cv, rect(cx - w * 0.30, top + h * 0.75, cx + w * 0.30, top + h * 2.2), hgrad('#f6f4ee', '#c8c2b8', cx - w * 0.3, cx + w * 0.3), bv=w * 0.06, gl=0.3, sh=0.45, ol=0.6)
    cv.over('#b8b0a4', lines([((cx + w * t, top + h * 0.8), (cx + w * t, top + h * 2.2)) for t in np.linspace(-0.24, 0.24, 7)], max(0.004, w * 0.012)) * 0.6)
    S(cv, rect(cx - w * 0.42, top + h * 0.30, cx + w * 0.42, top + h * 0.80), marble, bv=w * 0.05, gl=0.3, sh=0.4, ol=0.6)
    cv.over('#b8b0a4', ells([(cx + w * t, top + h * 0.62, w * 0.035, h * 0.13) for t in np.linspace(-0.3, 0.3, 6)]) * 0.6)
    S(cv, rect(cx - w * 0.50, top, cx + w * 0.50, top + h * 0.30), marble, bv=w * 0.04, gl=0.3, sh=0.4, ol=0.6)
    for sx in (-1, 1):
        vx, vy = cx + sx * w * 0.40, top + h * 0.62
        S(cv, ell(vx, vy, w * 0.17, w * 0.17), marble, bv=w * 0.06, gl=0.35, sh=0.4, ol=0.6)
        pts = []
        for i in range(60):
            t = i / 59.0
            a = t * 4.2 * math.pi
            r_ = w * 0.15 * (1 - t * 0.85)
            pts.append((vx + sx * r_ * math.cos(a), vy + r_ * math.sin(a)))
        cv.over('#9a9286', line(pts, max(0.006, w * 0.025)) * 0.8)
        D(cv, ell(vx, vy, w * 0.03), '#d8d2c6')


@wonder
def hz_society_of_dilettanti():
    cv = Canvas(8416)
    if ICON:
        cv.fill(rgrad(0.5, 0.45, 0.8, '#a01a24', '#3a0408'))
        texture(cv, rect(0, 0, 1, 1), 0.1, 12)
        ionic_capital(cv, 0.42, 0.60, 0.60)
        gx, gy = 0.56, 0.32
        R_ = lambda m: rot(m, -18, gx, gy)
        cup = union(ell(gx, gy - 0.08, 0.13, 0.05), poly([(gx - 0.13, gy - 0.08), (gx + 0.13, gy - 0.08), (gx + 0.08, gy + 0.06), (gx - 0.08, gy + 0.06)]),
                    ell(gx, gy + 0.06, 0.08, 0.04), rect(gx - 0.018, gy + 0.06, gx + 0.018, gy + 0.18), ell(gx, gy + 0.19, 0.08, 0.025))
        S(cv, R_(cup), agrad('#ffffff', '#7a8494', 40), bv=0.03, gl=0.9, sh=0.5, ol=0.65)
        cv.over('#7a0a14', R_(ell(gx, gy - 0.08, 0.11, 0.035)) * 0.9)
        sleeve_arm(cv, [(1.05, 0.62), (0.90, 0.55), (0.70, 0.48)], 0.16, 0.10, '#3a2a6a', cuff='#f6f2ea', skin='#f0c8a4')
        sparkles(cv, 6, 0.40, 0.10, 0.76, 0.26, '#ffffff', 0.005, 0.012, 1.0, 0.6)
        return fin(cv, 'silver', 'silver')
    # ---- splash: a London tavern room in the 1770s
    rm = room(cv, (-0.10, 0.06, 1.10, 0.60), (0.5, 0.40), '#3a2414', vgrad('#4a2e18', '#24140a', 0.60, 1.0), ceil='#1a0e06', left='#2e1c10', right='#2a180e')
    cv.over('#2a180c', lines([((x, 0.06), (x, 0.60)) for x in np.arange(-0.10, 1.12, 0.10)], 0.006) * 0.6)
    for (x0, w, c) in ((0.0, 0.18, '#7a8a6a'), (0.36, 0.28, '#8a6a4a'), (0.84, 0.18, '#5a6a8a')):
        S(cv, rect(x0, 0.12, x0 + w, 0.34), '#c8a050', bv=0.004, gl=0.6, sh=0.4, ol=0.5)
        cv.over(vgrad(lighten(c, 0.2), darken(c, 0.3), 0.13, 0.33), rect(x0 + 0.01, 0.13, x0 + w - 0.01, 0.33))
    busts(cv, [0.50], 0.33, 0.10, ['#3a2a3a'], hats=('wig',), hatcs={'wig': '#3a3036'}, skins=('#e8d8c8',))
    chandelier(cv, 0.5, 0.10, 0.07)
    tt = poly([(0.10, 0.66), (0.90, 0.66), (1.0, 0.80), (0.0, 0.80)])
    coats = ['#7a1a2a', '#2a4a7a', '#4a2a6a', '#2a5a3a', '#8a5a1a', '#5a1a3a']
    rng = cv.rng
    seated = ((-0.08, 1, (110, 140)), (0.12, 1, (100, 150)), (0.30, 1, (80, 60)), (0.70, -1, (120, 150)), (0.88, -1, (60, 90)), (1.08, -1, (110, 140)))
    cameo_hand = None
    for (x, d, a) in seated:
        hand, m, hh = man(cv, x, 1.0, 0.46, coats[int(rng.integers(len(coats)))], d=d, skin=SKINS[int(rng.integers(2))], hat='wig', arm=a, sh=0.35,
                          lit=('#ffc070', 0, 1, 0.25))
        if x == 0.30:
            cameo_hand = hand
        if hand is not None and a[0] >= 100:
            S(cv, union(poly([(hand[0] - 0.012, hand[1] - 0.04), (hand[0] + 0.012, hand[1] - 0.04), (hand[0] + 0.006, hand[1] - 0.01), (hand[0] - 0.006, hand[1] - 0.01)]),
                        rect(hand[0] - 0.002, hand[1] - 0.01, hand[0] + 0.002, hand[1] + 0.01)), '#e8f0f0', bv=0.003, gl=0.9, sh=0.2, ol=0.4)
    S(cv, tt, '#3a2414', bv=0.004, gl=0.5, sh=0.5, ol=0.5)
    S(cv, rect(0.0, 0.80, 1.0, 0.84), '#24140a', bv=0.003, sh=0.3, ol=0.5)
    for (x, y) in ((0.22, 0.70), (0.34, 0.74), (0.62, 0.71), (0.76, 0.74), (0.45, 0.69)):
        S(cv, union(poly([(x - 0.012, y - 0.05), (x + 0.012, y - 0.05), (x + 0.006, y - 0.02), (x - 0.006, y - 0.02)]), rect(x - 0.002, y - 0.02, x + 0.002, y),
                    ell(x, y, 0.012, 0.004)), '#e8f0f0', bv=0.003, gl=0.9, sh=0.3, ol=0.4)
    S(cv, union(ell(0.52, 0.66, 0.035, 0.045), rect(0.50, 0.69, 0.54, 0.73)), '#f2eee6', bv=0.012, gl=0.4, sh=0.4, ol=0.5)
    pg = poly([(0.56, 0.72), (0.70, 0.71), (0.71, 0.77), (0.55, 0.78)])
    S(cv, pg, '#f2e8d0', bv=0.003, gl=0.1, sh=0.35, ol=0.5)
    cv.over('#5a4a3a', union(poly([(0.58, 0.745), (0.62, 0.725), (0.66, 0.745)]), rects([(x, 0.745, x + 0.004, 0.765) for x in np.arange(0.585, 0.66, 0.012)])) * pg * 0.8)
    for x in (0.40, 0.60):
        candle(cv, x, 0.70, 0.08)
    cv.add('#ffc070', blur(ell(0.5, 0.68, 0.45, 0.2), 0.06) * 0.25)
    if cameo_hand is not None:
        hx_, hy_ = cameo_hand
        S(cv, ell(hx_ + 0.006, hy_ - 0.012, 0.012, 0.016), '#e8d8c8', bv=0.004, gl=0.4, sh=0.2, ol=0.5)
        D(cv, ell(hx_ + 0.006, hy_ - 0.012, 0.007, 0.010), '#c86a4a', bv=0.002)
        S(cv, ring(hx_ + 0.05, hy_ - 0.05, 0.026, 0.026, 0.006), '#c8a050', bv=0.002, gl=0.7, sh=0.2, ol=0.45)
        S(cv, line([(hx_ + 0.068, hy_ - 0.032), (hx_ + 0.09, hy_ - 0.0)], 0.008), '#5a3a1e', bv=0.002, gl=0.4, sh=0.2, ol=0.45)
        cv.add('#d8e8ff', ell(hx_ + 0.05, hy_ - 0.05, 0.022) * 0.45)
    hand, m, hh = man(cv, 1.18, 0.98, 0.50, '#6a5a3a', d=-1, skin=SKINS[1], hat='hair', hatc='#5a3a20', arm=(80, 60), sh=0.35)
    if hand is not None:
        S(cv, rect(hand[0] - 0.08, hand[1] - 0.06, hand[0], hand[1] + 0.02), '#f2ead6', bv=0.004, gl=0.1, sh=0.3, ol=0.5)
    return fin(cv, 'silver', 'silver')


@scene
def hz_railway_hotel():
    cv = Canvas(8417)
    K.sky(cv, 'dusk', horizon=0.86, clouds=0.25)
    brick = '#b0503a'
    shed = union(ell(0.86, 0.86, 0.30, 0.56) * band(-1, 0.86))
    S(cv, shed, '#4a5a6a', bv=0.01, gl=0.3, sh=0.4, ol=0.6)
    cv.add('#ffd890', shed * 0.15)
    cv.over('#24303a', lines([((0.86, 0.86), (0.86 + 0.30 * math.cos(math.radians(a)), 0.86 + 0.56 * math.sin(math.radians(a)))) for a in np.linspace(185, 355, 12)] +
                             [arcpts(0.86, 0.86, 0.30 * k, 0.56 * k, 180, 360, 20) for k in (0.4, 0.7)], mw(0.008, 0.003)) * shed * 0.8)
    S(cv, arc(0.86, 0.86, 0.30, 0.56, 180, 360, mw(0.02, 0.008)), '#2a3440', bv=0.004, gl=0.4, sh=0.2, ol=0.5)
    body = rect(0.16, 0.36, 0.70, 0.88)
    S(cv, body, vgrad('#c86048', '#8a3a28', 0.36, 0.88), bv=0.008, gl=0.2, sh=0.45, ol=0.6)
    cv.over('#6a2a1a', courses(0.16, 0.36, 0.70, 0.88, 0.03, 0.06, mw(0.004, 0.0015)) * body * 0.4)
    for j, y in enumerate((0.42, 0.56, 0.70)):
        for x in np.arange(0.21, 0.68, 0.075):
            wm = union(rect(x - 0.02, y, x + 0.02, y + 0.08), poly([(x - 0.02, y + 0.005), (x, y - 0.03), (x + 0.02, y + 0.005)]))
            S(cv, wm, '#ffd060' if (j + int(x * 40)) % 3 else '#3a3020', bv=0.003, gl=0.5, sh=0, ol=0.5)
    cv.over('#f2e6d0', lines([((0.16, y), (0.70, y)) for y in (0.52, 0.66, 0.80)], mw(0.008, 0.003)) * 0.6)
    roof = poly([(0.14, 0.38), (0.20, 0.26), (0.66, 0.26), (0.72, 0.38)])
    S(cv, roof, '#4a5060', bv=0.008, gl=0.3, sh=0.35, ol=0.6)
    for x in (0.30, 0.44, 0.58):
        S(cv, poly([(x - 0.03, 0.30), (x, 0.22), (x + 0.03, 0.30)]), '#c86048', bv=0.004, gl=0.2, sh=0.25, ol=0.55)
    tx = 0.16
    S(cv, rect(tx - 0.07, 0.20, tx + 0.07, 0.90), vgrad('#c86048', '#8a3a28', 0.2, 0.9), bv=0.012, gl=0.25, sh=0.45, ol=0.6)
    S(cv, ell(tx, 0.30, 0.048), '#f4ecd8', bv=0.01, gl=0.4, sh=0.2, ol=0.6)
    cv.over('#1a1410', lines([((tx, 0.30), (tx, 0.268)), ((tx, 0.30), (tx + 0.024, 0.312))], mw(0.008, 0.003)) * 0.9)
    S(cv, poly([(tx - 0.08, 0.21), (tx, 0.03), (tx + 0.08, 0.21)]), '#4a5060', bv=0.01, gl=0.35, sh=0.35, ol=0.6)
    for x in (tx - 0.055, tx + 0.055):
        S(cv, poly([(x - 0.018, 0.22), (x, 0.13), (x + 0.018, 0.22)]), '#4a5060', bv=0.004, gl=0.3, sh=0.2, ol=0.5)
    S(cv, rect(tx - 0.03, 0.42, tx + 0.03, 0.52), '#ffd060', bv=0.003, gl=0.5, sh=0, ol=0.5)
    cv.over('#5a5458', band(0.88, 1.1))
    return fin(cv, 'steel')


@scene
def hz_hill_station():
    cv = Canvas(8418)
    cv.fill(vgrad('#3a7ad8', '#c8e4f8', 0.0, 0.55))
    K.mountains(cv, 0.40, '#9ab0c8', n=4, height=0.18)
    cv.over(vgrad('#ffffff', '#dfe8f0', 0.42, 0.62), band(0.44, 0.66))
    cloud_band(cv, 0.47, 0.06, '#ffffff', 0.9, 9)
    ridge_m = poly([(XMIN, 1.1), (XMIN, 0.78), (0.12, 0.66), (0.40, 0.58), (0.70, 0.60), (0.92, 0.70), (XMAX, 0.74), (XMAX, 1.1)])
    S(cv, ridge_m, vgrad('#2a5a2a', '#143a18', 0.58, 1.0), bv=0.006, gl=0.1, sh=0.3, ol=0.5)
    for (x, y, s) in ((0.06, 0.74, 0.24), (0.16, 0.66, 0.30), (0.84, 0.70, 0.30), (0.94, 0.76, 0.24), (0.74, 0.66, 0.20), (0.28, 0.66, 0.18)):
        K.tree(cv, x, y, s, 'pine', leaf='#1e4a24')
    P = proj(0.30, 0.66, 0.16, 0.14)
    box(cv, P, 0.0, 0.40, 0.0, 0.22, 0.0, 0.14, '#f6f4ee', top='#f6f4ee', side='#d8d4cc', bevel=0.008, ow=mw(0.012, 0.005))
    roof = poly([P(-0.05, -0.05, 0.14), P(0.45, -0.05, 0.14), P(0.43, 0.11, 0.26), P(-0.03, 0.11, 0.26)])
    S(cv, roof, '#c8282a', bv=0.01, gl=0.4, sh=0.35, ol=0.6)
    S(cv, poly([P(0.45, -0.05, 0.14), P(0.45, 0.27, 0.14), P(0.43, 0.11, 0.26)]), '#8a1a1a', bv=0.006, gl=0.3, sh=0.2, ol=0.55)
    cv.over('#7a1414', lines([(P(u, -0.05, 0.14), P(u, 0.11, 0.26)) for u in np.arange(0.0, 0.42, 0.04)], mw(0.005, 0.002)) * roof * 0.5)
    for u in np.arange(0.0, 0.42, 0.08):
        S(cv, rect(P(u, -0.04, 0)[0] - 0.007, P(u, -0.04, 0.14)[1], P(u, -0.04, 0)[0] + 0.007, P(u, -0.04, 0)[1]), '#f6f4ee', bv=0.003, sh=0.25, ol=0.5)
    cv.over('#3a3028', rects([(P(u, 0, 0)[0] + 0.012, P(0, 0, 0.10)[1], P(u, 0, 0)[0] + 0.04, P(0, 0, 0.03)[1]) for u in (0.03, 0.27)]) * 0.7)
    S(cv, rect(P(0.15, 0, 0)[0], P(0, 0, 0.11)[1], P(0.23, 0, 0)[0], P(0, 0, 0)[1]), '#6a4226', bv=0.003, sh=0, ol=0.5)
    return fin(cv, 'steel')


def ferris(cv, cx, cy, r, base, steel='#d8dce2', lit=0.0, cars=36, cc='#e8d8b0'):
    """The great Ferris wheel of 1893: a spoked rim on two lattice towers, boxy cars round the rim."""
    lw = max(mw(0.010, 0.0025), r * 0.012)
    tw = union(lattice(cx - r * 0.18, base, base - cy, 0.30, 0.05, 6, lw), lattice(cx + r * 0.18, base, base - cy, 0.30, 0.05, 6, lw))
    S(cv, tw, darken(steel, 0.15), bv=0.002, gl=0.4, sh=0.3, ol=0.5, ow=mw(0.008, 0.003))
    spokes = [((cx, cy), (cx + r * math.cos(a), cy + r * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 32, endpoint=False)]
    S(cv, union(lines(spokes, lw * 0.6), ring(cx, cy, r, r, lw * 1.8), ring(cx, cy, r * 0.92, r * 0.92, lw)), steel, bv=0.002, gl=0.4, sh=0.25, ol=0.45, ow=mw(0.008, 0.003))
    S(cv, ell(cx, cy, r * 0.08), darken(steel, 0.2), bv=r * 0.03, gl=0.6, sh=0.3, ol=0.55)
    cw = r * 0.085
    cm = rects([(cx + r * math.cos(a) - cw, cy + r * math.sin(a), cx + r * math.cos(a) + cw, cy + r * math.sin(a) + cw * 1.3)
                for a in np.linspace(0, 2 * math.pi, cars, endpoint=False)])
    S(cv, cm, cc, bv=cw * 0.25, gl=0.3, sh=0.3, ol=0.55, ow=mw(0.008, 0.003))
    if lit:
        bulbs(cv, [arcpts(cx, cy, r, r, 0, 360, 72)], '#fff0b0', max(0.003, r * 0.012), max(0.008, r * 0.045), 0.7 * lit)
        bulbs(cv, [[s_[0], s_[1]] for s_ in spokes[::2]], '#fff0b0', max(0.0025, r * 0.008), max(0.012, r * 0.08), 0.5 * lit)


def admin_building(cv, cx, base, w, white='#f6f2ea', gold='#e8c050', lit=0.0):
    """The Administration Building of 1893: a white classical block, an octagonal drum and a gilded dome."""
    S(cv, rect(cx - w * 0.5, base - w * 0.36, cx + w * 0.5, base), white, bv=w * 0.02, gl=0.25, sh=0.4, ol=0.55)
    cv.over('#c8c0b0', rects([(cx + w * t - w * 0.012, base - w * 0.30, cx + w * t + w * 0.012, base - w * 0.04) for t in np.linspace(-0.42, 0.42, 9)]) * 0.6)
    S(cv, rect(cx - w * 0.16, base - w * 0.30, cx + w * 0.16, base), white, bv=w * 0.02, gl=0.25, sh=0.3, ol=0.55)
    S(cv, union(rect(cx - w * 0.07, base - w * 0.24, cx + w * 0.07, base), ell(cx, base - w * 0.24, w * 0.07, w * 0.07)), '#3a3a44', bv=0.003, sh=0, ol=0.5)
    S(cv, rect(cx - w * 0.30, base - w * 0.62, cx + w * 0.30, base - w * 0.36), white, bv=w * 0.02, gl=0.25, sh=0.35, ol=0.55)
    cv.over('#c8c0b0', rects([(cx + w * t - w * 0.01, base - w * 0.58, cx + w * t + w * 0.01, base - w * 0.40) for t in np.linspace(-0.26, 0.26, 7)]) * 0.6)
    K.dome(cv, cx, base - w * 0.62, w * 0.26, w * 0.30, gold, finial=gold, ribs=6)
    if lit:
        bulbs(cv, [[(cx - w * 0.5, base - w * 0.36), (cx + w * 0.5, base - w * 0.36)], [(cx - w * 0.3, base - w * 0.62), (cx + w * 0.3, base - w * 0.62)],
                   arcpts(cx, base - w * 0.62, w * 0.26, w * 0.30, 180, 360, 30)], '#fff0b0', max(0.0025, w * 0.008), max(0.006, w * 0.025), 0.7 * lit)


@wonder
def hz_worlds_columbian_exposition():
    cv = Canvas(8419)
    if ICON:
        cv.fill(vgrad('#2a2a6a', '#c87aa8', 0.0, 0.80))
        K.stars(cv, 15, region=lambda x, y: y < 0.3)
        ferris(cv, 0.66, 0.40, 0.27, 0.84, lit=1.0)
        cv.over(vgrad('#3a3a7a', '#1a1a3a', 0.80, 1.0), band(0.80, 1.1))
        admin_building(cv, 0.30, 0.82, 0.40, lit=1.0)
        cv.add('#ffe8a0', blur(rect(0.08, 0.82, 0.52, 0.95), 0.02) * 0.2)
        return fin(cv, 'gold', 'gold')
    # ---- splash: the Court of Honor at dusk, 1893
    cv.fill(vgrad('#2a2266', '#d07a8a', 0.0, 0.48))
    K.stars(cv, 25, region=lambda x, y: y < 0.22)
    ferris(cv, 1.02, 0.24, 0.20, 0.50, lit=1.0)
    P = cam((0.0, 0.45, -1.2), 0, 3, 0.95, (0.5, 0.44))
    basin = face(P, [(-0.5, 0, 0), (0.5, 0, 0), (0.5, 0, 6), (-0.5, 0, 6)])
    cv.over(vgrad('#c8a8c8', '#2a2a5a', 0.45, 1.0), band(0.44, 1.1))
    ax, ay = P(0, 0, 6.6)
    admin_building(cv, ax, ay + 0.005, 0.24, lit=1.0)
    for sx in (-1, 1):
        for (z0, z1, hh) in ((0.0, 2.4, 0.42), (2.6, 5.6, 0.36)):
            fr = face(P, [(sx * 0.95, 0, z0), (sx * 0.95, 0, z1), (sx * 0.95, hh, z1), (sx * 0.95, hh, z0)])
            S(cv, fr, '#f2eee4', bv=0.004, gl=0.2, sh=0.35, ol=0.5)
            cv.over('#b8b0c0', lines([(P(sx * 0.95, 0.02, z), P(sx * 0.95, hh - 0.06, z)) for z in np.arange(z0 + 0.1, z1, 0.2)], 0.004) * fr * 0.7)
            bulbs(cv, [[P(sx * 0.95, hh, z0), P(sx * 0.95, hh, z1)], [P(sx * 0.95, hh * 0.15, z0), P(sx * 0.95, hh * 0.15, z1)]], '#fff0b0', 0.004, 0.012, 0.9)
            dx, dy = P(sx * 0.95, hh, (z0 + z1) / 2)
            k = depth_of(P, sx * 0.95, hh, (z0 + z1) / 2)
            K.dome(cv, dx, dy, 0.24 * k, 0.20 * k, '#f2eee4', finial=None, ribs=4)
        S(cv, face(P, [(sx * 0.5, 0, -0.5), (sx * 0.95, 0, -0.5), (sx * 0.95, 0, 6), (sx * 0.5, 0, 6)]), '#d8d0c8', bv=0.002, gl=0.1, sh=0.2, ol=0.3)
    water(cv, basin, '#6a5a9a', '#1a1a44', 0.44, 1.0, '#ffe8c0', 0.3, 110)
    cv.add('#ffd890', blur(basin * np.clip((XN - 0.48) ** 2 < 0.004, 0, 1), 0.01) * 0.5)
    sx_, sy_ = P(-0.36, 0, 0.4)
    S(cv, rect(sx_ - 0.035, sy_ - 0.04, sx_ + 0.035, sy_), '#f2eee4', bv=0.004, sh=0.3, ol=0.5)
    S(cv, X.figure(sx_, sy_ - 0.04, 0.20, arm='up'), '#f0c040', bv=0.006, gl=0.8, sh=0.3, ol=0.5)
    cv.glow(X.figure(sx_, sy_ - 0.04, 0.20, arm='up'), '#ffe080', 0.02, 0.4)
    gondola(cv, 0.62, 0.62, 0.13, d=-1, col='#2a2018')
    coats = ['#2a2a34', '#f2ece0', '#4a3a5a', '#e8d8c8', '#3a4a6a', '#c8a8b8']
    busts(cv, np.arange(-0.24, 1.26, 0.06), 0.90, 0.09, coats, hats=('boater', 'boater', 'bun', 'bonnet', 'bowler', 'boater'), dim=0.25)
    busts(cv, np.arange(-0.20, 1.26, 0.075), 0.99, 0.12, coats, hats=('boater', 'bun', 'bonnet', 'boater', 'long'), dim=0.35)
    return fin(cv, 'gold', 'gold')


def swiss_shield(cv, cx, top, w):
    sm = poly(_shield_pts(cx, top, w, w * 1.15))
    S(cv, sm, '#d8202a', bv=w * 0.06, gl=0.4, sh=0.45, ol=0.65)
    cross = union(rect(cx - w * 0.09, top + w * 0.20, cx + w * 0.09, top + w * 0.78), rect(cx - w * 0.29, top + w * 0.40, cx + w * 0.29, top + w * 0.58))
    D(cv, cross, '#fbf8f2', bv=w * 0.03, gl=0.4)


@wonder
def hz_capstone_inn():
    cv = Canvas(8420)
    if ICON:
        cv.fill(vgrad('#4a2e1c', '#2a180c'))
        cv.over('#5a3a24', lines([((x, 0.0), (x, 0.62)) for x in np.arange(0.0, 1.0, 0.16)], 0.008) * 0.6)
        S(cv, rect(XMIN, 0.62, XMAX, 1.1), vgrad('#a8622e', '#5a2e12', 0.62, 1.0), bv=0.006, gl=0.6, sh=0.4, ol=0.55)
        cv.add('#ffe0b0', lines([((0.0, 0.64), (1.0, 0.64))], 0.008) * 0.4)
        swiss_shield(cv, 0.5, 0.10, 0.24)
        tq = union(rect(0.14, 0.40, 0.42, 0.72), ell(0.28, 0.40, 0.17, 0.10), ell(0.18, 0.36, 0.08), ell(0.38, 0.36, 0.08), ell(0.28, 0.32, 0.09))
        S(cv, tq, vgrad('#ffffff', '#d8d8d4', 0.25, 0.72), bv=0.03, gl=0.4, sh=0.5, ol=0.65)
        cv.over('#c8c8c4', lines([((x, 0.44), (x, 0.70)) for x in np.arange(0.17, 0.42, 0.035)], 0.006) * tq * 0.6)
        S(cv, rect(0.13, 0.66, 0.43, 0.73), '#f4f4f0', bv=0.008, gl=0.3, sh=0.2, ol=0.55)
        cv.mul(blur(ell(0.70, 0.74, 0.16, 0.03), 0.01), 0.5)
        S(cv, ell(0.70, 0.73, 0.15, 0.035), '#a87a2a', bv=0.01, gl=0.6, sh=0.3, ol=0.6)
        S(cv, ell(0.70, 0.66, 0.12, 0.09) * band(-1, 0.68), agrad('#ffe8a0', '#a87418', 50), bv=0.04, gl=0.9, sh=0.3, ol=0.6)
        S(cv, rect(0.69, 0.53, 0.71, 0.58), '#c89a3a', bv=0.003, gl=0.7, sh=0.1, ol=0.5)
        S(cv, ell(0.70, 0.53, 0.025, 0.012), '#e8c050', bv=0.006, gl=0.8, sh=0.1, ol=0.5)
        return fin(cv, 'silver', 'silver')
    # ---- splash: Lausanne, autumn 1893
    rm = room(cv, (-0.12, 0.04, 1.12, 0.62), (0.5, 0.40), '#efe6d2', vgrad('#8a6040', '#5a3a22', 0.62, 1.0), ceil='#f6f0e2', left='#e2d8c2', right='#ddd2bc')
    for x0 in (0.06, 0.40, 0.74):
        wm = union(rect(x0, 0.12, x0 + 0.20, 0.58), ell(x0 + 0.10, 0.12, 0.10, 0.05))

        def lake(c, x0=x0):
            c.fill(vgrad('#e8a0a0', '#f8dcb0', 0.06, 0.40))
            c.over('#d8c8e0', poly([(x0 - 0.1, 0.42), (x0 + 0.02, 0.30), (x0 + 0.08, 0.36), (x0 + 0.14, 0.26), (x0 + 0.22, 0.34), (x0 + 0.32, 0.42)]))
            c.over('#ffffff', poly([(x0 + 0.11, 0.29), (x0 + 0.14, 0.26), (x0 + 0.17, 0.29), (x0 + 0.14, 0.30)]))
            c.over(vgrad('#6a8ac8', '#3a5a9a', 0.42, 0.58), band(0.42, 0.62))
            c.add('#ffd8a0', blur(rect(x0, 0.43, x0 + 0.2, 0.45), 0.01) * 0.5)
        window_view(cv, wm, lake, '#f4eee2', [((x0 + 0.10, 0.07), (x0 + 0.10, 0.58)), ((x0, 0.30), (x0 + 0.20, 0.30))], 0.014)
        S(cv, rect(x0 - 0.03, 0.06, x0 + 0.015, 0.62), '#c8a878', bv=0.006, gl=0.3, sh=0.35, ol=0.5)
        S(cv, rect(x0 + 0.185, 0.06, x0 + 0.23, 0.62), '#c8a878', bv=0.006, gl=0.3, sh=0.35, ol=0.5)
    chandelier(cv, 0.5, 0.08, 0.06, metal='#e8d8a0')
    planks(cv, rm['floor'], (0.5, 0.40), 0.62, 18, '#3a2414', 0.3)
    tt = poly([(0.10, 0.70), (0.90, 0.70), (1.02, 0.80), (-0.02, 0.80)])
    S(cv, tt, '#fbfaf6', bv=0.004, gl=0.3, sh=0.5, ol=0.55)
    S(cv, rect(-0.02, 0.80, 1.02, 0.86), '#f2f0ea', bv=0.004, gl=0.2, sh=0.3, ol=0.5)
    for (x, y) in [(x, 0.735 + 0.03 * (i % 2)) for i, x in enumerate(np.arange(0.12, 0.92, 0.08))]:
        S(cv, ell(x, y, 0.025, 0.008), '#f8f8f4', bv=0.003, gl=0.5, sh=0.25, ol=0.45)
        S(cv, union(poly([(x + 0.03, y - 0.04), (x + 0.045, y - 0.04), (x + 0.042, y - 0.015), (x + 0.033, y - 0.015)]), rect(x + 0.036, y - 0.015, x + 0.039, y)),
          '#e0f0f4', bv=0.002, gl=0.9, sh=0.2, ol=0.35)
        S(cv, rect(x - 0.035, y - 0.01, x - 0.031, y + 0.01), '#c8ccd2', bv=0.001, gl=0.9, sh=0.1, ol=0.3)
    for (x, d, a) in ((0.20, 1, (70, 50)), (0.46, 1, (90, 60)), (0.72, -1, (80, 60))):
        hand, m, hh = man(cv, x, 0.70, 0.30, '#f6f4ee', d=d, skin=SKINS[int(cv.rng.integers(3))], hat='hair', legs='#2a2a30', arm=a, sh=0.3)
        if hand is not None:
            S(cv, ell(hand[0] + d * 0.01, hand[1], 0.02, 0.006), '#e8eef2', bv=0.002, gl=0.9, sh=0.2, ol=0.4)
    man(cv, -0.10, 0.98, 0.50, '#1a1a22', d=1, skin=SKINS[0], hat='hair', hatc='#c8c4bc', legs='#14141a', arm=(20, 30), arm2=(-20, -30), sh=0.35)
    S(cv, poly([(0.98, 0.74), (1.24, 0.74), (1.26, 0.80), (0.96, 0.80)]), '#6a4426', bv=0.004, sh=0.4, ol=0.5)
    hand, m, hh = man(cv, 1.10, 0.98, 0.48, '#f6f6f2', d=-1, skin=SKINS[1], hat='toque', legs='#2a2a30', arm=(100, 80), sh=0.35)
    S(cv, ell(1.04, 0.73, 0.05, 0.015), '#c8ccd2', bv=0.004, gl=0.8, sh=0.3, ol=0.5)
    S(cv, ell(1.04, 0.71, 0.035, 0.02) * band(-1, 0.72), '#d8b070', bv=0.006, gl=0.4, sh=0.2, ol=0.5)
    cv.add('#ffd8a0', blur(rect(XMIN, 0.1, XMAX, 0.6), 0.1) * 0.1)
    return fin(cv, 'silver', 'silver')


@scene
def hz_pleasure_pier():
    cv = Canvas(8421)
    cv.fill(vgrad('#4a8ad8', '#d8ecf8', 0.0, 0.34))
    K.sea(cv, '#2a7ab8', 0.34, waves=0.45)
    P = cam((1.5, 0.6, -0.5), -30, 5, 0.9, (0.5, 0.42))
    L_ = 4.5
    S(cv, poly([(XMIN, 1.1), (XMIN, 0.76), (0.10, 0.82), (0.26, 1.1)]), vgrad('#f0d8a0', '#d8b878', 0.76, 1.0), bv=0.006, gl=0.1, sh=0.2, ol=0.4)
    legs, brace = [], []
    for z in np.arange(-0.4, L_, 0.3):
        for x in (-0.2, 0.2):
            legs.append((P(x, 0.30, z), P(x, -0.05, z)))
        brace.append((P(0.2, 0.28, z), P(0.2, 0.02, z + 0.3)))
        brace.append((P(0.2, 0.02, z), P(0.2, 0.28, z + 0.3)))
    S(cv, lines(legs, mw(0.010, 0.003)), '#eef2f4', bv=0.002, gl=0.4, sh=0.2, ol=0.45, ow=mw(0.008, 0.003))
    cv.over('#c8d0d8', lines(brace, mw(0.006, 0.002)) * 0.7)
    deck = face(P, [(-0.24, 0.30, -0.8), (0.24, 0.30, -0.8), (0.24, 0.30, L_), (-0.24, 0.30, L_)])
    S(cv, deck, '#f4f2ec', bv=0.004, gl=0.3, sh=0.4, ol=0.55)
    S(cv, face(P, [(0.24, 0.30, -0.8), (0.24, 0.24, -0.8), (0.24, 0.24, L_), (0.24, 0.30, L_)]), '#d8d4cc', bv=0.002, gl=0.2, sh=0, ol=0.45)
    rails = [[P(x, 0.40, -0.8), P(x, 0.40, L_)] for x in (-0.23, 0.23)]
    posts = [(P(x, 0.30, z), P(x, 0.40, z)) for x in (-0.23, 0.23) for z in np.arange(-0.8, L_, 0.25)]
    S(cv, union(lines(rails, mw(0.008, 0.003)), lines(posts, mw(0.006, 0.002))), '#ffffff', bv=0.002, gl=0.4, sh=0.2, ol=0.45, ow=mw(0.008, 0.003))
    lamps = [(P(x, 0.30, z), P(x, 0.62, z)) for x in (-0.23, 0.23) for z in np.arange(-0.2, L_ - 0.3, 0.8)]
    S(cv, lines(lamps, mw(0.008, 0.003)), '#3a4a5a', bv=0.002, gl=0.4, sh=0.2, ol=0.4, ow=mw(0.008, 0.003))
    S(cv, ells([(b[0], b[1], max(0.008, (a[1] - b[1]) * 0.14), max(0.008, (a[1] - b[1]) * 0.14)) for (a, b) in lamps]), '#e8c050', bv=0.003, gl=0.7, sh=0, ol=0.4)
    px, py = P(0.0, 0.30, L_ + 0.25)
    k = depth_of(P, 0.0, 0.30, L_ + 0.25)
    pw = 0.40 * k
    S(cv, rect(px - pw, py - pw * 0.55, px + pw, py), '#f6f4ee', bv=0.004, gl=0.3, sh=0.35, ol=0.55)
    cv.over('#3a5a7a', rects([(px - pw + pw * 0.2 * i + pw * 0.05, py - pw * 0.42, px - pw + pw * 0.2 * i + pw * 0.14, py - pw * 0.1) for i in range(10)]) * 0.7)
    K.dome(cv, px, py - pw * 0.55, pw * 0.55, pw * 0.70, '#e8c050', finial='#e8c050', ribs=4)
    for sx in (-1, 1):
        K.dome(cv, px + sx * pw * 0.85, py - pw * 0.55, pw * 0.16, pw * 0.26, '#e8c050', finial='#e8c050')
    return fin(cv, 'steel')


@scene
def hz_lido():
    cv = Canvas(8422)
    cv.fill(vgrad('#4a9ae8', '#d8f0fc', 0.0, 0.40))
    cv.glow(ell(0.84, 0.12, 0.06), '#fff0a0', 0.08, 0.9)
    S(cv, ell(0.84, 0.12, 0.06), '#ffe24a', bv=0.02, gl=0.4, sh=0, ol=0.3)
    P = cam((0.0, 1.0, -1.6), 0, 22, 0.95, (0.5, 0.52))
    S(cv, face(P, [(-3, 0, -1), (3, 0, -1), (3, 0, 9), (-3, 0, 9)]), vgrad('#f2e4b8', '#e0cc94', 0.3, 1.0), bv=0.002, gl=0.1, sh=0, ol=0.3)
    S(cv, face(P, [(-0.95, 0.0, 0.0), (0.95, 0.0, 0.0), (0.95, 0.0, 3.4), (-0.95, 0.0, 3.4)]), '#f6f4ee', bv=0.004, gl=0.2, sh=0.3, ol=0.5)
    pool = face(P, [(-0.8, 0.0, 0.15), (0.8, 0.0, 0.15), (0.8, 0.0, 3.25), (-0.8, 0.0, 3.25)])
    water(cv, pool, '#4ac0f0', '#1a7ac8', 0.3, 0.7, '#ffffff', 0.35, 120)
    cv.over('#e8f8ff', lines([(P(x, 0.001, 0.15), P(x, 0.001, 3.25)) for x in np.linspace(-0.6, 0.6, 5)], mw(0.006, 0.002)) * pool * 0.6)
    tx, tz = 0.0, 3.45
    for k, (w, y0, y1, dz) in enumerate(((0.50, 0.0, 0.30, 0.0), (0.38, 0.30, 0.56, 0.10), (0.26, 0.56, 0.80, 0.20))):
        fr = face(P, [(tx - w / 2, y0, tz - 0.05 - dz), (tx + w / 2, y0, tz - 0.05 - dz), (tx + w / 2, y1, tz - 0.05 - dz), (tx - w / 2, y1, tz - 0.05 - dz)])
        S(cv, fr, '#fbfaf6', bv=0.006, gl=0.3, sh=0.4, ol=0.55)
        S(cv, face(P, [(tx - w / 2 - 0.02, y1, tz - 0.32 - dz), (tx + w / 2 + 0.02, y1, tz - 0.32 - dz), (tx + w / 2 + 0.02, y1, tz + 0.1), (tx - w / 2 - 0.02, y1, tz + 0.1)]),
          '#e8e4dc', bv=0.004, gl=0.3, sh=0.25, ol=0.5)
    cv.over('#3a8ac8', lines([(P(tx - 0.10, 0.15, tz - 0.06), P(tx + 0.10, 0.15, tz - 0.06)), (P(tx - 0.08, 0.43, tz - 0.16), P(tx + 0.08, 0.43, tz - 0.16))],
                             mw(0.012, 0.004)) * 0.7)
    for (X_, Z_, c) in ((-1.15, 1.2, '#ffd23a'), (1.15, 1.8, '#ff7a3a'), (-1.2, 2.6, '#3ac0e0')):
        x, y = P(X_, 0, Z_)
        k = depth_of(P, X_, 0, Z_)
        S(cv, line([(x, y), (x, y - 0.5 * k)], max(0.004, 0.02 * k)), '#8a8a8a', bv=0.001, sh=0.2, ol=0.4)
        S(cv, ell(x, y - 0.5 * k, 0.34 * k, 0.12 * k) * band(-1, y - 0.5 * k + 0.01), c, bv=0.01, gl=0.4, sh=0.3, ol=0.55)
    return fin(cv, 'steel')


def tower_lattice(cx, base, h, wb, wt, lw, n=10, curve=0.35):
    """Mask of a lattice tower whose legs curve inward (Blackpool / Eiffel style)."""
    def half(t):
        return wt / 2 + (wb / 2 - wt / 2) * (1 - t) ** (1 + curve * 2)
    ts = np.linspace(0, 1, 40)
    legs = [[(cx - half(t), base - h * t) for t in ts], [(cx + half(t), base - h * t) for t in ts]]
    web = []
    for i in range(n):
        t0, t1 = i / float(n), (i + 1) / float(n)
        a0, a1 = half(t0), half(t1)
        y0, y1 = base - h * t0, base - h * t1
        web += [((cx - a1, y1), (cx + a1, y1)), ((cx - a0, y0), (cx + a1, y1)), ((cx + a0, y0), (cx - a1, y1))]
    return union(lines(legs, lw), lines(web, lw * 0.6))


def blackpool_tower(cv, cx, base, h, red='#b8452e', brick='#b05a3e', bh=0.22, lit=0.0):
    """Blackpool Tower: the brick Tower Buildings with the iron lattice tower rising from its roof."""
    hb = h * bh
    S(cv, rect(cx - h * 0.26, base - hb, cx + h * 0.26, base), vgrad('#c8684a', '#8a3e28', base - hb, base), bv=h * 0.01, gl=0.2, sh=0.45, ol=0.6)
    for sx in (-1, 1):
        tx = cx + sx * h * 0.24
        S(cv, rect(tx - h * 0.035, base - hb * 1.3, tx + h * 0.035, base), '#c8684a', bv=h * 0.008, gl=0.2, sh=0.35, ol=0.55)
        S(cv, poly([(tx - h * 0.045, base - hb * 1.3), (tx, base - hb * 1.55), (tx + h * 0.045, base - hb * 1.3)]), '#5a6a72', bv=h * 0.006, gl=0.3, sh=0.3, ol=0.55)
    for j in range(2):
        for i in range(7):
            x = cx - h * 0.18 + i * h * 0.06
            y = base - hb * (0.82 - 0.4 * j)
            S(cv, union(rect(x - h * 0.012, y, x + h * 0.012, y + hb * 0.24), ell(x, y, h * 0.012, h * 0.012)), '#ffd870' if lit else '#3a2a24', bv=0.002, gl=0.5, sh=0, ol=0.45)
    th = h * (1 - bh)
    lw = max(mw(0.012, 0.003), h * 0.012)
    tm = tower_lattice(cx, base - hb, th * 0.86, h * 0.34, h * 0.05, lw, 12, 0.5)
    S(cv, tm, red, bv=0.002, gl=0.4, sh=0.35, ol=0.55, ow=mw(0.008, 0.003))
    dy = base - hb - th * 0.80
    S(cv, rect(cx - h * 0.055, dy - h * 0.03, cx + h * 0.055, dy), red, bv=h * 0.008, gl=0.4, sh=0.3, ol=0.55)
    S(cv, rect(cx - h * 0.04, dy - h * 0.09, cx + h * 0.04, dy - h * 0.03), '#d8c8a0', bv=h * 0.006, gl=0.3, sh=0.2, ol=0.55)
    cv.over('#3a4a5a', rects([(cx - h * 0.032 + k * h * 0.022, dy - h * 0.08, cx - h * 0.022 + k * h * 0.022, dy - h * 0.045) for k in range(4)]) * 0.8)
    S(cv, poly([(cx - h * 0.045, dy - h * 0.09), (cx, dy - h * 0.14), (cx + h * 0.045, dy - h * 0.09)]), red, bv=h * 0.006, gl=0.4, sh=0.2, ol=0.55)
    S(cv, line([(cx, dy - h * 0.14), (cx, dy - h * 0.19)], max(mw(0.008, 0.002), h * 0.006)), '#3a3a3a', bv=0.001, sh=0.1, ol=0.4)
    if lit:
        bulbs(cv, [[(cx - h * 0.17, base - hb), (cx - h * 0.04, dy)], [(cx + h * 0.17, base - hb), (cx + h * 0.04, dy)]], '#fff0b0', max(0.0025, h * 0.004), max(0.008, h * 0.02), 0.6 * lit)


@wonder
def hz_blackpool_tower():
    cv = Canvas(8423)
    if ICON:
        K.sky(cv, 'day', horizon=0.80, clouds=0.3)
        K.sea(cv, '#2a7ab8', 0.80, waves=0.4)
        S(cv, poly([(XMIN, 0.84), (0.70, 0.84), (0.62, 1.1), (XMIN, 1.1)]), '#b8b4aa', bv=0.004, gl=0.2, sh=0.3, ol=0.5)
        S(cv, rect(0.04, 0.82, 0.74, 0.85), '#e8e4dc', bv=0.003, gl=0.3, sh=0.3, ol=0.5)
        blackpool_tower(cv, 0.44, 0.86, 0.80)
        return fin(cv, 'gold', 'gold')
    # ---- splash: Blackpool seafront on a bank-holiday afternoon, 1900s
    K.sky(cv, 'day', horizon=0.55, clouds=0.4)
    K.sea(cv, '#3a86c0', 0.55, waves=0.45)
    sand = poly([(XMIN, 0.70), (0.45, 0.66), (0.95, 0.60), (XMAX, 0.58), (XMAX, 1.1), (XMIN, 1.1)])
    S(cv, sand, vgrad('#f0dcaa', '#d8bc84', 0.58, 1.0), bv=0.004, gl=0.1, sh=0.2, ol=0.35)
    cv.add('#ffffff', sline([(0.45, 0.66), (0.95, 0.60), (XMAX, 0.58)], 0.006) * 0.6)
    pl = [((x, 0.57), (x, 0.66)) for x in np.arange(0.82, 1.30, 0.035)]
    S(cv, lines(pl, 0.004), '#e8e4dc', bv=0.001, gl=0.3, sh=0.2, ol=0.4)
    S(cv, poly([(0.80, 0.55), (XMAX + 0.1, 0.52), (XMAX + 0.1, 0.535), (0.80, 0.565)]), '#f4f2ec', bv=0.003, gl=0.3, sh=0.3, ol=0.5)
    K.dome(cv, 1.18, 0.53, 0.03, 0.035, '#e8c050', finial='#e8c050')
    row = [(-0.30, -0.12, 0.40, '#c8a888'), (-0.12, 0.10, 0.44, '#d8c0a0'), (0.66, 0.84, 0.42, '#c8b090'), (0.84, 1.02, 0.36, '#d0b898')]
    for (x0, x1, top, c) in row:
        S(cv, rect(x0, top, x1, 0.62), c, bv=0.004, gl=0.15, sh=0.35, ol=0.5)
        cv.over('#4a4a5a', rects([(x, y, x + 0.018, y + 0.03) for x in np.arange(x0 + 0.015, x1 - 0.02, 0.035) for y in np.arange(top + 0.03, 0.58, 0.06)]) * 0.7)
        S(cv, rect(x0 - 0.005, top - 0.015, x1 + 0.005, top + 0.004), '#7a6a5a', bv=0.003, sh=0.2, ol=0.45)
    blackpool_tower(cv, 0.38, 0.64, 0.62)
    cut = rect(0.29, 0.555, 0.47, 0.63)

    def ballroom(c):
        c.fill(vgrad('#c8a050', '#7a4a20', 0.555, 0.63))
        c.over('#f0c860', lines([((x, 0.555), (x, 0.60)) for x in np.arange(0.30, 0.47, 0.02)], 0.003) * 0.6)
        c.over('#a86a3a', rect(0.29, 0.605, 0.47, 0.63))
        for i, x in enumerate(np.arange(0.31, 0.46, 0.03)):
            man(c, x, 0.625, 0.055, ['#1a1a20', '#e8c8d8', '#1a1a20', '#c8d8e8'][i % 4], d=1 if i % 2 else -1, hat='hair', robe=0.0 if i % 2 else None, sh=0.1)
    inside(cv, cut, ballroom)
    S(cv, sub(rect(0.285, 0.55, 0.475, 0.635), cut), '#e8c050', bv=0.002, gl=0.7, sh=0.3, ol=0.5)
    S(cv, rect(XMIN, 0.62, XMAX, 0.66), '#a8a49a', bv=0.003, gl=0.2, sh=0.3, ol=0.45)
    S(cv, rect(XMIN, 0.655, XMAX, 0.672), '#e8e4dc', bv=0.002, gl=0.3, sh=0.25, ol=0.45)
    tram = rrect(0.54, 0.555, 0.70, 0.635, 0.008)
    S(cv, tram, '#c8382a', bv=0.006, gl=0.4, sh=0.4, ol=0.55)
    S(cv, rect(0.54, 0.585, 0.70, 0.595), '#f2e6c8', bv=0.002, gl=0.3, sh=0, ol=0.4)
    cv.over('#3a4a5a', rects([(x, 0.562, x + 0.018, 0.58) for x in np.arange(0.55, 0.69, 0.026)] + [(x, 0.60, x + 0.018, 0.618) for x in np.arange(0.55, 0.69, 0.026)]) * 0.8)
    S(cv, line([(0.62, 0.555), (0.64, 0.50)], 0.003), '#3a3a3a', bv=0.001, sh=0.1, ol=0.3)
    qz_horse(cv, 0.10, 0.655, 0.05, d=1, col='#5a3418', pose='tap', tail='hang', eye=False, sh=0.2, ol=0.5)
    S(cv, rrect(0.0, 0.60, 0.07, 0.64, 0.01), '#2a2a34', bv=0.004, gl=0.4, sh=0.3, ol=0.5)
    S(cv, ring(0.02, 0.645, 0.014, 0.014, 0.003), '#3a2a1a', bv=0.001, sh=0.1, ol=0.4)
    coats = ['#2a2a34', '#4a3a2a', '#f2ece0', '#6a2a2a', '#3a4a6a', '#e8d8c0', '#5a4a3a']
    for j, (y, s) in enumerate(((0.70, 0.035), (0.76, 0.045), (0.83, 0.06), (0.92, 0.08), (1.02, 0.10))):
        busts(cv, np.arange(XMIN + 0.02 * j, XMAX, s * 0.9), y, s, coats, hats=('boater', 'cap', 'bowler', 'bonnet', 'boater', 'bun'), dim=0.15 * (4 - j) / 4)
    return fin(cv, 'gold', 'gold')


@scene
def hz_steel_roller_coaster():
    cv = Canvas(8424)
    cv.fill(vgrad('#3a8ae0', '#d0ecfc', 0.0, 0.9))
    cloud_band(cv, 0.22, 0.10, '#ffffff', 0.6, 6)
    cv.over(vgrad('#6aaa4a', '#3a7a2a', 0.88, 1.0), band(0.88, 1.1))
    cx_, top, bot = 0.52, 0.17, 0.80
    loop = []
    for ph in np.linspace(0, 2 * math.pi, 80):
        r_ = 1.0 - 0.25 * (1 - math.cos(ph)) / 2
        loop.append((cx_ + 0.21 * r_ * math.sin(ph), bot - (bot - top) * (1 - math.cos(ph)) / 2))
    entry = [(XMIN, 0.70), (0.10, 0.80), (0.30, 0.82), (cx_, bot)]
    exit_ = [(cx_ + 0.02, bot + 0.02), (0.74, 0.82), (0.90, 0.74), (XMAX, 0.62)]
    path = cr(entry, 6) + loop + cr(exit_, 6)
    sup = [((x, y), (x, 0.92)) for (x, y) in ((0.12, 0.80), (0.24, 0.82), (0.80, 0.80), (0.92, 0.73))] + [((cx_ - 0.20, 0.52), (cx_ - 0.24, 0.92)), ((cx_ + 0.20, 0.52), (cx_ + 0.24, 0.92))]
    S(cv, lines(sup, mw(0.018, 0.008)), '#f4f4f0', bv=0.004, gl=0.4, sh=0.35, ol=0.55)
    S(cv, line(path, mw(0.036, 0.014)), '#d8262a', bv=mw(0.012, 0.005), gl=0.6, sh=0.4, ol=0.6)
    cv.add('#ffb0a0', line(path, mw(0.01, 0.004)) * 0.0)
    ties = []
    for i in range(0, len(path) - 1, 3):
        (x0, y0), (x1, y1) = path[i], path[i + 1]
        L = math.hypot(x1 - x0, y1 - y0) or 1e-6
        nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        ties.append(((x0 - nx * 0.022, y0 - ny * 0.022), (x0 + nx * 0.022, y0 + ny * 0.022)))
    S(cv, lines(ties, mw(0.008, 0.003)), '#f4f4f0', bv=0.002, gl=0.3, sh=0.1, ol=0.4)
    car = union(rrect(cx_ - 0.07, top - 0.005, cx_ + 0.07, top + 0.07, 0.02))
    S(cv, car, '#f2c230', bv=0.016, gl=0.6, sh=0.4, ol=0.6)
    S(cv, rect(cx_ - 0.07, top + 0.045, cx_ + 0.07, top + 0.07), '#2a4ab0', bv=0.006, gl=0.5, sh=0, ol=0.5)
    cv.over('#1a1a1e', ells([(cx_ - 0.045, top + 0.0, 0.016, 0.016), (cx_ + 0.045, top + 0.0, 0.016, 0.016)]))
    return fin(cv, 'steel')


def greek_vase(cv, cx, base, s, body='#c8703a', black='#1a120c', crack=True):
    """A small black-figure Greek vase (amphora shape) standing on its foot; s = height."""
    T = lambda u, v: (cx + u * s, base - v * s)
    m = poly(cr([T(-0.10, 0.0), T(-0.14, 0.06), T(-0.30, 0.38), T(-0.28, 0.60), T(-0.12, 0.76), T(-0.10, 0.92), T(-0.16, 0.98), T(0.16, 0.98),
                 T(0.10, 0.92), T(0.12, 0.76), T(0.28, 0.60), T(0.30, 0.38), T(0.14, 0.06), T(0.10, 0.0)], 5, True))
    hm = union(sline([T(-0.12, 0.88), T(-0.26, 0.86), T(-0.24, 0.66)], s * 0.05), sline([T(0.12, 0.88), T(0.26, 0.86), T(0.24, 0.66)], s * 0.05))
    S(cv, union(m, hm), vgrad('#e08a4a', '#9a4a1e', base - s, base), bv=s * 0.08, gl=0.45, sh=0.45, ol=0.6)
    cv.over(black, (band(base - s * 0.62, base - s * 0.34) + band(base - s * 0.14, base - s * 0.08)) * m * 0.9)
    cv.over(body, union(ell(*T(-0.08, 0.48), s * 0.05, s * 0.06), poly([T(-0.12, 0.44), T(-0.04, 0.44), T(-0.02, 0.35), T(-0.14, 0.35)]),
                        ell(*T(0.10, 0.50), s * 0.05, s * 0.06), poly([T(0.06, 0.45), T(0.15, 0.45), T(0.16, 0.35), T(0.04, 0.35)])) * m * 0.9)
    if crack:
        cv.over('#140a06', lines([[T(0.04, 0.95), T(0.08, 0.80), T(0.02, 0.70), T(0.10, 0.58), T(0.06, 0.45)]], max(0.004, s * 0.018)) * m * 0.9)


@scene
def hz_conservation_laboratory():
    cv = Canvas(8425)
    cv.fill(vgrad('#e8eef2', '#b8c4cc', 0.0, 0.66))
    S(cv, rect(XMIN, 0.66, XMAX, 1.1), vgrad('#fbfbf8', '#d8dcde', 0.66, 1.0), bv=0.006, gl=0.3, sh=0.3, ol=0.5)
    steel, dark = '#b8c2cc', '#3a424c'
    S(cv, rrect(0.12, 0.80, 0.52, 0.88, 0.02), dark, bv=0.014, gl=0.5, sh=0.45, ol=0.6)
    S(cv, rect(0.16, 0.18, 0.22, 0.82), hgrad('#dfe6ec', '#7a8692', 0.16, 0.22), bv=0.02, gl=0.6, sh=0.4, ol=0.6)
    S(cv, rrect(0.13, 0.24, 0.46, 0.32, 0.02), steel, bv=0.02, gl=0.6, sh=0.4, ol=0.6)
    head = rot(rrect(0.36, 0.22, 0.62, 0.40, 0.04), -20, 0.49, 0.31)
    S(cv, head, hgrad('#eef2f6', '#8a96a2', 0.36, 0.62), bv=0.03, gl=0.6, sh=0.45, ol=0.6)
    for dx in (-0.035, 0.035):
        ep = rot(rrect(0.41 + dx, 0.08, 0.455 + dx, 0.24, 0.015), 28, 0.43 + dx, 0.22)
        S(cv, ep, dark, bv=0.012, gl=0.6, sh=0.35, ol=0.6)
    obj = rrect(0.53, 0.38, 0.61, 0.50, 0.02)
    S(cv, obj, dark, bv=0.015, gl=0.6, sh=0.35, ol=0.6)
    S(cv, ell(0.57, 0.50, 0.055, 0.015), '#e8f4ff', bv=0.004, gl=0.8, sh=0, ol=0.5)
    cv.add('#ffffff', blur(poly([(0.53, 0.50), (0.61, 0.50), (0.68, 0.72), (0.46, 0.72)]), 0.02) * 0.35)
    greek_vase(cv, 0.57, 0.84, 0.36)
    cv.mul(blur(ell(0.60, 0.845, 0.10, 0.02), 0.01), 0.35)
    return fin(cv, 'steel')


# ============================================================== runner (keep at the end of the module)
def make_sheets(keys, outdir, mode, tag=''):
    """Contact sheets: icons 15 per sheet (192 px render, true 64, 48 and 32 px), splashes 9 per sheet."""
    from PIL import Image, ImageDraw
    outs = []
    if mode == 'splash':
        ok = [k for k in keys if os.path.exists(os.path.join(outdir, 'splash', k + '.png'))]
        tw, th, cols = 432, 288, 3
        for si in range(0, len(ok), SHEET_SPLASH):
            chunk = ok[si:si + SHEET_SPLASH]
            rows = int(math.ceil(len(chunk) / float(cols)))
            sh = Image.new('RGB', (cols * (tw + 8) + 8, rows * (th + 22) + 8), (40, 40, 44))
            d = ImageDraw.Draw(sh)
            for i, k in enumerate(chunk):
                im = Image.open(os.path.join(outdir, 'splash', k + '.png')).convert('RGB').resize((tw, th), Image.LANCZOS)
                x, y = 8 + (i % cols) * (tw + 8), 8 + (i // cols) * (th + 22)
                sh.paste(im, (x, y))
                d.text((x, y + th + 4), k, fill=(220, 220, 220))
            p = os.path.join(outdir, 'r8_threads_a_splash%s_%d.png' % (tag, si // SHEET_SPLASH + 1))
            sh.save(p)
            outs.append(p)
        return outs
    ok = [k for k in keys if os.path.exists(os.path.join(outdir, 'big', k + '.png'))]
    cols, cw, chh = 5, 208, 290
    for si in range(0, len(ok), SHEET_ICONS):
        chunk = ok[si:si + SHEET_ICONS]
        rows = int(math.ceil(len(chunk) / float(cols)))
        sh = Image.new('RGB', (cols * cw + 8, rows * chh + 8), (40, 40, 44))
        d = ImageDraw.Draw(sh)
        for i, k in enumerate(chunk):
            x, y = 8 + (i % cols) * cw, 8 + (i // cols) * chh
            sh.paste(Image.open(os.path.join(outdir, 'big', k + '.png')).convert('RGB'), (x, y))
            sm = Image.open(os.path.join(outdir, 'png', k + '.png')).convert('RGB')
            sh.paste(sm, (x, y + 198))
            sh.paste(sm.resize((48, 48), Image.LANCZOS), (x + 72, y + 214))
            sh.paste(sm.resize((32, 32), Image.LANCZOS), (x + 128, y + 230))
            d.text((x, y + 268), k[:34], fill=(220, 220, 220))
        p = os.path.join(outdir, 'r8_threads_a_icon%s_%d.png' % (tag, si // SHEET_ICONS + 1))
        sh.save(p)
        outs.append(p)
    return outs


if __name__ == '__main__':
    from multiprocessing import Pool
    from sheet import _work
    HERE = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(HERE, 'out')
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    tag = ''
    for a in sys.argv[1:]:
        if a.startswith('--tag='):
            tag = '_' + a.split('=', 1)[1]
    allkeys = list(ICONS.keys()) if MODE != 'splash' else list(SPLASH_IDS)
    keys = [k for k in args if k in allkeys] or allkeys
    if '--sheets' not in sys.argv:
        procs = int(os.environ.get('PAINT_PROCS', '2'))
        with Pool(min(procs, len(keys))) as p:
            res = p.map(_work, [('icons_r8_threads_a', k, out) for k in keys], chunksize=1)
        for k, e in res:
            if e:
                print('ERROR in', k, '\n', e)
        print('mode %s: rendered %d, errors %d' % (MODE, sum(1 for k, e in res if not e), sum(1 for k, e in res if e)))
    for p in make_sheets(keys if (args or tag) else allkeys, out, MODE, tag):
        print(p)
    print('DONE')
