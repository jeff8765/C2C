"""Horizons round 9 "Firmament", painter "agora": batches BC (Agora) and BZ (Reaches).

BC "Agora" - theatres, libraries, courts, councils, memorials of orbital cities: 34 icons, 5 National Wonders with
a splash. Interiors with people at human scale, each with ONE sign that it is inside a habitat (the ground curving up
and over, a glazing strip of stars, a window onto the up-curving landscape, people floating in low gravity).
Ordinary buildings fin(cv, 'steel'); National Wonders fin(cv, 'silver', 'silver').

BZ "Reaches" - four place-bound lines, every picture showing WHERE it is:
  near-Earth (the blue limb of the Earth)         fin 'steel'
  sunward (a huge close Sun, louvres, hard shadow) fin 'copper'
  the belt and the giants (rock, a banded giant)   fin 'copper'
  the far dark (a small cold Sun in blue-black)    fin 'violet'
National Wonders of BZ fin(cv, 'silver', 'silver').

A National Wonder is ONE scene function: in splash mode (WIDE) it paints the hall its splash brief describes, in icon
mode the emblem its icon brief describes.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r3_oh import (T, local, lpoly, lell, polys, dots, lines, bez, smooth, thin, glint, flare, sun, sph, ball,
                         cyl_hab, wheel, lumpy, mini_hab, cyl_cast, ptex, phiband, haze, sunline, smile_floor, rects_,
                         shrink)
import kit_people as KP

ICON = (MODE == 'icon')
ICONS = {}


def reg(fn):
    ICONS[fn.__name__] = fn
    return fn


def mw(icon, other):
    """Mode-dependent size: thin things must survive the 6x reduction of an icon."""
    return icon if ICON else other


# ============================================================== generic helpers
def starfield(cv, n=150, mask=None, bright=1.0, big=None, tint='#f4f0ff'):
    """Fast star field (vectorised), n stars per unit of picture width, a few larger ones that survive the icon."""
    rng = cv.rng
    N = int(n * (XMAX - XMIN))
    s = 1.7 if ICON else 1.0
    img = np.zeros((H, W), np.float32)
    xs = XMIN + (XMAX - XMIN) * rng.random(N)
    ys = rng.random(N)
    b = (0.15 + 0.85 * rng.random(N) ** 3) * bright
    px = np.clip((X0 + xs * (U - 1)).astype(int), 0, W - 1)
    py = np.clip((ys * (U - 1)).astype(int), 0, H - 1)
    np.add.at(img, (py, px), b.astype(np.float32))
    img = ndi.gaussian_filter(img, s) * (2 * math.pi * s * s)
    nb = big if big is not None else max(3, N // 14)
    bx = XMIN + (XMAX - XMIN) * rng.random(nb)
    by = rng.random(nb)
    r = mw(0.0050, 0.0020)
    if nb:
        img = img + dots([(x, y, r * (0.6 + 0.7 * rng.random())) for x, y in zip(bx, by)], 0.8) * 0.85 * bright
    if mask is not None:
        img = img * mask
    cv.add(tint, np.clip(img, 0, 1))


def space_bg(cv, top='#01020a', bottom='#0a1030', n=140, neb=None, neb_k=0.35):
    cv.fill(vgrad(top, bottom))
    if neb:
        nn = noise(cv.rng, 3, 4)
        cv.add(neb, np.clip((nn - 0.45) * 2.0, 0, 1) * neb_k)
    starfield(cv, n)


def inset(cv, mask, painter, seed=7, **kw):
    """Paint a whole backdrop on a scratch canvas and show it through `mask` (a window)."""
    tmp = Canvas(seed)
    painter(tmp, **kw)
    cv.over(np.clip(tmp.img, 0, 1), mask)


def hab_land(cv, cam=(0.0, -0.55), f=0.5, vx=0.5, vy=0.42, L=10.0, land=('#5ab848', '#8cc860', '#3a9048'),
             win='#0b1638', hz='#d6ecff', hk=2.0, hmax=0.85, nstrip=3, wfrac=0.40, capcol='#f4f8ff', towns=0.0,
             town_col='#e8e0d0', stars=True, sunl=True, sun_col='#fff6d0', check=12.0):
    """Inside of a spinning cylinder: land strips curve up and over, window strips between them (O'Neill)."""
    g = cyl_cast(cam, f, vx, vy, L)
    phi, z = g['phi'], g['z']
    t1 = ptex(cv.rng, g, 36, 24, 2.5, 0.9)
    chk = ((np.floor((phi + 180) / check) + np.floor(z * 2.0)) % 3).astype(np.int32)
    pal = np.array([C(c) for c in land])
    col = pal[chk] * (0.82 + 0.36 * t1[..., None])
    seg = 360.0 / nstrip
    wm = np.zeros_like(phi)
    for k in range(nstrip):
        c = -90 + seg / 2 + k * seg
        wm = np.maximum(wm, phiband(phi, c - seg * wfrac / 2, c + seg * wfrac / 2, 1.5))
    if towns:
        t2 = ptex(cv.rng, g, 90, 60, 6, 0.4)
        tm = np.clip((t2 - 0.70) * 8, 0, 1) * (1 - wm) * towns
        col = col * (1 - tm[..., None]) + C(town_col) * tm[..., None]
    col = col * (1 - wm[..., None]) + C(win) * wm[..., None]
    col = haze(col, g, hz, hk, hmax)
    col = col * (1 - g['cap'][..., None]) + C(capcol) * g['cap'][..., None]
    cv.fill(np.clip(col, 0, 1))
    if stars:
        d = np.clip(1 - (1 - np.exp(-g['dist'] / hk)) * 1.2, 0, 1)
        starfield(cv, 220, mask=wm * (1 - g['cap']) * d, bright=0.8)
    if sunl:
        sunline(cv, g, mw(0.012, 0.007), sun_col, '#ffe9a0')
    return g, wm


def star_strip(cv, y0=0.04, y1=0.13, curve=0.05, frame='#2a3040', mull=0.13):
    """A glazing band in the ceiling, following the curve of the hull, with stars beyond."""
    xs = np.linspace(XMIN - 0.05, XMAX + 0.05, 32)
    top = [(x, y0 + curve * ((x - 0.5) / 0.6) ** 2) for x in xs]
    bot = [(x, y1 + curve * ((x - 0.5) / 0.6) ** 2) for x in xs[::-1]]
    m = poly(top + bot)
    cv.shape(m, vgrad('#01030c', '#0e1c48', y0, y1 + curve), bevel=0.006, depth=-1.0, gloss=0.1, shadow=0, outline=0.7)
    starfield(cv, 320, mask=m, big=max(4, int(9 * (XMAX - XMIN))))
    if mull:
        ms = []
        for x in np.arange(0.5 - 6 * mull, XMAX + mull, mull):
            if x < XMIN - 0.05:
                continue
            dy = curve * ((x - 0.5) / 0.6) ** 2
            ms.append(((x, y0 + dy - 0.01), (x, y1 + dy + 0.01)))
        cv.over(frame, lines(ms, mw(0.010, 0.006)) * 0.95)
    edge = lines([[(x, y1 + curve * ((x - 0.5) / 0.6) ** 2) for x in xs]], mw(0.012, 0.007))
    cv.over(frame, edge)
    return m


def window_frame(cv, mask, col='#3a2a1e', w=0.022):
    rim = np.clip(sub(np.clip(blur(mask, 0.002) * 1.5, 0, 1), shrink(mask, w)), 0, 1)
    cv.shape(rim, col, bevel=w * 0.5, gloss=0.4, shadow=0.3, outline=0.5)


def crowd(figs, soft=0.7):
    """Masks (bodies, heads) of people against the light.  figs: (x, base, s[, kind]) with kind 'stand' (default), 'seat' (head and
    shoulders), 'up' (standing, an arm raised)."""
    b, h = Z(), Z()
    for k, fg in enumerate(figs):
        x, y, s = fg[:3]
        kind = fg[3] if len(fg) > 3 else 'stand'
        bm, hm = KP.sit_m(x, y, s, k) if kind == 'seat' else KP.stand_m(x, y, s, k, **(dict(ra=(0.30, 1.02)) if kind == 'up' else {}))
        b, h = union(b, bm), union(h, hm)
    return b, h


def people(cv, figs, body, head='#e0b090', ol=0.45, sh=0.2, bevel=0.006):
    """People drawn one by one, each with hair, face and slightly different clothes (body = a colour or a list of colours).  A dark head = seen from behind
    against the light, a blue head = a figure of light in one colour; who sits at the lower edge of the picture is seen from behind."""
    hc_ = C(head) if head else None
    if hc_ is None or hc_[2] > hc_[0] + 0.15:
        b, h = crowd(figs)
        cv.shape(union(b, h), body, bevel=bevel, gloss=0.2, shadow=sh, outline=ol, ow=0.005)
        if head:
            cv.shape(h, head, bevel=bevel * 0.7, gloss=0.3, shadow=0, outline=0.3, ow=0.004)
        return b, h
    dark = KP.lum(head) < 0.30
    cols = list(body) if isinstance(body, (list, tuple)) and isinstance(body[0], str) else [body]
    allm = Z()
    for k, fg in enumerate(figs):
        x, y, s = fg[:3]
        kind = fg[3] if len(fg) > 3 else 'stand'
        sk, hc, wear = KP.who(x + 3.1 * y, k)
        c = KP.vary(cols[k % len(cols)], k * 13 + int(abs(x) * 977), 0.05 if dark else 0.07)
        if dark:
            sk, hc = mix(sk, cols[0], 0.62), mix(hc, cols[0], 0.45)
        front = not dark and y < 0.975
        if kind == 'seat':
            m = KP.sit(cv, x, y, s, c, sk, hc, wear, front=front, sh=sh, ol=ol, d=1 if x < 0.5 else -1)
        else:
            r = KP.stand(cv, x, y, s, c, skin=sk, hairc=hc, kind=wear, front=front, ra=(0.30, 1.02) if kind == 'up' else None, sh=sh, ol=ol)
            m = union(r[0], r[1])
        allm = union(allm, m)
    return allm, Z()


def open_book(cv, cx, cy, s, cover='#6a2a1a', pages='#f2e8cf', strokes=0.0, rng=None):
    hw = s * 0.5
    cv.shape(poly([(cx - hw * 1.04, cy - s * 0.20), (cx, cy - s * 0.13), (cx + hw * 1.04, cy - s * 0.20),
                   (cx + hw * 1.04, cy + s * 0.27), (cx, cy + s * 0.33), (cx - hw * 1.04, cy + s * 0.27)]), cover, bevel=0.012)
    pgs = []
    for sg in (-1, 1):
        pg = poly([(cx, cy - s * 0.13), (cx + sg * hw * 0.5, cy - s * 0.24), (cx + sg * hw * 0.97, cy - s * 0.215),
                   (cx + sg * hw * 0.97, cy + s * 0.22), (cx + sg * hw * 0.5, cy + s * 0.195), (cx, cy + s * 0.28)])
        cv.shape(pg, pages, bevel=0.018, depth=0.8, shadow=0.15, gloss=0.1)
        pgs.append(pg)
        if strokes:
            ls = []
            for k in range(6):
                t = 0.12 + k * 0.13
                x0, x1 = cx + sg * hw * 0.12, cx + sg * hw * (0.85 - 0.25 * (k == 5))
                y0 = cy - s * 0.17 + t * s * 0.42
                ls.append(((x0, y0 - s * 0.02 * (1 - abs(0.0))), (x1, y0 - s * 0.035)))
            cv.mul(lines(ls, mw(0.008, 0.005)) * pg, strokes)
    cv.mul(blur(rect(cx - 0.004, cy - s * 0.13, cx + 0.004, cy + s * 0.28), 0.006), 0.5)
    return pgs


def heart(x, y, r):
    """Heart outline points (pointing down)."""
    pts = []
    for i in range(24):
        t = 2 * math.pi * i / 24
        hx = 16 * math.sin(t) ** 3
        hy = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((x + hx / 17.0 * r, y - hy / 17.0 * r))
    return pts


def robot(cv, cx, base, s, col='#8fa8c8', visor='#7fe0ff', bow=0.0, arm='down', face=1, shade=None):
    """A slim humanoid robot. bow = degrees the torso leans forward (towards `face`, +1 = right)."""
    hip = (cx, base - s * 0.46)
    legs = union(lines([((cx - s * 0.06, base - s * 0.46), (cx - s * 0.08, base)),
                        ((cx + s * 0.06, base - s * 0.46), (cx + s * 0.08, base))], s * 0.075),
                 rrect(cx - s * 0.13, base - s * 0.03, cx - s * 0.02, base, s * 0.01),
                 rrect(cx + s * 0.02, base - s * 0.03, cx + s * 0.13, base, s * 0.01))
    f = T(hip[0], hip[1], 90 - face * bow)
    torso = lpoly(f, [(-s * 0.02, -s * 0.10), (s * 0.30, -s * 0.14), (s * 0.34, -s * 0.12), (s * 0.34, s * 0.12),
                      (s * 0.30, s * 0.14), (-s * 0.02, s * 0.10)])
    pelvis = lell(f, 0, 0, s * 0.06, s * 0.11)
    head = lell(f, s * 0.47, face * s * 0.01, s * 0.085, s * 0.075)
    neck = lpoly(f, [(s * 0.33, -s * 0.025), (s * 0.40, -s * 0.025), (s * 0.40, s * 0.025), (s * 0.33, s * 0.025)])
    sh_l, sh_r = f(s * 0.30, -face * s * 0.12), f(s * 0.30, face * s * 0.12)
    if arm == 'bow':
        a1 = [sh_r, f(s * 0.12, face * s * 0.20), f(s * 0.02, face * s * 0.10)]
        a2 = [sh_l, (sh_l[0] - face * s * 0.10, sh_l[1] + s * 0.10), (sh_l[0] - face * s * 0.22, sh_l[1] + s * 0.08)]
    elif arm == 'up':
        a1 = [sh_r, (sh_r[0] + face * s * 0.08, sh_r[1] - s * 0.14), (sh_r[0] + face * s * 0.10, sh_r[1] - s * 0.28)]
        a2 = [sh_l, (sh_l[0] - face * s * 0.04, sh_l[1] + s * 0.14), (sh_l[0] - face * s * 0.04, sh_l[1] + s * 0.28)]
    else:
        a1 = [sh_r, (sh_r[0] + face * s * 0.03, sh_r[1] + s * 0.15), (sh_r[0] + face * s * 0.05, sh_r[1] + s * 0.29)]
        a2 = [sh_l, (sh_l[0] - face * s * 0.03, sh_l[1] + s * 0.15), (sh_l[0] - face * s * 0.05, sh_l[1] + s * 0.29)]
    arms = union(line(a1, s * 0.06), line(a2, s * 0.06))
    body = union(legs, torso, pelvis, head, neck, arms)
    cv.shape(body, shade if shade is not None else col, bevel=s * 0.04, gloss=0.6, shadow=0.35, outline=0.6, ow=0.006)
    vm = lell(f, s * 0.48, face * s * 0.035, s * 0.028, s * 0.05)
    cv.glow(vm, visor, s * 0.06, 0.8)
    cv.add(visor, vm)
    cv.mul(lpoly(f, [(s * 0.16, -s * 0.13), (s * 0.18, -s * 0.13), (s * 0.18, s * 0.13), (s * 0.16, s * 0.13)]) * torso, 0.3)
    return body


def hand_mask(cx, cy, s, ang=0.0, flip=1, arm=1.2):
    """An open hand, palm towards the viewer, fingers along screen angle 90+ang; forearm below."""
    f = T(cx, cy, 90 + ang)
    palm = lpoly(f, [(-s * 0.16, -s * 0.17), (s * 0.15, -s * 0.18), (s * 0.20, -s * 0.10), (s * 0.20, s * 0.12),
                     (s * 0.14, s * 0.18), (-s * 0.16, s * 0.15)])
    fl = Z()
    for (v, L) in ((-0.135, 0.27), (-0.045, 0.32), (0.045, 0.30), (0.135, 0.24)):
        fl = union(fl, line([f(s * 0.16, flip * v * s), f(s * (0.16 + L), flip * v * s * 1.1)], s * 0.085))
    thumb = line([f(-s * 0.02, flip * -s * 0.17), f(s * 0.10, flip * -s * 0.30), f(s * 0.20, flip * -s * 0.36)], s * 0.09)
    fore = lpoly(f, [(-s * 0.14, -s * 0.15), (-s * arm, -s * 0.17), (-s * arm, s * 0.17), (-s * 0.14, s * 0.15)])
    return union(palm, fl, thumb, fore), fl, f


def scales_mask(cx, ty, w, h, pans=True, tilt=0.0):
    """Balance: post from ty to ty+h, beam of half width w, pans hanging at both ends. Returns (frame, pans)."""
    post = rect(cx - 0.012, ty, cx + 0.012, ty + h)
    beam = rot(rrect(cx - w, ty + 0.01, cx + w, ty + 0.03, 0.01), tilt, cx, ty + 0.02)
    knob = ell(cx, ty, 0.03)
    base = poly([(cx - 0.10, ty + h + 0.02), (cx - 0.04, ty + h - 0.02), (cx + 0.04, ty + h - 0.02), (cx + 0.10, ty + h + 0.02)])
    pm = Z()
    ch = Z()
    if pans:
        for sg in (-1, 1):
            x = cx + sg * w * 0.94
            y = ty + 0.02 - sg * math.tan(math.radians(tilt)) * w
            py = y + h * 0.45
            ch = union(ch, lines([((x, y), (x - 0.07, py)), ((x, y), (x + 0.07, py))], mw(0.007, 0.004)))
            pm = union(pm, ell(x, py, 0.10, 0.04) * band(py - 0.005, 2))
    return union(post, beam, knob, base, ch), pm


def big_sun(cv, x, y, r, k=1.0, core='#fffef4', edge='#ffd060', halo='#ff8a20', gran=True):
    cv.glow(ell(x, y, r), halo, r * 0.9, 1.0 * k)
    cv.add('#ffb040', blur(ell(x, y, r * 1.35), r * 0.45) * 0.85 * k)
    cv.over(rgrad(x, y, r, core, edge, 2.6), ell(x, y, r, soft=1.5))
    if gran:
        nn = noise(cv.rng, 30, 2)
        cv.mul(ell(x, y, r * 0.98) * np.clip((nn - 0.5) * 0.6, 0, 1), 0.25)


def cold_sun(cv, x, y, s=1.0):
    """The Sun seen from beyond Neptune: the brightest star, a hard white point."""
    cv.glow(ell(x, y, 0.010 * s), '#cfe0ff', 0.05 * s, 0.75)
    cv.add('#ffffff', ell(x, y, 0.009 * s, soft=1.0))
    glint(cv, x, y, 0.06 * s, '#e8f0ff', 0.9)


def far_dark(cv, sx=0.80, sy=0.18, n=170, s=1.0):
    cv.fill(vgrad('#000106', '#06102a'))
    nn = noise(cv.rng, 3, 3)
    cv.add('#0c1a44', np.clip((nn - 0.45) * 2, 0, 1) * 0.35)
    starfield(cv, n, bright=0.9, tint='#e6eeff')
    if sx is not None:
        cold_sun(cv, sx, sy, s)


def rock(cv, x, y, r, seed, col='#6a5e54', light=(-0.6, -0.65), k=0.2, craters=3, ol=0.55, sh=0.0):
    m = lumpy(x, y, r, seed, k)
    cv.shape(m, sph(col, x, y, r * 1.15, light, 0.07, 0.12, 8), bevel=r * 0.2, gloss=0.1, shadow=sh, outline=ol,
             grad=0, ow=0.005)
    rg = np.random.default_rng(seed + 1)
    for _ in range(craters):
        a = rg.random() * 6.283
        d = rg.random() ** 0.7 * r * 0.6
        cr = r * (0.12 + 0.15 * rg.random())
        cm = ell(x + d * math.cos(a), y + d * math.sin(a), cr, cr * 0.8) * m
        cv.mul(cm, 0.35)
        cv.add('#ffffff', np.clip(shift(cm, 0.004, 0.005) - cm, 0, 1) * m * 0.15)
    return m


def earth(cv, cx, cy, r, light=(-0.55, -0.6), green=None):
    over = {}
    if green:
        over['land'] = green
    return K.planet(cv, cx, cy, r, 'earth', light=light, **over)


def ribbon(center, w):
    """Polygon of a band of half width w along a polyline."""
    left, right = [], []
    n = len(center)
    for i, (x, y) in enumerate(center):
        x0, y0 = center[max(0, i - 1)]
        x1, y1 = center[min(n - 1, i + 1)]
        dx, dy = x1 - x0, y1 - y0
        d = math.hypot(dx, dy) + 1e-9
        ww = w(i / (n - 1)) if callable(w) else w
        left.append((x - dy / d * ww, y + dx / d * ww))
        right.append((x + dy / d * ww, y - dx / d * ww))
    return left + right[::-1]


def sample_mask(rng, m, n, thr=0.5):
    ys, xs = np.nonzero(m > thr)
    if len(xs) == 0:
        return []
    idx = rng.integers(0, len(xs), n)
    return [((xs[i] - X0) / (U - 1.0), ys[i] / (U - 1.0)) for i in idx]


def dish(cv, cx, cy, r, ang, col='#e8eef4', k=0.36, feed=True, back=None):
    """Parabolic bowl whose axis points along screen angle ang (deg CCW from +x)."""
    f = T(cx, cy, ang)
    bm = lell(f, -r * 0.20, 0, r * k * 0.75, r * 0.92)
    cv.shape(bm, back or darken(col, 0.45), bevel=0.01, gloss=0.2, shadow=0.3, outline=0.55)
    rim = lell(f, 0, 0, r * k, r)
    cv.shape(rim, col, bevel=r * 0.25, depth=-1.0, gloss=0.4, shadow=0, outline=0.55)
    cv.mul(lell(f, -r * 0.02, r * 0.18, r * k * 0.7, r * 0.7) * rim, 0.22)
    fx, fy = f(r * 0.85, 0)
    if feed:
        thin(cv, lines([(f(0, -r * 0.9), (fx, fy)), (f(0, r * 0.9), (fx, fy))], mw(0.008, 0.004)), '#c8d0da', sh=0.1)
        cv.shape(ell(fx, fy, max(0.012, r * 0.08)), '#ffcf5a', bevel=0.006, gloss=0.8, shadow=0, outline=0.4)
    return fx, fy


def rings_from(cv, x, y, ang, radii, spread=34, col='#ffa040', w=None, k=0.9):
    m = Z()
    for r in radii:
        m = union(m, arc(x, y, r, r, -ang - spread, -ang + spread, w or mw(0.016, 0.008)))
    cv.glow(m, col, 0.02, 0.8 * k)
    cv.add(lighten(col, 0.4), m * k)


def glow_dots(cv, pts, r, col, core='#ffffff', g=0.02, k=0.9):
    m = dots([(x, y, r) for (x, y) in pts], 0.8)
    cv.glow(m, col, g, k)
    cv.add(core, m * 0.9)
    return m


def truss(cv, pts, w, col='#9aa4b0', cross=True, k=1.0):
    """A lattice beam along a polyline of two rails (pts = list of (x, y) along the beam axis)."""
    segs = []
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        x0, y0 = pts[max(0, i - 1)]
        x1, y1 = pts[min(len(pts) - 1, i + 1)]
        dx, dy = x1 - x0, y1 - y0
        d = math.hypot(dx, dy) + 1e-9
        left.append((x - dy / d * w, y + dx / d * w))
        right.append((x + dy / d * w, y - dx / d * w))
    segs.append(tuple(left))
    segs.append(tuple(right))
    if cross:
        for i in range(len(pts) - 1):
            segs.append((left[i], right[i + 1]))
            segs.append((left[i], right[i]))
    m = lines(segs, mw(0.008, 0.0045) * k)
    thin(cv, m, col, sh=0.25)
    return m


# ============================================================== BC: AGORA
@reg
def hz_procession_concourse():
    cv = Canvas(9101)
    cv.fill(vgrad('#3a2c5c', '#f6d49a', 0.0, 0.62))
    arch = sub(ell(0.5, 1.18, 1.32, 1.12), ell(0.5, 1.18, 1.32, 1.02))
    cv.over(vgrad('#03050f', '#162044', 0.05, 0.22), arch)
    starfield(cv, 260, mask=arch)
    cv.over('#241a2a', np.clip(sub(ell(0.5, 1.18, 1.32, 1.02), ell(0.5, 1.18, 1.32, 1.005)), 0, 1))

    def E(t, sd, k=1.0):
        y = 1.05 - 0.95 * (1 - (1 - t) ** 1.8)
        w = (0.40 * (1 - t) ** 1.3 + 0.006) * k
        xc = 0.5 + 0.05 * math.sin(t * math.pi * 1.2)
        return (xc + sd * w, y)
    ts = np.linspace(0, 1, 44)
    land = poly([E(t, -1, 2.4) for t in ts] + [E(t, 1, 2.4) for t in ts[::-1]])
    nn = noise(cv.rng, 12, 3)
    cv.over(np.clip(vgrad('#e8e0b8', '#3f8a3c', 0.12, 0.95) * (0.88 + 0.24 * nn[..., None]), 0, 1), land)
    trees = []
    for t in np.linspace(0.04, 0.8, 16):
        for sd in (-1.5, 1.5, -1.9, 1.9):
            x, y = E(t, sd)
            trees.append((x + (cv.rng.random() - 0.5) * 0.02, y - 0.01, 0.028 * (1 - t) ** 1.2 + 0.004))
    cv.over('#2a6a2a', dots(trees) * 0.85)
    road = poly([E(t, -1) for t in ts] + [E(t, 1) for t in ts[::-1]])
    cv.shape(road, vgrad('#e8e2dc', '#7a7880', 0.1, 1.0), bevel=0, shadow=0.25, outline=0.4, grad=0)
    cv.add('#fff4d0', lines([[E(t, sd) for t in ts] for sd in (-0.97, 0.97)], mw(0.008, 0.004)) * 0.7)
    spec = []
    rg = cv.rng
    cols = ['#d83030', '#f0c040', '#ffffff', '#3a6ac8', '#e07020']
    for t in np.linspace(0.06, 0.72, 46):
        for sd in (-1.12, 1.12):
            x, y = E(t, sd)
            spec.append((x, y - 0.01, (0.016 * (1 - t) ** 1.2 + 0.003), cols[int(rg.integers(0, 5))]))
    for c in cols:
        m = dots([(x, y, r) for (x, y, r, cc) in spec if cc == c])
        cv.over(c, m)
    for (t, sd) in ((0.18, -0.80), (0.30, 0.80), (0.42, -0.78)):
        x, y = E(t, sd)
        s = 0.11 * (1 - t) ** 1.3
        m = rrect(x - s * 0.45, y - s * 0.32, x + s * 0.45, y + s * 0.05, s * 0.18)
        cv.shape(m, '#aab4c0', bevel=s * 0.15, gloss=0.6, shadow=0.3, outline=0.5, ow=0.005)
        cv.add('#bfe4ff', rrect(x - s * 0.3, y - s * 0.26, x + s * 0.3, y - s * 0.14, s * 0.05) * 0.8)
    for (t, sc) in ((0.64, 0.20), (0.44, 0.38)):
        x, y = E(t, 0)
        s = sc
        cv.shape(rrect(x - s * 0.22, y - s * 0.18, x + s * 0.22, y, s * 0.04), '#c82828', bevel=0.006, gloss=0.4,
                 shadow=0.3, outline=0.5)
        cv.shape(ell(x, y - s * 0.30, s * 0.10), '#f2c440', bevel=0.006, gloss=0.6, shadow=0, outline=0.4)
    fx, fb = 0.5, 0.86
    cv.shape(rrect(0.27, 0.69, 0.73, fb, 0.025), vgrad('#e83a2a', '#901010', 0.69, fb), bevel=0.02, gloss=0.4,
             shadow=0.45, outline=0.6)
    cv.shape(rect(0.26, 0.685, 0.74, 0.715), '#f4c84a', bevel=0.008, gloss=0.7, shadow=0, outline=0.5)
    sc_ = rect(0.27, 0.74, 0.73, 0.83)
    st = (np.sin((XN - 0.27) / 0.046 * math.pi) > 0).astype(np.float32)
    cv.add('#ffd060', sc_ * st * 0.25)
    for sx in (0.31, 0.69):
        thin(cv, rect(sx - 0.007, 0.43, sx + 0.007, 0.69), '#f4c84a')
        cv.shape(poly([(sx, 0.43), (sx + (0.12 if sx < 0.5 else -0.12), 0.47), (sx, 0.52)]), '#e83030', bevel=0.006,
                 gloss=0.3, shadow=0.2, outline=0.5)
    K.rays(cv, fx, 0.50, '#fff0a0', n=12, strength=0.35, length=0.22)
    sunb = star(fx, 0.50, 0.15, n=12, inner=0.62)
    cv.shape(sunb, agrad('#fff2a0', '#d89018', 50), bevel=0.02, gloss=0.8, shadow=0.35, outline=0.6)
    cv.shape(ell(fx, 0.50, 0.075), '#e83a2a', bevel=0.02, gloss=0.5, shadow=0, outline=0.5)
    cv.shape(rect(fx - 0.012, 0.58, fx + 0.012, 0.69), '#f4c84a', bevel=0.006, shadow=0.2, outline=0.5)
    for (x, c) in ((0.16, '#f2c440'), (0.84, '#e83030')):
        m = X.figure(x, 0.94, 0.22, arm='up', robe=True)
        cv.shape(m, c, bevel=0.012, gloss=0.4, shadow=0.35, outline=0.6)
    return fin(cv, 'steel')


@reg
def hz_connectome_gallery():
    cv = Canvas(9102)
    cv.fill(vgrad('#14204a', '#060a1a'))
    star_strip(cv, 0.03, 0.11, 0.05)
    cv.add('#3a5ab0', blur(ell(0.5, 0.46, 0.38, 0.30), 0.08) * 0.45)
    fx0, fy0, fx1, fy1 = 0.19, 0.19, 0.81, 0.73
    outer = rect(fx0, fy0, fx1, fy1)
    inner = rect(fx0 + 0.04, fy0 + 0.04, fx1 - 0.04, fy1 - 0.04)
    cv.shape(sub(outer, inner), agrad('#ffe48a', '#9a6a14', 50), bevel=0.016, gloss=0.6, shadow=0.5, outline=0.6)
    cv.over(rgrad(0.5, 0.52, 0.32, '#0c2a6a', '#030820'), inner)
    rg = np.random.default_rng(9102)
    segs = {}
    ends = []

    def grow(x, y, ang, L, d):
        x2, y2 = x + L * math.cos(ang), y - L * math.sin(ang)
        segs.setdefault(d, []).append(((x, y), (x2, y2)))
        if d == 0:
            ends.append((x2, y2))
            return
        n = 2 if d > 1 else 3
        for i in range(n):
            da = (-0.55 + 1.1 * i / (n - 1)) * (0.9 + 0.3 * rg.random())
            grow(x2, y2, ang + da, L * (0.70 + 0.12 * rg.random()), d - 1)
    grow(0.5, 0.65, math.pi / 2, 0.125, 5)
    for (a, L) in ((-1.2, 0.07), (-1.9, 0.06), (-2.6, 0.05)):
        segs.setdefault(1, []).append(((0.5, 0.65), (0.5 + L * math.cos(a + math.pi / 2), 0.65 + L * 0.6)))
    allm = Z()
    for d, sl in segs.items():
        m = lines(sl, mw(0.007 + 0.0045 * d, 0.0025 + 0.002 * d)) * inner
        allm = union(allm, m)
    cv.glow(allm, '#3a8aff', 0.025, 1.0)
    cv.add('#a8d4ff', allm * 0.9)
    cv.add('#ffffff', blur(allm, 0.002) * 0.4)
    em = dots([(x, y, mw(0.010, 0.005)) for (x, y) in ends]) * inner
    cv.glow(em, '#ffc040', 0.015, 0.9)
    cv.add('#ffe8a0', em)
    cv.glow(ell(0.5, 0.64, 0.035), '#ffc040', 0.03, 0.9)
    cv.shape(ell(0.5, 0.64, 0.032, 0.026), '#ffd870', bevel=0.01, gloss=0.8, shadow=0, outline=0.4)
    cv.over(vgrad('#2a1e18', '#0a0806', 0.80, 1.0), band(0.80, 1.1))
    cv.add('#3050a0', blur(ell(0.5, 0.80, 0.4, 0.03), 0.02) * 0.4)
    b, h = crowd([(0.22, 1.0, 0.40, 'seat'), (0.80, 1.0, 0.33, 'seat')])
    cv.shape(union(b, h), '#0a0e1a', bevel=0.01, gloss=0.2, shadow=0, outline=0.4)
    cv.add('#5a8aff', np.clip(union(b, h) - shift(union(b, h), 0.008, 0.006), 0, 1) * 0.6)
    return fin(cv, 'steel')


def helix_h(cv, x0, x1, yc, amp, c1, c2, w, turns=2.5, tilt=0.0, rung=None, n=60):
    f = T(x0, yc, tilt)
    L = x1 - x0
    p1, p2, rs = [], [], []
    for i in range(n + 1):
        t = i / n
        dv = amp * math.sin(t * math.pi * 2 * turns)
        p1.append(f(L * t, dv))
        p2.append(f(L * t, -dv))
        if i % 3 == 1:
            rs.append((f(L * t, dv * 0.9), f(L * t, -dv * 0.9)))
    cv.shape(lines(rs, w * 0.3), rung or lighten(c2, 0.2), bevel=0.003, shadow=0.1, outline=0.3, ow=0.004)
    m2 = line(p2, w)
    cv.shape(m2, c2, bevel=w * 0.4, gloss=0.5, shadow=0.2, outline=0.5, ow=0.005)
    m1 = line(p1, w)
    cv.shape(m1, c1, bevel=w * 0.4, gloss=0.6, shadow=0.25, outline=0.5, ow=0.005)
    return union(m1, m2)


@reg
def hz_genome_rights_court():
    cv = Canvas(9103)
    cv.fill(vgrad('#6a4428', '#2a180c'))
    cv.mul(rects_([(x, 0.0, x + 0.012, 1.0) for x in np.arange(XMIN, XMAX, 0.16)]), 0.3)
    wm = ell(0.5, 0.33, 0.27)
    inset(cv, wm, hab_land, seed=91031, cam=(0.0, -0.6), vy=0.30, vx=0.5, hz='#e4f2ff')
    window_frame(cv, wm, '#7a4a24', 0.03)
    cv.over('#5a3418', union(rect(0.494, 0.06, 0.506, 0.60), rect(0.23, 0.324, 0.77, 0.336)) * wm * 0.9)
    cv.shape(ell(0.5, 0.82, 0.40, 0.09), vgrad('#7a4a26', '#3a200e', 0.73, 0.91), bevel=0.02, gloss=0.4, shadow=0.4,
             outline=0.6)
    cv.shape(ell(0.5, 0.80, 0.37, 0.07), '#8a5a30', bevel=0.02, gloss=0.5, shadow=0, outline=0.4)
    helix_h(cv, 0.12, 0.88, 0.69, 0.055, '#2fb8a8', '#f2ead6', 0.032, turns=2.0, tilt=6)
    H_, E_ = (0.33, 0.58), (0.86, 0.43)
    ang = math.degrees(math.atan2(H_[1] - E_[1], E_[0] - H_[0]))
    f = T(H_[0], H_[1], ang)
    hl = math.hypot(E_[0] - H_[0], E_[1] - H_[1])
    handle = lpoly(f, [(0.05, -0.024), (hl, -0.018), (hl + 0.01, 0.0), (hl, 0.018), (0.05, 0.024)])
    cv.shape(handle, '#6a3a1a', bevel=0.012, gloss=0.6, shadow=0.45, outline=0.6)
    head = lpoly(f, [(-0.075, -0.16), (0.075, -0.16), (0.075, 0.16), (-0.075, 0.16)])
    cv.shape(head, cyl_col('#6a3818', H_[0], H_[1], ang + 90, 0.15, -1, 0.3, 0.5), bevel=0.02, gloss=0.6, shadow=0.5,
             outline=0.6, grad=0)
    for v in (-0.11, 0.11):
        bm = lpoly(f, [(-0.078, v - 0.014), (0.078, v - 0.014), (0.078, v + 0.014), (-0.078, v + 0.014)])
        cv.shape(bm, '#f2ead6', bevel=0.006, gloss=0.6, shadow=0, outline=0.4)
    for v in (-0.16, 0.16):
        cv.shape(lell(f, 0, v, 0.075, 0.022), '#8a5028', bevel=0.008, gloss=0.5, shadow=0, outline=0.5)
    return fin(cv, 'steel')


def cyl_col(col, cx, cy, ang, D, lit=-1, amb=0.14, spec=0.55):
    lu, lv = local(cx, cy, ang)
    v = np.clip(lv / (D / 2), -1, 1)
    nz = np.sqrt(np.clip(1 - v * v, 0, 1))
    lam = np.clip(-lit * v * 0.75 + nz * 0.55, 0, 1)
    hl = np.clip(1 - np.abs(v - lit * 0.42) / 0.2, 0, 1) ** 2 * spec
    return np.clip(C(col) * (amb + (1 - amb) * lam)[..., None] + hl[..., None], 0, 1)


HEAD = [(-0.30, -0.05), (-0.29, -0.28), (-0.17, -0.44), (0.02, -0.49), (0.18, -0.43), (0.26, -0.30), (0.28, -0.15),
        (0.37, 0.00), (0.29, 0.04), (0.31, 0.10), (0.27, 0.13), (0.30, 0.18), (0.24, 0.26), (0.12, 0.29), (0.11, 0.45),
        (-0.17, 0.45), (-0.19, 0.26), (-0.30, 0.12)]


@reg
def hz_hologram_atelier():
    cv = Canvas(9104)
    cv.fill(rgrad(0.5, 0.45, 0.85, '#241640', '#040208'))
    pm = ell(0.82, 0.19, 0.095)
    cv.over(vgrad('#01020a', '#0a1430', 0.1, 0.3), pm)
    starfield(cv, 400, mask=pm, big=4)
    wheel(cv, 0.80, 0.21, 0.045, k=0.42, tilt=10, tube=0.010, col='#d8e0ea', spokes=4, hub=0.010, nwin=0)
    window_frame(cv, pm, '#3a3448', 0.022)
    cx, cy, s = 0.49, 0.40, 0.66
    hm = poly([(cx + x * s, cy + y * s) for (x, y) in HEAD])
    t = 0.5 + 0.5 * np.sin(XN * 9 + YN * 5)
    u = 0.5 + 0.5 * np.sin(XN * 4 - YN * 8 + 1)
    col = C('#b058ff') * (1 - t[..., None]) + C('#38f0a0') * t[..., None]
    col = col * (1 - 0.45 * u[..., None]) + C('#60d0ff') * 0.45 * u[..., None]
    cone = poly([(0.47, 0.80), (0.53, 0.80), (0.80, 0.18), (0.18, 0.18)])
    cv.add('#7a60ff', blur(cone, 0.03) * 0.18)
    cv.glow(hm, '#9a6aff', 0.05, 0.7)
    cv.over(np.clip(col, 0, 1), hm * 0.80)
    scan = (np.sin(YN * U / mw(4.0, 3.0)) > 0.4).astype(np.float32)
    cv.mul(hm * scan, 0.22)
    cv.add('#ffffff', np.clip(hm - shrink(hm, 0.008), 0, 1) * 0.6)
    eye = ell(cx + 0.13 * s, cy - 0.12 * s, 0.03 * s * 1.6, 0.012 * s * 1.6)
    cv.mul(eye, 0.5)
    cv.shape(band(0.80, 1.1), vgrad('#2a2430', '#0a080c', 0.8, 1.0), bevel=0.01, gloss=0.3, shadow=0, outline=0.5)
    cv.add('#a080ff', band(0.80, 0.81) * 0.5)
    cv.shape(ell(0.5, 0.80, 0.07, 0.018), '#3a3448', bevel=0.006, gloss=0.6, shadow=0.2, outline=0.5)
    cv.glow(ell(0.5, 0.795, 0.03, 0.008), '#c0a0ff', 0.02, 0.9)
    lz = rrect(0.13, 0.72, 0.27, 0.80, 0.01)
    cv.shape(lz, '#4a4452', bevel=0.008, gloss=0.5, shadow=0.3, outline=0.6)
    cv.shape(rect(0.26, 0.738, 0.31, 0.756), '#8a8494', bevel=0.004, shadow=0, outline=0.5)
    bm = line([(0.31, 0.747), (cx + 0.09 * s, cy + 0.29 * s)], mw(0.006, 0.003))
    cv.glow(bm, '#40ff90', 0.012, 0.9)
    cv.add('#d0ffe0', bm)
    return fin(cv, 'steel')


@reg
def hz_registry_of_kin():
    cv = Canvas(9105)
    cv.fill(vgrad('#5a3a22', '#1e120a'))
    win = union(rect(0.13, 0.12, 0.87, 0.40), ell(0.5, 0.125, 0.37, 0.085) * band(-1, 0.125))
    inset(cv, win, hab_land, seed=91051, cam=(0.0, -0.62), vy=0.30, hz='#f0e8d8', land=('#7ab060', '#a8c070', '#c8b070'))
    window_frame(cv, win, '#4a2c16', 0.025)
    cv.over('#4a2c16', union(rect(0.37, 0.05, 0.38, 0.40), rect(0.62, 0.05, 0.63, 0.40)) * win)
    open_book(cv, 0.5, 0.67, 0.80, cover='#24447a', pages='#f2e2bc')
    br = [((0.5, 0.86), (0.5, 0.66)), ((0.5, 0.66), (0.30, 0.60)), ((0.5, 0.66), (0.70, 0.60)),
          ((0.30, 0.60), (0.19, 0.51)), ((0.30, 0.60), (0.37, 0.50)), ((0.70, 0.60), (0.63, 0.50)),
          ((0.70, 0.60), (0.81, 0.51)), ((0.5, 0.66), (0.5, 0.53))]
    leaves = [(x + (cv.rng.random() - 0.5) * 0.08, y + (cv.rng.random() - 0.5) * 0.05, 0.016)
              for (a, (x, y)) in br for _ in range(2)]
    cv.over('#6a9a3a', dots(leaves) * 0.6)
    cv.shape(lines(br, mw(0.026, 0.013)), '#6a3c18', bevel=0.006, gloss=0.3, shadow=0.2, outline=0.4)
    tips = [(0.19, 0.51), (0.37, 0.50), (0.5, 0.53), (0.63, 0.50), (0.81, 0.51), (0.30, 0.60), (0.70, 0.60)]
    people(cv, [(x, y + 0.035, 0.14, 'seat') for (x, y) in tips], '#2a5ab0', head='#3a6ac8', ol=0.55, sh=0.2)
    return fin(cv, 'steel')


@reg
def hz_commons_broadcasting_trust():
    if WIDE:
        return _cbt_splash()
    cv = Canvas(9106)
    space_bg(cv, '#01030c', '#0c1640', 130)
    hull = ell(0.16, 1.32, 0.95, 0.60)
    cv.shape(hull, sph('#c8d0dc', 0.16, 1.32, 0.95, (-0.3, -0.8), 0.18, 0.4), bevel=0, shadow=0, outline=0.6, grad=0)
    cv.mul(union(arc(0.16, 1.32, 0.80, 0.48, 230, 330, mw(0.006, 0.003)), arc(0.16, 1.32, 0.65, 0.36, 225, 335, mw(0.006, 0.003))) * hull, 0.3)
    cv.add('#ffe0a0', dots([(0.08, 0.82, 0.008), (0.28, 0.79, 0.008), (0.45, 0.82, 0.008)]) * hull)
    thin(cv, poly([(0.31, 0.78), (0.35, 0.66), (0.39, 0.66), (0.43, 0.78)]), '#a8b0bc')
    fx, fy = dish(cv, 0.40, 0.58, 0.17, 42, col='#eef2f6')
    rings_from(cv, fx, fy, 42, (0.10, 0.18, 0.26, 0.34, 0.42), spread=32, col='#ff9a30')
    habs = [(0.64, 0.20, 0.040, 'wheel'), (0.84, 0.36, 0.032, 'sphere'), (0.80, 0.12, 0.026, 'cyl'),
            (0.88, 0.62, 0.030, 'wheel'), (0.48, 0.12, 0.024, 'sphere')]
    for (x, y, s, kd) in habs:
        mini_hab(cv, x, y, s, kd, col='#dfe4ea', ang=20)
        rx, ry = x - s * 0.9, y + s * 0.9
        cv.glow(ell(rx, ry, 0.010), '#ff9a30', 0.02, 0.9)
        cv.add('#fff0c0', ell(rx, ry, 0.007))
    return fin(cv, 'silver', 'silver')


def _cbt_splash():
    cv = Canvas(9156)
    cv.fill(vgrad('#0a1028', '#121022'))
    win = poly([(x, 0.05 + 0.05 * ((x - 0.5) / 0.75) ** 2) for x in np.linspace(XMIN - 0.1, XMAX + 0.1, 30)] +
               [(x, 0.56 - 0.07 * ((x - 0.5) / 0.75) ** 2) for x in np.linspace(XMAX + 0.1, XMIN - 0.1, 30)])
    tmp = Canvas(91561)
    space_bg(tmp, '#01020a', '#0a1236', 160)
    K.planet(tmp, 1.08, 0.40, 0.10, 'earth')
    habs = [(0.10, 0.20, 0.05, 'wheel'), (0.30, 0.34, 0.035, 'cyl'), (0.62, 0.17, 0.04, 'sphere'), (0.84, 0.32, 0.05, 'wheel'),
            (-0.12, 0.38, 0.04, 'sphere'), (0.46, 0.42, 0.025, 'wheel'), (1.18, 0.18, 0.035, 'cyl'), (0.74, 0.46, 0.022, 'sphere')]
    for (x, y, s, kd) in habs:
        mini_hab(tmp, x, y, s, kd, col='#dfe4ea', ang=20)
        tmp.glow(ell(x - s, y + s * 0.8, 0.008), '#ff9a30', 0.02, 0.9)
        tmp.add('#fff0c0', ell(x - s, y + s * 0.8, 0.005))
    cv.over(tmp.img, win)
    ms = [((x, 0.0), (x + (x - 0.5) * 0.05, 0.6)) for x in np.arange(-0.2, 1.3, 0.25)]
    cv.over('#1a2034', lines(ms, 0.012) * win)
    window_frame(cv, win, '#3a4258', 0.02)
    cv.over(vgrad('#1a1a30', '#0a0a14', 0.56, 1.0), band(0.58, 1.1) * 1.0)
    for x in (0.12, 0.5, 0.88):
        cone = poly([(x - 0.03, 0.0), (x + 0.03, 0.0), (x + 0.22, 0.80), (x - 0.22, 0.80)])
        cv.add('#ffb860', blur(cone, 0.04) * 0.10)
        cv.shape(rrect(x - 0.04, -0.01, x + 0.04, 0.03, 0.01), '#c8ccd4', bevel=0.006, gloss=0.6, shadow=0, outline=0.5)
    cv.add('#ff9a40', blur(ell(0.5, 0.80, 0.42, 0.12), 0.05) * 0.4)
    people(cv, [(0.24, 0.76, 0.26, 'seat'), (0.37, 0.75, 0.26, 'seat'), (0.50, 0.745, 0.26, 'seat'),
                (0.63, 0.75, 0.26, 'seat'), (0.76, 0.76, 0.26, 'seat')], ['#3a4a6a', '#54406a', '#2e5a62', '#7a4a3c', '#4a5a40'], head='#d8a878')
    cv.shape(ell(0.5, 0.80, 0.36, 0.085), vgrad('#e89a50', '#7a3a10', 0.72, 0.88), bevel=0.02, gloss=0.6, shadow=0.45,
             outline=0.6)
    cv.add('#ffe0a0', ring(0.5, 0.79, 0.30, 0.06, 0.006) * 0.8)
    cv.shape(ell(0.5, 0.79, 0.08, 0.02), '#ffd890', bevel=0.006, gloss=0.8, shadow=0, outline=0.4)
    for (x, y) in ((0.36, 0.77), (0.64, 0.77), (0.5, 0.82)):
        cv.shape(rect(x - 0.004, y - 0.05, x + 0.004, y), '#c8ccd4', bevel=0.002, shadow=0, outline=0.4)
        cv.shape(ell(x, y - 0.055, 0.010), '#2a2a32', bevel=0.004, shadow=0, outline=0.4)
    for x in (-0.12, 1.12):
        thin(cv, lines([((x, 0.98), (x - 0.06, 1.1)), ((x, 0.98), (x + 0.06, 1.1)), ((x, 0.98), (x, 0.80))], 0.008), '#3a3e48')
        cv.shape(rrect(x - 0.07, 0.72, x + 0.05, 0.80, 0.01), '#4a4e5a', bevel=0.008, gloss=0.5, shadow=0.3, outline=0.6)
        cv.shape(ell(x + 0.06 * (1 if x < 0.5 else -1), 0.76, 0.025), '#1a1c24', bevel=0.006, gloss=0.6, shadow=0, outline=0.5)
        cv.add('#ff4a3a', ell(x - 0.04, 0.74, 0.006))
    people(cv, [(0.35, 1.02, 0.30, 'seat'), (0.66, 1.02, 0.30, 'seat')], '#14182a', head='#2a2a3a')
    return fin(cv, 'silver', 'silver')


@reg
def hz_kinetic_sculpture_court():
    cv = Canvas(9107)
    hab_land(cv, cam=(0.0, -0.78), vy=0.42, land=('#4a5a58', '#5e6c68', '#3a4848'), win='#060a18', hz='#5a6a7c',
             hk=1.6, hmax=0.8, towns=0.6, town_col='#ffe0a0', sun_col='#c8e8ff')
    cv.mul(band(0.0, 1.0), 0.15)
    pz = ell(0.5, 0.90, 0.50, 0.15)
    cv.shape(pz, vgrad('#4a4e56', '#22252a', 0.75, 1.05), bevel=0.01, gloss=0.3, shadow=0.3, outline=0.5)
    cv.mul(union(ring(0.5, 0.90, 0.36, 0.105, mw(0.008, 0.004)), ring(0.5, 0.90, 0.20, 0.06, mw(0.008, 0.004))) * pz, 0.35)
    cv.add('#40e0ff', blur(ell(0.5, 0.88, 0.22, 0.05), 0.03) * 0.5)
    wave = line(bez((0.10, 0.70), (0.26, 0.74), (0.30, 0.50), (0.44, 0.44), 30), 0.09)
    curl = arc(0.30, 0.50, 0.08, 0.07, 160, 390, 0.05)
    body = rot(ell(0.64, 0.36, 0.10, 0.042), 15, 0.64, 0.36)
    wing1 = poly([(0.58, 0.35), (0.70, 0.33), (0.80, 0.22), (0.90, 0.10), (0.84, 0.11), (0.74, 0.17), (0.66, 0.24)])
    wing2 = poly([(0.54, 0.37), (0.64, 0.34), (0.58, 0.24), (0.48, 0.12), (0.43, 0.14), (0.48, 0.25)])
    head = union(ell(0.755, 0.315, 0.035, 0.03), poly([(0.78, 0.30), (0.83, 0.315), (0.78, 0.33)]))
    tail = poly([(0.56, 0.38), (0.45, 0.43), (0.47, 0.47), (0.58, 0.40)])
    bird = union(body, wing1, wing2, head, tail)
    M = union(wave, curl, bird)
    rg = cv.rng
    pts = sample_mask(rg, bird, 1100 if ICON else 3200) + sample_mask(rg, union(wave, curl), 600 if ICON else 1800)
    pts += [(0.15 + 0.7 * rg.random(), 0.12 + 0.6 * rg.random()) for _ in range(15)]
    m = dots([(x, y, mw(0.0055, 0.0028) * (0.6 + 0.8 * rg.random())) for (x, y) in pts], 0.8)
    cv.glow(M, '#30c8e8', 0.04, 0.5)
    cv.add('#a8bccc', bird * 0.25)
    cv.add('#c8d4e0', m * 0.85)
    cv.add('#ffffff', m * M * 0.4)
    cv.add('#ffffff', np.clip(bird - shrink(bird, mw(0.008, 0.004)), 0, 1) * 0.35)
    return fin(cv, 'steel')


@reg
def hz_habitat_public_library():
    cv = Canvas(9108)
    hab_land(cv, cam=(0.0, -0.62), vy=0.33, land=('#7ab868', '#a8cc80', '#5a9a58'), hz='#e6f4ff', towns=0.5)
    cv.over('#c8e6ff', band(-1, 0.64) * 0.38)
    ms = [((x, 0.0), (x, 0.64)) for x in np.arange(-0.25, 1.3, 0.21)]
    cv.over('#e8f2fa', lines(ms, mw(0.012, 0.006)) * 0.9)
    cv.over('#e8f2fa', band(0.04, 0.055) * 0.9)
    rg = cv.rng
    pages = [(0.18, 0.22, 20), (0.36, 0.33, -12), (0.62, 0.20, 10), (0.83, 0.33, -18), (0.50, 0.11, 4), (0.27, 0.48, 14),
             (0.74, 0.50, -8), (0.06, 0.40, 8), (0.95, 0.15, -10)]
    if WIDE:
        pages += [(-0.12, 0.26, 12), (1.12, 0.40, -14)]
    for (x, y, a) in pages:
        pm = rot(rrect(x - 0.045, y - 0.06, x + 0.045, y + 0.06, 0.006), a, x, y)
        cv.glow(pm, '#80c8ff', 0.03, 0.7)
        cv.shape(pm, '#ffffff', bevel=0.004, gloss=0.3, shadow=0, outline=0.3, ow=0.004)
        cv.mul(rot(lines([((x - 0.03, y - 0.03 + k * 0.02), (x + 0.03, y - 0.03 + k * 0.02)) for k in range(4)],
                         mw(0.006, 0.003)), a, x, y) * pm, 0.35)
    cv.shape(band(0.64, 1.1), vgrad('#c89058', '#6a4020', 0.64, 1.0), bevel=0.0, shadow=0, outline=0.5, grad=0)
    cv.mul(lines([((x, 0.64), (0.5 + (x - 0.5) * 2.2, 1.0)) for x in np.arange(-0.4, 1.4, 0.1)], mw(0.004, 0.002)), 0.2)
    for (tx, ty, rx) in ((0.30, 0.83, 0.15), (0.73, 0.88, 0.15)):
        people(cv, [(tx - rx * 0.55, ty - 0.005, 0.17, 'seat'), (tx + rx * 0.55, ty - 0.005, 0.17, 'seat')],
               '#4a6a9a' if tx < 0.5 else '#9a4a3a', head='#e0b090')
        cv.shape(ell(tx, ty, rx, 0.045), vgrad('#e0a868', '#8a5428', ty - 0.04, ty + 0.04), bevel=0.012, gloss=0.5,
                 shadow=0.4, outline=0.6)
        pg = rot(rrect(tx - 0.035, ty - 0.03, tx + 0.035, ty - 0.005, 0.004), 6, tx, ty)
        cv.glow(pg, '#9ad8ff', 0.02, 0.8)
        cv.add('#e8f6ff', pg)
    return fin(cv, 'steel')


@reg
def hz_citizens_jury_hall():
    cv = Canvas(9109)
    hab_land(cv, cam=(0.0, -0.80), vy=0.56, land=('#6ab060', '#9cc878', '#4a9a5a'), hz='#e8f0f8', towns=0.5)
    wallm = poly([(x, 0.30 + 0.14 * ((x - 0.5) / 0.6) ** 2) for x in np.linspace(XMIN - 0.1, XMAX + 0.1, 24)] +
                 [(XMAX + 0.1, 1.1), (XMIN - 0.1, 1.1)])
    cv.shape(wallm, vgrad('#efe4cc', '#b89a70', 0.3, 0.7), bevel=0.0, shadow=0.3, outline=0.6, grad=0)
    cv.mul(rects_([(x, 0.30, x + 0.008, 0.62) for x in np.arange(XMIN, XMAX, 0.12)]) * wallm, 0.15)
    tcx, tcy = 0.5, 0.62
    figs = []
    for i, (rx, ry, sc) in enumerate(((0.44, 0.17, 0.17), (0.34, 0.12, 0.15))):
        cv.shape(ell(tcx, tcy + 0.08 - 0.06 * i, rx + 0.04, ry + 0.03) * band(-1, tcy + 0.08 - 0.06 * i + 0.01),
                 '#8a5a30', bevel=0.01, gloss=0.3, shadow=0.2, outline=0.5)
    jury = []
    for i, (rx, ry, sc, n) in enumerate(((0.40, 0.15, 0.17, 7), (0.29, 0.10, 0.15, 5))):
        for k in range(n):
            a = math.pi + math.pi * (k + 0.5) / n
            jury.append((tcx + rx * math.cos(a), tcy + 0.06 - 0.06 * i + ry * math.sin(a) * 0.9 + 0.02, sc, 'seat'))
    jury.sort(key=lambda p: p[1])
    cols = ['#c0503a', '#3a6ab0', '#d8a040', '#4a9a6a', '#8a4a9a', '#e07a3a']
    for j, fg in enumerate(jury):
        people(cv, [fg], cols[j % len(cols)], head='#e0b090', sh=0.15)
    cv.shape(ell(tcx, 0.86, 0.46, 0.10), vgrad('#f0e2c4', '#c8ae84', 0.76, 0.96), bevel=0.01, gloss=0.3, shadow=0.3,
             outline=0.5)
    cv.add('#ffffff', blur(ell(tcx, 0.86, 0.14, 0.03), 0.02) * 0.5)
    robot(cv, 0.5, 0.91, 0.30, col='#7a9ac0', visor='#9fe8ff', arm='down', face=1)
    return fin(cv, 'steel')


@reg
def hz_robot_repertory_theatre():
    cv = Canvas(9110)
    cv.fill(vgrad('#3a0808', '#140202'))
    op = union(rect(0.17, 0.20, 0.83, 0.80), ell(0.5, 0.21, 0.33, 0.10) * band(-1, 0.21))
    inset(cv, op, hab_land, seed=91101, cam=(0.0, -0.72), vy=0.44, land=('#1e3a2a', '#2a4a34', '#18301e'), win='#02040c',
          hz='#141c30', hk=1.6, hmax=0.75, towns=1.0, town_col='#ffd27a', sun_col='#7080a0')
    cv.mul(op, 0.15)
    for sg in (-1, 1):
        x0 = 0.5 + sg * 0.33
        pts = [(x0, 0.16), (x0 + sg * 0.20, 0.16), (x0 + sg * 0.20, 0.90), (x0 - sg * 0.02, 0.90), (x0 - sg * 0.07, 0.62),
               (x0 - sg * 0.04, 0.34)]
        if WIDE:
            pts = [(x0, 0.16), (x0 + sg * 0.60, 0.16), (x0 + sg * 0.60, 0.90), (x0 - sg * 0.02, 0.90), (x0 - sg * 0.07, 0.62),
                   (x0 - sg * 0.04, 0.34)]
        cm = poly(pts)
        folds = 0.75 + 0.25 * np.sin((XN - x0) / 0.035 * math.pi)
        cv.shape(cm, np.clip(full3('#c41a1a') * folds[..., None], 0, 1), bevel=0.01, gloss=0.4, shadow=0.5, outline=0.6)
    sw = poly([(x, 0.13 + 0.05 * math.sin((x - 0.17) / 0.66 * math.pi * 3) ** 2) for x in np.linspace(0.12, 0.88, 30)] +
              [(0.88, 0.10), (0.12, 0.10)])
    cv.shape(sw, '#a81414', bevel=0.01, gloss=0.4, shadow=0.4, outline=0.6)
    archm = sub(union(rect(0.10, 0.04, 0.90, 0.12), rect(0.10, 0.04, 0.15, 0.92), rect(0.85, 0.04, 0.90, 0.92)), Z())
    cv.shape(archm, agrad('#ffe08a', '#a8761c', 50), bevel=0.014, gloss=0.7, shadow=0.4, outline=0.6)
    cv.shape(ell(0.5, 0.08, 0.05, 0.035), '#ffe08a', bevel=0.01, gloss=0.8, shadow=0, outline=0.5)
    cv.shape(poly([(0.12, 0.76), (0.88, 0.76), (0.94, 0.86), (0.06, 0.86)]), vgrad('#8a5a30', '#4a2a10', 0.76, 0.86),
             bevel=0.006, gloss=0.3, shadow=0.3, outline=0.6)
    cone = poly([(0.47, 0.0), (0.53, 0.0), (0.68, 0.80), (0.32, 0.80)])
    cv.add('#fff4d0', blur(cone, 0.02) * 0.30)
    cv.add('#fff4d0', blur(ell(0.5, 0.79, 0.19, 0.04), 0.01) * 0.6)
    robot(cv, 0.47, 0.79, 0.46, col='#b8c4d0', visor='#ffd060', bow=48, arm='bow', face=1)
    b, h = crowd([(x, 1.04, 0.22, 'seat') for x in (0.10, 0.27, 0.44, 0.61, 0.78, 0.95)])
    cv.shape(union(b, h), '#0a0204', bevel=0.004, shadow=0, outline=0.3)
    return fin(cv, 'steel')


@reg
def hz_guardians_chamber():
    cv = Canvas(9111)
    cv.fill(vgrad('#0e3a2a', '#04140c'))
    win = union(rect(0.28, 0.10, 0.72, 0.46), ell(0.5, 0.105, 0.22, 0.08) * band(-1, 0.105))
    inset(cv, win, hab_land, seed=91111, cam=(0.0, -0.6), vy=0.34, land=('#5aa860', '#8ac070', '#3a8a50'), hz='#e0f4e8')
    window_frame(cv, win, '#1a3a2a', 0.022)
    fl = (YN > smile_floor(XN, 0.80, 1.5)).astype(np.float32)
    cv.shape(blur(fl, 0.002), vgrad('#2a5a40', '#0a2014', 0.6, 1.0), bevel=0, shadow=0, outline=0.5, grad=0)
    sm, pm = scales_mask(0.5, 0.17, 0.28, 0.36)
    cv.shape(sm, agrad('#ffe08a', '#a06a1a', 50), bevel=0.01, gloss=0.7, shadow=0.4, outline=0.6)
    cv.shape(pm, agrad('#ffe08a', '#a06a1a', 50), bevel=0.012, gloss=0.7, shadow=0.3, outline=0.6)
    hm1, f1, _ = hand_mask(0.40, 0.66, 0.30, ang=-14, flip=-1)
    cv.shape(hm1, vgrad('#e0a070', '#9a5a30', 0.45, 1.0), bevel=0.03, gloss=0.4, shadow=0.45, outline=0.6)
    hm2, f2, _ = hand_mask(0.60, 0.66, 0.30, ang=14, flip=1)
    cv.shape(hm2, agrad('#f4f8fc', '#6a7a8a', 40), bevel=0.03, gloss=0.9, shadow=0.45, outline=0.6)
    jl = lines([((0.48, y + (0.60 - 0.5) * 0.0), (0.75, y + 0.07)) for y in (0.48, 0.55, 0.62)], mw(0.006, 0.003))
    cv.mul(jl * f2, 0.4)
    cv.add('#7fe0ff', dots([(0.60, 0.70, 0.012)]) * 0.9)
    return fin(cv, 'steel')


@reg
def hz_strand_library():
    cv = Canvas(9112)
    cv.fill(vgrad('#3a2410', '#120802'))
    star_strip(cv, 0.03, 0.11, 0.04, frame='#2a1a0c')
    cv.add('#ffb040', blur(ell(0.5, 0.42, 0.42, 0.24), 0.06) * 0.45)
    open_book(cv, 0.5, 0.40, 0.84, cover='#8a4a10', pages='#f8f0de', strokes=0.4)
    xs = np.linspace(0.17, 0.83, 6)
    for x in xs:
        tube = rrect(x - 0.042, 0.47, x + 0.042, 0.84, 0.04)
        cv.shape(tube, '#3a5050', bevel=0.012, gloss=0.2, shadow=0.45, outline=0.6)
        cv.over('#0a2a28', shrink(tube, 0.008) * 0.6)
        hx = lines([((x + 0.022 * math.sin(t * 9), 0.53 + t * 0.28), (x + 0.022 * math.sin((t + 0.04) * 9), 0.53 + (t + 0.04) * 0.28))
                    for t in np.arange(0, 0.98, 0.04)], mw(0.008, 0.004))
        hx2 = lines([((x - 0.022 * math.sin(t * 9), 0.53 + t * 0.28), (x - 0.022 * math.sin((t + 0.04) * 9), 0.53 + (t + 0.04) * 0.28))
                     for t in np.arange(0, 0.98, 0.04)], mw(0.008, 0.004))
        cv.glow(union(hx, hx2), '#30e0c0', 0.02, 0.9)
        cv.add('#d0fff0', union(hx, hx2))
        cv.add('#ffffff', rect(x - 0.03, 0.50, x - 0.02, 0.80) * 0.35)
        cv.shape(rrect(x - 0.046, 0.445, x + 0.046, 0.49, 0.008), '#e8a030', bevel=0.008, gloss=0.7, shadow=0.2, outline=0.5)
    cv.shape(rect(XMIN, 0.76, XMAX, 0.90), vgrad('#c87a28', '#6a3a10', 0.76, 0.90), bevel=0.014, gloss=0.5, shadow=0.45,
             outline=0.6)
    cv.mul(rects_([(x - 0.046, 0.76, x + 0.046, 0.775) for x in xs]), 0.5)
    return fin(cv, 'steel')


@reg
def hz_petition_commons():
    cv = Canvas(9113)
    hab_land(cv, cam=(0.0, -0.80), vy=0.60, land=('#5a9a68', '#8ab880', '#4a8a6a'), hz='#dce8f4', towns=0.6)
    tcx, tcy = 0.5, 0.80
    for i, (rx, ry, c) in enumerate(((0.60, 0.22, '#7a4a20'), (0.48, 0.16, '#8a5a28'), (0.36, 0.11, '#9a6a30'))):
        m = ell(tcx, tcy + 0.02 * i, rx, ry) * band(-1, tcy + 0.02 * i + 0.02)
        cv.shape(m, c, bevel=0.012, gloss=0.4, shadow=0.35, outline=0.6)
        seats = []
        n = int(rx * 30)
        for k in range(n):
            a = math.pi + math.pi * (k + 0.5) / n
            seats.append((tcx + (rx - 0.03) * math.cos(a), tcy + 0.02 * i + (ry - 0.02) * math.sin(a) + 0.01, 0.06 + 0.02 * (2 - i), 'seat'))
        people(cv, seats, '#2a3a5a', head='#d8a878', sh=0.1, ol=0.4)
    cv.add('#ffc860', blur(ell(0.5, 0.70, 0.5, 0.2), 0.05) * 0.25)
    sx0, sy0, sx1, sy1 = 0.10, 0.12, 0.44, 0.38
    scr = rrect(sx0, sy0, sx1, sy1, 0.015)
    cv.glow(scr, '#4a9aff', 0.05, 0.9)
    cv.shape(scr, vgrad('#7ac0ff', '#1a5ad0', sy0, sy1), bevel=0.01, gloss=0.6, shadow=0.4, outline=0.7)
    cv.add('#ffffff', lines([((sx0 + 0.04, sy0 + 0.05 + k * 0.04), (sx1 - 0.06 - 0.05 * (k % 2), sy0 + 0.05 + k * 0.04)) for k in range(5)],
                            mw(0.007, 0.0035)) * 0.6)
    cl = bez((0.27, 0.36), (0.30, 0.66), (0.66, 0.50), (0.84, 0.86), 36)
    rp = poly(ribbon(cl, lambda t: 0.075 + 0.03 * t))
    cv.shape(rp, vgrad('#f8ecc8', '#d8c090', 0.3, 0.9), bevel=0.01, gloss=0.3, shadow=0.45, outline=0.6)
    sig = []
    rg = cv.rng
    for i in range(3, 34, 3):
        x, y = cl[i]
        for o in (-0.04, -0.005, 0.03):
            pts = [(x - 0.03 + 0.012 * j, y + o * (1 + i / 36) + 0.008 * math.sin(j * 2.2 + rg.random() * 3)) for j in range(6)]
            sig.append(tuple(pts))
    cv.mul(lines(sig, mw(0.006, 0.003)) * rp, 0.55)
    ex, ey = cl[-1]
    cv.shape(rot(rrect(ex - 0.13, ey - 0.035, ex + 0.06, ey + 0.035, 0.03), -40, ex, ey), cyl_col('#e8d4a0', ex, ey, -40 + 90, 0.07),
             bevel=0.01, gloss=0.4, shadow=0.4, outline=0.6, grad=0)
    cv.add('#ffd060', dots([(x, y, 0.006) for (x, y) in cl[::4]]) * rp * 0.0)
    return fin(cv, 'steel')


@reg
def hz_oral_history_studio():
    cv = Canvas(9114)
    cv.fill(vgrad('#6a4a2c', '#2a180c'))
    pm = ell(0.76, 0.24, 0.13)
    inset(cv, pm, hab_land, seed=91141, cam=(0.0, -0.7), f=0.3, vx=0.76, vy=0.13, land=('#8ab868', '#b0c880', '#6a9a58'), hz='#f4ecd8',
          hk=3.0, hmax=0.55)
    window_frame(cv, pm, '#4a2c16', 0.024)
    cv.add('#ffc070', blur(ell(0.2, 0.25, 0.2), 0.08) * 0.35)
    cv.shape(band(0.84, 1.1), vgrad('#8a5a34', '#4a2a14', 0.84, 1.0), bevel=0.006, shadow=0, outline=0.5)
    ch = union(rrect(0.08, 0.32, 0.20, 0.80, 0.04), rrect(0.08, 0.62, 0.44, 0.74, 0.03), rect(0.10, 0.74, 0.13, 0.88),
               rect(0.39, 0.74, 0.42, 0.88))
    cv.shape(ch, '#7a9a6a', bevel=0.02, gloss=0.3, shadow=0.4, outline=0.6)
    body = poly([(0.20, 0.44), (0.32, 0.42), (0.36, 0.50), (0.38, 0.62), (0.52, 0.62), (0.53, 0.70), (0.36, 0.71),
                 (0.22, 0.70), (0.18, 0.56)])
    legs = poly([(0.46, 0.62), (0.53, 0.63), (0.54, 0.86), (0.48, 0.86)])
    cv.shape(union(body, legs), '#e8d8b8', bevel=0.02, gloss=0.3, shadow=0.4, outline=0.6)
    cv.shape(rrect(0.46, 0.84, 0.57, 0.875, 0.01), '#5a3a24', bevel=0.006, shadow=0.2, outline=0.5)
    arm = line([(0.30, 0.47), (0.40, 0.56), (0.49, 0.47)], 0.045)
    cv.shape(arm, '#dcc8a4', bevel=0.012, gloss=0.3, shadow=0.3, outline=0.6)
    cv.shape(ell(0.50, 0.455, 0.022), '#e0b08c', bevel=0.008, shadow=0, outline=0.5)
    cv.shape(ell(0.29, 0.355, 0.062, 0.07), '#e0b08c', bevel=0.02, gloss=0.3, shadow=0.3, outline=0.6)
    hair = union(ell(0.27, 0.33, 0.066, 0.056) * band(-1, 0.345), ell(0.23, 0.31, 0.032))
    cv.shape(hair, '#f0eeea', bevel=0.012, gloss=0.5, shadow=0, outline=0.5)
    cv.mul(ell(0.33, 0.35, 0.008), 0.6)
    cv.shape(rrect(0.56, 0.68, 0.94, 0.72, 0.01), '#8a5a30', bevel=0.008, gloss=0.4, shadow=0.4, outline=0.6)
    cv.shape(rect(0.73, 0.72, 0.77, 0.86), '#6a4220', bevel=0.006, shadow=0.3, outline=0.6)
    rx, ry, rr = 0.75, 0.55, 0.12
    ball(cv, rx, ry, rr, '#e8f0e4', amb=0.35, sh=0.4)
    cv.shape(ell(rx - 0.02, ry - 0.01, 0.07, 0.05), '#1a2a24', bevel=0.01, gloss=0.6, shadow=0, outline=0.4)
    cv.add('#a0ffb0', dots([(rx - 0.045, ry - 0.015, 0.010), (rx + 0.005, ry - 0.015, 0.010)]))
    mic = ell(rx - 0.10, ry + 0.03, 0.022)
    cv.glow(mic, '#60ff90', 0.04, 1.0)
    cv.add('#d8ffe0', mic)
    cv.shape(rrect(0.60, 0.645, 0.68, 0.68, 0.012), '#f0e8e0', bevel=0.006, gloss=0.5, shadow=0.3, outline=0.5)
    cv.add('#fff8e8', blur(lines([((0.62, 0.63), (0.63, 0.59)), ((0.65, 0.63), (0.66, 0.58))], 0.006), 0.006) * 0.4)
    return fin(cv, 'steel')


@reg
def hz_archive_of_the_hulls():
    if WIDE:
        return _archive_splash()
    cv = Canvas(9115)
    cv.fill(rgrad(0.54, 0.5, 0.75, '#4a5262', '#10141c'))
    cx = 0.55
    cv.add('#ffd890', blur(ell(cx, 0.55, 0.22, 0.35), 0.06) * 0.35)
    cv.shape(ell(cx, 0.88, 0.25, 0.06), agrad('#ffe08a', '#8a5a14', 30), bevel=0.016, gloss=0.6, shadow=0.45, outline=0.6)
    cv.shape(rect(cx - 0.25, 0.83, cx + 0.25, 0.88), agrad('#f0c860', '#7a4a10', 20), bevel=0.01, gloss=0.6, shadow=0, outline=0.5)
    ys = np.linspace(0.80, 0.34, 9)
    for y in ys:
        d = ell(cx, y, 0.20, 0.045)
        cv.shape(d, vgrad('#e8fbff', '#7ab0c8', y - 0.045, y + 0.045), bevel=0.008, gloss=0.9, shadow=0.2, outline=0.55)
        cv.add('#ffffff', ell(cx - 0.06, y - 0.012, 0.07, 0.01, soft=2.0) * 0.5)
        cv.mul(union(ring(cx, y, 0.15, 0.032, mw(0.004, 0.002)), ring(cx, y, 0.10, 0.021, mw(0.004, 0.002))) * d, 0.35)
        cv.shape(ring(cx, y + 0.004, 0.20, 0.045, mw(0.008, 0.004)), '#e8b850', bevel=0.003, gloss=0.6, shadow=0, outline=0.3)
    tube = rect(cx - 0.235, 0.28, cx + 0.235, 0.85)
    cv.add('#c8e8ff', tube * 0.07)
    cv.add('#ffffff', union(rect(cx - 0.23, 0.30, cx - 0.215, 0.84), rect(cx + 0.19, 0.30, cx + 0.20, 0.84)) * 0.35)
    cv.shape(ell(cx, 0.28, 0.24, 0.05), agrad('#ffe08a', '#8a5a14', 30), bevel=0.014, gloss=0.7, shadow=0.3, outline=0.6)
    wheel(cv, cx, 0.16, 0.09, k=0.42, tilt=0, tube=0.018, col='#f4cc60', spokes=6, hub=0.018, nwin=6, win='#fff4c0')
    cv.glow(ell(cx, 0.16, 0.10, 0.05), '#ffd060', 0.03, 0.3)
    return fin(cv, 'silver', 'silver')


def _archive_splash():
    cv = Canvas(9165)
    vx, vy = 0.5, 0.44
    cv.fill(vgrad('#1a1e26', '#0c0e14'))
    Xw, Yc, Yf = 0.95, -0.55, 0.62
    P = lambda Xx, Yy, z: (vx + Xx / z, vy + Yy / z)
    ze = 5.0
    for sg in (-1, 1):
        wall = poly([P(sg * Xw, Yc, 0.9), P(sg * Xw, Yc, ze), P(sg * Xw, Yf, ze), P(sg * Xw, Yf, 0.9)])
        cv.over(vgrad('#2a2c30', '#16171a', 0.0, 1.0), wall)
    ceil = poly([P(-Xw, Yc, 0.9), P(Xw, Yc, 0.9), P(Xw, Yc, ze), P(-Xw, Yc, ze)])
    cv.over(vgrad('#0c0e14', '#2a2e38', 0.0, vy), ceil)
    floor = poly([P(-Xw, Yf, 0.9), P(Xw, Yf, 0.9), P(Xw, Yf, ze), P(-Xw, Yf, ze)])
    cv.over(vgrad('#34363c', '#16181c', vy, 1.0), floor)
    plates = []
    zs = [1.0]
    while zs[-1] < ze - 0.2:
        zs.append(zs[-1] * 1.14)
    for sg in (-1, 1):
        for i in range(len(zs) - 1):
            z0, z1 = zs[i] * 1.01, zs[i + 1] * 0.99
            for Yy in np.arange(Yc + 0.05, Yf - 0.08, 0.12):
                plates.append([P(sg * Xw, Yy, z0), P(sg * Xw, Yy, z1), P(sg * Xw, Yy + 0.10, z1), P(sg * Xw, Yy + 0.10, z0)])
    pm = polys(plates)
    fog = np.clip(1.3 - np.abs(XN - vx) * 0.6, 0, 1)
    cv.glow(pm, '#ffc860', 0.012, 0.5)
    cv.over(np.clip(vgrad('#fff4d0', '#e0b050', 0.0, 1.0), 0, 1), pm * 0.85)
    cv.mul(pm * (1 - fog) * 0.0, 0.2)
    refl = blur(np.flipud(pm) if False else pm, 0.004)
    cv.add('#ffd080', shift(refl, 0, 0.0) * floor * 0.0)
    cv.add('#ffcf70', blur(floor * np.clip(1 - np.abs(XN - vx) / 0.8, 0, 1), 0.03) * 0.12)
    ex0, ey0 = P(-Xw * 0.55, Yc * 0.7, ze)
    ex1, ey1 = P(Xw * 0.55, Yf * 0.7, ze)
    endw = poly([P(-Xw, Yc, ze), P(Xw, Yc, ze), P(Xw, Yf, ze), P(-Xw, Yf, ze)])
    cv.over('#24262c', endw)
    em = rect(ex0, ey0, ex1, ey1)
    cv.over(vgrad('#01020a', '#0a1236', ey0, ey1), em)
    starfield(cv, 500, mask=em, big=6)
    for (x, y, s, kd) in ((ex0 + 0.05, ey0 + 0.04, 0.012, 'wheel'), (ex1 - 0.06, ey0 + 0.07, 0.010, 'sphere'),
                          (vx + 0.01, ey1 - 0.04, 0.008, 'cyl')):
        mini_hab(cv, x, y, s, kd)
        glint(cv, x - s, y - s, 0.02, '#fff4d0')
    window_frame(cv, em, '#5a4a30', 0.006)
    lad = []
    for (sg, z) in ((-1, 1.45), (1, 1.9), (-1, 2.8)):
        for dx in (-0.06, 0.06):
            lad.append((P(sg * Xw, Yc + 0.1, z + dx), P(sg * Xw, Yf, z + dx)))
        for Yy in np.arange(Yc + 0.15, Yf, 0.09):
            lad.append((P(sg * Xw, Yy, z - 0.06), P(sg * Xw, Yy, z + 0.06)))
    thin(cv, lines(lad, 0.005), '#8a6a3a', sh=0.2)
    for (sg, z, Yy) in ((-1, 1.45, 0.05), (1, 1.9, -0.10), (-1, 2.8, 0.20)):
        x, y = P(sg * (Xw - 0.04), Yy, z)
        s = 0.34 / z
        sk, hc, wear = KP.who(x, 3)
        KP.stand(cv, x - 0.10 * sg * s, y, s, KP.vary('#d6cfc0', int(10 * z), 0.05), robe=True, skin=sk, hairc=hc, kind=wear, trim='#b08a3a', ground=False,
                 **({'la': (-0.33, 0.95), 'ra': (0.02, 0.60), 'before': 'r'} if sg < 0 else {'ra': (0.33, 0.95), 'la': (-0.02, 0.60), 'before': 'l'}))
    for (Xx, z, front) in ((0.05, 3.4, False), (0.34, 2.4, False), (-0.24, 1.6, True)):
        x, y = P(Xx, Yf, z)
        s = 0.60 / z
        sk, hc, wear = KP.who(x, 5)
        KP.stand(cv, x, y, s, KP.vary('#ddd6c8', int(10 * z), 0.05), robe=True, skin=sk, hairc=hc, kind=wear, front=front, trim='#b08a3a',
                 **({'la': ((-0.19, 0.58), (-0.095, 0.545)), 'ra': ((0.19, 0.58), (0.095, 0.545))} if front else {}))
        if front:                                                                  # a plate of the archive in both hands
            pl = rrect(x - 0.105 * s, y - 0.665 * s, x + 0.105 * s, y - 0.505 * s, 0.008 * s)
            cv.glow(pl, '#ffc860', 0.012, 0.5)
            cv.shape(pl, vgrad('#fff4d0', '#e0b050', y - 0.67 * s, y - 0.50 * s), bevel=0.006 * s / 0.3, gloss=0.5, shadow=0.35, outline=0.5, ow=0.004)
            cv.mul(lines([((x - 0.08 * s, y - (0.63 - 0.028 * k) * s), (x + (0.08 - 0.03 * (k % 2)) * s, y - (0.63 - 0.028 * k) * s)) for k in range(4)], 0.0022) * pl, 0.4)
            for g in (-1, 1):
                cv.shape(ell(x + g * 0.108 * s, y - 0.548 * s, 0.030 * s, 0.024 * s), sk, bevel=0.012 * s, gloss=0.1, shadow=0.15, outline=0.5, ow=0.003)
    return fin(cv, 'silver', 'silver')


@reg
def hz_legislative_drafting_office():
    cv = Canvas(9116)
    hab_land(cv, cam=(0.0, -0.55), vy=0.45, land=('#9ab888', '#c0cca0', '#7aa078'), hz='#f2f0e6', hk=1.6)
    cv.over('#2a2620', band(0.86, 1.1))
    sheet = rot(rect(0.10, 0.20, 0.90, 0.82), 4, 0.5, 0.5)
    cut = 0.5
    zig = poly([(cut + 0.03 * ((i % 2) * 2 - 1), y) for i, y in enumerate(np.linspace(0.12, 0.90, 16))] + [(1.3, 0.90), (1.3, 0.12)])
    left = sub(sheet, zig)
    right = sheet * zig
    cv.shape(sheet, '#000000', bevel=0, shadow=0.5, outline=0.7)
    cv.shape(left, vgrad('#fbf6e8', '#e2d8c0', 0.2, 0.8), bevel=0.012, gloss=0.2, shadow=0, outline=0.0)
    cv.shape(right, vgrad('#14181a', '#060808', 0.2, 0.8), bevel=0.008, gloss=0.2, shadow=0, outline=0.0)
    rg = cv.rng
    tx = []
    for k in range(10):
        y = 0.27 + k * 0.053
        x1 = 0.48 - (0.10 if k % 4 == 3 else 0.0) - rg.random() * 0.04
        tx.append(((0.16, y), (x1, y)))
    cv.mul(rot(lines(tx, mw(0.012, 0.006)), 4, 0.5, 0.5) * left, 0.75)
    code = []
    for k in range(10):
        y = 0.27 + k * 0.053
        ind = [0, 0.04, 0.08, 0.08, 0.04, 0.08, 0.12, 0.04, 0, 0.04][k]
        x0 = 0.56 + ind
        x1 = x0 + 0.08 + rg.random() * 0.18
        code.append(((x0, y), (min(x1, 0.85), y)))
    cm = rot(lines(code, mw(0.012, 0.006)), 4, 0.5, 0.5) * right
    cv.glow(cm, '#30ff70', 0.012, 0.8)
    cv.add('#7aff9a', cm)
    pix = []
    for i in range(40):
        y = 0.22 + rg.random() * 0.58
        x = 0.46 + rg.random() * 0.10
        pix.append((x, y, x + 0.018, y + 0.018))
    pm = rot(rects_(pix), 4, 0.5, 0.5) * sheet
    cv.over('#30d060', pm * 0.6)
    f = T(0.47, 0.82, 64)
    q = union(lpoly(f, [(0.0, 0.0), (0.12, -0.012), (0.70, -0.06), (0.78, -0.02), (0.74, 0.03), (0.30, 0.03), (0.12, 0.012)]))
    cv.shape(q, agrad('#ffffff', '#b8b0a0', 30), bevel=0.012, gloss=0.6, shadow=0.45, outline=0.6)
    cv.mul(lines([(f(0.1, 0.0), f(0.76, -0.02))], mw(0.006, 0.003)), 0.5)
    cv.shape(lpoly(f, [(-0.06, 0.0), (0.02, -0.012), (0.02, 0.012)]), '#2a2a2a', bevel=0.004, shadow=0, outline=0.5)
    return fin(cv, 'steel')


@reg
def hz_colour_organ_hall():
    cv = Canvas(9117)
    cv.fill(vgrad('#0c0614', '#020104'))
    n = 9
    xs = np.linspace(0.20, 0.80, n)
    hs = [0.22, 0.28, 0.33, 0.38, 0.42, 0.38, 0.33, 0.28, 0.22]
    cols = ['#9a40ff', '#ffc030', '#20e080']
    for i, (x, h) in enumerate(zip(xs, hs)):
        top = 0.92 - h - 0.06
        c = cols[i % 3]
        rib = bez((x, top), (x + (x - 0.5) * 0.4, top - 0.18), (x + (x - 0.5) * 1.0, 0.18), (x + (x - 0.5) * 1.6 + 0.04 * math.sin(i), -0.05), 24)
        rm = poly(ribbon(rib, lambda t: 0.018 + 0.05 * t))
        cv.glow(rm, c, 0.04, 0.6)
        cv.add(c, blur(rm, 0.006) * 0.7)
        cv.add('#ffffff', blur(poly(ribbon(rib, lambda t: 0.004 + 0.01 * t)), 0.004) * 0.35)
    for i, (x, h) in enumerate(zip(xs, hs)):
        w = 0.026
        y0 = 0.92 - h
        pm = union(rrect(x - w, y0, x + w, 0.92, 0.01), poly([(x - w, y0 + 0.002), (x, y0 - 0.05), (x + w, y0 + 0.002)]))
        cv.shape(pm, cyl_col('#e8b440', x, 0.5, 90, 2 * w, -1, 0.25, 0.7), bevel=0.008, gloss=0.6, shadow=0.4, outline=0.6, grad=0)
        mouth = poly([(x - w * 0.7, y0 + 0.07), (x + w * 0.7, y0 + 0.07), (x, y0 + 0.035)])
        cv.over('#1a0a04', mouth)
        cv.glow(ell(x, y0 + 0.02, 0.01), cols[i % 3], 0.03, 0.8)
    cv.shape(rect(0.14, 0.90, 0.86, 0.96), vgrad('#5a3a20', '#2a180c', 0.9, 0.96), bevel=0.008, gloss=0.4, shadow=0.3, outline=0.6)
    fl = [(0.16, 0.30, 0.13, 40, '#c8a0ff'), (0.82, 0.24, 0.12, -50, '#ffe0a0'), (0.66, 0.55, 0.10, 120, '#a0ffd0'),
          (0.30, 0.56, 0.10, -110, '#ffe0a0')]
    if WIDE:
        fl += [(-0.1, 0.4, 0.14, 30, '#c8a0ff'), (1.1, 0.5, 0.13, -40, '#a0ffd0')]
    for (x, y, s, a, c) in fl:
        m = rot(X.figure(x, y + s / 2, s * 1.2, arm='out', robe=False), a, x, y)
        cv.glow(m, c, 0.02, 0.5)
        cv.shape(m, mix('#2a1a40', c, 0.35), bevel=0.008, gloss=0.4, shadow=0, outline=0.5)
        cv.add(c, np.clip(m - shift(m, 0.008, 0.008), 0, 1) * 0.9)
    return fin(cv, 'steel')


@reg
def hz_immersion_playhouse():
    cv = Canvas(9118)
    hab_land(cv, cam=(0.0, -0.40), vy=0.42, land=('#1e5a32', '#2a6a3a', '#174a2a'), win='#2a1450', hz='#3a2a5a', hk=1.4,
             hmax=0.7, nstrip=4, wfrac=0.18, stars=True, sunl=False, check=8.0)
    g_ = cyl_cast((0.0, -0.40), 0.5, 0.5, 0.42, 10.0)
    t2 = ptex(cv.rng, g_, 120, 80, 8, 0.5)
    trees = np.clip((t2 - 0.55) * 5, 0, 1)
    cv.mul(trees * np.clip(1.2 - g_['dist'] / 4, 0, 1), 0.45)
    cv.add('#a0e060', np.clip((t2 - 0.75) * 5, 0, 1) * 0.25)
    dx0, dx1, dy0, dy1 = 0.32, 0.68, 0.22, 0.88
    door = union(rect(dx0, dy0 + 0.1, dx1, dy1), ell(0.5, dy0 + 0.1, 0.18, 0.12) * band(-1, dy0 + 0.1))
    cv.glow(door, '#ffc040', 0.06, 0.9)
    cv.over(rgrad(0.5, 0.55, 0.38, '#fff8d0', '#e8b040', 1.2), door)
    for (x, y, s) in ((0.42, 0.70, 0.13), (0.58, 0.66, 0.11), (0.50, 0.58, 0.09)):
        K.tree(cv, x, y, s, leaf='#c89a30', trunk='#8a5a20')
    cv.mul(door, 0.0)
    fr = sub(union(rect(dx0 - 0.03, dy0 + 0.1, dx1 + 0.03, dy1 + 0.02), ell(0.5, dy0 + 0.1, 0.21, 0.15) * band(-1, dy0 + 0.1)), door)
    cv.shape(fr, agrad('#ffe48a', '#9a6a14', 50), bevel=0.012, gloss=0.7, shadow=0.4, outline=0.6)
    cv.add('#ffe8a0', blur(poly([(dx0, dy1), (dx1, dy1), (0.92, 1.1), (0.08, 1.1)]), 0.02) * 0.45)
    m = union(ell(0.53, 0.47, 0.045, 0.05), poly([(0.47, 0.53), (0.59, 0.53), (0.61, 0.70), (0.45, 0.70)]),
              line([(0.49, 0.68), (0.46, 0.86)], 0.04), line([(0.56, 0.68), (0.62, 0.76), (0.66, 0.74)], 0.04),
              line([(0.47, 0.56), (0.40, 0.66)], 0.032), line([(0.59, 0.56), (0.66, 0.50)], 0.032))
    cv.shape(m, '#140a1e', bevel=0.006, gloss=0.2, shadow=0, outline=0.4)
    cv.add('#ffe8a0', np.clip(m - shift(m, -0.006, 0.0), 0, 1) * 0.7)
    return fin(cv, 'steel')


@reg
def hz_library_of_ideal_commonwealths():
    cv = Canvas(9119)
    cv.fill(vgrad('#0e2034', '#06101c'))
    star_strip(cv, 0.03, 0.10, 0.04, frame='#1a2a3a')
    cv.add('#ffd070', blur(ell(0.5, 0.45, 0.30, 0.22), 0.06) * 0.35)
    open_book(cv, 0.5, 0.82, 0.80, cover='#6a3a18', pages='#f0e0b8', strokes=0.25)
    cv.add('#ffe8a0', blur(poly([(0.40, 0.76), (0.60, 0.76), (0.72, 0.46), (0.28, 0.46)]), 0.03) * 0.45)
    for (x0, x1, a) in ((0.47, 0.40, 1), (0.53, 0.60, 1), (0.50, 0.50, 1)):
        pm = poly([(0.5, 0.75), (x0, 0.74), (x1, 0.58), (x1 + (0.05 if x1 >= 0.5 else -0.05), 0.60)])
        cv.shape(pm, '#f8ecd0', bevel=0.004, gloss=0.3, shadow=0.25, outline=0.55)
    cx, cy = 0.5, 0.44
    cv.glow(ell(cx, cy, 0.30, 0.12), '#40a0d0', 0.04, 0.5)
    cv.shape(ell(cx, cy, 0.31, 0.12), vgrad('#5ac0e8', '#1a5a9a', cy - 0.1, cy + 0.12), bevel=0.02, gloss=0.6, shadow=0.4, outline=0.6)
    cv.add('#ffffff', ring(cx, cy, 0.26, 0.10, mw(0.006, 0.003)) * 0.4)
    cv.shape(ell(cx, cy - 0.01, 0.20, 0.075), '#7ab05a', bevel=0.012, gloss=0.3, shadow=0.2, outline=0.5)
    for (rx, ry, h, c) in ((0.17, 0.062, 0.035, '#f0d890'), (0.12, 0.044, 0.05, '#f4e0a0'), (0.07, 0.026, 0.07, '#f8e8b8')):
        wall = union(ell(cx, cy - h, rx, ry), rect(cx - rx, cy - h, cx + rx, cy - 0.01), ell(cx, cy - 0.01, rx, ry))
        cv.shape(wall, c, bevel=0.008, gloss=0.4, shadow=0.3, outline=0.55)
        cv.add('#ffffff', ell(cx, cy - h, rx, ry) * 0.15)
    cv.shape(rect(cx - 0.015, cy - 0.17, cx + 0.015, cy - 0.06), '#f8e8b8', bevel=0.006, gloss=0.5, shadow=0.2, outline=0.5)
    K.dome(cv, cx, cy - 0.16, 0.04, 0.04, col='#f2c440', finial='#fff0a0')
    cv.mul(lines([((cx + 0.17 * math.cos(a), cy - 0.035 + 0.062 * math.sin(a)), (cx + 0.07 * math.cos(a), cy - 0.07 + 0.026 * math.sin(a)))
                  for a in np.linspace(0.3, 2.84, 5)], mw(0.005, 0.0025)), 0.4)
    return fin(cv, 'steel')


def glyph_mask(cx, cy, s, style, w):
    """Abstract script-like marks that are no letters: 'block' = small boxes with a dot, 'loop' = wavy strokes."""
    ls, rs = [], []
    if style == 'block':
        for k in range(3):
            x = cx - s * 0.75 + k * s * 0.75
            h = s * 0.26
            ls.append(((x - h, cy - h), (x + h, cy - h), (x + h, cy + h), (x - h, cy + h), (x - h, cy - h)))
            rs.append((x, cy, s * 0.09))
    else:
        for k in range(2):
            y = cy - s * 0.2 + k * s * 0.4
            ls.append(tuple((cx - s + i * s * 0.1, y + s * 0.13 * math.sin(i * 1.4 + k * 1.7)) for i in range(21)))
    m = lines(ls, w)
    if rs:
        m = union(m, dots(rs))
    return m


@reg
def hz_translation_commons():
    cv = Canvas(9120)
    cv.fill(vgrad('#0a1c2a', '#06101a'))
    fl = (YN > smile_floor(XN, 0.80, 1.4)).astype(np.float32)
    cv.shape(blur(fl, 0.002), vgrad('#2a6a70', '#0a2228', 0.55, 1.0), bevel=0, shadow=0, outline=0.5, grad=0)
    crowd_pts = []
    rg = cv.rng
    for x in np.linspace(XMIN + 0.02, XMAX - 0.02, int(26 * (XMAX - XMIN))):
        yb = smile_floor(x, 0.80, 1.4) + 0.06
        crowd_pts.append((x, yb, 0.07 + 0.02 * rg.random()))
    b, h = crowd(crowd_pts)
    cv.over('#06141a', union(b, h) * 0.85)
    starfield(cv, 120, mask=(1 - fl) * band(-1, 0.4), bright=0.6)
    bub = [(0.30, 0.36, 0.20, 0.15, '#2ab0a8', -1, 'block'), (0.70, 0.58, 0.20, 0.15, '#f0a030', 1, 'loop')]
    for (x, y, rx, ry, c, sg, st) in bub:
        m = union(ell(x, y, rx, ry), poly([(x + sg * rx * 0.2, y + ry * 0.6), (x + sg * rx * 0.75, y + ry * 1.45), (x + sg * rx * 0.6, y + ry * 0.4)]))
        cv.shape(m, c, bevel=0.02, gloss=0.6, shadow=0.45, outline=0.6)
        gm = glyph_mask(x, y, 0.11, st, mw(0.016, 0.008))
        cv.shape(gm * ell(x, y, rx, ry), '#ffffff', bevel=0.004, gloss=0.3, shadow=0.1, outline=0.3, ow=0.004)
    br = bez((0.42, 0.46), (0.50, 0.30), (0.56, 0.36), (0.58, 0.48), 30)
    bm = poly(ribbon(br, 0.022))
    cv.glow(bm, '#ffe080', 0.04, 0.8)
    cv.add('#fff0b0', bm * 0.55)
    syms = []
    for i in range(2, 29, 4):
        x, y = br[i]
        syms.append((x, y, mw(0.010, 0.006)))
    sm = dots(syms)
    cv.add('#ffffff', sm)
    return fin(cv, 'steel')


@reg
def hz_habitat_census_bureau():
    cv = Canvas(9121)
    space_bg(cv, '#01030e', '#0a1a48', 110)
    wheel(cv, 0.5, 0.80, 0.36, k=0.30, tilt=0, tube=0.045, col='#e4e8ee', spokes=6, hub=0.05, win='#ffe0a0', nwin=11)
    rg = cv.rng
    bars = [(0.24, 0.46), (0.37, 0.36), (0.50, 0.28), (0.63, 0.20), (0.76, 0.12)]
    pts = []
    for (x, top) in bars:
        bm = rect(x - 0.05, top, x + 0.05, 0.62)
        pts += sample_mask(rg, bm, int((0.62 - top) * (900 if ICON else 2400)))
        cv.add('#4a8aff', blur(bm, 0.02) * 0.25)
    pts += [(0.15 + 0.7 * rg.random(), 0.08 + 0.58 * rg.random()) for _ in range(80)]
    m = dots([(x, y, mw(0.0055, 0.0025) * (0.5 + rg.random())) for (x, y) in pts], 0.8)
    cv.glow(m, '#6ab0ff', 0.012, 0.8)
    cv.add('#f0f8ff', m)
    gl = rg.integers(0, len(pts), 8)
    for i in gl:
        glint(cv, pts[i][0], pts[i][1], 0.022, '#ffffff', 0.8)
    return fin(cv, 'steel')


@reg
def hz_participatory_budget_council():
    cv = Canvas(9122)
    cv.fill(vgrad('#f0e2c4', '#c8a878'))
    win = rect(XMIN - 0.1, 0.05, XMAX + 0.1, 0.30)
    inset(cv, win, hab_land, seed=91221, cam=(0.0, -0.72), vy=0.30, land=('#7ab868', '#a8cc80', '#c8b070'), hz='#fff4e0')
    cv.over('#8a6a40', union(band(0.045, 0.06), band(0.295, 0.31)))
    cv.over('#8a6a40', rects_([(x, 0.05, x + 0.012, 0.30) for x in np.arange(XMIN, XMAX, 0.18)]) * 0.9)
    cv.shape(ell(0.5, 0.82, 0.40, 0.12), vgrad('#5a7ab0', '#1a3a6a', 0.7, 0.94), bevel=0.02, gloss=0.5, shadow=0.45, outline=0.6)
    cx, cy = 0.5, 0.50
    cv.add('#60c0ff', blur(poly([(0.44, 0.80), (0.56, 0.80), (0.66, 0.50), (0.34, 0.50)]), 0.02) * 0.35)
    for (a0, a1, c) in ((-90, 40, '#ffa030'), (40, 150, '#40a0ff'), (150, 270, '#f4ecd8')):
        pm = pie(cx, cy, 0.15, a0, a1) * ell(cx, cy, 0.15)
        pm = sub(np.clip(pm, 0, 1), ell(cx, cy, 0.06))
        cv.glow(pm, c, 0.02, 0.6)
        cv.over(c, pm * 0.9)
    cv.add('#ffffff', ring(cx, cy, 0.15, 0.15, mw(0.008, 0.004)) * 0.8)
    arms = [(0.02, 1.05, 0.13, 0.44, -20, '#ff8a20'), (0.18, 1.08, 0.24, 0.30, -8, '#3a8aff'), (0.98, 1.05, 0.87, 0.42, 18, '#f4ecd8'),
            (0.82, 1.08, 0.76, 0.28, 8, '#ff8a20'), (0.30, 1.08, 0.31, 0.70, -4, '#e83a3a'), (0.70, 1.08, 0.69, 0.68, 5, '#3a8aff')]
    skins = ['#e0b090', '#a86a40', '#f0c8a0', '#7a4a2a', '#d09a70', '#c88a60']
    for i, (x0, y0, x1, y1, a, c) in enumerate(arms):
        am = line([(x0, y0), (x1, y1 + 0.06)], 0.05)
        cv.shape(am, skins[i], bevel=0.015, gloss=0.3, shadow=0.35, outline=0.6)
        cd = rot(rrect(x1 - 0.045, y1 - 0.075, x1 + 0.045, y1 + 0.02, 0.008), a, x1, y1)
        cv.shape(cd, c, bevel=0.008, gloss=0.4, shadow=0.35, outline=0.6)
        cv.shape(ell(x1, y1 + 0.05, 0.03, 0.032), skins[i], bevel=0.01, gloss=0.3, shadow=0, outline=0.5)
    return fin(cv, 'steel')


@reg
def hz_great_lexicon():
    if WIDE:
        return _lexicon_splash()
    cv = Canvas(9123)
    cv.fill(rgrad(0.5, 0.62, 0.8, '#2a2418', '#06050a'))
    for r in (0.40, 0.52, 0.64):
        cv.add('#5a4a2a', arc(0.5, 0.95, r * 1.2, r, 195, 345, mw(0.020, 0.01)) * 0.35)
    cv.glow(ell(0.5, 0.72, 0.32, 0.14), '#ffc040', 0.06, 0.6)
    open_book(cv, 0.5, 0.76, 0.84, cover='#14120e', pages='#f8f0dc', strokes=0.35)
    rg = np.random.default_rng(9123)
    leaves = [(0.62, 0.52, 25, 0.075), (0.72, 0.40, -15, 0.068), (0.55, 0.38, 10, 0.06), (0.82, 0.28, 30, 0.058),
              (0.66, 0.22, -20, 0.052), (0.42, 0.50, -25, 0.066), (0.36, 0.38, 15, 0.058), (0.48, 0.25, -8, 0.05),
              (0.86, 0.50, -30, 0.05), (0.76, 0.12, 12, 0.042), (0.30, 0.56, 20, 0.05)]
    for i, (x, y, a, s) in enumerate(leaves):
        pm = rot(union(rrect(x - s * 0.6, y - s * 0.75, x + s * 0.6, y + s * 0.75, s * 0.15)), a, x, y)
        cv.shape(pm, '#f6eedb', bevel=0.006, gloss=0.3, shadow=0.35, outline=0.6)
        st = ['block', 'loop'][i % 2]
        gm = glyph_mask(x, y, s * 0.55, st, mw(0.010, 0.005))
        cv.mul(rot(gm, a, x, y) * pm, 0.8)
    cv.add('#ffd060', dots([(0.5 + 0.35 * rg.random(), 0.1 + 0.5 * rg.random(), 0.006) for _ in range(20)]) * 0.8)
    return fin(cv, 'silver', 'silver')


def _lexicon_splash():
    cv = Canvas(9173)
    cx, cy, R = 0.5, 0.5, 0.95
    cv.fill(rgrad(cx, cy, 1.1, '#1a2a5a', '#04081a', 1.2))
    shelves = Z()
    books = []
    rg = cv.rng
    for k in (0.15, 0.35, 0.55, 0.75, 0.92):
        rx, ry = R * 1.2, R * k
        shelves = union(shelves, ring(cx, cy, rx, ry, 0.012))
        n = int(90 * (0.4 + k))
        for i in range(n):
            a = 2 * math.pi * i / n
            x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
            if XMIN - 0.05 < x < XMAX + 0.05 and -0.05 < y < 1.05:
                books.append((x, y - 0.012, x + 0.008, y))
    for k in (0.3, 0.65, 1.0):
        shelves = union(shelves, ring(cx, cy, R * 1.2 * k, R, 0.010))
    cv.add('#8a7a50', shelves * 0.5)
    bm = rects_(books)
    cv.glow(bm, '#ffd070', 0.01, 0.6)
    cv.add('#fff0c0', bm * 0.8)
    cv.glow(ell(cx, cy, 0.08), '#ffd070', 0.12, 0.9)
    cv.over(rgrad(cx, cy, 0.07, '#fffbe8', '#f0c040', 1.5), ell(cx, cy, 0.07))
    pages = [(0.18, 0.30, 20), (0.32, 0.70, -30), (0.70, 0.26, 15), (0.82, 0.66, -10), (0.58, 0.78, 35), (0.42, 0.20, -15),
             (-0.08, 0.50, 10), (1.08, 0.40, -25), (0.05, 0.80, 30), (0.98, 0.14, 12)]
    th = []
    for (x, y, a) in pages:
        th.append(((x, y), (cx, cy)))
    tm = lines(th, 0.003)
    cv.glow(tm, '#ffd070', 0.006, 0.6)
    cv.add('#fff4c0', tm * 0.6)
    for (x, y, a) in pages:
        pm = rot(rrect(x - 0.025, y - 0.035, x + 0.025, y + 0.035, 0.004), a, x, y)
        cv.shape(pm, '#f6eedb', bevel=0.004, gloss=0.3, shadow=0.2, outline=0.5)
        cv.mul(rot(glyph_mask(x, y, 0.018, 'block' if a > 0 else 'loop', 0.003), a, x, y) * pm, 0.7)
    for (x, y, s, a) in ((0.26, 0.44, 0.16, 30), (0.74, 0.50, 0.15, -40), (0.50, 0.22, 0.12, 170), (0.12, 0.62, 0.14, 70),
                         (0.90, 0.30, 0.13, -80), (0.56, 0.84, 0.13, 10)):
        s *= 1.22
        k = int(x * 100)
        sk, hc, wear = KP.who(x, 9)
        KP.stand(cv, x, y + s / 2, s, ('#e8e0cc', '#c8a070', '#9ab0c4', '#d2b98e', '#b88c84', '#b4c4ae')[k % 6], robe=True, front=k % 2 == 0, skin=sk, hairc=hc, kind=wear,
                 ang=a, ra=(0.40, 0.80), la=((-0.20, 0.62), (-0.26, 0.47)), trim='#e8c870' if k % 2 == 0 else None)
    return fin(cv, 'silver', 'silver')


@reg
def hz_epidemic_memorial():
    cv = Canvas(9124)
    cv.fill(vgrad('#040a1e', '#0e1a3a'))
    far = []
    rg = cv.rng
    for _ in range(40):
        x = XMIN + (XMAX - XMIN) * rg.random()
        y = 0.04 + 0.16 * rg.random() + 0.10 * (abs(x - 0.5))
        far.append((x, y, mw(0.004, 0.002)))
    cv.add('#ffd8a0', dots(far) * 0.6)

    def Wl(s):
        x = -0.12 + 1.15 * (1 - (1 - s) ** 1.5)
        yb = 0.94 - 0.58 * s ** 1.5
        h = 0.62 * (1 - s) ** 1.25 + 0.035
        return x, yb, h
    ss = np.linspace(0, 1, 40)
    fl = poly([(Wl(s)[0], Wl(s)[1]) for s in ss] + [(1.4, 0.40), (1.4, 1.2), (-0.3, 1.2)])
    cv.over(vgrad('#2a3040', '#141822', 0.4, 1.0), fl)
    wall = poly([(Wl(s)[0], Wl(s)[1]) for s in ss] + [(Wl(s)[0], Wl(s)[1] - Wl(s)[2]) for s in ss[::-1]])
    cv.shape(wall, vgrad('#e8e2d8', '#a8a090', 0.2, 1.0), bevel=0.01, gloss=0.2, shadow=0.4, outline=0.6)
    hp, nm = [], []
    for s in np.linspace(0.0, 0.92, 26):
        x, yb, h = Wl(s)
        x2 = Wl(min(1, s + 0.036))[0]
        r = h * 0.045
        for v in np.arange(0.10, 0.92, 0.12):
            jx = (rg.random() - 0.5) * (x2 - x) * 0.5
            hp.append(heart(x + jx, yb - v * h, r))
            nm.append(((x + jx - r, yb - v * h + r * 1.6), (x + jx + r * 1.3, yb - v * h + r * 1.5)))
    hm = polys(hp) * wall
    cv.over('#d0202a', hm * 0.95)
    cv.mul(lines(nm, mw(0.004, 0.002)) * wall, 0.4)
    lx, ly = 0.36, 0.92
    cv.glow(ell(lx, ly - 0.08, 0.05), '#ffb040', 0.10, 0.9)
    cv.shape(rect(lx - 0.008, ly - 0.06, lx + 0.008, ly), '#3a3028', bevel=0.004, shadow=0.3, outline=0.5)
    lm = rrect(lx - 0.03, ly - 0.13, lx + 0.03, ly - 0.055, 0.01)
    cv.shape(lm, '#ffd890', bevel=0.01, gloss=0.6, shadow=0.3, outline=0.6)
    cv.glow(ell(lx, ly - 0.09, 0.02), '#ffe0a0', 0.03, 1.0)
    cv.shape(poly([(lx - 0.035, ly - 0.13), (lx + 0.035, ly - 0.13), (lx, ly - 0.16)]), '#3a3028', bevel=0.004, shadow=0, outline=0.5)
    cv.add('#ffb050', blur(ell(lx + 0.05, ly - 0.05, 0.16, 0.14), 0.05) * wall * 0.35)
    return fin(cv, 'steel')


@reg
def hz_mythographers_hall():
    cv = Canvas(9125)
    K.parchment(cv, '#e8d2a0')
    cv.shape(sub(rrect(0.10, 0.10, 0.90, 0.90, 0.02), rrect(0.14, 0.14, 0.86, 0.86, 0.015)), agrad('#ffe48a', '#a8761c', 45),
             bevel=0.008, gloss=0.7, shadow=0.2, outline=0.5)
    for (x, y) in ((0.12, 0.12), (0.88, 0.12), (0.12, 0.88), (0.88, 0.88)):
        cv.shape(ell(x, y, 0.035), '#c8302a', bevel=0.01, gloss=0.5, shadow=0.2, outline=0.5)
        cv.add('#ffe08a', ell(x, y, 0.014))
    cx, cy, R = 0.5, 0.5, 0.33
    cv.shape(ell(cx, cy, R), rgrad(cx, cy, R, '#2a4ab8', '#0e1a5a', 1.2), bevel=0.012, gloss=0.3, shadow=0.3, outline=0.6)
    cv.shape(ring(cx, cy, R, R, 0.016), '#f2c440', bevel=0.006, gloss=0.8, shadow=0, outline=0.4)
    rg = cv.rng
    cv.add('#ffd860', dots([(cx + R * 0.9 * math.cos(a) * rg.random(), cy + R * 0.9 * math.sin(a) * rg.random(), 0.006)
                            for a in rg.random(30) * 6.283]) * ell(cx, cy, R * 0.95) * 0.7)
    wheel(cv, cx, cy + 0.02, 0.12, k=0.45, tilt=-12, tube=0.022, col='#f2e8d0', spokes=6, hub=0.02, nwin=0)
    pts = []
    for i in range(40):
        t = i / 39
        a = math.radians(160 + t * 330)
        r = 0.22 - 0.03 * t
        pts.append((cx + r * math.cos(a), cy + 0.02 + r * 0.85 * math.sin(a)))
    wing = poly([(0.47, 0.29), (0.36, 0.13), (0.42, 0.20), (0.30, 0.16), (0.36, 0.25), (0.24, 0.24), (0.36, 0.33)])
    wing2 = poly([(0.56, 0.30), (0.70, 0.16), (0.66, 0.24), (0.78, 0.21), (0.70, 0.30), (0.80, 0.32), (0.64, 0.36)])
    cv.shape(union(wing, wing2), '#b82a20', bevel=0.01, gloss=0.4, shadow=0.35, outline=0.65)
    cv.mul(lines([((0.47, 0.29), (0.36, 0.13)), ((0.45, 0.30), (0.30, 0.16)), ((0.56, 0.30), (0.70, 0.16)), ((0.58, 0.31), (0.78, 0.21))],
                 mw(0.006, 0.003)) * union(wing, wing2), 0.5)
    bm = poly(ribbon(pts, lambda t: 0.012 + 0.03 * math.sin(min(1, t * 1.3) * math.pi * 0.95)))
    cv.shape(bm, '#d83a2a', bevel=0.012, gloss=0.5, shadow=0.4, outline=0.65)
    cv.add('#ffd060', poly(ribbon(pts, lambda t: 0.004 + 0.01 * math.sin(min(1, t * 1.3) * math.pi * 0.95))) * 0.7)
    hx, hy = pts[-1]
    hm = union(rot(ell(hx + 0.02, hy, 0.045, 0.028), 20, hx, hy), poly([(hx + 0.03, hy - 0.02), (hx + 0.05, hy - 0.06), (hx + 0.045, hy - 0.015)]))
    cv.shape(hm, '#d83a2a', bevel=0.01, gloss=0.5, shadow=0.3, outline=0.65)
    cv.add('#ffe060', ell(hx + 0.025, hy - 0.008, 0.007))
    tx, ty = pts[0]
    cv.shape(poly([(tx, ty - 0.02), (tx - 0.05, ty + 0.02), (tx, ty + 0.025)]), '#d83a2a', bevel=0.006, shadow=0.2, outline=0.6)
    return fin(cv, 'steel')


@reg
def hz_equal_standing_commission():
    cv = Canvas(9126)
    cv.fill(vgrad('#14304a', '#060e1a'))
    pm_ = ell(0.5, 0.135, 0.10)
    inset(cv, pm_, hab_land, seed=91261, cam=(0.0, -0.7), f=0.3, vy=0.045, land=('#6ab070', '#9ac880', '#4a9a68'), hz='#e8f4ff',
          hk=3.0, hmax=0.55)
    window_frame(cv, pm_, '#2a3a4a', 0.02)
    fl = (YN > smile_floor(XN, 0.86, 1.6)).astype(np.float32)
    cv.shape(blur(fl, 0.002), vgrad('#3a5068', '#141e2a', 0.6, 1.0), bevel=0, shadow=0, outline=0.5, grad=0)
    sm, pm = scales_mask(0.5, 0.27, 0.31, 0.60)
    cv.shape(sm, agrad('#f0b860', '#7a4a18', 50), bevel=0.01, gloss=0.7, shadow=0.4, outline=0.6)
    for sg, kind in ((-1, 'plain'), (1, 'aug')):
        x = 0.5 + sg * 0.31 * 0.94
        base = 0.29 + 0.60 * 0.45 + 0.012
        m = X.figure(x, base, 0.25, robe=False)
        if kind == 'plain':
            cv.shape(m, '#f4f0e8', bevel=0.012, gloss=0.4, shadow=0.3, outline=0.6)
        else:
            cv.glow(m, '#30d0ff', 0.04, 0.9)
            cv.shape(m, '#d8f8ff', bevel=0.012, gloss=0.7, shadow=0.2, outline=0.5)
            cv.add('#20b0e0', lines([((x, base - 0.21), (x, base - 0.06)), ((x - 0.03, base - 0.15), (x + 0.03, base - 0.15)),
                                     ((x - 0.02, base - 0.10), (x + 0.025, base - 0.10))], mw(0.006, 0.003)) * m * 0.9)
    cv.shape(pm, agrad('#f0b860', '#7a4a18', 50), bevel=0.012, gloss=0.7, shadow=0.3, outline=0.6)
    return fin(cv, 'steel')


@reg
def hz_chamber_of_lots():
    cv = Canvas(9127)
    cv.fill(vgrad('#1a3060', '#0a1430'))
    star_strip(cv, 0.03, 0.11, 0.05, frame='#14203a')
    sl = poly([(0.16, 0.20), (0.66, 0.17), (0.68, 0.92), (0.14, 0.94)])
    cv.shape(sl, vgrad('#fbf8f2', '#c8c2b8', 0.2, 0.94), bevel=0.02, gloss=0.4, shadow=0.5, outline=0.6)
    rg = cv.rng
    slots, toks = [], {'#2a5ad0': [], '#d03a2a': [], '#f0c040': []}
    for r in range(9):
        for c in range(5):
            x = 0.21 + c * 0.088 + r * 0.0
            y = 0.27 + r * 0.073
            slots.append((x, y, x + 0.05, y + 0.022))
            if rg.random() < 0.55:
                k = list(toks.keys())[int(rg.integers(0, 3))]
                toks[k].append((x + 0.004, y + 0.002, x + 0.046, y + 0.020))
    cv.shape(rects_(slots), '#5a5650', bevel=0.004, depth=-1.0, gloss=0.1, shadow=0, outline=0.4)
    for c, rs in toks.items():
        cv.shape(rects_(rs), c, bevel=0.004, gloss=0.6, shadow=0, outline=0.4)
    tb = rrect(0.72, 0.22, 0.80, 0.92, 0.03)
    cv.shape(tb, cyl_col('#d89a48', 0.76, 0.5, 90, 0.08, -1, 0.25, 0.6), bevel=0.01, gloss=0.6, shadow=0.45, outline=0.6, grad=0)
    cv.shape(ell(0.76, 0.22, 0.05, 0.018), '#5a3a14', bevel=0.004, depth=-1, shadow=0, outline=0.5)
    tk = rot(rrect(0.725, 0.165, 0.795, 0.20, 0.006), 10, 0.76, 0.18)
    cv.glow(tk, '#80a0ff', 0.02, 0.6)
    cv.shape(tk, '#2a5ad0', bevel=0.006, gloss=0.6, shadow=0.3, outline=0.6)
    arm = line([(1.15, -0.02), (0.88, 0.10)], 0.10)
    palm = rot(ell(0.84, 0.12, 0.07, 0.05), -25, 0.84, 0.12)
    fing = union(line([(0.82, 0.14), (0.77, 0.16)], 0.03), line([(0.84, 0.155), (0.79, 0.175)], 0.028), line([(0.86, 0.09), (0.80, 0.135)], 0.026))
    cv.shape(union(arm, palm, fing), vgrad('#f0b888', '#a86a40', 0.04, 0.22), bevel=0.02, gloss=0.3, shadow=0.45, outline=0.65)
    cv.shape(line([(1.15, -0.02), (0.95, 0.07)], 0.11) * (XN > 0.93), '#3a5aa0', bevel=0.01, gloss=0.3, shadow=0, outline=0.5)
    return fin(cv, 'steel')


@reg
def hz_blue_marble_gallery():
    cv = Canvas(9128)
    cv.fill(vgrad('#121418', '#050608'))
    fl = (YN > smile_floor(XN, 0.86, 1.6)).astype(np.float32)
    cv.shape(blur(fl, 0.002), vgrad('#2a2c30', '#101114', 0.6, 1.0), bevel=0, shadow=0, outline=0.5, grad=0)
    for (x, w) in ((0.42, 0.24), (0.82, 0.10)):
        cv.add('#fff4e0', blur(poly([(x - 0.02, 0.0), (x + 0.02, 0.0), (x + w, 0.80), (x - w, 0.80)]), 0.03) * 0.12)
    fx0, fy0, fx1, fy1 = 0.12, 0.16, 0.70, 0.74
    cv.shape(rect(fx0, fy0, fx1, fy1), '#1a1a1e', bevel=0.012, gloss=0.6, shadow=0.55, outline=0.6)
    cv.shape(rect(fx0 + 0.03, fy0 + 0.03, fx1 - 0.03, fy1 - 0.03), '#f0ece4', bevel=0.004, shadow=0, outline=0.3)
    ph = rect(fx0 + 0.06, fy0 + 0.06, fx1 - 0.06, fy1 - 0.06)
    cv.over('#020204', ph)
    tmp = Canvas(91281)
    earth(tmp, 0.41, 0.45, 0.205, light=(-0.1, -0.2), green='#a88a4a')
    cv.over(tmp.img, ph * ell(0.41, 0.45, 0.21))
    cv.add('#ffffff', blur(ell(0.38, 0.50, 0.06, 0.05), 0.01) * ell(0.41, 0.45, 0.2) * 0.3)
    gx0, gy0, gx1, gy1 = 0.74, 0.34, 0.90, 0.56
    cv.shape(rect(gx0, gy0, gx1, gy1), '#1a1a1e', bevel=0.008, gloss=0.6, shadow=0.5, outline=0.6)
    cv.shape(rect(gx0 + 0.015, gy0 + 0.015, gx1 - 0.015, gy1 - 0.015), '#f0ece4', bevel=0.003, shadow=0, outline=0.3)
    p2 = rect(gx0 + 0.03, gy0 + 0.03, gx1 - 0.03, gy1 - 0.03)
    cv.over('#06060a', p2)
    cv.add('#a87a5a', blur(rot(rect(gx0, 0.43, gx1 + 0.05, 0.46), -20, 0.82, 0.45), 0.006) * p2 * 0.6)
    cv.add('#c8e0ff', ell(0.81, 0.455, 0.006) * 1.0)
    people(cv, [(0.40, 1.02, 0.36, 'seat')], '#1a1c22', head='#2a2a30', sh=0)
    return fin(cv, 'steel')


@reg
def hz_high_court_of_the_habitats():
    if WIDE:
        return _high_court_splash()
    cv = Canvas(9129)
    space_bg(cv, '#01030c', '#0e1840', 120)
    rcx, rcy, rrx, rry = 0.5, 0.76, 0.42, 0.13
    habs = []
    for i in range(10):
        a = 2 * math.pi * i / 10 + 0.3
        habs.append((rcx + rrx * math.cos(a), rcy + rry * math.sin(a), math.sin(a)))
    cv.add('#7a9ad8', ring(rcx, rcy, rrx, rry, mw(0.008, 0.004)) * 0.5)
    kinds = ['wheel', 'sphere', 'cyl']
    for i, (x, y, z) in enumerate(habs):
        if z < 0:
            mini_hab(cv, x, y, 0.035, kinds[i % 3], col='#d8dee8')
    cx, base, w = 0.5, 0.80, 0.56
    cv.shape(rect(cx - w / 2 - 0.03, base - 0.05, cx + w / 2 + 0.03, base + 0.01), '#d8d2c4', bevel=0.012, gloss=0.4,
             shadow=0.4, outline=0.6)
    cv.shape(rect(cx - w / 2, base - 0.10, cx + w / 2, base - 0.045), '#ece6da', bevel=0.012, gloss=0.4, shadow=0.2, outline=0.6)
    K.columns(cv, cx - w / 2 + 0.02, cx + w / 2 - 0.02, 0.43, base - 0.095, 6, '#f6f2ea')
    cv.over('#0a1020', rect(cx - 0.05, 0.55, cx + 0.05, base - 0.10) * 0.0)
    cv.shape(rect(cx - w / 2 - 0.01, 0.38, cx + w / 2 + 0.01, 0.44), '#f2ece0', bevel=0.012, gloss=0.4, shadow=0.3, outline=0.6)
    cv.shape(poly([(cx - w / 2 - 0.04, 0.385), (cx, 0.21), (cx + w / 2 + 0.04, 0.385)]), '#f6f2ea', bevel=0.025, gloss=0.4,
             shadow=0.35, outline=0.6)
    cv.shape(poly([(cx - w / 2 + 0.06, 0.37), (cx, 0.245), (cx + w / 2 - 0.06, 0.37)]), '#1a2a5a', bevel=0.008, gloss=0.2,
             shadow=0, outline=0.4)
    sm, pm = scales_mask(cx, 0.275, 0.08, 0.075)
    cv.shape(union(sm, pm), '#f2c440', bevel=0.005, gloss=0.8, shadow=0, outline=0.4)
    for i, (x, y, z) in enumerate(habs):
        if z >= 0:
            mini_hab(cv, x, y, 0.040, kinds[i % 3], col='#e4e8f0')
    return fin(cv, 'silver', 'silver')


def _high_court_splash():
    cv = Canvas(9179)
    cv.fill(vgrad('#0a1230', '#1a2244', 0.0, 0.5))
    oc = ell(0.5, 0.0, 0.30, 0.10)
    cv.over('#01020a', oc)
    starfield(cv, 600, mask=oc, big=8)
    for k in (0.4, 0.62, 0.84):
        cv.add('#c8a040', arc(0.5, 0.0, 1.5 * k, 0.55 * k, 0, 180, 0.006) * 0.45)
    wall = band(0.30, 0.66)
    cv.over(vgrad('#f4f0e8', '#c8c0b0', 0.30, 0.66), wall)
    cv.over('#d8ae48', union(band(0.30, 0.315), band(0.645, 0.66)))
    cols = rects_([(x - 0.012, 0.315, x + 0.012, 0.645) for x in np.arange(-0.2, 1.3, 0.10)])
    cv.shape(cols, '#fbf8f2', bevel=0.008, gloss=0.4, shadow=0.3, outline=0.5)
    scr = [(-0.18, 0.36, 0.0), (0.08, 0.36, 0.0), (0.92, 0.36, 0.0), (1.18, 0.36, 0.0)]
    for (x, y, _) in scr:
        sm = rrect(x - 0.08, y, x + 0.08, y + 0.15, 0.008)
        cv.glow(sm, '#7ab8ff', 0.03, 0.6)
        cv.over(vgrad('#a8d4ff', '#2a5ab0', y, y + 0.15), sm)
        b, h = crowd([(x - 0.02, y + 0.15, 0.14, 'seat'), (x + 0.03, y + 0.15, 0.12, 'seat')])
        cv.over('#1a2a5a', union(b, h) * sm * 0.85)
        cv.over('#4a6aa0', shift(union(b, h), 0.008, 0.0) * sm * 0.35)
        cv.shape(sub(rrect(x - 0.085, y - 0.005, x + 0.085, y + 0.155, 0.01), sm), '#d8ae48', bevel=0.004, gloss=0.6, shadow=0, outline=0.4)
    fl = band(0.66, 1.1)
    cv.over(vgrad('#e8e2d6', '#a8a094', 0.66, 1.0), fl)
    for k in (0.3, 0.55, 0.8):
        cv.add('#d8ae48', ring(0.5, 0.92, 0.9 * k, 0.22 * k, 0.008) * fl * 0.7)
    cv.shape(ell(0.5, 0.66, 0.40, 0.10) * band(-1, 0.66), '#2a1e14', bevel=0.012, gloss=0.4, shadow=0.4, outline=0.6)
    judges = [(0.5 + 0.30 * math.cos(a), 0.62 - 0.07 * math.sin(a), 0.16, 'seat') for a in np.linspace(0.25, math.pi - 0.25, 7)]
    people(cv, judges, '#141018', head='#c89a70', sh=0.2)
    cv.shape(poly([(0.12, 0.62), (0.88, 0.62), (0.92, 0.70), (0.08, 0.70)]), vgrad('#5a3a20', '#2a180c', 0.62, 0.70), bevel=0.01,
             gloss=0.5, shadow=0.45, outline=0.6)
    cv.over('#d8ae48', rect(0.12, 0.62, 0.88, 0.632))
    sm, pm = scales_mask(0.5, 0.52, 0.05, 0.04)
    cv.shape(union(sm, pm), '#f2c440', bevel=0.004, gloss=0.8, shadow=0, outline=0.4)
    people(cv, [(0.10, 1.03, 0.28, 'seat'), (0.27, 1.02, 0.28, 'seat'), (0.40, 1.04, 0.28, 'seat'), (0.68, 1.03, 0.28, 'seat'), (0.88, 1.02, 0.28, 'seat')],
           ['#2a3048', '#5a3a34', '#33503f', '#4a3c5c', '#5c4c2c'], head='#d8a878')
    return fin(cv, 'silver', 'silver')


@reg
def hz_seedship_inheritance_library():
    cv = Canvas(9130)
    cv.fill(vgrad('#3a3428', '#14100a'))
    pm = ell(0.24, 0.24, 0.14)
    tmp = Canvas(91301)
    space_bg(tmp, '#01020a', '#0a1236', 160)
    f = T(0.26, 0.24, 30)
    tmp.add('#ffffff', blur(lpoly(f, [(-0.12, -0.002), (0.0, -0.002), (0.0, 0.002), (-0.12, 0.002)]), 0.002) * 0.5)
    tmp.shape(lpoly(f, [(0.0, -0.035), (0.05, 0.0), (0.0, 0.035)]), '#f4f0e8', bevel=0.004, gloss=0.6, shadow=0, outline=0.4)
    cv.over(tmp.img, pm)
    window_frame(cv, pm, '#5a4a30', 0.022)
    cv.add('#ffe0a0', blur(ell(0.5, 0.65, 0.4, 0.2), 0.06) * 0.3)
    cv.shape(band(0.82, 1.1), vgrad('#8a6a40', '#3a2a14', 0.82, 1.0), bevel=0.006, shadow=0, outline=0.5)
    pgs = open_book(cv, 0.36, 0.70, 0.56, cover='#d8a030', pages='#fbf4e2')
    lp, rp = pgs
    cv.shape(ell(0.24, 0.66, 0.035), '#ffc830', bevel=0.008, gloss=0.6, shadow=0, outline=0.4)
    K.tree(cv, 0.29, 0.76, 0.10, leaf='#4aa040', trunk='#8a5a30')
    cv.shape(union(rect(0.42, 0.68, 0.50, 0.75), poly([(0.41, 0.685), (0.46, 0.63), (0.51, 0.685)])), '#d84a3a', bevel=0.006, gloss=0.4,
             shadow=0, outline=0.4)
    cv.shape(union(ell(0.45, 0.80, 0.035, 0.018), poly([(0.48, 0.80), (0.51, 0.78), (0.51, 0.82)])), '#3a8ad8', bevel=0.005, gloss=0.4,
             shadow=0, outline=0.4)
    cx, cy = 0.74, 0.54
    cv.glow(ell(cx, cy, 0.12, 0.26), '#a8d8ff', 0.04, 0.4)
    cap = union(ell(cx, cy - 0.20, 0.10, 0.06), rect(cx - 0.10, cy - 0.20, cx + 0.10, cy + 0.20), ell(cx, cy + 0.20, 0.10, 0.05))
    cv.shape(cap, cyl_col('#cfe6f4', cx, cy, 90, 0.20, -1, 0.45, 0.7), bevel=0.02, gloss=0.8, shadow=0.45, outline=0.6, grad=0)
    nn = noise(cv.rng, 40, 2)
    cv.add('#ffffff', cap * np.clip((nn - 0.55) * 3, 0, 1) * 0.5)
    cv.glow(ell(cx, cy, 0.03, 0.035), '#ffb070', 0.04, 0.9)
    cv.add('#ffe8c8', ell(cx, cy, 0.018, 0.022))
    for y in (cy - 0.13, cy + 0.13):
        cv.shape(rect(cx - 0.105, y - 0.012, cx + 0.105, y + 0.012), agrad('#ffe08a', '#a8761c', 30), bevel=0.005, gloss=0.7, shadow=0,
                 outline=0.4)
    cv.shape(rrect(cx - 0.11, cy + 0.22, cx + 0.11, cy + 0.30, 0.01), '#d8b058', bevel=0.01, gloss=0.6, shadow=0.4, outline=0.6)
    return fin(cv, 'steel')


FEST = ['leaf', 'flake', 'star', 'flower', 'moon', 'flame', 'wave', 'drop', 'leaf', 'flake', 'star', 'flower']


def fest_sym(kind, x, y, r):
    if kind == 'leaf':
        return rot(ell(x, y, r * 0.5, r), 30, x, y)
    if kind == 'flake':
        return lines([((x - r, y), (x + r, y)), ((x - r * 0.5, y - r * 0.87), (x + r * 0.5, y + r * 0.87)),
                      ((x - r * 0.5, y + r * 0.87), (x + r * 0.5, y - r * 0.87))], r * 0.3)
    if kind == 'star':
        return star(x, y, r, 5, 0.45)
    if kind == 'flower':
        return union(*[ell(x + r * 0.55 * math.cos(a), y + r * 0.55 * math.sin(a), r * 0.38) for a in np.linspace(0, 6.28, 5, endpoint=False)])
    if kind == 'moon':
        return sub(ell(x, y, r), ell(x + r * 0.45, y - r * 0.2, r * 0.85))
    if kind == 'flame':
        return union(ell(x, y + r * 0.3, r * 0.55), poly([(x - r * 0.5, y + r * 0.2), (x, y - r), (x + r * 0.5, y + r * 0.2)]))
    if kind == 'wave':
        return lines([[(x - r + i * r * 0.2, y + r * 0.3 * math.sin(i * 1.2)) for i in range(11)]], r * 0.35)
    return union(ell(x, y + r * 0.3, r * 0.55), poly([(x - r * 0.48, y + r * 0.1), (x, y - r), (x + r * 0.48, y + r * 0.1)]))


@reg
def hz_keepers_of_the_calendar():
    if WIDE:
        return _calendar_splash()
    cv = Canvas(9131)
    cv.fill(rgrad(0.53, 0.53, 0.75, '#1a2058', '#04061a'))
    starfield(cv, 90)
    cx, cy, R = 0.53, 0.54, 0.34
    cv.shape(ring(cx, cy, R, R, 0.10), agrad('#ffe08a', '#8a5a14', 45), bevel=0.03, gloss=0.6, shadow=0.5, outline=0.65)
    cv.mul(union(ring(cx, cy, R + 0.035, R + 0.035, mw(0.006, 0.003)), ring(cx, cy, R - 0.035, R - 0.035, mw(0.006, 0.003))), 0.4)
    ticks = lines([((cx + (R - 0.05) * math.cos(a), cy + (R - 0.05) * math.sin(a)), (cx + (R - 0.04) * math.cos(a), cy + (R - 0.04) * math.sin(a)))
                   for a in np.linspace(0, 6.283, 48, endpoint=False)], mw(0.006, 0.003))
    cv.mul(ticks, 0.4)
    sm = Z()
    for i, kd in enumerate(FEST):
        a = -math.pi / 2 + 2 * math.pi * (i + 0.5) / 12
        sm = union(sm, fest_sym(kd, cx + R * math.cos(a), cy + R * math.sin(a), 0.032))
    cv.shape(sm, '#1e2a80', bevel=0.006, gloss=0.6, shadow=0.15, outline=0.5)
    cv.glow(ell(cx, cy, 0.07), '#ffb030', 0.08, 1.0)
    cv.over(rgrad(cx, cy, 0.07, '#fffbe0', '#ffb830', 1.6), ell(cx, cy, 0.07))
    K.rays(cv, cx, cy, '#ffe8a0', n=16, strength=0.35, length=0.20)
    a = -math.pi / 2 + 0.12
    px, py = cx + (R + 0.07) * math.cos(a), cy + (R + 0.07) * math.sin(a)
    pt = poly([(px - 0.03, py - 0.04), (px + 0.03, py - 0.04), (cx + (R - 0.02) * math.cos(a), cy + (R - 0.02) * math.sin(a))])
    cv.shape(pt, '#c8302a', bevel=0.008, gloss=0.6, shadow=0.4, outline=0.6)
    return fin(cv, 'silver', 'silver')


def _calendar_splash():
    cv = Canvas(9181)
    hab_land(cv, cam=(0.0, -0.80), vy=0.62, L=12.0, land=('#2a2a3a', '#34303e', '#242030'), win='#020410', hz='#1a1a34', hk=1.8,
             hmax=0.7, towns=0.0, sunl=False)
    g = cyl_cast((0.0, -0.80), 0.5, 0.5, 0.62, 12.0)
    rg0 = np.random.default_rng(91811)
    lp = []
    for _ in range(260):
        z = 0.9 + 6.0 * rg0.random() ** 1.5
        phi = math.radians(-90 + (rg0.random() - 0.5) * 300)
        if abs(math.degrees(phi) + 90 - 60) < 20 or abs(math.degrees(phi) + 90 + 60) < 20:
            continue
        X_, Y_ = math.cos(phi), math.sin(phi)
        x, y = 0.5 + (X_ - 0.0) * 0.5 / z, 0.62 - (Y_ + 0.80) * 0.5 / z
        lp.append((x, y, max(0.003, 0.012 / z)))
    lm_ = dots(lp)
    cv.glow(lm_, '#ff6a2a', 0.012, 0.9)
    cv.add('#ffd0a0', lm_)
    ring_m = ring(0.5, 0.30, 0.95, 0.22, 0.02)
    cv.glow(ring_m, '#ffc040', 0.03, 0.9)
    cv.add('#fff0b0', ring_m)
    segs = []
    for i in range(12):
        a = 2 * math.pi * i / 12
        segs.append(((0.5 + 0.92 * math.cos(a), 0.30 + 0.20 * math.sin(a)), (0.5 + 0.98 * math.cos(a), 0.30 + 0.235 * math.sin(a))))
    cv.add('#ffe080', lines(segs, 0.006))
    mk = ell(0.5 + 0.95 * math.cos(-1.1), 0.30 + 0.22 * math.sin(-1.1), 0.02)
    cv.glow(mk, '#ffffff', 0.05, 1.0)
    cv.add('#ffffff', mk)
    rg = cv.rng
    cr = []
    for _ in range(140):
        x = XMIN + (XMAX - XMIN) * rg.random()
        y = 0.80 + 0.2 * rg.random() + 0.05 * abs(x - 0.5)
        cr.append((x, y, 0.06 + 0.04 * (y - 0.8) * 5))
    b, h = crowd(cr)
    cv.over('#140a10', union(b, h) * 0.9)
    cv.add('#ff8a40', np.clip(union(b, h) - shift(union(b, h), 0.004, 0.004), 0, 1) * 0.5)
    gal = poly([(XMIN - 0.1, 0.62), (0.18, 0.62), (0.26, 0.74), (0.26, 1.1), (XMIN - 0.1, 1.1)])
    cv.shape(gal, vgrad('#2a1a20', '#0a0608', 0.62, 1.0), bevel=0.01, gloss=0.3, shadow=0.5, outline=0.6)
    cv.shape(rect(XMIN - 0.1, 0.60, 0.20, 0.625), '#d8a040', bevel=0.004, gloss=0.6, shadow=0.3, outline=0.5)
    for x in (-0.16, -0.05, 0.07):
        sk, hc, wear = KP.who(x, 4)
        r = KP.behind(cv, 0.602, lambda: KP.stand(cv, x, 0.665, 0.345, '#3a2444', robe=True, front=True, skin=sk, hairc=hc, kind=wear, trim='#d8a040', ground=False))
        m = union(r[0], r[1]) * band(-1, 0.602)
        cv.add('#ffc060', np.clip(m - shift(m, -0.005, 0.002), 0, 1) * 0.45)
    return fin(cv, 'silver', 'silver')


@reg
def hz_hall_of_lost_works():
    cv = Canvas(9132)
    cv.fill(vgrad('#120c06', '#030201'))
    star_strip(cv, 0.03, 0.10, 0.04, frame='#2a1a0a')
    px0, py0, px1, py1 = 0.12, 0.16, 0.88, 0.90
    pan = rect(px0, py0, px1, py1)
    cv.shape(sub(pan, rect(px0 + 0.04, py0 + 0.04, px1 - 0.04, py1 - 0.04)), agrad('#ffe48a', '#8a5a14', 50), bevel=0.014, gloss=0.7,
             shadow=0.5, outline=0.6)
    inner = rect(px0 + 0.04, py0 + 0.04, px1 - 0.04, py1 - 0.04)
    rg = np.random.default_rng(9132)
    tiles = []
    for i in range(7):
        for j in range(9):
            x0 = px0 + 0.04 + i * 0.097
            y0 = py0 + 0.04 + j * 0.073
            tiles.append((x0 + 0.004, y0 + 0.004, x0 + 0.093, y0 + 0.069))
    cart = [ell(0.5, 0.40, 0.14, 0.12), ell(0.5, 0.72, 0.10, 0.08)]
    built = [t for t in tiles if (t[0] + t[2]) / 2 < 0.42 or ((t[0] + t[2]) / 2 < 0.62 and rg.random() < 0.5)]
    miss = [t for t in tiles if t not in built]
    bm = rects_(built) * inner
    n = noise(cv.rng, 20, 3)
    amb = vgrad('#ffb040', '#a04a08', py0, py1) * (0.75 + 0.5 * n[..., None])
    cv.shape(bm, np.clip(amb, 0, 1), bevel=0.008, gloss=0.8, shadow=0.2, outline=0.5)
    cm = union(*cart)
    lh = 0.5
    cv.shape(cm * hgrad('#ffffff', '#ffffff', 0, 1)[..., 0] * (XN < 0.5), agrad('#ffe48a', '#a8761c', 50), bevel=0.01, gloss=0.8,
             shadow=0.3, outline=0.6)
    out = Z()
    for (x0, y0, x1, y1) in miss:
        out = union(out, sub(rect(x0, y0, x1, y1), rect(x0 + 0.006, y0 + 0.006, x1 - 0.006, y1 - 0.006)))
    out = union(out, sub(cm, shrink(cm, 0.008)) * (XN >= 0.5))
    out = out * inner
    cv.glow(out, '#ffc860', 0.012, 0.8)
    cv.add('#fff0c0', out * 0.75)
    for (x0, y0, x1, y1) in miss[::7]:
        m = rect(x0 + 0.01, y0 + 0.01, x1 - 0.01, y1 - 0.01)
        cv.shape(shift(m, 0.02, -0.02), '#ffb848', bevel=0.006, gloss=0.8, shadow=0.4, outline=0.5)
    return fin(cv, 'steel')


@reg
def hz_gerousia():
    cv = Canvas(9133)
    hab_land(cv, cam=(0.0, -0.78), vy=0.50, land=('#8ab070', '#b0c488', '#709a60'), hz='#f2eee0', towns=0.6, sun_col='#fff8e0')
    tcx, tcy = 0.5, 0.62
    for i, (rx, ry) in enumerate(((0.46, 0.20), (0.36, 0.14))):
        cy_ = tcy + 0.10 - 0.07 * i
        m = sub(ell(tcx, cy_, rx + 0.05, ry + 0.04), ell(tcx, cy_ - 0.01, rx - 0.04, ry - 0.04)) * band(-1, cy_ + 0.015)
        cv.shape(m, vgrad('#c8c4bc', '#7a7670', cy_ - ry, cy_), bevel=0.01, gloss=0.3, shadow=0.4, outline=0.6)
    eld = []
    for i, (rx, ry, sc, n) in enumerate(((0.43, 0.19, 0.25, 5), (0.33, 0.13, 0.21, 4))):
        cy_ = tcy + 0.10 - 0.07 * i
        for k in range(n):
            a = math.pi + math.pi * (k + 0.5) / n
            eld.append((tcx + rx * math.cos(a), cy_ + ry * math.sin(a) * 0.9 + 0.005, sc, 'seat'))
    eld.sort(key=lambda p: p[1])
    for j, fg in enumerate(eld):
        x, bb, s = fg[:3]
        b = KP.sit(cv, x, bb, s, '#f0ece2' if j % 2 else '#d8d2c4', KP.who(x, j)[0], '#f4f2ec', 'long' if j % 3 == 1 else 'hair', front=True, ol=0.55)
        cv.over('#d8a840', line([(x - s * 0.18, bb - s * 0.45), (x + s * 0.12, bb - s * 0.10)], s * 0.05) * b * 0.9)
    cv.shape(ell(tcx, 0.90, 0.36, 0.08), vgrad('#d8d2c8', '#9a948a', 0.82, 0.98), bevel=0.01, gloss=0.3, shadow=0.3, outline=0.5)
    cv.shape(ell(tcx, 0.885, 0.06, 0.02), '#f2c440', bevel=0.006, gloss=0.8, shadow=0, outline=0.4)
    return fin(cv, 'steel')


@reg
def hz_museum_of_the_human_form():
    cv = Canvas(9134)
    cv.fill(rgrad(0.5, 0.45, 0.8, '#3a3a3e', '#0c0c0e'))
    pm_ = ell(0.5, 0.0, 0.42, 0.10)
    inset(cv, pm_, hab_land, seed=91341, cam=(0.0, -0.4), vy=0.02, land=('#8ab070', '#a8c088', '#709a60'), hz='#f2eee0')
    cv.over('#2a2a2e', np.clip(sub(ell(0.5, 0.0, 0.44, 0.115), pm_), 0, 1))
    fl = (YN > smile_floor(XN, 0.88, 1.4)).astype(np.float32)
    cv.shape(blur(fl, 0.002), vgrad('#3a3a3e', '#141416', 0.6, 1.0), bevel=0, shadow=0, outline=0.5, grad=0)
    cx, cy = 0.5, 0.50
    lm = union(ring(cx, cy + 0.02, 0.34, 0.34, mw(0.012, 0.006)),
               sub(rect(cx - 0.29, cy - 0.27, cx + 0.29, cy + 0.31), rect(cx - 0.29 + mw(0.012, 0.006), cy - 0.27 + mw(0.012, 0.006),
                                                                           cx + 0.29 - mw(0.012, 0.006), cy + 0.31 - mw(0.012, 0.006))))
    cv.glow(lm, '#ffc040', 0.025, 0.9)
    cv.add('#fff0b0', lm)
    cv.shape(rect(cx - 0.11, 0.80, cx + 0.11, 0.90), '#d8d4cc', bevel=0.012, gloss=0.4, shadow=0.45, outline=0.6)
    s = 0.56
    base = 0.80
    head = ell(cx, base - s * 0.90, s * 0.075, s * 0.088)
    torso = poly([(cx - s * 0.15, base - s * 0.78), (cx + s * 0.15, base - s * 0.78), (cx + s * 0.11, base - s * 0.52),
                  (cx + s * 0.12, base - s * 0.44), (cx - s * 0.12, base - s * 0.44), (cx - s * 0.11, base - s * 0.52)])
    neck = rect(cx - s * 0.03, base - s * 0.84, cx + s * 0.03, base - s * 0.76)
    legs = union(line([(cx - s * 0.06, base - s * 0.46), (cx - s * 0.08, base - s * 0.22), (cx - s * 0.07, base)], s * 0.085),
                 line([(cx + s * 0.06, base - s * 0.46), (cx + s * 0.10, base - s * 0.22), (cx + s * 0.13, base - s * 0.01)], s * 0.08))
    arms = union(line([(cx - s * 0.14, base - s * 0.75), (cx - s * 0.20, base - s * 0.58), (cx - s * 0.21, base - s * 0.44)], s * 0.06),
                 line([(cx + s * 0.14, base - s * 0.75), (cx + s * 0.22, base - s * 0.62), (cx + s * 0.26, base - s * 0.50)], s * 0.06))
    m = union(head, torso, neck, legs, arms)
    cv.shape(m, vgrad('#ffffff', '#bab4aa', base - s, base), bevel=0.025, gloss=0.5, shadow=0.5, outline=0.6)
    return fin(cv, 'steel')


# ============================================================== BZ: REACHES
def near_earth(cv, y=0.84, r=0.95, cx=0.5, n=130, top='#01020a', bottom='#081236'):
    """Near-Earth place: black sky and the blue limb of the Earth."""
    space_bg(cv, top, bottom, n)
    cv.glow(ell(cx, y + r, r), '#4a9aff', 0.05, 0.9)
    earth(cv, cx, y + r, r, light=(-0.3, -0.9))


def belt_sky(cv, giant=(0.84, 0.18, 0.08), rocks=4, seed=0, n=120, giant_body='jupiter'):
    """Belt and giants place: black sky, tumbling rocks, a banded giant."""
    space_bg(cv, '#010103', '#0c0a14', n)
    if giant:
        K.planet(cv, giant[0], giant[1], giant[2], giant_body)
    rg = np.random.default_rng(seed + 77)
    for i in range(rocks):
        x = XMIN + 0.05 + (XMAX - XMIN - 0.1) * rg.random()
        y = 0.05 + 0.35 * rg.random()
        rock(cv, x, y, 0.018 + 0.03 * rg.random(), seed + i * 13, col='#7a6e64', craters=1, ol=0.45)


def sunward_sky(cv, n=40):
    cv.fill(vgrad('#0a0200', '#1e0a04'))
    starfield(cv, n, bright=0.5)


def ice_cubes(cx, cy, s):
    return regpoly(cx, cy, s, 4, math.pi / 4)


@reg
def hz_geostationary_slot_exchange():
    cv = Canvas(9201)
    space_bg(cv, '#01020a', '#0a1236', 150)
    cx, cy, r, rx, ry, tl = 0.5, 0.54, 0.21, 0.40, 0.11, 12
    ta = math.radians(tl)

    def P(a):
        dx, dy = rx * math.cos(a), ry * math.sin(a)
        return (cx + dx * math.cos(ta) + dy * math.sin(ta), cy - dx * math.sin(ta) + dy * math.cos(ta))
    rm = rot(ring(cx, cy, rx, ry, mw(0.012, 0.006)), tl, cx, cy)
    sel = rot(rect(-1, -1, 2, cy), tl, cx, cy)
    cv.glow(rm * sel, '#ffc040', 0.01, 0.5)
    cv.add('#f2c440', rm * sel * 0.8)
    angs = np.linspace(0, 2 * math.pi, 16, endpoint=False) + 0.1
    back = [P(a) for a in angs if math.sin(a) < 0]
    front = [P(a) for a in angs if math.sin(a) >= 0]
    glow_dots(cv, back, mw(0.010, 0.005), '#ffc040', '#ffe8a0', 0.01, 0.6)
    earth(cv, cx, cy, r)
    cv.glow(rm * (1 - sel), '#ffc040', 0.012, 0.7)
    cv.add('#ffd860', rm * (1 - sel))
    glow_dots(cv, front, mw(0.012, 0.006), '#ffc040', '#fff0c0', 0.012, 0.8)
    hx, hy = P(angs[3])
    cv.glow(ell(hx, hy, 0.02), '#ffffff', 0.04, 1.0)
    cv.add('#ffffff', ell(hx, hy, 0.016))
    cv.add('#ff5a40', ring(hx, hy, 0.04, 0.04, mw(0.008, 0.004)))
    glint(cv, hx, hy, 0.06, '#ffffff', 0.9)
    return fin(cv, 'steel')


@reg
def hz_lunar_regolith_smeltery():
    cv = Canvas(9202)
    near_earth(cv, y=0.86, r=1.0)
    K.planet(cv, 0.80, 0.20, 0.10, 'moon')
    fx0, fy0, fx1, fy1, ox, oy = 0.22, 0.30, 0.66, 0.74, 0.10, -0.08
    bk = [(fx0 + ox, fy0 + oy), (fx1 + ox, fy0 + oy), (fx1 + ox, fy1 + oy), (fx0 + ox, fy1 + oy)]
    thin(cv, lines([tuple(bk + [bk[0]])], mw(0.012, 0.006)), '#5a626c')
    cxc, cyc = 0.50, 0.50
    cv.add('#ff8a20', blur(ell(cxc, cyc, 0.24), 0.08) * 0.5)
    ch = lines([((cxc - 0.12, 0.42), (fx0 + ox + 0.05, fy0 + oy)), ((cxc + 0.12, 0.42), (fx1 + ox - 0.05, fy0 + oy))], mw(0.007, 0.004))
    thin(cv, ch, '#8a929c')
    bowl = union(ell(cxc, 0.44, 0.15, 0.05), poly([(cxc - 0.15, 0.44), (cxc + 0.15, 0.44), (cxc + 0.10, 0.62), (cxc - 0.10, 0.62)]),
                 ell(cxc, 0.62, 0.10, 0.03))
    cv.shape(bowl, cyl_col('#6a7078', cxc, 0.53, 90, 0.30, -1, 0.25, 0.4), bevel=0.02, gloss=0.4, shadow=0.4, outline=0.6, grad=0)
    cv.add('#ff6a10', np.clip(bowl - shift(bowl, 0.012, 0.0), 0, 1) * 0.6)
    mt = ell(cxc, 0.44, 0.13, 0.04)
    cv.glow(mt, '#ff8a20', 0.05, 1.0)
    cv.over(rgrad(cxc, 0.44, 0.13, '#fff6c0', '#ff7a10', 1.4), mt)
    sp = poly([(cxc + 0.13, 0.435), (cxc + 0.17, 0.45), (cxc + 0.19, 0.80), (cxc + 0.17, 0.80)])
    cv.glow(sp, '#ff8a20', 0.03, 0.9)
    cv.add('#ffe0a0', sp)
    rg = cv.rng
    glow_dots(cv, [(cxc + 0.2 * (rg.random() - 0.5), 0.36 - 0.1 * rg.random()) for _ in range(8)], mw(0.006, 0.003), '#ff9a30',
              '#fff0b0', 0.01, 0.8)
    fr = [(fx0, fy0), (fx1, fy0), (fx1, fy1), (fx0, fy1)]
    segs = [tuple(fr + [fr[0]])] + [(fr[i], bk[i]) for i in range(4)] + [((fx0, fy1), (fx1, fy0))]
    thin(cv, lines(segs, mw(0.014, 0.007)), '#a8b0ba')
    return fin(cv, 'steel')


@reg
def hz_lunar_telepresence_hall():
    cv = Canvas(9203)
    cv.fill(vgrad('#0e1018', '#030406'))
    xs = np.linspace(XMIN - 0.1, XMAX + 0.1, 30)
    win = poly([(x, 0.07 + 0.05 * ((x - 0.5) / 0.6) ** 2) for x in xs] + [(x, 0.64 - 0.07 * ((x - 0.5) / 0.6) ** 2) for x in xs[::-1]])
    tmp = Canvas(92031)
    K.surface(tmp, 'moon', horizon=0.44, sky_body='earth', sky_pos=(0.78, 0.20, 0.07))
    rx, ry = 0.42, 0.48
    tmp.shape(rrect(rx - 0.12, ry - 0.07, rx + 0.12, ry, 0.015), '#e8eaee', bevel=0.012, gloss=0.6, shadow=0.4, outline=0.6)
    tmp.shape(rect(rx - 0.07, ry - 0.11, rx + 0.02, ry - 0.07), '#c8ccd4', bevel=0.006, gloss=0.5, shadow=0.2, outline=0.5)
    thin(tmp, line([(rx + 0.08, ry - 0.07), (rx + 0.10, ry - 0.17)], mw(0.008, 0.004)), '#c8ccd4')
    tmp.shape(ell(rx + 0.10, ry - 0.18, 0.02, 0.012), '#3a3e48', bevel=0.004, shadow=0, outline=0.5)
    for k in range(3):
        tmp.shape(ell(rx - 0.09 + k * 0.09, ry + 0.01, 0.032), '#2a2c30', bevel=0.008, gloss=0.3, shadow=0.3, outline=0.6)
    tmp.mul(blur(ell(rx + 0.08, ry + 0.04, 0.16, 0.02), 0.01), 0.6)
    cv.over(tmp.img, win)
    window_frame(cv, win, '#2a2e38', 0.02)
    cv.add('#c8dcff', blur(win, 0.05) * (YN > 0.5) * 0.15)
    cv.shape(band(0.80, 1.1), vgrad('#1a1e28', '#08090c', 0.8, 1.0), bevel=0.006, shadow=0, outline=0.5)
    cv.add('#7ab8ff', band(0.80, 0.81) * 0.4)
    sh = poly([(0.30, 1.05), (0.33, 0.80), (0.42, 0.74), (0.58, 0.74), (0.67, 0.80), (0.70, 1.05)])
    arms = union(line([(0.40, 0.77), (0.28, 0.66), (0.27, 0.52)], 0.045), line([(0.60, 0.77), (0.72, 0.66), (0.73, 0.52)], 0.045))
    hands = union(ell(0.27, 0.50, 0.03, 0.035), ell(0.73, 0.50, 0.03, 0.035))
    head = ell(0.5, 0.66, 0.065, 0.075)
    m = union(sh, arms, hands, head)
    cv.shape(m, vgrad('#4a5468', '#1a1e28', 0.5, 1.0), bevel=0.012, gloss=0.3, shadow=0, outline=0.6)
    cv.add('#cfe4ff', np.clip(m - shift(m, 0.0, 0.010), 0, 1) * 0.8)
    cv.shape(hands, '#c89a78', bevel=0.008, gloss=0.3, shadow=0, outline=0.5)
    hb = ring(0.5, 0.63, 0.070, 0.024, mw(0.016, 0.008))
    cv.glow(hb, '#9fd8ff', 0.04, 1.0)
    cv.add('#f4faff', hb)
    cv.glow(ell(0.5, 0.42, 0.06, 0.03), '#9fd8ff', 0.05, 0.4)
    return fin(cv, 'steel')


@reg
def hz_lunar_water_depot():
    cv = Canvas(9204)
    near_earth(cv, y=0.84, r=1.0, cx=0.62)
    K.planet(cv, 0.18, 0.20, 0.095, 'moon', light=(0.9, -0.1))
    cl = bez((0.26, 0.24), (0.36, 0.20), (0.48, 0.28), (0.54, 0.44), 14)
    sq = []
    rg = cv.rng
    for i, (x, y) in enumerate(cl[1:-1]):
        s = 0.010 + 0.016 * i / 12
        a = rg.random() * 1.5
        sq.append([(x + s * math.cos(a + k * math.pi / 2), y + s * math.sin(a + k * math.pi / 2)) for k in range(4)])
    qm = polys(sq)
    cv.glow(qm, '#9ad8ff', 0.012, 0.6)
    cv.shape(qm, '#d8f2ff', bevel=0.004, gloss=0.8, shadow=0, outline=0.4, ow=0.004)
    cx, cy, R = 0.66, 0.52, 0.20
    thin(cv, lines([((cx - R * 0.6, cy + R * 0.9), (cx - R * 0.8, cy + R * 1.4)), ((cx + R * 0.6, cy + R * 0.9), (cx + R * 0.8, cy + R * 1.4))],
                   mw(0.012, 0.006)), '#8a929c')
    ball(cv, cx, cy, R, '#f2f4f6', amb=0.16, sh=0.3)
    cv.over('#7ac0f0', band(cy - 0.018, cy + 0.018) * ell(cx, cy, R) * 0.85)
    cv.mul(ell(cx, cy, R) * np.clip((XN - cx) / R + 0.2, 0, 1) * 0.0, 0.3)
    tf = T(0.40, 0.60, 15)
    tk = union(lpoly(tf, [(-0.12, -0.035), (0.06, -0.035), (0.08, 0.0), (0.06, 0.035), (-0.12, 0.035)]), lell(tf, -0.12, 0, 0.02, 0.035))
    cv.shape(tk, cyl_col('#e0e4ea', 0.40, 0.60, 15, 0.07, -1, 0.2, 0.5), bevel=0.01, gloss=0.6, shadow=0.4, outline=0.6, grad=0)
    cv.shape(lell(tf, -0.04, 0, 0.03, 0.042), '#7ac0f0', bevel=0.006, gloss=0.6, shadow=0, outline=0.5)
    thin(cv, line([tf(0.08, 0.0), (cx - R * 0.95, cy + 0.04)], mw(0.012, 0.006)), '#b8c0ca')
    return fin(cv, 'steel')


@reg
def hz_downmass_terminal():
    cv = Canvas(9205)
    space_bg(cv, '#01020a', '#081030', 120)
    ecx, ecy, er = 0.80, 1.62, 1.08
    cv.glow(ell(ecx, ecy, er), '#4a9aff', 0.06, 1.0)
    earth(cv, ecx, ecy, er, light=(-0.4, -0.85))
    cx, cy, ang = 0.40, 0.40, -42
    f = T(cx, cy, ang)
    tr = lpoly(f, [(0.10, -0.15), (-0.55, -0.05), (-0.55, 0.05), (0.10, 0.15)])
    cv.add('#ff7a20', blur(tr, 0.04) * 0.55)
    cv.add('#ffd8a0', blur(lpoly(f, [(0.10, -0.08), (-0.40, -0.02), (-0.40, 0.02), (0.10, 0.08)]), 0.02) * 0.45)
    body = lpoly(f, [(0.09, -0.14), (-0.13, -0.06), (-0.13, 0.06), (0.09, 0.14)])
    cv.shape(body, cyl_col('#eef0f2', cx, cy, ang, 0.24, 1, 0.25, 0.4), bevel=0.012, gloss=0.6, shadow=0.3, outline=0.6, grad=0)
    cv.mul(lines([(f(0.0, -0.11), f(0.0, 0.11)), (f(-0.07, -0.085), f(-0.07, 0.085))], mw(0.006, 0.003)) * body, 0.3)
    pk = lpoly(f, [(-0.13, -0.045), (-0.19, -0.04), (-0.19, 0.04), (-0.13, 0.045)])
    cv.shape(pk, '#e86a2a', bevel=0.008, gloss=0.5, shadow=0, outline=0.6)
    sh = lell(f, 0.10, 0, 0.035, 0.155)
    cv.glow(sh, '#ff6a10', 0.06, 1.0)
    cv.shape(sh, rgrad(f(0.12, 0)[0], f(0.12, 0)[1], 0.16, '#fff4c0', '#ff6a10', 1.2), bevel=0.01, gloss=0.4, shadow=0, outline=0.5)
    sx, sy = f(0.16, 0.0)
    cv.add('#ffb050', blur(ell(sx, sy, 0.06), 0.03) * 0.8)
    return fin(cv, 'steel')


@reg
def hz_whole_earth_watch():
    cv = Canvas(9206)
    cv.fill(vgrad('#14100a', '#050403'))
    for (x, y, a) in ((0.0, 0.0, 0), (1.0, 0.0, 0), (0.0, 1.0, 0), (1.0, 1.0, 0)):
        m = ell(x, y, 0.30)
        n = noise(cv.rng, 30, 2)
        cv.shape(m, np.clip(full3('#d8a830') * (0.7 + 0.6 * n[..., None]), 0, 1), bevel=0.02, gloss=0.8, shadow=0.3, outline=0.6)
    cx, cy = 0.5, 0.5
    cv.shape(ell(cx, cy, 0.42), vgrad('#3a3c42', '#121316', 0.1, 0.9), bevel=0.03, gloss=0.6, shadow=0.5, outline=0.7)
    kn = ring(cx, cy, 0.39, 0.39, 0.03) * (np.sin(np.arctan2(YN - cy, XN - cx) * 60) > 0)
    cv.mul(kn, 0.4)
    cv.shape(ell(cx, cy, 0.355), '#08090c', bevel=0.02, depth=-1.0, gloss=0.4, shadow=0, outline=0.6)
    cv.add('#7a8090', ring(cx, cy, 0.345, 0.345, mw(0.008, 0.004)) * 0.6)
    earth(cv, cx, cy, 0.28, light=(-0.15, -0.25))
    sp = []
    for k in (0, 1):
        pts = []
        for i in range(40):
            th = i * 0.25
            rr = 0.006 * math.exp(0.22 * th)
            a = th + k * math.pi
            pts.append((0.57 + rr * math.cos(a), 0.44 + rr * math.sin(a) * 0.9))
        sp.append(tuple(pts))
    smk = lines(sp, mw(0.014, 0.007)) * ell(cx, cy, 0.28)
    cv.add('#ffffff', blur(smk, 0.003) * 0.9)
    cv.add('#ffffff', ell(0.57, 0.44, 0.012) * 0.8)
    cv.add('#a080ff', arc(cx, cy, 0.31, 0.31, 200, 250, mw(0.012, 0.006)) * 0.5)
    cv.add('#60e0a0', arc(cx, cy, 0.30, 0.30, 30, 60, mw(0.010, 0.005)) * 0.4)
    cv.add('#ffffff', blur(ell(0.40, 0.36, 0.08, 0.04), 0.02) * 0.25)
    return fin(cv, 'steel')


@reg
def hz_earthside_exocortex_relay():
    cv = Canvas(9207)
    space_bg(cv, '#02010a', '#0e0a30', 130)
    cv.glow(ell(0.16, 0.92, 0.42), '#4a9aff', 0.05, 0.9)
    earth(cv, 0.16, 0.92, 0.42)
    hx, hy = 0.76, 0.24
    rg = np.random.default_rng(9207)
    ax, ay, bx_, by_ = 0.42, 0.62, hx - 0.06, hy + 0.06
    fib, ends = [], []
    for k in range(7):
        j = (rg.random() - 0.5) * 0.16
        c1 = (ax + 0.12 + j, ay - 0.08 - j)
        c2 = (bx_ - 0.10 - j, by_ + 0.10 + j * 0.5)
        pts = bez((ax + (rg.random() - 0.5) * 0.04, ay), c1, c2, (bx_, by_), 24)
        fib.append(tuple(pts))
        for _ in range(2):
            i = int(rg.integers(4, 20))
            x, y = pts[i]
            a = rg.random() * 6.283
            L = 0.04 + 0.05 * rg.random()
            e = (x + L * math.cos(a), y + L * math.sin(a))
            fib.append(((x, y), ((x + e[0]) / 2 + 0.01, (y + e[1]) / 2 - 0.01), e))
            ends.append(e)
    fm = lines(fib, mw(0.016, 0.008))
    core = lines([tuple(bez((ax, ay), (ax + 0.12, ay - 0.08), (bx_ - 0.10, by_ + 0.10), (bx_, by_), 24))], mw(0.040, 0.020))
    cv.glow(core, '#9050ff', 0.06, 1.0)
    cv.add('#c8a0ff', blur(core, 0.004) * 0.8)
    cv.glow(fm, '#a050ff', 0.04, 1.0)
    cv.glow(fm, '#7a40ff', 0.015, 0.9)
    cv.add('#e8d8ff', fm)
    glow_dots(cv, ends, mw(0.008, 0.004), '#c080ff', '#ffffff', 0.012, 0.8)
    cv.glow(ell(ax, ay, 0.03), '#a0c8ff', 0.05, 0.9)
    wheel(cv, hx, hy, 0.13, k=0.42, tilt=-18, tube=0.022, col='#e8ecf2', spokes=6, hub=0.024, win='#ffe0a0')
    return fin(cv, 'steel')


@reg
def hz_lagrange_port_authority():
    if WIDE:
        return _lagrange_splash()
    cv = Canvas(9208)
    cv.fill(rgrad(0.5, 0.55, 0.75, '#16245a', '#050a22'))
    starfield(cv, 60, bright=0.6)
    ex, ey, er = 0.42, 0.55, 0.13
    orb = ring(ex, ey, 0.30, 0.30, mw(0.008, 0.004))
    cv.add('#d8b050', orb * 0.7)
    cv.add('#d8b050', line([(0.10, ey), (0.80, ey)], mw(0.005, 0.0025)) * 0.35)
    earth(cv, ex, ey, er)
    cv.mul(ell(ex, ey, er), 0.35)
    K.planet(cv, 0.72, ey, 0.045, 'moon')
    an = union(ring(ex, ey - 0.085, 0.022, 0.022, mw(0.012, 0.006)), rect(ex - 0.008, ey - 0.065, ex + 0.008, ey + 0.08),
               rect(ex - 0.05, ey - 0.05, ex + 0.05, ey - 0.035), arc(ex, ey + 0.01, 0.075, 0.075, 20, 160, mw(0.016, 0.008)),
               poly([(ex - 0.085, ey + 0.02), (ex - 0.06, ey + 0.05), (ex - 0.095, ey + 0.05)]),
               poly([(ex + 0.085, ey + 0.02), (ex + 0.06, ey + 0.05), (ex + 0.095, ey + 0.05)]))
    cv.shape(an, agrad('#ffe48a', '#a8761c', 50), bevel=0.008, gloss=0.8, shadow=0.4, outline=0.6)
    Lp = [(0.665, ey), (0.79, ey), (0.12, ey), (ex + 0.15, ey - 0.26), (ex + 0.15, ey + 0.26)]
    for (x, y) in Lp:
        sm = star(x, y, 0.035, 5, 0.45)
        cv.glow(sm, '#ffc040', 0.02, 0.8)
        cv.shape(sm, '#ffd860', bevel=0.006, gloss=0.8, shadow=0.2, outline=0.5)
    return fin(cv, 'silver', 'silver')


def _lagrange_splash():
    cv = Canvas(9258)
    space_bg(cv, '#01020a', '#0a1238', 140)
    cv.glow(ell(-0.05, 1.05, 0.50), '#4a9aff', 0.06, 1.0)
    earth(cv, -0.05, 1.05, 0.50, light=(0.4, -0.8))
    K.planet(cv, 1.12, 0.16, 0.07, 'moon')
    truss(cv, [(XMIN - 0.05, 0.52), (0.5, 0.47), (XMAX + 0.05, 0.42)], 0.022, '#9aa4b0')
    truss(cv, [(XMIN - 0.05, 0.66), (0.5, 0.62), (XMAX + 0.05, 0.58)], 0.018, '#8a949e')
    for x in np.arange(-0.15, 1.25, 0.28):
        y0 = 0.52 - (x + 0.3) * 0.066
        truss(cv, [(x, y0), (x, y0 + 0.15)], 0.012, '#7a848e', cross=False)
    rg = cv.rng
    ships = [(-0.12, 0.45, 'tank'), (0.14, 0.43, 'pass'), (0.30, 0.41, 'tug'), (0.72, 0.38, 'tank'), (0.92, 0.36, 'pass'),
             (1.10, 0.34, 'tug'), (0.05, 0.71, 'tug'), (0.66, 0.66, 'pass'), (0.88, 0.64, 'tank')]
    for (x, y, k) in ships:
        if k == 'tank':
            cyl_hab(cv, x, y, 0.12, 0.03, 4, col='#dfe4ea', petals=False, nwin=0, sh=0.3)
            for d in (-0.035, 0.0, 0.035):
                ball(cv, x + d, y - 0.03, 0.016, '#f2f2f2')
        elif k == 'pass':
            cyl_hab(cv, x, y, 0.14, 0.035, 4, col='#e8ecf2', petals=False, nwin=1, win='#ffe0a0', sh=0.3)
        else:
            cv.shape(rrect(x - 0.025, y - 0.015, x + 0.025, y + 0.015, 0.006), '#e0a030', bevel=0.006, gloss=0.5, shadow=0.3, outline=0.6)
            cv.add('#ff5a3a', ell(x + 0.025, y, 0.004))
    wheel(cv, 0.5, 0.47, 0.13, k=0.38, tilt=-4, tube=0.026, col='#cfe8ff', spokes=6, hub=0.03, win='#ffe0a0', nwin=11)
    cv.glow(ell(0.5, 0.47, 0.14, 0.06), '#7ac0ff', 0.03, 0.3)
    for (x, y) in ((0.80, 0.24), (1.22, 0.10), (-0.20, 0.30), (0.58, 0.14), (0.58, 0.84)):
        cv.glow(ell(x, y, 0.012), '#ffc040', 0.05, 1.0)
        glint(cv, x, y, 0.04, '#ffe8a0', 0.9)
    return fin(cv, 'silver', 'silver')


@reg
def hz_earthsong_hall():
    cv = Canvas(9209)
    cv.fill(vgrad('#0e1220', '#05060a'))
    win = ell(0.5, 0.66, 0.66, 0.60) * band(-1, 0.66)
    tmp = Canvas(92091)
    space_bg(tmp, '#01020a', '#0a1236', 120)
    tmp.glow(ell(0.5, 0.40, 0.25), '#4a9aff', 0.05, 0.9)
    earth(tmp, 0.5, 0.40, 0.25)
    cv.over(tmp.img, win)
    cv.over('#20283a', lines([((x, 0.0), (0.5 + (x - 0.5) * 0.7, 0.66)) for x in np.arange(-0.4, 1.5, 0.22)], mw(0.010, 0.006)) * win)
    window_frame(cv, win, '#2a3244', 0.022)
    rings_from(cv, 0.5, 0.40, -90, (0.32, 0.40, 0.48, 0.56), spread=55, col='#ffc040', w=mw(0.014, 0.007), k=0.9)
    rows = []
    for (y, s, n) in ((0.80, 0.14, 9), (0.92, 0.18, 7)):
        for x in np.linspace(XMIN + 0.06, XMAX - 0.06, int(n * (XMAX - XMIN))):
            rows.append((x + (0.03 if y > 0.85 else 0.0), y + 0.03, s, 'seat'))
    b, h = crowd(rows)
    cv.shape(union(b, h), '#0c0e16', bevel=0.004, gloss=0.2, shadow=0, outline=0.4)
    cv.add('#ffd070', np.clip(union(b, h) - shift(union(b, h), 0.0, 0.006), 0, 1) * 0.6)
    return fin(cv, 'steel')


@reg
def hz_homeworld_trust():
    if WIDE:
        return _homeworld_splash()
    cv = Canvas(9210)
    cv.fill(rgrad(0.52, 0.48, 0.75, '#1a4a4a', '#04121a'))
    starfield(cv, 60, bright=0.6)
    ex, ey, er = 0.52, 0.42, 0.165
    cv.glow(ell(ex, ey, er), '#4adaa0', 0.05, 0.8)
    earth(cv, ex, ey, er, green='#3aa848')
    for sg in (-1, 1):
        a0, a1 = (93, 222) if sg < 0 else (-42, 87)
        cup = sub(ell(ex, ey + 0.03, er + 0.10, er + 0.09), ell(ex, ey, er + 0.012)) * pie(ex, ey, 0.7, a0, a1)
        ae = math.radians(222 if sg < 0 else -42)
        fing = Z()
        for k, rr in enumerate((er + 0.030, er + 0.058, er + 0.086)):
            p0 = (ex + rr * math.cos(ae), ey + rr * math.sin(ae))
            p1 = (ex + (rr - 0.015) * math.cos(ae - sg * 0.28), ey + (rr - 0.015) * math.sin(ae - sg * 0.28))
            fing = union(fing, line([p0, p1], 0.030))
        thumb = line([(ex + sg * (er + 0.085), ey + 0.07), (ex + sg * (er + 0.125), ey - 0.01)], 0.036)
        wrist = poly([(ex + sg * 0.012, ey + er + 0.06), (ex + sg * 0.16, ey + er + 0.02), (ex + sg * 0.19, 1.05), (ex + sg * 0.05, 1.05)])
        hm = np.clip(union(cup, fing, thumb, wrist), 0, 1)
        cv.shape(hm, vgrad('#f0c090', '#9a5e34', ey - er, 1.0) if sg < 0 else vgrad('#d89a68', '#7a4a28', ey - er, 1.0),
                 bevel=0.03, gloss=0.4, shadow=0.5, outline=0.65)
        cv.mul(np.clip(fing - shrink(fing, 0.006), 0, 1), 0.3)
    return fin(cv, 'silver', 'silver')


def _homeworld_splash():
    cv = Canvas(9260)
    cv.fill(vgrad('#1a2418', '#0a0e0a'))
    win = rect(XMIN - 0.1, 0.05, XMAX + 0.1, 0.70)
    tmp = Canvas(92601)
    space_bg(tmp, '#01020a', '#0a1236', 160)
    tmp.glow(ell(0.5, 1.10, 0.75), '#4a9aff', 0.06, 1.0)
    earth(tmp, 0.5, 1.10, 0.75, light=(-0.2, -0.95), green='#3aa848')
    cv.over(tmp.img, win)
    cv.over('#1a2218', lines([((x, 0.0), (x, 0.72)) for x in np.arange(-0.25, 1.3, 0.25)] + [((XMIN, 0.36), (XMAX, 0.36))], 0.010) * win)
    window_frame(cv, win, '#2a3426', 0.016)
    for i, x in enumerate(np.arange(-0.13, 1.2, 0.25)):
        bm = poly([(x - 0.045, 0.0), (x + 0.045, 0.0), (x + 0.045, 0.40), (x, 0.44), (x - 0.045, 0.40)])
        green = (i % 2 == 0)
        cv.shape(bm, '#2a7a3a' if green else '#2a5a9a', bevel=0.01, gloss=0.3, shadow=0.4, outline=0.6)
        if green:
            cv.shape(rot(ell(x, 0.22, 0.016, 0.04), 30, x, 0.22), '#f0e0a0', bevel=0.004, shadow=0, outline=0.3)
        else:
            cv.add('#f0e0a0', lines([[(x - 0.03 + j * 0.006, 0.22 + 0.01 * math.sin(j * 1.1)) for j in range(11)]], 0.006))
    cv.over(vgrad('#3a3424', '#14120c', 0.70, 1.0), band(0.70, 1.1))
    cv.add('#ffe0a0', blur(ell(0.5, 0.80, 0.6, 0.1), 0.05) * 0.25)
    dl = [(x, 0.80, 0.30) for x in np.linspace(0.08, 0.92, 9)] + [(-0.15, 0.82, 0.30), (1.15, 0.82, 0.30)]
    people(cv, dl, ['#5a5a4a', '#4a5a6e', '#7a4a38', '#4c6250', '#6a5478'], head='#d8a878')
    cv.shape(rect(XMIN + 0.05, 0.78, XMAX - 0.05, 0.84), vgrad('#a87a40', '#5a3a18', 0.78, 0.84), bevel=0.01, gloss=0.5, shadow=0.5,
             outline=0.6)
    cv.shape(rect(XMIN + 0.08, 0.84, XMAX - 0.08, 0.90), '#3a2810', bevel=0.004, gloss=0.2, shadow=0, outline=0.5)
    return fin(cv, 'silver', 'silver')


@reg
def hz_sunward_louvre_array():
    cv = Canvas(9211)
    sunward_sky(cv)
    big_sun(cv, -0.10, 0.26, 0.32)
    K.rays(cv, -0.10, 0.26, '#ffd890', n=14, strength=0.3, length=1.0)
    cx, cy, L, D, ang = 0.58, 0.62, 0.70, 0.26, -32
    cyl_hab(cv, cx, cy, L, D, ang, col='#d8dde4', petals=False, nwin=0, lit=1, amb=0.06, sh=0.3)
    f = T(cx, cy, ang)
    sl = []
    for u in np.arange(-L * 0.44, L * 0.44, 0.045):
        sl.append([f(u, -D * 0.52), f(u + 0.024, -D * 0.52), f(u + 0.012, D * 0.02), f(u - 0.012, D * 0.02)])
    sm = polys(sl)
    cv.shape(sm, agrad('#ffffff', '#9aa0aa', 30), bevel=0.004, gloss=0.9, shadow=0.0, outline=0.6, ow=0.005)
    cv.add('#fff4d0', sm * 0.25)
    cv.mul(polys([[f(u + 0.024, -D * 0.52), f(u + 0.045, -D * 0.52), f(u + 0.033, D * 0.02), f(u + 0.012, D * 0.02)]
                  for u in np.arange(-L * 0.44, L * 0.44, 0.045)]) * cyl_mask_(f, L, D), 0.55)
    cv.over('#ffe0a0', lpoly(f, [(-L * 0.42, D * 0.18), (L * 0.42, D * 0.18), (L * 0.42, D * 0.26), (-L * 0.42, D * 0.26)]) * 0.0)
    return fin(cv, 'copper')


def cyl_mask_(f, L, D, cap=0.2, n=12):
    pts = []
    for i in range(n + 1):
        t = -math.pi / 2 + math.pi * i / n
        pts.append(f(L / 2 + D * cap * math.cos(t), D / 2 * math.sin(t)))
    for i in range(n + 1):
        t = math.pi / 2 + math.pi * i / n
        pts.append(f(-L / 2 + D * cap * math.cos(t), D / 2 * math.sin(t)))
    return poly(pts)


@reg
def hz_venus_cloud_sampling_station():
    cv = Canvas(9212)
    K.surface(cv, 'venus', horizon=0.52)
    big_sun(cv, 0.95, 0.02, 0.15, k=1.0, halo='#fff0a0', gran=False)
    cv.add('#fffbe0', blur(ell(0.95, 0.02, 0.4), 0.15) * 0.5)
    cyl_hab(cv, 0.22, 0.15, 0.12, 0.04, 20, col='#f2f2ea', petals=False, nwin=1, sh=0.2)
    glint(cv, 0.24, 0.14, 0.05, '#ffffff', 0.9)
    bx, by = 0.50, 0.32
    thin(cv, lines([((bx - 0.07, by + 0.08), (bx - 0.03, by + 0.18)), ((bx + 0.07, by + 0.08), (bx + 0.03, by + 0.18))], mw(0.006, 0.003)), '#8a6a3a')
    cv.shape(ell(bx, by, 0.13, 0.11), sph('#fffaf0', bx, by, 0.13, (0.6, -0.7), 0.35, 0.5), bevel=0, gloss=0.4, shadow=0.35, outline=0.6, grad=0)
    cv.mul(union(arc(bx, by, 0.065, 0.11, 270, 450, mw(0.006, 0.003)), line([(bx, by - 0.11), (bx, by + 0.11)], mw(0.006, 0.003))) * ell(bx, by, 0.13, 0.11), 0.2)
    cv.shape(rrect(bx - 0.04, by + 0.17, bx + 0.04, by + 0.22, 0.008), '#c88a30', bevel=0.006, gloss=0.5, shadow=0.3, outline=0.6)
    sl = bez((bx, by + 0.22), (bx + 0.02, 0.62), (bx - 0.06, 0.74), (bx - 0.08, 0.88), 20)
    thin(cv, lines([tuple(sl)], mw(0.008, 0.004)), '#5a4020')
    ex, ey = sl[-1]
    cv.shape(ell(ex, ey, 0.018, 0.026), '#e0a040', bevel=0.006, gloss=0.6, shadow=0.2, outline=0.6)
    for (y, a) in ((0.80, 0.55), (0.90, 0.6)):
        prof = y + (noise(cv.rng, 4, 2)[0, :] - 0.5) * 0.06
        m = ndi.gaussian_filter((YN >= prof[None, :]).astype(np.float32), 3.0)
        cv.over('#f2d68a', m * a)
    return fin(cv, 'copper')


@reg
def hz_perihelion_relativity_station():
    cv = Canvas(9213)
    space_bg(cv, '#06010c', '#1e0a36', 80)
    big_sun(cv, 0.50, 0.66, 0.25)
    A, B = (0.12, 0.20), (0.88, 0.22)
    sl = lines([(A, B)], mw(0.006, 0.003))
    dash = (np.sin(XN * 120) > 0).astype(np.float32)
    cv.add('#c8a0ff', sl * dash * 0.4)
    cl = bez(A, (0.36, 0.40), (0.64, 0.40), B, 40)
    bm = lines([tuple(cl)], mw(0.012, 0.006))
    cv.glow(bm, '#b070ff', 0.025, 1.0)
    cv.add('#f4e8ff', bm)
    for (x, y, ang) in ((A[0], A[1], -20), (B[0], B[1], 200)):
        cv.shape(rrect(x - 0.03, y - 0.02, x + 0.03, y + 0.02, 0.004), '#e0b040', bevel=0.006, gloss=0.6, shadow=0.3, outline=0.6)
        thin(cv, line([(x - 0.08, y - 0.03), (x + 0.08, y + 0.03)], mw(0.012, 0.006)), '#3a4aa0')
        dish(cv, x + (0.03 if x < 0.5 else -0.03), y + 0.0, 0.035, ang, col='#f2f2f2', feed=False)
    return fin(cv, 'copper')


@reg
def hz_zero_boiloff_depot():
    cv = Canvas(9214)
    sunward_sky(cv, 30)
    big_sun(cv, -0.12, 0.42, 0.28)
    K.rays(cv, -0.12, 0.42, '#ffd890', n=12, strength=0.3, length=0.9)
    sh = poly([(0.40, 0.16), (0.58, 0.16), (1.4, 0.04), (1.4, 0.96), (0.58, 0.84), (0.40, 0.84)])
    cv.mul(blur(sh, 0.01), 0.55)
    for (x, y, r) in ((0.70, 0.36, 0.085), (0.82, 0.55, 0.095), (0.68, 0.62, 0.09), (0.84, 0.30, 0.06)):
        cv.shape(ell(x, y, r), sph('#f0f2f6', x, y, r, (0.7, -0.4), 0.30, 0.15, 6), bevel=0, shadow=0.3, outline=0.6, grad=0)
        cv.add('#9ac0ff', np.clip(ell(x, y, r) - shift(ell(x, y, r), -0.01, 0.0), 0, 1) * 0.5)
    thin(cv, lines([((0.70, 0.36), (0.82, 0.55)), ((0.68, 0.62), (0.82, 0.55)), ((0.70, 0.36), (0.84, 0.30))], mw(0.010, 0.005)), '#6a707a')
    for i, x in enumerate((0.36, 0.40, 0.44, 0.48, 0.52)):
        w = 0.014
        pm = poly([(x, 0.14 + i * 0.012), (x + w, 0.16 + i * 0.012), (x + w, 0.86 - i * 0.012), (x, 0.88 - i * 0.012)])
        cv.shape(pm, agrad('#ffffff', '#a8acb4', 10), bevel=0.003, gloss=0.9, shadow=0.0, outline=0.6, ow=0.005)
        cv.add('#fff0c0', np.clip(pm - shift(pm, 0.008, 0.0), 0, 1) * 0.9)
    thin(cv, line([(0.36, 0.50), (0.68, 0.55)], mw(0.010, 0.005)), '#8a8e96')
    return fin(cv, 'copper')


@reg
def hz_sunward_sanatorium():
    cv = Canvas(9215)
    cv.fill(vgrad('#1a0e06', '#0a0604'))
    scr = band(-1, 0.52)
    tmp = Canvas(92151)
    sunward_sky(tmp, 20)
    big_sun(tmp, 0.66, 0.22, 0.20)
    cv.over(tmp.img, scr)
    cv.over('#6a2ad0', scr * 0.42)
    grid = lines([((x, 0.0), (x, 0.52)) for x in np.arange(-0.2, 1.3, 0.16)] + [((XMIN, y), (XMAX, y)) for y in (0.18, 0.36)], mw(0.012, 0.006))
    cv.over('#2a1438', grid * scr)
    cv.over('#2a1438', band(0.50, 0.53))
    steps = [(0.53, 0.66, '#e8b860'), (0.66, 0.80, '#f0c870'), (0.80, 1.05, '#f6d480')]
    for (y0, y1, c) in steps:
        cv.over(vgrad(c, darken(c, 0.25), y0, y1), band(y0, y1))
        cv.over(darken(c, 0.55), band(y0, y0 + 0.012))
    shd = polys([[(x - 0.02, 0.53), (x + 0.02, 0.53), (x + 0.24, 1.05), (x + 0.18, 1.05)] for x in np.arange(-0.4, 1.3, 0.16)])
    cv.mul(shd * band(0.53, 1.1), 0.4)

    def lounger(x, y, s, c):
        lm = poly([(x - 0.12 * s, y), (x + 0.06 * s, y), (x + 0.12 * s, y - 0.06 * s), (x + 0.14 * s, y - 0.05 * s), (x + 0.09 * s, y + 0.012 * s),
                   (x - 0.12 * s, y + 0.012 * s)])
        cv.shape(lm, '#f4f0ea', bevel=0.006, gloss=0.3, shadow=0.35, outline=0.6)
        bd = line([(x - 0.10 * s, y - 0.015 * s), (x + 0.06 * s, y - 0.02 * s), (x + 0.10 * s, y - 0.05 * s)], 0.035 * s)
        cv.shape(bd, c, bevel=0.008, gloss=0.3, shadow=0.1, outline=0.5)
        cv.shape(ell(x + 0.115 * s, y - 0.08 * s, 0.022 * s), '#d8a070', bevel=0.006, gloss=0.3, shadow=0, outline=0.5)
    for (x, y, s, c) in ((0.22, 0.64, 0.9, '#8a6ad8'), (0.66, 0.64, 0.9, '#e8e0f0'), (0.30, 0.78, 1.3, '#e8e0f0'),
                         (0.76, 0.78, 1.3, '#8a6ad8'), (0.50, 0.97, 1.8, '#a080e0')):
        lounger(x, y, s, c)
    return fin(cv, 'copper')


@reg
def hz_brightfield_biome():
    cv = Canvas(9216)
    hab_land(cv, cam=(0.0, -0.80), vy=0.44, land=('#8ab080', '#a8c49a', '#6a9a68'), win='#fff8e0', hz='#f4f8ee', hk=2.4, hmax=0.6,
             stars=False, sun_col='#ffffff', towns=0.5)
    cv.add('#fffbe8', vgrad('#ffffff', '#000000', 0.0, 0.30)[..., 0] * 0.25)
    rg = cv.rng
    for (y, s, n, top) in ((0.40, 0.05, 14, '#d8e8d0'), (0.56, 0.075, 10, '#c4dcbc'), (0.74, 0.11, 7, '#b0ccaa')):
        shade = band(y, y + 0.30)
        cv.over(vgrad('#1a4a2a', '#06180c', y, y + 0.25), shade * 0.97)
        tr = rects_([(x - s * 0.08, y, x + s * 0.08, y + s * 2.4) for x in np.linspace(XMIN, XMAX, int(n * (XMAX - XMIN)))])
        cv.over('#0a200e', tr)
        cs = [(x + (rg.random() - 0.5) * s, y - s * 0.2 + (rg.random() - 0.5) * s * 0.5, s * (0.7 + 0.5 * rg.random()))
              for x in np.linspace(XMIN, XMAX, int(n * 2.2 * (XMAX - XMIN)))]
        cm = dots(cs)
        cv.shape(cm, vgrad(top, '#4a7a52', y - s, y + s * 0.6), bevel=s * 0.3, gloss=0.6, shadow=0.4, outline=0.5)
    stripes = (np.sin((XN + YN * 0.6) * 18) > 0.2).astype(np.float32)
    cv.add('#ffffff', blur(stripes, 0.004) * band(0.30, 1.1) * 0.12)
    cv.mul(blur(1 - stripes, 0.004) * band(0.36, 1.1), 0.15)
    return fin(cv, 'copper')


@reg
def hz_venus_shade_directorate():
    if WIDE:
        return _venus_shade_splash()
    cv = Canvas(9217)
    cv.fill(vgrad('#020100', '#0a0602'))
    starfield(cv, 60, bright=0.6)
    sx, sy, sr = 0.50, 0.40, 0.24
    big_sun(cv, sx, sy, sr, gran=False)
    dx, dy, dr = 0.58, 0.46, 0.235
    cone = poly([(dx - dr * 0.7, dy + dr * 0.7), (dx + dr * 0.7, dy - dr * 0.7), (0.98, 0.98), (0.70, 1.02)])
    cv.mul(blur(cone, 0.02), 0.6)
    dm = ell(dx, dy, dr)
    edge = np.clip(ell(dx, dy, dr + 0.012) - dm, 0, 1) * blur(ell(sx, sy, sr * 1.05), 0.01)
    cv.glow(edge, '#ff6010', 0.03, 1.0)
    cv.shape(dm, rgrad(dx - 0.05, dy - 0.05, dr, '#2a2420', '#0a0806', 1.2), bevel=0.02, gloss=0.2, shadow=0, outline=0.6)
    cv.add('#ffd060', edge * 0.9)
    K.planet(cv, 0.80, 0.80, 0.075, 'venus', light=(-0.5, -0.5))
    cv.mul(ell(0.80, 0.80, 0.075), 0.35)
    return fin(cv, 'silver', 'silver')


def _venus_shade_splash():
    cv = Canvas(9267)
    cv.fill(vgrad('#120a04', '#040201'))
    xs = np.linspace(XMIN - 0.1, XMAX + 0.1, 30)
    win = poly([(x, 0.04 + 0.04 * ((x - 0.5) / 0.75) ** 2) for x in xs] + [(x, 0.58 - 0.06 * ((x - 0.5) / 0.75) ** 2) for x in xs[::-1]])
    tmp = Canvas(92671)
    tmp.fill(vgrad('#020100', '#0a0402'))
    starfield(tmp, 120, bright=0.5)
    big_sun(tmp, 0.44, 0.26, 0.24, gran=False)
    dm = ell(0.50, 0.30, 0.25)
    edge = np.clip(ell(0.50, 0.30, 0.262) - dm, 0, 1) * blur(ell(0.44, 0.26, 0.25), 0.01)
    tmp.glow(edge, '#ff6010', 0.04, 1.0)
    tmp.over('#0c0a08', dm)
    tmp.add('#ffd060', edge)
    K.rays(tmp, 0.44, 0.26, '#ffc060', n=10, strength=0.25, length=0.9)
    tmp.over('#0c0a08', dm)
    K.planet(tmp, 0.88, 0.42, 0.05, 'venus')
    tmp.mul(ell(0.88, 0.42, 0.05), 0.4)
    cv.over(tmp.img, win)
    window_frame(cv, win, '#2a2018', 0.018)
    cv.over('#2a2018', lines([((x, 0.0), (x, 0.6)) for x in np.arange(-0.2, 1.3, 0.3)], 0.010) * win)
    cv.shape(poly([(XMIN - 0.1, 0.74), (XMAX + 0.1, 0.74), (XMAX + 0.1, 0.84), (XMIN - 0.1, 0.84)]), vgrad('#3a3028', '#1a140e', 0.74, 0.84),
             bevel=0.01, gloss=0.4, shadow=0.4, outline=0.6)
    for x in np.arange(-0.15, 1.25, 0.24):
        sm = rrect(x - 0.09, 0.66, x + 0.09, 0.74, 0.008)
        cv.glow(sm, '#ffc040', 0.02, 0.6)
        cv.over(vgrad('#3a2a08', '#1a1004', 0.66, 0.74), sm)
        cv.add('#ffd060', union(ring(x - 0.03, 0.70, 0.025, 0.025, 0.004), arc(x + 0.02, 0.72, 0.05, 0.03, 200, 340, 0.004),
                                ell(x - 0.03, 0.70, 0.008)) * 0.9)
    people(cv, [(x, 0.80, 0.26, 'seat') for x in np.arange(-0.03, 1.25, 0.24)], '#1a1410', head='#3a2a20', sh=0)
    people(cv, [(0.40, 0.98, 0.42), (0.62, 0.98, 0.40, 'up')], '#140e0a', head='#2a1e16', sh=0)
    cv.add('#ffb040', blur(band(0.64, 0.76), 0.03) * 0.15)
    return fin(cv, 'silver', 'silver')


@reg
def hz_corona_dive_hangar():
    cv = Canvas(9218)
    cv.fill(vgrad('#020100', '#0a0402'))
    starfield(cv, 50, bright=0.5)
    scx, scy, sr = -0.05, 1.18, 0.72
    ang = np.arctan2(YN - scy, XN - scx)
    d = np.sqrt((XN - scx) ** 2 + (YN - scy) ** 2)
    rg = cv.rng
    st = np.zeros_like(d)
    for k in range(14):
        a0 = -math.pi / 2 + (rg.random() - 0.3) * 1.6
        w = 0.02 + 0.05 * rg.random()
        st += np.exp(-((ang - a0) / w) ** 2) * (0.5 + 0.5 * rg.random())
    st = st * np.clip(1 - (d - sr) / (0.5 + 0.3 * 1), 0, 1) * (d > sr * 0.98)
    cv.add('#ffb060', np.clip(st, 0, 1) * 0.8)
    cv.add('#fff0d0', np.clip(st - 0.6, 0, 1) * 0.6)
    big_sun(cv, scx, scy, sr, k=1.0)
    cx, cy = 0.60, 0.36
    f = T(cx, cy, -130)
    cv.add('#000000', Z())
    craft = union(lpoly(f, [(-0.02, -0.03), (-0.16, -0.025), (-0.16, 0.025), (-0.02, 0.03)]), lell(f, -0.17, 0, 0.02, 0.04))
    cv.shape(craft, '#3a3e46', bevel=0.006, gloss=0.4, shadow=0, outline=0.6)
    thin(cv, lines([(f(-0.10, 0.0), f(-0.13, 0.10)), (f(-0.10, 0.0), f(-0.13, -0.10))], mw(0.010, 0.005)), '#2a3a7a')
    sh = lell(f, 0.0, 0, 0.022, 0.13)
    cv.shape(sh, '#fbf8f2', bevel=0.012, gloss=0.8, shadow=0.3, outline=0.6)
    cv.glow(lell(f, 0.02, 0, 0.012, 0.12), '#ffb050', 0.03, 0.8)
    cv.add('#ffffff', lell(f, 0.01, 0, 0.008, 0.11) * 0.6)
    return fin(cv, 'copper')


@reg
def hz_atmosphere_skimmer_hangar():
    cv = Canvas(9219)
    space_bg(cv, '#010208', '#061420', 110)
    cv.add('#a8e8f0', rot(ring(0.5, 1.45, 1.6, 0.30, mw(0.006, 0.003)), -6, 0.5, 1.45) * band(-1, 0.30) * 0.5)
    pcx, pcy, pr = 0.42, 1.36, 0.98
    bands = []
    cols = ['#1e6a78', '#c4f4ee', '#3a9aa8', '#9ae4dc', '#1a5a6a', '#d0f8f0', '#2a8090']
    for i, y0 in enumerate(np.arange(-1.0, -0.30, 0.10)):
        bands.append((y0, y0 + 0.07, cols[i % len(cols)], 0.75))
    cv.glow(ell(pcx, pcy, pr), '#5ae0e8', 0.04, 0.8)
    K.planet(cv, pcx, pcy, pr, 'uranus', ring=False, light=(-0.3, -0.9), base='#4aaab4', bands=bands)
    cx, cy, ang = 0.52, 0.44, 172
    f = T(cx, cy, ang)
    tr = lpoly(f, [(-0.12, -0.01), (-0.55, -0.03), (-0.55, 0.03), (-0.12, 0.01)])
    cv.add('#ffffff', blur(tr, 0.01) * 0.3)
    wing = lpoly(f, [(0.20, 0.0), (0.02, -0.06), (-0.12, -0.24), (-0.16, -0.22), (-0.10, 0.0), (-0.16, 0.20), (-0.12, 0.22), (0.02, 0.06)])
    cv.shape(wing, agrad('#ffffff', '#7a8494', 40), bevel=0.012, gloss=0.8, shadow=0.4, outline=0.6)
    fus = lpoly(f, [(0.24, 0.0), (0.12, -0.03), (-0.14, -0.035), (-0.16, 0.0), (-0.14, 0.035), (0.12, 0.03)])
    cv.shape(fus, agrad('#f4f6f8', '#8a94a4', 40), bevel=0.012, gloss=0.8, shadow=0.2, outline=0.6)
    cv.shape(lell(f, 0.12, 0.0, 0.04, 0.016), '#2a4a6a', bevel=0.006, gloss=0.8, shadow=0, outline=0.4)
    nx, ny = f(0.25, 0.0)
    sc = arc(nx + 0.11, ny, 0.12, 0.12, 140, 220, mw(0.010, 0.005))
    sc = union(sc, arc(nx + 0.16, ny, 0.16, 0.18, 145, 215, mw(0.006, 0.003)))
    cv.add('#e8ffff', sc * 0.6)
    flare(cv, *f(-0.16, 0.0), ang=-8, L=0.10, w=0.02, col='#7ad8ff')
    return fin(cv, 'copper')


@reg
def hz_rock_crawler_garage():
    cv = Canvas(9220)
    belt_sky(cv, giant=(0.82, 0.16, 0.07), rocks=4, seed=9220)
    gm = lumpy(0.5, 1.30, 0.80, 9221, k=0.06, n=40, sx=1.3)
    cv.shape(gm, vgrad('#5a544e', '#1a1816', 0.5, 1.0), bevel=0.02, gloss=0.1, shadow=0, outline=0.6)
    nn = noise(cv.rng, 18, 3)
    cv.mul(gm * np.clip((nn - 0.5) * 2, 0, 1), 0.4)
    for (x, y, r, s) in ((0.12, 0.70, 0.05, 1), (0.86, 0.66, 0.04, 2), (0.20, 0.88, 0.07, 3), (0.80, 0.88, 0.06, 4), (0.95, 0.76, 0.03, 5)):
        rock(cv, x, y, r, 9230 + s, col='#4a4440', craters=1, sh=0.3)
    cx, cy = 0.50, 0.58
    legs = []
    for k, x in enumerate(np.linspace(cx - 0.17, cx + 0.17, 6)):
        legs.append(((x, cy + 0.04), (x + (x - cx) * 0.15, cy + 0.10), (x + (x - cx) * 0.25, cy + 0.15)))
    thin(cv, lines(legs, mw(0.026, 0.013)), '#a8a8b0', sh=0.4)
    feet = rects_([(x + (x - cx) * 0.25 - 0.022, cy + 0.145, x + (x - cx) * 0.25 + 0.022, cy + 0.165) for x in np.linspace(cx - 0.17, cx + 0.17, 6)])
    cv.shape(feet, '#2a2a2c', bevel=0.004, shadow=0.2, outline=0.5)
    cab = lines([((cx - 0.20, cy - 0.02), (cx - 0.34, cy + 0.16)), ((cx + 0.20, cy - 0.02), (cx + 0.36, cy + 0.15))], mw(0.007, 0.0035))
    cv.add('#f0e8c0', cab * 0.85)
    for (x, y) in ((cx - 0.34, cy + 0.16), (cx + 0.36, cy + 0.15)):
        cv.shape(poly([(x - 0.012, y - 0.012), (x + 0.012, y - 0.012), (x, y + 0.03)]), '#c8ccd4', bevel=0.003, shadow=0.2, outline=0.5)
    body = rrect(cx - 0.22, cy - 0.12, cx + 0.22, cy + 0.06, 0.07)
    cv.shape(body, cyl_col('#f0c030', cx, cy - 0.03, 0, 0.18, 1, 0.3, 0.5), bevel=0.03, gloss=0.6, shadow=0.45, outline=0.6, grad=0)
    cv.shape(rrect(cx - 0.17, cy - 0.09, cx + 0.17, cy - 0.04, 0.02), '#1a2430', bevel=0.006, gloss=0.8, shadow=0, outline=0.5)
    cv.add('#bfe0ff', rrect(cx - 0.15, cy - 0.085, cx - 0.05, cy - 0.07, 0.01) * 0.5)
    cv.over('#2a2a2e', rect(cx - 0.22, cy + 0.00, cx + 0.22, cy + 0.02) * body * 0.8)
    cv.shape(ell(cx + 0.21, cy - 0.04, 0.02), '#ffffff', bevel=0.004, gloss=0.8, shadow=0, outline=0.4)
    cv.glow(ell(cx + 0.21, cy - 0.04, 0.02), '#ffffc0', 0.03, 0.8)
    return fin(cv, 'copper')


@reg
def hz_electrodynamic_tether_station():
    cv = Canvas(9221)
    space_bg(cv, '#010104', '#0a0a1c', 120)
    pcx, pcy, pr = 0.74, 0.92, 0.64
    K.planet(cv, pcx, pcy, pr, 'jupiter', light=(-0.6, -0.5))
    au = arc(pcx, pcy, pr * 0.98, pr * 0.98, 235, 305, mw(0.03, 0.015))
    cv.glow(au, '#a050ff', 0.04, 1.0)
    cv.add('#d0a0ff', au * 0.5)
    tl = bez((0.20, 0.22), (0.45, 0.42), (0.68, 0.56), (0.97, 0.86), 30)
    tm = lines([tuple(tl)], mw(0.008, 0.004))
    cv.glow(tm, '#6aa0ff', 0.02, 1.0)
    cv.add('#fff0c0', tm)
    glow_dots(cv, [tl[i] for i in (8, 16, 24)], mw(0.006, 0.003), '#ffc040', '#ffffff', 0.012, 0.8)
    sx, sy = 0.20, 0.22
    thin(cv, lines([((sx - 0.14, sy - 0.05), (sx + 0.10, sy + 0.05))], mw(0.014, 0.007)), '#2a3a8a')
    for (dx, dy) in ((-0.14, -0.05), (-0.09, -0.03), (0.06, 0.03), (0.10, 0.05)):
        cv.shape(rot(rect(sx + dx - 0.02, sy + dy - 0.05, sx + dx + 0.02, sy + dy + 0.05), -22, sx + dx, sy + dy), '#2a4ab8', bevel=0.004,
                 gloss=0.6, shadow=0.2, outline=0.5)
    cv.shape(rrect(sx - 0.04, sy - 0.03, sx + 0.04, sy + 0.03, 0.008), '#e0b848', bevel=0.008, gloss=0.6, shadow=0.3, outline=0.6)
    cv.glow(ell(sx + 0.03, sy + 0.02, 0.012), '#ffe080', 0.03, 0.9)
    return fin(cv, 'copper')


@reg
def hz_prospectors_suit_hall():
    cv = Canvas(9222)
    belt_sky(cv, giant=(0.84, 0.18, 0.08), rocks=5, seed=9222)
    gm = lumpy(0.5, 1.25, 0.75, 9223, k=0.07, n=40, sx=1.4)
    cv.shape(gm, vgrad('#6a5e54', '#201c18', 0.55, 1.0), bevel=0.02, gloss=0.1, shadow=0, outline=0.6)
    cx, base = 0.48, 0.86
    pack = rrect(cx - 0.10, 0.34, cx + 0.04, 0.56, 0.02)
    cv.shape(pack, '#c8ccd4', bevel=0.012, gloss=0.5, shadow=0.4, outline=0.6)
    legs = union(line([(cx - 0.05, 0.58), (cx - 0.08, 0.72), (cx - 0.07, base - 0.02)], 0.065),
                 line([(cx + 0.05, 0.58), (cx + 0.09, 0.72), (cx + 0.11, base - 0.02)], 0.065))
    torso = rrect(cx - 0.09, 0.34, cx + 0.09, 0.62, 0.05)
    arms = union(line([(cx - 0.08, 0.38), (cx - 0.15, 0.50), (cx - 0.10, 0.60)], 0.05), line([(cx + 0.08, 0.38), (cx + 0.18, 0.47), (cx + 0.24, 0.56)], 0.05))
    suit = union(legs, torso, arms)
    cv.shape(suit, agrad('#ffffff', '#a8acb4', 40), bevel=0.02, gloss=0.6, shadow=0.45, outline=0.6)
    cv.over('#e86a20', union(line([(cx - 0.065, 0.62), (cx - 0.075, base - 0.04)], 0.012), line([(cx + 0.07, 0.62), (cx + 0.10, base - 0.04)], 0.012)) * legs)
    jt = [(cx - 0.08, 0.72), (cx + 0.09, 0.72), (cx - 0.15, 0.50), (cx + 0.18, 0.47), (cx - 0.08, 0.38), (cx + 0.08, 0.38), (cx, 0.56)]
    cv.shape(dots([(x, y, 0.024) for (x, y) in jt]), '#f07a20', bevel=0.006, gloss=0.6, shadow=0.1, outline=0.5)
    cv.shape(union(rrect(cx - 0.10, base - 0.04, cx - 0.02, base, 0.01), rrect(cx + 0.06, base - 0.04, cx + 0.15, base, 0.01)), '#3a3c42',
             bevel=0.004, shadow=0.3, outline=0.5)
    cv.shape(ell(cx, 0.27, 0.075, 0.08), agrad('#ffffff', '#a8acb4', 40), bevel=0.02, gloss=0.7, shadow=0.35, outline=0.6)
    cv.shape(ell(cx + 0.02, 0.275, 0.055, 0.05), vgrad('#ffcf60', '#7a3a10', 0.23, 0.33), bevel=0.01, gloss=0.9, shadow=0, outline=0.5)
    cv.add('#ffffff', ell(cx, 0.255, 0.02, 0.01) * 0.6)
    dx, dy = cx + 0.24, 0.56
    dr = union(rrect(dx - 0.03, dy - 0.03, dx + 0.04, dy + 0.03, 0.008), line([(dx + 0.02, dy + 0.02), (dx + 0.06, dy + 0.16)], 0.016))
    cv.shape(dr, '#5a5e66', bevel=0.006, gloss=0.6, shadow=0.35, outline=0.6)
    cv.glow(ell(dx + 0.065, dy + 0.18, 0.015), '#ffb050', 0.03, 0.9)
    return fin(cv, 'copper')


@reg
def hz_ablation_tug_station():
    cv = Canvas(9223)
    belt_sky(cv, giant=None, rocks=3, seed=9223)
    sx, sy = 0.70, 0.46
    mx, my, mr = 0.20, 0.50, 0.25
    cone = poly([(mx + 0.05, my - mr * 0.92), (mx + 0.05, my + mr * 0.92), (sx, sy + 0.01), (sx, sy - 0.01)])
    cv.add('#ffe0a0', blur(cone, 0.02) * 0.22)
    dish(cv, mx, my, mr, 0, col='#e8ecf2', k=0.30, feed=False)
    cv.add('#ffffff', blur(lell(T(mx, my, 0), 0.0, -mr * 0.4, mr * 0.12, mr * 0.3), 0.02) * 0.5)
    rock(cv, 0.80, 0.48, 0.15, 9224, col='#6a5a4a', craters=3)
    cv.add('#fff6e0', lines([((mx + 0.05, my), (sx, sy))], mw(0.010, 0.005)))
    flare(cv, sx, sy, ang=215, L=0.32, w=0.07, col='#ff8a20', core='#fff4c0')
    cv.glow(ell(sx, sy, 0.02), '#ffffff', 0.04, 1.0)
    cv.add('#ffffff', ell(sx, sy, 0.016))
    return fin(cv, 'copper')


@reg
def hz_belt_claims_registry():
    if WIDE:
        return _claims_splash()
    cv = Canvas(9224)
    cv.fill(rgrad(0.55, 0.55, 0.8, '#3a3632', '#0e0c0a'))
    starfield(cv, 50, bright=0.5)
    for (x, y, r, s) in ((0.88, 0.14, 0.04, 1), (0.12, 0.84, 0.035, 2)):
        rock(cv, x, y, r, 9240 + s, craters=1)
    pg = rot(rect(0.18, 0.22, 0.86, 0.88), -6, 0.52, 0.55)
    cv.shape(pg, vgrad('#f4e8c8', '#d8c498', 0.2, 0.9), bevel=0.012, gloss=0.2, shadow=0.55, outline=0.6)
    cv.mul(rot(lines([((0.24, y), (0.80, y)) for y in np.arange(0.30, 0.86, 0.06)], mw(0.006, 0.003)), -6, 0.52, 0.55) * pg, 0.25)
    cv.over('#c84030', rot(rect(0.30, 0.22, 0.31, 0.88), -6, 0.52, 0.55) * pg * 0.5)
    am = lumpy(0.52, 0.52, 0.19, 9245, k=0.22)
    cv.over('#4a4038', am * 0.85)
    nn = noise(cv.rng, 20, 2)
    cv.mul(am * np.clip((nn - 0.5) * 2, 0, 1), 0.4)
    ol = np.clip(am - shrink(am, mw(0.026, 0.013)), 0, 1)
    cv.shape(ol, agrad('#ffe890', '#b07810', 50), bevel=0.006, gloss=0.8, shadow=0.3, outline=0.6)
    cv.over('#e8b030', lines([((0.40, 0.52), (0.64, 0.52)), ((0.52, 0.40), (0.52, 0.64))], mw(0.010, 0.005)) * am * 0.9)
    sx, sy = 0.74, 0.76
    seal = union(ell(sx, sy, 0.085), star(sx, sy, 0.10, 12, 0.85))
    cv.shape(seal, '#b81e1a', bevel=0.02, gloss=0.5, shadow=0.45, outline=0.6)
    cv.shape(ring(sx, sy, 0.05, 0.05, mw(0.010, 0.005)), '#d83a2a', bevel=0.006, depth=-1.0, gloss=0.3, shadow=0, outline=0.3)
    cv.shape(star(sx, sy, 0.035, 5, 0.45), '#d83a2a', bevel=0.006, depth=-1.0, gloss=0.3, shadow=0, outline=0.3)
    return fin(cv, 'silver', 'silver')


def _claims_splash():
    cv = Canvas(9274)
    cv.fill(vgrad('#2a1e16', '#120c08'))
    hall = poly([(x, 0.10 + 0.10 * ((x - 0.5) / 0.75) ** 2 + 0.02 * math.sin(x * 23)) for x in np.linspace(XMIN - 0.1, XMAX + 0.1, 40)] +
                [(XMAX + 0.1, 1.1), (XMIN - 0.1, 1.1)])
    cv.over(vgrad('#5a4030', '#2a1c12', 0.1, 0.9), hall)
    nn = noise(cv.rng, 10, 4)
    cv.img = np.clip(cv.img * (0.75 + 0.5 * nn[..., None]), 0, 1)
    maps = []
    for i, x in enumerate(np.arange(-0.18, 1.25, 0.20)):
        y0 = 0.20 + 0.06 * abs(x - 0.5)
        maps.append((x, y0))
        m = rrect(x - 0.08, y0, x + 0.08, y0 + 0.16, 0.006)
        cv.glow(m, '#ffb040', 0.025, 0.6)
        cv.over(vgrad('#3a2410', '#1a0e06', y0, y0 + 0.16), m)
        rl = Z()
        rg = np.random.default_rng(i + 30)
        for k in range(3):
            rl = union(rl, np.clip(lumpy(x - 0.04 + 0.04 * k, y0 + 0.05 + 0.06 * rg.random(), 0.02, 300 + i * 5 + k) -
                                   shrink(lumpy(x - 0.04 + 0.04 * k, y0 + 0.05 + 0.06 * rg.random(), 0.02, 300 + i * 5 + k), 0.003), 0, 1))
        cv.add('#ffd060', rl * m)
        cv.add('#ff7a30', lines([((x - 0.06, y0 + 0.08), (x + 0.06, y0 + 0.11)), ((x, y0 + 0.02), (x - 0.01, y0 + 0.14))], 0.003) * m * 0.7)
    for (x0, x1) in ((XMIN - 0.05, 0.28), (0.72, XMAX + 0.05)):
        cv.shape(rect(x0, 0.66, x1, 0.74), vgrad('#a87040', '#5a3418', 0.66, 0.74), bevel=0.01, gloss=0.5, shadow=0.45, outline=0.6)
        cv.shape(rect(x0, 0.74, x1, 0.92), '#3a2414', bevel=0.006, gloss=0.2, shadow=0, outline=0.5)
        clerks = [(x, 0.66, 0.22) for x in np.arange(x0 + 0.08, x1 - 0.02, 0.14)]
        people(cv, [(x, y - 0.0, s, 'seat') for (x, y, s) in clerks], ['#5a4632', '#3e4c58', '#6a3e34'], head='#d8a878', sh=0.2)
        for (x, y, s) in clerks[::2]:
            cv.shape(rect(x + 0.03, y - 0.04, x + 0.05, y), '#8a6a3a', bevel=0.003, shadow=0, outline=0.4)
            cv.add('#ff5a3a', ell(x + 0.04, y + 0.002, 0.008) * 0.8)
    q = [(0.50 + 0.03 * math.sin(k), 0.62 + k * 0.08, 0.20 + k * 0.05) for k in range(5)]
    for (x, y, s) in q:
        k = int(round((y - 0.62) / 0.08))
        x = (0.500, 0.545, 0.462, 0.560, 0.440)[k]
        KP.stand(cv, x, y + s * 0.4, s * 1.06, ('#e4ddd0', '#d8c8a8', '#c8d0d4', '#e4ddd0', '#d6cdbc')[k], helm='#d4d8de', pack=('#a8acb4', '#8a7a5a', '#7a8a96', '#a8acb4', '#98907e')[k],
                 trim=('#e86a20', '#3a8ac8', '#e8b030', '#c83a30', '#e86a20')[k], gloves='#4a4e56')
    for x in (0.2, 0.5, 0.8):
        cv.glow(ell(x, 0.13 + 0.10 * ((x - 0.5) / 0.75) ** 2, 0.015), '#ffc060', 0.08, 0.9)
    return fin(cv, 'silver', 'silver')


@reg
def hz_small_moon_worldhouse():
    cv = Canvas(9225)
    space_bg(cv, '#010104', '#0c0a18', 120)
    K.planet(cv, 0.72, 0.30, 0.22, 'saturn', light=(-0.6, -0.4))
    mx, my, mr = 0.40, 0.64, 0.19
    cv.add('#7ad8ff', blur(ell(mx, my, mr + 0.04), 0.03) * 0.35)
    K.planet(cv, mx, my, mr, 'rock', base='#c0a07a', craters=7)
    nn = noise(cv.rng, 12, 3)
    gp = ell(mx, my, mr) * np.clip((nn - 0.5) * 6, 0, 1) * np.clip((0.5 - (XN - mx) - (YN - my)) * 3, 0, 1)
    cv.over('#4aa040', gp * 0.85)
    dm = ell(mx, my, mr + 0.03)
    cv.add('#a8e0ff', dm * 0.12)
    q = Z()
    for k in (0.35, 0.7, 1.0):
        q = union(q, ring(mx, my, (mr + 0.03) * k, mr + 0.03, mw(0.006, 0.003)), ring(mx, my, mr + 0.03, (mr + 0.03) * k, mw(0.006, 0.003)))
    cv.add('#d8f4ff', q * dm * 0.55)
    cv.add('#ffffff', ring(mx, my, mr + 0.03, mr + 0.03, mw(0.010, 0.005)) * 0.6)
    cv.add('#ffffff', blur(arc(mx, my, mr - 0.01, mr - 0.01, 200, 250, 0.02), 0.006) * 0.7)
    return fin(cv, 'copper')


@reg
def hz_cloud_city_consulate():
    cv = Canvas(9226)
    K.surface(cv, 'jupiter', horizon=0.40)
    cv.fill(np.clip(cv.img * np.array([1.05, 0.85, 0.6], np.float32) + np.array([0.05, 0.0, 0.0], np.float32), 0, 1))
    cv.over(vgrad('#04060e', '#2a1a20', 0.0, 0.30), band(-1, 0.30) * 1.0)
    starfield(cv, 80, mask=band(-1, 0.25), bright=0.6)
    cv.over('#e8a060', blur(band(0.28, 0.42), 0.03) * 0.5)
    wheel(cv, 0.78, 0.12, 0.10, k=0.40, tilt=-8, tube=0.018, col='#e4e8ee', spokes=6, hub=0.018, win='#ffe0a0', nwin=7)
    bx, by = 0.40, 0.40
    thin(cv, lines([((bx - 0.12, by + 0.08), (bx - 0.16, by + 0.22)), ((bx + 0.12, by + 0.08), (bx + 0.16, by + 0.22)), ((bx, by + 0.12), (bx, by + 0.22))],
                   mw(0.008, 0.004)), '#6a4a30')
    cv.shape(ell(bx, by, 0.18, 0.13), sph('#fbf2e0', bx, by, 0.18, (-0.5, -0.7), 0.4, 0.4), bevel=0, gloss=0.4, shadow=0.4, outline=0.6, grad=0)
    cv.mul(union(arc(bx, by, 0.09, 0.13, 270, 450, mw(0.006, 0.003)), line([(bx, by - 0.13), (bx, by + 0.13)], mw(0.006, 0.003))) * ell(bx, by, 0.18, 0.13), 0.2)
    cy_ = by + 0.25
    cv.shape(ell(bx, cy_ + 0.02, 0.22, 0.06), vgrad('#c8ccd4', '#5a5e66', cy_, cy_ + 0.08), bevel=0.012, gloss=0.5, shadow=0.45, outline=0.6)
    for (x, r) in ((bx - 0.12, 0.05), (bx, 0.075), (bx + 0.12, 0.05)):
        K.dome(cv, x, cy_ + 0.01, r, r * 0.9, col='#5aa0e0', finial='#f0e0a0')
    cv.add('#ffe0a0', dots([(x, cy_ + 0.05, 0.006) for x in np.linspace(bx - 0.18, bx + 0.18, 9)]))
    sx, sy = 0.66, 0.30
    tl = lines([((bx + 0.08, cy_ - 0.04), (sx, sy))], mw(0.010, 0.005))
    cv.add('#ffffff', blur(tl, 0.006) * 0.5)
    cv.shape(rot(rrect(sx - 0.03, sy - 0.012, sx + 0.03, sy + 0.012, 0.01), 40, sx, sy), '#f2f2f2', bevel=0.006, gloss=0.6, shadow=0.3, outline=0.6)
    flare(cv, sx - 0.02, sy + 0.02, ang=140, L=0.06, w=0.012, col='#7ad8ff')
    return fin(cv, 'copper')


@reg
def hz_autonomy_works():
    cv = Canvas(9227)
    far_dark(cv, 0.78, 0.15)
    gm = lumpy(0.5, 1.28, 0.78, 9228, k=0.06, n=40, sx=1.35)
    cv.shape(gm, vgrad('#a8c4d8', '#2a3a4a', 0.5, 1.0), bevel=0.02, gloss=0.4, shadow=0, outline=0.6)
    nn = noise(cv.rng, 16, 3)
    cv.add('#ffffff', gm * np.clip((nn - 0.6) * 3, 0, 1) * 0.3)
    cv.mul(gm * np.clip((0.45 - nn) * 3, 0, 1), 0.3)
    cx, cy = 0.48, 0.56
    legs = []
    for sg in (-1, 1):
        for k, dx in enumerate((-0.10, 0.0, 0.10)):
            x0 = cx + dx
            legs.append(((x0, cy), (x0 + sg * 0.0 + dx * 0.8 + sg * 0.03, cy - 0.10 + 0.0 * k), (x0 + dx * 1.6 + sg * 0.06, cy + 0.16)))
    legs = [((cx + dx, cy), (cx + dx * 1.5 + 0.0, cy - 0.12), (cx + dx * 2.6, cy + 0.15)) for dx in (-0.12, -0.07, -0.03, 0.03, 0.07, 0.12)]
    thin(cv, lines(legs, mw(0.016, 0.008)), '#7a8088', sh=0.3)
    cv.shape(dots([(x2, y2, 0.012) for (_, _, (x2, y2)) in legs]), '#4a4e56', bevel=0.004, shadow=0.2, outline=0.5)
    cv.shape(ell(cx, cy, 0.13, 0.065), cyl_col('#a8aeb8', cx, cy, 0, 0.13, 1, 0.25, 0.6), bevel=0.02, gloss=0.6, shadow=0.45, outline=0.6, grad=0)
    hx, hy = cx + 0.15, cy - 0.11
    thin(cv, line([(cx + 0.08, cy - 0.02), (hx - 0.02, hy + 0.02)], mw(0.022, 0.011)), '#7a8088')
    cv.shape(ell(hx, hy, 0.065, 0.05), '#5a606a', bevel=0.012, gloss=0.6, shadow=0.3, outline=0.65)
    lm = ell(hx + 0.022, hy - 0.002, 0.032, 0.028)
    cv.glow(lm, '#ffa020', 0.08, 1.0)
    cv.shape(lm, rgrad(hx + 0.018, hy - 0.008, 0.032, '#fff4c0', '#ff9a10', 1.0), bevel=0.008, gloss=0.9, shadow=0, outline=0.5)
    return fin(cv, 'violet')


@reg
def hz_long_haul_antenna_yard():
    cv = Canvas(9228)
    far_dark(cv, 0.86, 0.12, s=0.8)
    cx, cy, rx, ry, tl = 0.46, 0.54, 0.40, 0.33, -14
    hr = 0.042
    hexes, missing = [], []
    rg = np.random.default_rng(9228)
    ta = math.radians(tl)
    for i in range(-12, 13):
        for j in range(-12, 13):
            u = hr * 1.75 * (i + 0.5 * (j % 2))
            v = hr * 1.5 * j
            if (u / rx) ** 2 + (v / (rx * 0.98)) ** 2 > 0.92:
                continue
            vv = v * ry / rx
            x = cx + u * math.cos(ta) + vv * math.sin(ta)
            y = cy - u * math.sin(ta) + vv * math.cos(ta)
            pts = []
            for k in range(6):
                a = math.pi / 6 + k * math.pi / 3
                du, dv = hr * 0.92 * math.cos(a), hr * 0.92 * math.sin(a) * ry / rx
                pts.append((x + du * math.cos(ta) + dv * math.sin(ta), y - du * math.sin(ta) + dv * math.cos(ta)))
            if u > rx * 0.35 and v < 0 and rg.random() < 0.75:
                missing.append(pts)
            else:
                hexes.append(pts)
    rim = rot(ring(cx, cy, rx + 0.01, ry + 0.01, mw(0.012, 0.006)), tl, cx, cy)
    thin(cv, rim, '#6a7a90', sh=0.0)
    hm = polys(hexes)
    shade = np.clip(0.55 + 0.6 * ((XN - cx) * -0.8 + (YN - cy) * -1.2), 0.3, 1.2)
    cv.shape(hm, np.clip(full3('#d8e0ea') * shade[..., None], 0, 1), bevel=0.006, gloss=0.7, shadow=0.2, outline=0.55, ow=0.004)
    cv.add('#9ad0ff', np.clip(polys(missing) - shrink(polys(missing), mw(0.006, 0.003)), 0, 1) * 0.5)
    cv.shape(ell(cx, cy, 0.03, 0.025), '#ffcf5a', bevel=0.006, gloss=0.8, shadow=0, outline=0.5)
    for (x, y, a) in ((0.80, 0.30, 20), (0.66, 0.16, -15), (0.92, 0.48, 40)):
        pm = regpoly(x - 0.03, y + 0.04, 0.035, 6, math.radians(a))
        cv.shape(pm, '#e8eef4', bevel=0.004, gloss=0.8, shadow=0.3, outline=0.55)
        cv.shape(rrect(x - 0.02, y - 0.02, x + 0.02, y + 0.015, 0.006), '#4a5260', bevel=0.004, gloss=0.5, shadow=0.2, outline=0.6)
        thin(cv, lines([((x - 0.01, y + 0.01), (x - 0.025, y + 0.03)), ((x + 0.01, y + 0.01), (x - 0.01, y + 0.035))], mw(0.007, 0.0035)), '#8a929e')
        cv.add('#7ad8ff', ell(x + 0.012, y - 0.006, 0.006))
    return fin(cv, 'violet')


@reg
def hz_fusion_hearth():
    cv = Canvas(9229)
    cv.fill(vgrad('#0a0e16', '#020305'))
    win = rect(XMIN - 0.1, 0.06, XMAX + 0.1, 0.40)
    tmp = Canvas(92291)
    far_dark(tmp, 0.80, 0.16, s=0.9)
    cv.over(tmp.img, win)
    cv.over('#1a2030', lines([((x, 0.05), (x, 0.41)) for x in np.arange(-0.25, 1.3, 0.25)], mw(0.012, 0.006)) * win)
    window_frame(cv, win, '#2a3040', 0.016)
    cx, cy, rx, ry = 0.5, 0.64, 0.32, 0.14
    n = 12
    coils = []
    for i in range(n):
        a = 2 * math.pi * i / n + 0.13
        coils.append((cx + rx * math.cos(a), cy + ry * math.sin(a), math.sin(a)))
    nn = noise(cv.rng, 40, 2)

    def coil(x, y, z):
        h = 0.20 + 0.03 * z
        w = 0.045 + 0.01 * z
        m = rrect(x - w, y - h * 0.55, x + w, y + h * 0.45, w * 0.8)
        hole = rrect(x - w * 0.45, y - h * 0.35, x + w * 0.45, y + h * 0.25, w * 0.4)
        m = sub(m, hole)
        c = mix('#2a2e36', '#14161a', 0.5 - 0.5 * z)
        cv.shape(m, c, bevel=0.012, gloss=0.5, shadow=0.35, outline=0.6)
        fr = m * np.clip((nn - 0.55) * 4, 0, 1) * (YN < y - h * 0.1)
        cv.add('#e8f4ff', fr * 0.8)
    for (x, y, z) in sorted([c for c in coils if c[2] < 0], key=lambda c: c[2]):
        coil(x, y, z)
    pm = ring(cx, cy, rx, ry, 0.05)
    cv.glow(pm, '#5ab0ff', 0.08, 1.0)
    cv.add('#a8d8ff', blur(pm, 0.01))
    cv.add('#ffffff', ring(cx, cy, rx, ry, 0.016))
    for (x, y, z) in sorted([c for c in coils if c[2] >= 0], key=lambda c: c[2]):
        coil(x, y, z)
    cv.shape(ell(cx, cy, 0.08, 0.035), '#1a1e26', bevel=0.01, gloss=0.4, shadow=0.2, outline=0.6)
    return fin(cv, 'violet')


@reg
def hz_terraformers_ice_wharf():
    cv = Canvas(9230)
    far_dark(cv, 0.86, 0.14)
    a0, a1 = (XMIN - 0.1, 0.92), (XMAX + 0.1, 0.62)
    deck = poly([(a0[0], a0[1] - 0.06), (a1[0], a1[1] - 0.04), (a1[0], a1[1] + 0.01), (a0[0], a0[1] + 0.02)])
    cv.shape(deck, vgrad('#3a3e48', '#14161c', 0.6, 0.95), bevel=0.008, gloss=0.4, shadow=0.3, outline=0.6)
    yl = lambda x: a0[1] + (a1[1] - a0[1]) * (x - a0[0]) / (a1[0] - a0[0])
    tr = []
    for x in np.arange(XMIN - 0.1, XMAX + 0.1, 0.06):
        tr.append(((x, yl(x) + 0.02), (x + 0.03, yl(x + 0.03) + 0.10)))
        tr.append(((x + 0.03, yl(x + 0.03) + 0.10), (x + 0.06, yl(x + 0.06) + 0.02)))
    tr.append(tuple((x, yl(x) + 0.10) for x in (XMIN - 0.1, XMAX + 0.1)))
    thin(cv, lines(tr, mw(0.008, 0.004)), '#4a505c', sh=0.2)
    rail = lines([((0.46, yl(0.46) - 0.05), (0.80, 0.20))], mw(0.014, 0.007))
    thin(cv, rail, '#8a94a4')
    for t in np.linspace(0.1, 0.9, 7):
        x, y = 0.46 + (0.80 - 0.46) * t, yl(0.46) - 0.05 + (0.20 - yl(0.46) + 0.05) * t
        cv.shape(rot(ring(x, y, 0.016 * (1.3 - t * 0.6), 0.03 * (1.3 - t * 0.6), mw(0.008, 0.004)), -25, x, y), '#c8a040', bevel=0.003, gloss=0.6,
                 shadow=0, outline=0.4)

    def block(x, y, s):
        top = poly([(x - s, y - s * 0.5), (x, y - s * 0.9), (x + s, y - s * 0.5), (x, y - s * 0.1)])
        left = poly([(x - s, y - s * 0.5), (x, y - s * 0.1), (x, y + s * 0.8), (x - s, y + s * 0.4)])
        right = poly([(x, y - s * 0.1), (x + s, y - s * 0.5), (x + s, y + s * 0.4), (x, y + s * 0.8)])
        cv.shape(union(top, left, right), '#f0d8dc', bevel=0, shadow=0.4, outline=0.6)
        cv.over('#fff4f6', top)
        cv.over('#e8bcc4', left)
        cv.over('#b88a94', right)
        cv.add('#ffffff', np.clip(top - shrink(top, 0.006), 0, 1) * 0.5)
    for (x, y, s) in ((0.14, 0.78, 0.075), (0.30, 0.74, 0.075), (0.22, 0.66, 0.075), (0.46, 0.66, 0.06), (0.38, 0.62, 0.06), (0.30, 0.58, 0.06)):
        block(x, y, s)
    if WIDE:
        block(-0.05, 0.82, 0.08)
    return fin(cv, 'violet')


@reg
def hz_wild_worlds_trust():
    if WIDE:
        return _wild_splash()
    cv = Canvas(9231)
    cv.fill(rgrad(0.53, 0.53, 0.75, '#0e1a40', '#02040e'))
    starfield(cv, 60, bright=0.5)
    cx, cy, R = 0.54, 0.55, 0.35
    for i in range(8):
        a0 = -90 + i * 45
        pm = pie(cx, cy, R, a0, a0 + 45)
        if i == 2:
            cv.over(rgrad(cx, cy, R, '#5a3a10', '#c88a30', 1.0), pm)
        else:
            cv.over(mix('#0e1836', '#141e40', (i % 2) * 1.0), pm)
    div = lines([((cx, cy), (cx + R * math.cos(math.radians(-90 + i * 45)), cy + R * math.sin(math.radians(-90 + i * 45)))) for i in range(8)],
                mw(0.012, 0.006))
    cv.shape(union(div, ring(cx, cy, R, R, mw(0.022, 0.011))), agrad('#ffffff', '#7a8494', 40), bevel=0.005, gloss=0.8, shadow=0.3, outline=0.5)
    am = math.radians(-90 + 2 * 45 + 22.5)
    tx, ty = cx + R * 0.62 * math.cos(am), cy + R * 0.62 * math.sin(am)
    tool = union(line([(tx - 0.05, ty + 0.05), (tx + 0.04, ty - 0.04)], mw(0.016, 0.008)), arc(tx + 0.04, ty - 0.04, 0.05, 0.05, 135, 315, mw(0.018, 0.009)) * ell(tx + 0.04, ty - 0.04, 0.07))
    tool = union(line([(tx - 0.055, ty + 0.055), (tx + 0.035, ty - 0.035)], mw(0.018, 0.009)),
                 poly([(tx + 0.0, ty - 0.08), (tx + 0.035, ty - 0.035), (tx + 0.08, ty - 0.0), (tx + 0.06, ty + 0.01), (tx + 0.03, ty - 0.03),
                       (tx - 0.01, ty - 0.06)]))
    cv.shape(tool, '#ffe0a0', bevel=0.006, gloss=0.6, shadow=0.35, outline=0.6)
    cv.glow(ell(cx, cy, 0.016), '#ffd890', 0.04, 0.7)
    cv.add('#fff4d8', ell(cx, cy, 0.012))
    return fin(cv, 'silver', 'silver')


def _wild_splash():
    cv = Canvas(9281)
    cv.fill(vgrad('#a8c8e0', '#3a5a7a'))
    br = []
    for j in range(16):
        y0 = j * 0.07
        off = (j % 2) * 0.09
        for x in np.arange(XMIN - 0.2 + off, XMAX + 0.1, 0.18):
            br.append(((x, y0), (x, y0 + 0.07)))
        br.append(((XMIN - 0.1, y0), (XMAX + 0.1, y0)))
    cv.mul(lines(br, 0.004), 0.3)
    nn = noise(cv.rng, 8, 3)
    cv.img = np.clip(cv.img * (0.85 + 0.3 * nn[..., None]), 0, 1)
    win = ell(1.08, 0.32, 0.14, 0.18)
    tmp = Canvas(92811)
    far_dark(tmp, 1.16, 0.20, s=0.7)
    K.planet(tmp, 1.04, 0.36, 0.06, 'pluto')
    cv.over(tmp.img, win)
    window_frame(cv, win, '#5a7a98', 0.016)
    cv.over(vgrad('#2a3a4a', '#121a24', 0.75, 1.0), band(0.76, 1.1))
    for x in (0.12, 0.88):
        cv.glow(ell(x, 0.16, 0.025), '#ffb040', 0.12, 1.0)
        cv.add('#fff0c0', ell(x, 0.16, 0.02))
        thin(cv, line([(x, 0.0), (x, 0.14)], 0.005), '#3a3a40')
    cv.add('#ffb040', blur(ell(0.5, 0.55, 0.5, 0.4), 0.08) * 0.25)
    gx, gy, gr = 0.5, 0.50, 0.28
    cv.shape(rect(gx - 0.02, gy + gr - 0.02, gx + 0.02, 0.82), '#5a4a30', bevel=0.006, shadow=0.3, outline=0.6)
    cv.shape(ell(gx, 0.83, 0.12, 0.03), '#5a4a30', bevel=0.008, shadow=0.3, outline=0.6)
    cv.shape(ell(gx, gy, gr), sph('#1a2440', gx, gy, gr, (-0.6, -0.5), 0.35, 0.3), bevel=0, shadow=0.4, outline=0.6, grad=0)
    cv.add('#3a5a8a', union(arc(gx, gy, gr, gr * 0.3, 0, 360, 0.003), arc(gx, gy, gr * 0.5, gr, 0, 360, 0.003)) * ell(gx, gy, gr) * 0.5)
    rg = cv.rng
    for k in range(26):
        a = rg.random() * 6.283
        d = rg.random() ** 0.6 * gr * 0.85
        x, y = gx + d * math.cos(a), gy + d * math.sin(a)
        r = 0.008 + 0.01 * rg.random()
        cv.add('#d8e8f4', ell(x, y, r) * 0.9)
        c = '#ffb040' if k % 7 == 0 else '#40e070'
        cv.add(c, ring(x, y, r + 0.008, r + 0.008, 0.003) * 0.9)
    for (x, b, s, c) in ((0.16, 0.94, 0.46, '#4a4038'), (0.30, 0.86, 0.38, '#3a4a50'), (0.71, 0.86, 0.38, '#504438'), (0.86, 0.95, 0.46, '#3a3a44')):
        sk, hc, wear = KP.who(x, 6)
        r = KP.stand(cv, x, b, s, {0.16: '#5a4a3e', 0.30: '#37595c', 0.71: '#6a5234', 0.86: '#44405e'}[x], robe=True, skin=sk, hairc=hc, kind=wear, trim='#c8a050',
                     **({'ra': ((0.24, 0.66), (0.37, 0.80))} if x == 0.30 else {'la': ((-0.21, 0.62), (-0.33, 0.70))} if x == 0.71 else {}))
        m = union(r[0], r[1])
        cv.add('#ffb040', np.clip(m - shift(m, -0.004 if x < 0.5 else 0.004, 0.003), 0, 1) * 0.38)
    return fin(cv, 'silver', 'silver')


@reg
def hz_four_seasons_garden():
    cv = Canvas(9232)
    g, wm = hab_land(cv, cam=(0.0, -0.86), vy=0.40, land=('#2a4a34', '#34543a', '#24402c'), win='#020614', hz='#0e1a2c', hk=1.6, hmax=0.75,
                     nstrip=3, wfrac=0.5, towns=0.8, town_col='#ffe0a0', sunl=False)
    cold_sun(cv, 0.30, 0.13, 0.9)
    T_, Rr, B_, Ll = (0.5, 0.36), (0.94, 0.62), (0.5, 0.92), (0.06, 0.62)
    mid = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    Cc = (0.5, 0.62)
    quads = [([T_, mid(T_, Rr), Cc, mid(Ll, T_)], '#f4f8fc', 'winter'), ([mid(T_, Rr), Rr, mid(Rr, B_), Cc], '#c84a20', 'autumn'),
             ([Cc, mid(Rr, B_), B_, mid(B_, Ll)], '#3aa040', 'summer'), ([mid(Ll, T_), Cc, mid(B_, Ll), Ll], '#f0a8c8', 'spring')]
    cv.shape(poly([(T_[0], T_[1] - 0.02), (Rr[0] + 0.03, Rr[1]), (B_[0], B_[1] + 0.03), (Ll[0] - 0.03, Ll[1])]), '#c8bca8', bevel=0.012, gloss=0.4,
             shadow=0.5, outline=0.6)
    rg = cv.rng
    for (pts, c, kind) in quads:
        qm = poly(pts)
        base = {'winter': '#dce8f0', 'autumn': '#8a5a2a', 'summer': '#4a8a3a', 'spring': '#7ab060'}[kind]
        cv.over(base, shrink(qm, 0.012))
        qx = sum(p[0] for p in pts) / 4
        qy = sum(p[1] for p in pts) / 4
        tr = [(qx + (rg.random() - 0.5) * 0.18, qy + (rg.random() - 0.5) * 0.10, 0.022 + 0.01 * rg.random()) for _ in range(7)]
        tm = dots(tr) * shrink(qm, 0.02)
        cv.shape(tm, c, bevel=0.008, gloss=0.5, shadow=0.3, outline=0.5)
        lx, ly = qx, qy - 0.17
        lc = {'winter': '#d8ecff', 'autumn': '#ffb060', 'summer': '#fff4b0', 'spring': '#ffd0e8'}[kind]
        cv.add(lc, blur(poly([(lx - 0.01, ly), (lx + 0.01, ly), (qx + 0.11, qy + 0.02), (qx - 0.11, qy + 0.02)]), 0.02) * 0.35)
        cv.glow(ell(lx, ly, 0.026), lc, 0.06, 1.0)
        cv.add('#ffffff', ell(lx, ly, 0.022))
    wl = lines([(T_, Rr), (Rr, B_), (B_, Ll), (Ll, T_), (mid(T_, Rr), mid(B_, Ll)), (mid(Ll, T_), mid(Rr, B_))], mw(0.014, 0.007))
    cv.shape(wl, '#e0d4bc', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.5)
    return fin(cv, 'violet')


BC_ORDER = ['hz_procession_concourse', 'hz_connectome_gallery', 'hz_genome_rights_court', 'hz_hologram_atelier', 'hz_registry_of_kin',
            'hz_commons_broadcasting_trust', 'hz_kinetic_sculpture_court', 'hz_habitat_public_library', 'hz_citizens_jury_hall',
            'hz_robot_repertory_theatre', 'hz_guardians_chamber', 'hz_strand_library', 'hz_petition_commons', 'hz_oral_history_studio',
            'hz_archive_of_the_hulls', 'hz_legislative_drafting_office', 'hz_colour_organ_hall', 'hz_immersion_playhouse',
            'hz_library_of_ideal_commonwealths', 'hz_translation_commons', 'hz_habitat_census_bureau', 'hz_participatory_budget_council',
            'hz_great_lexicon', 'hz_epidemic_memorial', 'hz_mythographers_hall', 'hz_equal_standing_commission', 'hz_chamber_of_lots',
            'hz_blue_marble_gallery', 'hz_high_court_of_the_habitats', 'hz_seedship_inheritance_library', 'hz_keepers_of_the_calendar',
            'hz_hall_of_lost_works', 'hz_gerousia', 'hz_museum_of_the_human_form']
BZ_ORDER = [k for k in ICONS if k not in BC_ORDER]
SPLASH_IDS = ['hz_commons_broadcasting_trust', 'hz_archive_of_the_hulls', 'hz_great_lexicon', 'hz_high_court_of_the_habitats',
              'hz_keepers_of_the_calendar', 'hz_lagrange_port_authority', 'hz_homeworld_trust', 'hz_venus_shade_directorate',
              'hz_belt_claims_registry', 'hz_wild_worlds_trust']


# ============================================================== sheets
BC_IDS = None
BZ_IDS = None


def _sheets(prefix, groups, mode):
    from PIL import Image, ImageDraw
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, 'out')
    paths = []
    n = 0
    for ids in groups:
        if mode == 'icon':
            cw, ch, cols = 200, 280, 5
        else:
            cw, ch, cols = 368, 262, 3
        have = [k for k in ids if os.path.exists(os.path.join(out, 'png' if mode == 'icon' else 'splash', k + '.png'))]
        if not have:
            continue
        n += 1
        rows = (len(have) + cols - 1) // cols
        sh = Image.new('RGB', (cols * cw + 8, rows * ch + 8), (44, 44, 48))
        d = ImageDraw.Draw(sh)
        for i, k in enumerate(have):
            x, y = 8 + (i % cols) * cw, 8 + (i // cols) * ch
            if mode == 'icon':
                im = Image.open(os.path.join(out, 'png', k + '.png')).convert('RGB')
                sh.paste(im.resize((192, 192), Image.NEAREST), (x, y))
                sh.paste(im, (x, y + 196))
                sh.paste(im.resize((32, 32), Image.LANCZOS), (x + 72, y + 196))
                d.text((x, y + 264), k[3:33], fill=(215, 215, 215))
            else:
                im = Image.open(os.path.join(out, 'splash', k + '.png')).convert('RGB')
                sh.paste(im.resize((360, 240), Image.LANCZOS), (x, y))
                d.text((x, y + 244), k[:52], fill=(215, 215, 215))
        p = os.path.join(out, '%s_%s_%d.png' % (prefix, mode, n))
        sh.save(p)
        paths.append(p)
    return paths


if __name__ == '__main__':
    from sheet import run
    import glob
    here = os.path.dirname(os.path.abspath(__file__))
    args = [a for a in sys.argv[1:] if a in ICONS]
    if MODE == 'splash':
        args = [a for a in (args or SPLASH_IDS) if a in SPLASH_IDS]
    run('icons_r9_agora', '_tmp_r9_agora', procs=6, keys=args or None)
    for p in glob.glob(os.path.join(here, 'out', '_tmp_r9_agora*.png')):
        os.remove(p)
    keys = args or list(ICONS.keys())
    if MODE == 'splash':
        nw = [k for k in keys if k in SPLASH_IDS]
        for p in _sheets('r9_agora', [nw[i:i + 9] for i in range(0, len(nw), 9)], 'splash'):
            print(p)
    else:
        groups = []
        for chunk in (BC_ORDER, BZ_ORDER):
            ks = [k for k in chunk if k in keys]
            per = 12 if len(ks) > 15 else 15
            groups += [ks[i:i + per] for i in range(0, len(ks), per)]
        for p in _sheets('r9_agora', groups, 'icon'):
            print(p)
    print('DONE r9_agora', MODE)
