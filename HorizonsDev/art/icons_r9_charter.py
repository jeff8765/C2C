"""Horizons round 9 "Firmament": painter "charter" - batches BG (Charters) and BR (Lodes, icon rows only).

BG: eight habitat charters and the four buildings of each charter's line (40 icons, fin(cv, 'steel')).
    The charters share ONE motif: a sealed charter plate held up in two hands before the part of the habitat the
    charter sets apart; the scene behind and the colour of the wax seal differ. Each line has its own accent colour
    (ACC below); its four buildings take it up in the scene AND carry a small wax seal of that colour in the
    lower-right corner, so that a player sees at a glance which charter a building belongs to.
BR: 14 map resources of open space (medallion with a black-space field, rim colour by zone: near-Earth silver,
    inner system gold, outer system copper, beyond Neptune violet; fin(cv, 'steel', vig=0.15)), 11 tile
    improvements (the worked plot at a slant, fin(cv, 'steel')) and 14 buildings (fin(cv, 'steel')).
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r2_fw_a import rects, lines, ells, polys, blade, glowdot, lattice, fig
from icons_r3_oh import (T, local, lpoly, lell, dots, flare, sun, glint, sph, ball, cyl_cast, ptex, phiband, haze,
                         axis_pt, sunline, wheel, cyl_hab, mini_hab, lumpy, smooth, cyl_col)
from icons_r6_outbound import starfield, sunstar, orb, lump, human, bowl

ICON = (MODE == 'icon')
ICONS = {}


def reg(fn):
    ICONS[fn.__name__] = fn
    return fn


def mw(icon, other):
    return icon if ICON else other


# ============================================================== accent colours of the eight charter lines
ACC = dict(academy='#3a64f0', shipyard='#18c6dc', granary='#f2c22a', free_port='#e8382c',
           retreat='#a868f0', bastion='#2fb456', foundry='#ff7418', forum='#e8449a')


# ============================================================== generic helpers
def ribbon(p0, p1, w, notch=0.45):
    """Ribbon tail from p0 to p1 of width w with a V-notched end."""
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1.0
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    h = w / 2
    return poly([(x0 + nx * h, y0 + ny * h), (x1 + nx * h, y1 + ny * h), (x1 - ux * w * notch, y1 - uy * w * notch),
                 (x1 - nx * h, y1 - ny * h), (x0 - nx * h, y0 - ny * h)])


def seal(cv, x, y, r, col, tails=True, tl=1.6, glow=0.0):
    """Wax seal: wavy-edged disc, pressed ring, small star; two ribbon tails below."""
    if tails:
        tm = union(ribbon((x - r * 0.25, y), (x - r * 0.8, y + r * tl), r * 0.6), ribbon((x + r * 0.25, y), (x + r * 0.8, y + r * tl), r * 0.6))
        cv.shape(tm, darken(col, 0.12), bevel=r * 0.12, gloss=0.3, shadow=0.3, outline=0.55, ow=mw(0.008, 0.005))
    if glow:
        cv.glow(ell(x, y, r), col, r, glow)
    wax = star(x, y, r, 14, 0.86, soft=0.8)
    cv.shape(wax, col, bevel=r * 0.35, depth=1.3, gloss=0.55, shadow=0.35, outline=0.6, ow=mw(0.008, 0.005))
    cv.over(darken(col, 0.38), ring(x, y, r * 0.62, r * 0.62, r * 0.13) * 0.8)
    cv.shape(star(x, y, r * 0.38, 8, 0.5), lighten(col, 0.35), bevel=r * 0.1, shadow=0, outline=0.3, gloss=0.5, ow=0.004)


def mark(cv, key):
    """The small seal of a charter line in the lower-right corner of a line building."""
    seal(cv, 0.835, 0.82, 0.062, ACC[key], tl=1.25)


def hands(cv, x0=0.30, x1=0.70, hy=0.775, sleeve='#3c3848', skin='#c89a74'):
    """Two forearms rising from the bottom edge to the lower corners of the plate (drawn BEFORE the plate)."""
    for (x, sg) in ((x0 + 0.012, -1), (x1 - 0.012, 1)):
        arm = line([(x + sg * 0.22, 1.10), (x + sg * 0.11, 0.93), (x + sg * 0.01, hy + 0.01)], 0.088)
        cv.shape(arm, sleeve, bevel=0.03, gloss=0.2, shadow=0.35, outline=0.55)
        cv.shape(ell(x, hy, 0.042, 0.05), skin, bevel=0.02, gloss=0.2, shadow=0.2, outline=0.5)


def thumbs(cv, x0=0.30, x1=0.70, hy=0.775, skin='#c89a74'):
    for (x, sg) in ((x0 + 0.03, -1), (x1 - 0.03, 1)):
        cv.shape(rot(ell(x, hy - 0.035, 0.016, 0.034), sg * 20, x, hy - 0.035), skin, bevel=0.01, gloss=0.25, shadow=0.15, outline=0.5, ow=0.006)


def charter_plate(cv, key, x0=0.335, y0=0.50, x1=0.665, y1=0.865):
    """THE charter motif: a sealed plate held up in two hands."""
    acc = ACC[key]
    hy = y1 - 0.06
    hands(cv, x0, x1, hy)
    pm = rrect(x0, y0, x1, y1, 0.03)
    cv.glow(pm, lighten(acc, 0.4), 0.05, 0.45)
    cv.shape(pm, vgrad('#fbf3dc', '#cdb98c', y0, y1), bevel=0.024, depth=1.2, gloss=0.5, shadow=0.55, outline=0.65)
    border = sub(rrect(x0 + 0.02, y0 + 0.02, x1 - 0.02, y1 - 0.02, 0.018), rrect(x0 + 0.034, y0 + 0.034, x1 - 0.034, y1 - 0.034, 0.012))
    cv.over(darken(acc, 0.1), border * 0.95)
    ls = []
    widths = [0.96, 0.80, 1.0, 0.68, 0.88]
    iw = (x1 - x0) - 0.12
    for i, wd in enumerate(widths):
        y = y0 + 0.07 + i * 0.04
        if y > y1 - 0.13:
            break
        ls.append(((x0 + 0.06, y), (x0 + 0.06 + wd * iw, y)))
    cv.over('#5a4630', lines(ls, mw(0.013, 0.008)) * 0.7)
    thumbs(cv, x0, x1, hy)
    seal(cv, 0.5, y1 - 0.035, 0.072, acc, tl=1.5)


def plate_slab(cv, x0, y0, x1, y1, acc, tilt=0.0, lines_n=3, col='#f4ead0', sealr=None, glow=0.0):
    """A smaller charter plate used inside scenes (review commission, etc.)."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    pm = rot(rrect(x0, y0, x1, y1, (x1 - x0) * 0.08), tilt, cx, cy)
    if glow:
        cv.glow(pm, lighten(acc, 0.3), 0.03, glow)
    cv.shape(pm, col, bevel=(x1 - x0) * 0.08, gloss=0.4, shadow=0.4, outline=0.6, ow=mw(0.009, 0.005))
    ls = []
    for i in range(lines_n):
        y = y0 + (y1 - y0) * (0.22 + 0.15 * i)
        ls.append(((x0 + (x1 - x0) * 0.18, y), (x0 + (x1 - x0) * (0.82 - 0.12 * (i % 2)), y)))
    cv.over('#6a5438', rot(lines(ls, mw(0.010, 0.006)), tilt, cx, cy) * 0.6)
    r = sealr or (x1 - x0) * 0.2
    sx, sy = cx, y1 - (y1 - y0) * 0.18
    a = math.radians(tilt)
    sx, sy = cx + (sx - cx) * math.cos(a) + (sy - cy) * math.sin(a), cy - (sx - cx) * math.sin(a) + (sy - cy) * math.cos(a)
    seal(cv, sx, sy, r, acc, tails=False)
    return pm


def wall_stars(cv, m, n=40, rmax=0.006):
    """Stars inside mask m (windows)."""
    rng = cv.rng
    ys, xs = np.where(m > 0.6)
    if len(xs) == 0:
        return
    es = []
    for i in rng.integers(0, len(xs), n):
        r = 0.002 + rmax * rng.random() ** 3
        es.append(((xs[i] - _P.X0) / float(U), ys[i] / float(U), r * mw(1.6, 1.0), r * mw(1.6, 1.0)))
    cv.add('#ffffff', ells(es, 1.0) * m * 0.9)


def tex(cv, m, amt=0.2, scale=30, octaves=2):
    n = noise(cv.rng, scale, octaves)
    cv.img = np.clip(cv.img * (1 + (n - 0.5)[..., None] * 2 * amt * m[..., None]), 0, 1)


def person(cv, cx, base, s, d=1, body='#3a4a6a', skin='#c89a74', hair='#2a1e16', **kw):
    return human(cv, cx, base, s, d, body=body, skin=skin, hair=hair, **kw)


def capsule(cx, cy, L, D, ang=0.0, nose=0.5):
    """Ship hull: a long rounded capsule with a pointed nose toward +u."""
    f = T(cx, cy, ang)
    pts = []
    for i in range(13):
        t = -math.pi / 2 + math.pi * i / 12
        pts.append(f(L / 2 - D * nose + D * nose * math.cos(t) * 1.6, D / 2 * math.sin(t)))
    for i in range(13):
        t = math.pi / 2 + math.pi * i / 12
        pts.append(f(-L / 2 + D * 0.25 * math.cos(t), D / 2 * math.sin(t)))
    return poly(pts)


def truss(p0, p1, h, n, w, ang_sign=1):
    """Flat Warren truss mask between p0 and p1, height h (towards the left normal), n bays, member width w."""
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    nx, ny = uy * ang_sign, -ux * ang_sign
    segs = [((x0, y0), (x1, y1)), ((x0 + nx * h, y0 + ny * h), (x1 + nx * h, y1 + ny * h))]
    for i in range(n + 1):
        t = i / n
        a = (x0 + dx * t, y0 + dy * t)
        segs.append((a, (a[0] + nx * h, a[1] + ny * h)))
        if i < n:
            b = (x0 + dx * (i + 1) / n + nx * h, y0 + dy * (i + 1) / n + ny * h)
            segs.append((a, b))
    return lines(segs, w)


def panel(cv, cx, cy, w, h, ang, col='#2a4fb3', grid=4, frame='#b8c0cc'):
    """A flat solar panel (rotated rectangle) with cell lines."""
    m = rot(rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), ang, cx, cy)
    cv.shape(m, agrad(lighten(col, 0.25), darken(col, 0.2), 40), bevel=0.006, gloss=0.6, shadow=0.25, outline=0.55, ow=mw(0.008, 0.005))
    gl = []
    for k in range(1, grid):
        x = cx - w / 2 + w * k / grid
        gl.append(((x, cy - h / 2), (x, cy + h / 2)))
    cv.over(lighten(col, 0.45), rot(lines(gl, mw(0.006, 0.003)), ang, cx, cy) * m * 0.55)
    return m


def comet_tail(cv, x, y, ang, L, w, col='#cfe0ff', a=0.5, w1=None):
    """Soft fan-shaped tail from (x, y) along screen angle ang (deg, 0 = +x, 90 = down)."""
    r = math.radians(ang)
    dx, dy = math.cos(r), math.sin(r)
    px, py = -dy, dx
    w1 = w1 if w1 is not None else w * 3
    m = poly([(x + px * w, y + py * w), (x + dx * L + px * w1, y + dy * L + py * w1), (x + dx * L - px * w1, y + dy * L - py * w1),
              (x - px * w, y - py * w)], soft=2.0)
    d = np.sqrt((XN - x) ** 2 + (YN - y) ** 2)
    fade = np.clip(1 - d / L, 0, 1) ** 1.3
    cv.add(col, blur(m, w * 0.8) * fade * a)


def dashed_arc(cx, cy, rx, ry, a0, a1, w, n=14, duty=0.55, tilt=0.0):
    segs = []
    for i in range(n):
        s0 = a0 + (a1 - a0) * i / n
        s1 = s0 + (a1 - a0) / n * duty
        pts = []
        for k in range(5):
            a = math.radians(s0 + (s1 - s0) * k / 4)
            pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
        segs.append(pts)
    m = lines(segs, w)
    return rot(m, tilt, cx, cy) if tilt else m


def crates(cv, pts, col='#c8a050'):
    for (x, y, s) in pts:
        m = rect(x - s, y - s * 0.8, x + s, y + s * 0.8)
        cv.shape(m, col, bevel=s * 0.25, gloss=0.3, shadow=0.35, outline=0.6, ow=mw(0.008, 0.005))
        cv.over(darken(col, 0.4), union(rect(x - s, y - s * 0.12, x + s, y + s * 0.12), rect(x - s * 0.12, y - s * 0.8, x + s * 0.12, y + s * 0.8)) * m * 0.5)


def hab_arch_window(cv, x0, y0, x1, y1, col0='#04081e', col1='#14286a', n=30):
    """A tall window onto space (stars)."""
    m = union(rect(x0, y0 + (x1 - x0) / 2, x1, y1), ell((x0 + x1) / 2, y0 + (x1 - x0) / 2, (x1 - x0) / 2) * band(-1, y0 + (x1 - x0) / 2 + 0.002))
    cv.over(vgrad(col0, col1, y0, y1), m)
    wall_stars(cv, m, n)
    return m


# ============================================================== BG: THE EIGHT CHARTERS
@reg
def hz_charter_academy():
    cv = Canvas(9101)
    cv.fill(vgrad('#0a1238', '#1c2c6c'))
    strip = band(0.03, 0.10)
    cv.over('#02040e', strip)
    wall_stars(cv, strip, 26)
    cv.over('#0e1a48', band(0.10, 0.125))
    # library shelves on both sides, glowing blue spines
    rng = cv.rng
    for (sx0, sx1) in ((0.04, 0.27), (0.73, 0.96)):
        cv.shape(rect(sx0, 0.15, sx1, 1.0), '#2a2030', bevel=0.01, gloss=0.1, shadow=0.3, outline=0.5)
        for row in range(5):
            y = 0.18 + row * 0.11
            x = sx0 + 0.015
            while x < sx1 - 0.03:
                w = 0.016 + 0.012 * rng.random()
                h = 0.07 + 0.02 * rng.random()
                c = mix('#3a64f0', ['#c8d4ff', '#7a4a3a', '#d8b860', '#3a8a8a'][int(rng.integers(0, 4))], 0.55)
                cv.over(c, rect(x, y + 0.09 - h, x + w, y + 0.09) * 0.95)
                x += w + 0.004
            cv.over('#140c14', rect(sx0, y + 0.09, sx1, y + 0.105))
    # acoustic levitator: two emitters and a floating droplet
    cv.glow(rect(0.38, 0.14, 0.62, 0.46), '#7aa8ff', 0.08, 0.6)
    for (y, flip) in ((0.135, 1), (0.455, -1)):
        cv.shape(rect(0.485, min(y, y - flip * 0.06), 0.515, max(y, y - flip * 0.06)), '#8a94a8', bevel=0.006, gloss=0.4, shadow=0.2, outline=0.5)
        cv.shape(ell(0.5, y, 0.12, 0.035), agrad('#e8eef8', '#5a6a88', 60), bevel=0.012, gloss=0.7, shadow=0.25, outline=0.6)
    for k in (1, 2, 4, 5):
        y = 0.135 + k * 0.053
        cv.add('#9ec0ff', ring(0.5, y, 0.085, 0.016, mw(0.009, 0.005)) * 0.5)
    cv.glow(ell(0.5, 0.295, 0.05), '#ffffff', 0.06, 0.9)
    cv.shape(X.drop(0.5, 0.297, 0.13), '#bfe6ff', bevel=0.02, depth=1.5, gloss=0.95, shadow=0, outline=0.5)
    charter_plate(cv, 'academy')
    return fin(cv, 'steel')


@reg
def hz_charter_shipyard():
    cv = Canvas(9102)
    K.space(cv, '#05070e', nstars=50)
    K.limb(cv, 'earth', 0.86, 1.1, cx=0.5)
    # girder framework around a half-built hull
    fr = '#7a828e'
    hull_c = 0.29
    hm = capsule(0.50, hull_c, 0.80, 0.21, 0.0, 0.45)
    plated = hm * smooth(0.56 - XN, -0.004, 0.004)
    cv.shape(plated, cyl_col('#e8ecf2', 0.5, hull_c, 0, 0.17, -1, 0.3), bevel=0.01, gloss=0.4, shadow=0.35, outline=0.6, grad=0)
    cv.over('#18c6dc', band(hull_c - 0.012, hull_c + 0.012) * plated * 0.85)
    ribs = []
    for x in np.arange(0.58, 0.88, 0.045):
        hh = 0.10 * math.sqrt(max(0.0, 1 - ((x - 0.56) / 0.36) ** 2)) + 0.01
        ribs.append([(x, hull_c - hh), (x + 0.01, hull_c), (x, hull_c + hh)])
    ribs.append([(0.56, hull_c - 0.085), (0.92, hull_c)])
    ribs.append([(0.56, hull_c + 0.085), (0.92, hull_c)])
    cv.shape(lines(ribs, mw(0.014, 0.008)), '#b0b8c4', bevel=0.004, shadow=0.2, outline=0.5, ow=mw(0.007, 0.004))
    tm = union(truss((0.06, 0.12), (0.94, 0.12), 0.04, 9, mw(0.013, 0.007)), truss((0.06, 0.50), (0.94, 0.50), -0.04, 9, mw(0.013, 0.007)),
               lines([((0.08, 0.12), (0.08, 0.52)), ((0.92, 0.12), (0.92, 0.52))], mw(0.016, 0.009)))
    cv.shape(tm, fr, bevel=0.004, gloss=0.3, shadow=0.3, outline=0.55, ow=mw(0.008, 0.005))
    # welding sparks at the seam
    for (x, y) in ((0.565, 0.23), (0.57, 0.35)):
        cv.glow(ell(x, y, 0.02), '#ffb050', 0.05, 1.0)
        glint(cv, x, y, 0.045, '#fff2c0')
    sp = []
    for i in range(14):
        a = cv.rng.random() * math.pi + math.pi * 0.1
        L = 0.03 + 0.05 * cv.rng.random()
        sp.append(((0.565, 0.23), (0.565 + math.cos(a) * L, 0.23 + math.sin(a) * L * 0.6)))
    cv.add('#ffc860', lines(sp, mw(0.006, 0.003)) * 0.9)
    # a tug pushing a hull plate
    cv.shape(rot(rect(0.70, 0.04, 0.82, 0.075), -8, 0.76, 0.06), '#c8ccd2', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.55)
    cv.shape(rrect(0.82, 0.03, 0.89, 0.08, 0.012), '#f0b030', bevel=0.012, gloss=0.5, shadow=0.3, outline=0.6)
    flare(cv, 0.895, 0.055, 0, 0.05, 0.012, '#7ff0ff')
    charter_plate(cv, 'shipyard')
    return fin(cv, 'steel')


@reg
def hz_charter_granary():
    cv = Canvas(9103)
    cv.fill(vgrad('#2a1a10', '#4a3020'))
    tex(cv, band(0, 1), 0.15, 20)
    # the round vault doorway, seen open
    dx, dy, dr = 0.57, 0.31, 0.28
    door = ell(dx, dy, dr)
    cv.shape(ring(dx, dy, dr + 0.015, dr + 0.015, 0.05), agrad('#d8d0c0', '#5a5048', 50), bevel=0.02, gloss=0.6, shadow=0.4, outline=0.6)
    cv.over(vgrad('#f6d890', '#a8742c', dy - dr, dy + dr), door)
    # seed drawers: a grid of small drawers with brass knobs on the back wall
    dm = Z()
    kn = []
    for r_ in range(5):
        for c_ in range(6):
            x0 = dx - 0.20 + c_ * 0.068
            y0 = dy - 0.20 + r_ * 0.055
            dm = union(dm, rect(x0, y0, x0 + 0.058, y0 + 0.045))
            kn.append((x0 + 0.029, y0 + 0.024, 0.006, 0.006))
    cv.shape(dm * door, '#8a5a30', bevel=0.006, gloss=0.3, shadow=0.25, outline=0.5, ow=mw(0.008, 0.005))
    cv.shape(ells(kn) * door, '#f2c84a', bevel=0, shadow=0, outline=0.3, ow=0.004)
    # golden rice sheaves in front of the drawers
    for (x, s) in ((0.72, 0.22), (0.80, 0.20), (0.40, 0.18)):
        X.wheat(cv, x, 0.50, s * 1.15, '#f2c84a')
    # the heavy round door swung open to the left
    cv.shape(ell(0.15, 0.32, 0.09, 0.29), agrad('#e6e0d4', '#6a6258', 20), bevel=0.04, depth=1.4, gloss=0.6, shadow=0.5, outline=0.65)
    bolts = [(0.15 + 0.06 * math.cos(a), 0.32 + 0.23 * math.sin(a), 0.012, 0.016) for a in np.linspace(0, 2 * math.pi, 10, endpoint=False)]
    cv.shape(ells(bolts), '#a8a090', bevel=0.006, gloss=0.6, shadow=0.15, outline=0.5, ow=0.005)
    cv.shape(ell(0.15, 0.32, 0.03, 0.08), '#d0a040', bevel=0.012, gloss=0.7, shadow=0.2, outline=0.5)
    charter_plate(cv, 'granary')
    return fin(cv, 'steel')


@reg
def hz_charter_free_port():
    cv = Canvas(9104)
    K.space(cv, '#061436', neb='#0e3a6a', nstars=60)
    K.planet(cv, 0.84, 0.15, 0.12, 'moon')
    cv.glow(ell(0.44, 0.28, 0.28, 0.12), '#3a9aff', 0.08, 0.35)
    wheel(cv, 0.44, 0.28, 0.31, k=0.42, tilt=-6, tube=0.042, col='#e2e8f0', spokes=6, hub=0.05, win='#7fd8ff', nwin=11)
    for (x, y, a, fl) in ((0.86, 0.36, 160, 0), (0.12, 0.44, 20, 200), (0.70, 0.06, 200, 20)):
        m = rot(rrect(x - 0.04, y - 0.022, x + 0.04, y + 0.022, 0.008), a, x, y)
        flare(cv, x + 0.05 * math.cos(math.radians(fl)), y + 0.05 * math.sin(math.radians(fl)), fl, 0.06, 0.012, '#9fe8ff')
        cv.shape(m, '#d8a040', bevel=0.01, gloss=0.5, shadow=0.3, outline=0.6)
    charter_plate(cv, 'free_port')
    return fin(cv, 'steel')


@reg
def hz_charter_retreat():
    cv = Canvas(9105)
    cv.fill(vgrad('#c8b8f0', '#f4e8f8', 0.0, 0.6))
    # far side of the habitat overhead (fields upside down) and the light strip
    top = band(-0.1, 0.07)
    n = noise(cv.rng, 14, 2)
    cv.over(np.clip(mix('#6aa058', '#a8c870', 0.5) * (0.8 + 0.4 * n[..., None]), 0, 1), top * 0.75)
    cv.add('#fffef0', blur(band(0.085, 0.10), 0.006) * 0.9)
    cv.glow(band(0.085, 0.10), '#fff8d8', 0.03, 0.5)
    # the lawn curves up into the sky on both sides
    base, curve = 0.53, 1.5
    fl = blur((YN > base - curve * (XN - 0.5) ** 2).astype(np.float32), 0.002)
    n2 = noise(cv.rng, 10, 2)
    cv.shape(fl, np.clip(vgrad('#8ad070', '#3a7a3a', 0.2, 1.0) * (0.85 + 0.3 * n2[..., None]), 0, 1), bevel=0, shadow=0, outline=0.4, grad=0)
    for (x, s) in ((0.10, 0.26), (0.24, 0.22), (0.80, 0.22), (0.93, 0.26)):
        yb = base - curve * (x - 0.5) ** 2 + 0.03
        K.tree(cv, x, yb, s, leaf='#b07ae0', trunk='#6a4a3a')
    # bench and lute behind the plate's top edge
    wood = '#8a5530'
    cv.shape(lines([((x, 0.43), (x, 0.50)) for x in (0.33, 0.67)], 0.022), darken(wood, 0.25), bevel=0.004, gloss=0.2, shadow=0.35, outline=0.6)
    cv.shape(rect(0.30, 0.425, 0.70, 0.45), wood, bevel=0.008, gloss=0.4, shadow=0.4, outline=0.6)
    for y in (0.355, 0.39):
        cv.shape(rect(0.31, y, 0.69, y + 0.022), wood, bevel=0.006, gloss=0.4, shadow=0.3, outline=0.6)
    cv.shape(lines([((x, 0.35), (x, 0.43)) for x in (0.32, 0.68)], 0.018), darken(wood, 0.2), bevel=0.004, gloss=0.3, shadow=0.2, outline=0.6)
    lute = union(ell(0.75, 0.46, 0.05, 0.045), ell(0.765, 0.415, 0.035, 0.03), line([(0.77, 0.40), (0.80, 0.29)], 0.016), rect(0.79, 0.27, 0.815, 0.30))
    cv.shape(lute, '#d89040', bevel=0.012, gloss=0.6, shadow=0.4, outline=0.65)
    cv.over('#3a2010', ell(0.757, 0.445, 0.014) * 0.9)
    charter_plate(cv, 'retreat')
    return fin(cv, 'steel')


@reg
def hz_charter_bastion():
    cv = Canvas(9106)
    cv.fill(vgrad('#454c56', '#24282e'))
    seams = lines([((x, 0), (x, 1)) for x in (0.08, 0.92)] + [((0, y), (1, y)) for y in (0.5,)], mw(0.008, 0.004))
    cv.mul(seams, 0.4)
    tex(cv, band(0, 1), 0.12, 24)
    # the armoured door frame
    fm = sub(rrect(0.14, 0.11, 0.86, 1.10, 0.06), rrect(0.22, 0.19, 0.78, 1.10, 0.04))
    cv.shape(fm, '#5a626c', bevel=0.03, depth=1.4, gloss=0.5, shadow=0.5, outline=0.65)
    stripes = Z()
    for k in range(-6, 8):
        x = 0.14 + k * 0.06
        stripes = union(stripes, poly([(x, 0.11), (x + 0.03, 0.11), (x + 0.11, 0.19), (x + 0.08, 0.19)]))
    cv.over('#e8a020', stripes * fm * band(0.11, 0.19) * 0.9)
    bolts = [(x, 0.15, 0.009, 0.009) for x in ()] + [(0.18, y, 0.01, 0.01) for y in np.arange(0.26, 1.0, 0.1)] + [(0.82, y, 0.01, 0.01) for y in np.arange(0.26, 1.0, 0.1)]
    cv.shape(ells(bolts), '#9aa2ac', bevel=0.005, gloss=0.6, shadow=0.2, outline=0.5, ow=0.005)
    door = rrect(0.22, 0.19, 0.78, 1.10, 0.04)
    cv.over(vgrad('#6a727c', '#3a4048', 0.19, 1.0), door)
    cv.mul(rect(0.497, 0.19, 0.503, 1.1), 0.6)
    cv.shape(ring(0.5, 0.33, 0.10, 0.10, 0.026), '#b8c0c8', bevel=0.008, gloss=0.6, shadow=0.35, outline=0.6)
    cv.shape(lines([((0.5 - 0.10 * math.cos(a), 0.33 - 0.10 * math.sin(a)), (0.5 + 0.10 * math.cos(a), 0.33 + 0.10 * math.sin(a))) for a in (0.4, 1.45, 2.5)], 0.017),
             '#b8c0c8', bevel=0.004, gloss=0.5, shadow=0.2, outline=0.5)
    cv.shape(ell(0.5, 0.33, 0.026), '#d8dee4', bevel=0.008, gloss=0.6, shadow=0, outline=0.5)
    # warm lamp over the door
    cv.glow(ell(0.5, 0.065, 0.04, 0.02), '#ffb040', 0.08, 1.0)
    cv.shape(rrect(0.45, 0.05, 0.55, 0.08, 0.012), '#ffd080', bevel=0.01, gloss=0.8, shadow=0.3, outline=0.6)
    cv.add('#ffb040', blur(poly([(0.42, 0.08), (0.58, 0.08), (0.72, 0.45), (0.28, 0.45)]), 0.03) * 0.22)
    charter_plate(cv, 'bastion')
    return fin(cv, 'steel')


def octet(cx, cy, s, ang=-18, k=0.55):
    """Mask parts of a lattice cube (octet truss) in an oblique view: returns list of segments."""
    a = math.radians(ang)
    ex, ey = (math.cos(a) * s, -math.sin(a) * s * 0.45)
    fx, fy = (s * 0.42, -s * 0.28)
    gz = s

    def P(i, j, h):
        return (cx + ex * (i - 0.5) + fx * (j - 0.5), cy + ey * (i - 0.5) + fy * (j - 0.5) - gz * (h - 0.5) * k * 1.6)
    segs = []
    for h in (0, 0.5, 1):
        for (i0, j0, i1, j1) in ((0, 0, 1, 0), (1, 0, 1, 1), (1, 1, 0, 1), (0, 1, 0, 0), (0, 0, 1, 1), (1, 0, 0, 1)):
            segs.append((P(i0, j0, h), P(i1, j1, h)))
    for (i, j) in ((0, 0), (1, 0), (1, 1), (0, 1)):
        segs.append((P(i, j, 0), P(i, j, 1)))
        segs.append((P(i, j, 0), P(0.5, 0.5, 0.5)))
        segs.append((P(i, j, 1), P(0.5, 0.5, 0.5)))
    return segs


@reg
def hz_charter_foundry():
    cv = Canvas(9107)
    cv.fill(rgrad(0.5, 0.30, 0.7, '#4a2010', '#0c0806'))
    # the bench
    cv.shape(rect(XMIN - 0.1, 0.47, XMAX + 0.1, 0.56), '#3a3a40', bevel=0.012, gloss=0.4, shadow=0.4, outline=0.6)
    cv.glow(ell(0.5, 0.47, 0.30, 0.045), '#ff8a20', 0.05, 0.9)
    # the lattice part growing out of a shimmering haze
    segs = octet(0.5, 0.28, 0.38)
    m = lines(segs, mw(0.02, 0.012))
    built = m * smooth(YN - 0.27, -0.02, 0.02)
    ghost = m * (1 - smooth(YN - 0.27, -0.02, 0.02))
    cv.glow(built, '#ff7a20', 0.03, 0.7)
    cv.shape(built, agrad('#ffe0a0', '#c84a10', 70), bevel=0.006, gloss=0.6, shadow=0.3, outline=0.55, ow=mw(0.008, 0.005))
    cv.add('#ffcf8a', ghost * 0.35)
    rng = cv.rng
    ds = [(0.24 + 0.52 * rng.random(), 0.03 + 0.26 * rng.random(), 0.003 + 0.004 * rng.random()) for _ in range(90)]
    hm = dots(ds, 0.8)
    cv.glow(hm, '#ffb060', 0.01, 0.6)
    cv.add('#fff0d0', hm * 0.7)
    cv.add('#ff9a40', blur(rect(0.26, 0.04, 0.74, 0.26), 0.05) * 0.18)
    charter_plate(cv, 'foundry')
    return fin(cv, 'steel')


@reg
def hz_charter_forum():
    cv = Canvas(9108)
    cv.fill(vgrad('#6a88c8', '#e8d8c0', 0.0, 0.5))
    top = band(-0.1, 0.06)
    n = noise(cv.rng, 14, 2)
    cv.over(np.clip(mix('#a89878', '#c8b898', 0.5) * (0.8 + 0.4 * n[..., None]), 0, 1), top * 0.7)
    cv.add('#fffef0', blur(band(0.075, 0.09), 0.006) * 0.8)
    # the paved square
    cv.over(vgrad('#c8aa88', '#8a6e52', 0.36, 1.0), band(0.36, 1.1))
    pv = lines([((XMIN, y), (XMAX, y)) for y in (0.42, 0.50, 0.60)], mw(0.006, 0.003))
    cv.mul(pv * band(0.36, 1.1), 0.25)
    # ring of stone benches
    for (a0, a1) in ((185, 235), (245, 295), (305, 355)):
        cv.shape(arc(0.5, 0.47, 0.42, 0.10, a0, a1, 0.034), '#e6d4b4', bevel=0.012, gloss=0.4, shadow=0.4, outline=0.6)
    # tall slab with glowing lines
    cv.glow(rect(0.70, 0.10, 0.88, 0.50), '#6ab8ff', 0.05, 0.5)
    cv.shape(rect(0.70, 0.10, 0.88, 0.50), '#2a3448', bevel=0.012, gloss=0.4, shadow=0.45, outline=0.65)
    ls = [((0.725, y), (0.725 + 0.13 * (0.6 + 0.4 * ((i * 7) % 5) / 4), y)) for i, y in enumerate(np.arange(0.14, 0.48, 0.034))]
    m = lines(ls, mw(0.010, 0.006))
    cv.glow(m, '#7ad0ff', 0.01, 0.6)
    cv.add('#cfeeff', m * 0.9)
    # citizens talking
    person(cv, 0.11, 0.50, 0.32, 1, body='#c86a4a')
    person(cv, 0.24, 0.51, 0.30, -1, body='#4a7ac8', hair='#8a5a2a')
    charter_plate(cv, 'forum')
    return fin(cv, 'steel')


# ============================================================== BG: ACADEMY LINE (blue)
def leafm(x0, y0, x1, y1, w, p=0.75, n=30):
    """Pointed leaf from base (x0, y0) to tip (x1, y1), max width w. Returns (mask, left half, right half)."""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    a, b = [], []
    for i in range(n + 1):
        t = i / n
        hw = w / 2 * math.sin(math.pi * t) ** p * (1.0 + 0.25 * math.sin(math.pi * t * 0.8))
        px, py = x0 + dx * t, y0 + dy * t
        a.append((px + nx * hw, py + ny * hw))
        b.append((px - nx * hw, py - ny * hw))
    mid = [(x0 + dx * i / n, y0 + dy * i / n) for i in range(n + 1)]
    return poly(a + b[::-1]), poly(a + mid[::-1]), poly(b + mid[::-1])


@reg
def hz_biomimetics_atelier():
    cv = Canvas(9111)
    cv.fill(vgrad('#8a5a32', '#4a2c18'))
    grain = np.sin((XN * 3 + YN * 26) + noise(cv.rng, 4, 2) * 5)
    cv.img = np.clip(cv.img * (1 + 0.08 * grain[..., None]), 0, 1)
    sheet = rot(rect(0.12, 0.10, 0.84, 0.84), -5, 0.48, 0.47)
    cv.shape(sheet, '#f4ead2', bevel=0.01, gloss=0.2, shadow=0.45, outline=0.5)
    tex(cv, sheet, 0.06, 40)
    lm, left, right = leafm(0.24, 0.76, 0.70, 0.18, 0.40)
    # left half: the living leaf (green wash, curved veins)
    cv.over(np.clip(agrad('#8ad060', '#3a8a3a', 60) * (0.9 + 0.2 * noise(cv.rng, 18, 2)[..., None]), 0, 1), left * 0.95)
    veins_l, veins_r = [], []
    for t in (0.2, 0.36, 0.52, 0.68, 0.82):
        bx, by = 0.24 + 0.46 * t, 0.76 - 0.58 * t
        veins_l.append([(bx, by), (bx - 0.05, by - 0.01), (bx - 0.10, by - 0.04)])
        veins_r.append([(bx, by), (bx + 0.08, by + 0.065)])
    cv.over('#2a5a24', lines(veins_l, mw(0.009, 0.005)) * left * 0.8)
    # right half: the same leaf as a radiator drawing in blue ink (straight fins, a header pipe)
    ink = '#2a4ad8'
    cv.over(ink, np.clip(lm - ndi.minimum_filter(lm, size=int(mw(0.016, 0.006) * U)), 0, 1) * right * 0.95)
    cv.over(ink, lines(veins_r, mw(0.011, 0.006)) * right * 0.9)
    fins = []
    for t in np.linspace(0.14, 0.86, 12):
        bx, by = 0.24 + 0.46 * t, 0.76 - 0.58 * t
        fins.append(((bx + 0.012, by + 0.010), (bx + 0.05, by + 0.042)))
    cv.over(ink, lines(fins, mw(0.007, 0.004)) * right * 0.55)
    cv.over('#1e3a20', line([(0.24, 0.76), (0.70, 0.18)], mw(0.014, 0.008)) * 0.9)
    cv.over('#5a3a20', line([(0.24, 0.76), (0.20, 0.84)], mw(0.016, 0.009)))
    # the magnifying lens
    cv.shape(line([(0.80, 0.26), (0.93, 0.08)], 0.04), '#3a2418', bevel=0.012, gloss=0.4, shadow=0.4, outline=0.6)
    lens = ell(0.74, 0.34, 0.11)
    cv.over('#d8ecff', lens * 0.25)
    cv.add('#ffffff', ell(0.70, 0.30, 0.04, 0.025, soft=4.0) * lens * 0.6)
    cv.shape(ring(0.74, 0.34, 0.11, 0.11, 0.024), agrad('#ffe8a0', '#a07020', 50), bevel=0.01, gloss=0.7, shadow=0.4, outline=0.6)
    # a gecko on the edge of the table
    gx, gy = 0.17, 0.30
    body = union(ell(gx, gy, 0.035, 0.07), ell(gx, gy - 0.085, 0.028, 0.032), line([(gx, gy + 0.06), (gx + 0.03, gy + 0.13), (gx + 0.06, gy + 0.15)], 0.022))
    legs = lines([((gx, gy - 0.03), (gx - 0.05, gy - 0.06)), ((gx, gy - 0.03), (gx + 0.05, gy - 0.06)),
                  ((gx, gy + 0.03), (gx - 0.05, gy + 0.07)), ((gx, gy + 0.03), (gx + 0.05, gy + 0.06))], 0.016)
    cv.shape(union(body, legs), '#7ab83a', bevel=0.014, gloss=0.5, shadow=0.45, outline=0.6)
    cv.over('#ffe060', ells([(gx - 0.012, gy - 0.095, 0.007, 0.007), (gx + 0.012, gy - 0.095, 0.007, 0.007)]) * 0.9)
    mark(cv, 'academy')
    return fin(cv, 'steel')


def helix4(cv, cx, y0, y1, A, lam, cols, w, phase=0.0):
    """Four-stranded helix along a vertical axis; strands drawn back-to-front by depth sign."""
    ys = np.linspace(y0, y1, 90)
    segs_back, segs_front = {i: [] for i in range(4)}, {i: [] for i in range(4)}
    for i in range(4):
        ph = phase + i * math.pi / 2
        cur, cur_front = [], None
        for y in ys:
            t = 2 * math.pi * (y - y0) / lam + ph
            x = cx + A * math.sin(t)
            front = math.cos(t) > 0
            if cur_front is None or front == cur_front:
                cur.append((x, y))
            else:
                (segs_front if cur_front else segs_back)[i].append(cur)
                cur = [cur[-1], (x, y)]
            cur_front = front
        (segs_front if cur_front else segs_back)[i].append(cur)
    for i in range(4):
        m = lines([s for s in segs_back[i] if len(s) > 1], w * 0.8)
        cv.over(darken(cols[i], 0.45), m)
    # G-quartets: flat squares across the axis
    for y in np.arange(y0 + lam * 0.12, y1, lam / 4):
        cv.over('#f0e0ff', rot(rect(cx - A * 0.55, y - 0.006, cx + A * 0.55, y + 0.006), 0, cx, y) * 0.55)
    for i in range(4):
        m = lines([s for s in segs_front[i] if len(s) > 1], w)
        cv.glow(m, cols[i], 0.015, 0.5)
        cv.shape(m, cols[i], bevel=w * 0.4, gloss=0.7, shadow=0.15, outline=0.45, ow=mw(0.007, 0.004))


@reg
def hz_helix_seminary():
    cv = Canvas(9112)
    cv.fill(vgrad('#1a0e1c', '#2e1a24'))
    # vault ribs and a star slit along the crown of the vault
    vault = sub(ell(0.5, 0.70, 0.62, 0.66), ell(0.5, 0.70, 0.56, 0.60))
    cv.shape(vault * band(-1, 0.70), '#5a3a28', bevel=0.012, gloss=0.3, shadow=0.3, outline=0.5)
    for x in (0.18, 0.82):
        cv.shape(rect(x - 0.03, 0.32, x + 0.03, 1.0), '#4a2e20', bevel=0.012, gloss=0.3, shadow=0.3, outline=0.5)
    slit = ell(0.5, 0.06, 0.20, 0.03)
    cv.over('#02030c', slit)
    wall_stars(cv, slit, 12)
    cv.glow(ell(0.5, 0.36, 0.20, 0.28), '#a060ff', 0.10, 0.55)
    helix4(cv, 0.5, 0.10, 0.60, 0.10, 0.28, ['#c890ff', '#ff90e0', '#e8d8ff', '#8a6aff'], mw(0.022, 0.012))
    # long table in perspective with two students and their notebooks
    person(cv, 0.24, 0.80, 0.30, 1, body='#3a64f0', hair='#2a1a10', arm=(70, 120), lean=0.6)
    person(cv, 0.68, 0.80, 0.28, -1, body='#8a4a6a', hair='#d8b060', arm=(70, 120), lean=0.6)
    tab = poly([(0.08, 0.98), (0.92, 0.98), (0.74, 0.70), (0.26, 0.70)])
    cv.shape(tab, vgrad('#6a4026', '#3a2214', 0.70, 0.98), bevel=0.012, gloss=0.4, shadow=0.4, outline=0.6)
    cv.add('#c890ff', tab * blur(ell(0.5, 0.72, 0.2, 0.05), 0.04) * 0.4)
    for (x, y, a) in ((0.32, 0.76, 8), (0.62, 0.76, -8)):
        cv.shape(rot(rect(x - 0.05, y - 0.022, x + 0.05, y + 0.022), a, x, y), '#f2ead6', bevel=0.006, gloss=0.3, shadow=0.3, outline=0.5)
    mark(cv, 'academy')
    return fin(cv, 'steel')


@reg
def hz_learning_science_institute():
    cv = Canvas(9113)
    K.interior(cv, '#0a1430', '#20387a', 0.5, 0.36)
    # faint brain-shaped network of points behind
    rng = cv.rng
    pts = []
    while len(pts) < 34:
        x, y = 0.18 + 0.64 * rng.random(), 0.06 + 0.40 * rng.random()
        if ((x - 0.5) / 0.32) ** 2 + ((y - 0.27) / 0.21) ** 2 < 1 and abs(x - 0.5) > 0.012:
            pts.append((x, y))
    segs = []
    for i, p in enumerate(pts):
        ds = sorted(range(len(pts)), key=lambda j: (pts[j][0] - p[0]) ** 2 + (pts[j][1] - p[1]) ** 2)
        for j in ds[1:3]:
            segs.append((p, pts[j]))
    cv.add('#e8c060', lines(segs, mw(0.006, 0.003)) * 0.35)
    nd = dots([(x, y, mw(0.010, 0.006)) for (x, y) in pts])
    cv.glow(nd, '#ffd070', 0.01, 0.5)
    cv.add('#ffe8a8', nd * 0.7)
    cv.add('#e8c060', line([(0.5, 0.07), (0.5, 0.47)], mw(0.006, 0.003)) * 0.25)
    # open notebook
    lp = poly([(0.08, 0.50), (0.49, 0.53), (0.49, 0.93), (0.10, 0.90)])
    rp = poly([(0.51, 0.53), (0.92, 0.50), (0.90, 0.90), (0.51, 0.93)])
    cv.shape(poly([(0.06, 0.52), (0.94, 0.52), (0.92, 0.95), (0.08, 0.95)]), '#1c2a5a', bevel=0.012, gloss=0.3, shadow=0.5, outline=0.6)
    for pm in (lp, rp):
        cv.shape(pm, vgrad('#fbf3e0', '#e2d4b4', 0.5, 0.93), bevel=0.01, gloss=0.2, shadow=0.15, outline=0.5)
    cv.mul(blur(rect(0.47, 0.52, 0.53, 0.93), 0.012), 0.3)
    # the forgetting curve, caught and lifted again and again (spaced review)
    ink = '#1e3ab8'
    curve = []
    lifts = []
    x, y = 0.13, 0.60
    for k, seg in enumerate((0.13, 0.17, 0.22, 0.24)):
        xs = np.linspace(x, x + seg, 14)
        tau = 0.06 + 0.05 * k
        for xx in xs:
            curve.append((xx, y + (0.86 - y) * (1 - math.exp(-(xx - x) / tau)) * (0.55 - 0.1 * k)))
        x = xs[-1]
        yb = curve[-1][1]
        lifts.append((x, yb))
        y = 0.60 + 0.015 * k
        curve.append((x, y))
    cv.over(ink, lines([curve], mw(0.016, 0.008)) * 0.9)
    for (x, yb) in lifts[:-1]:
        cv.shape(poly([(x - 0.022, yb - 0.035), (x, yb - 0.075), (x + 0.022, yb - 0.035)]), '#e8b030', bevel=0.006, gloss=0.6, shadow=0.15, outline=0.5)
    mark(cv, 'academy')
    return fin(cv, 'steel')


@reg
def hz_stellar_lyceum():
    cv = Canvas(9114)
    K.space(cv, '#04050e', nstars=60)
    # the Sun half veiled by a ring of collectors
    sun(cv, 0.80, 0.24, 0.12, size=0.14)
    veil = rot(sub(ell(0.80, 0.24, 0.22, 0.07), ell(0.80, 0.24, 0.18, 0.045)), 18, 0.80, 0.24)
    cv.mul(veil * rot(band(0.24, 2), 18, 0.80, 0.24), 0.75)
    ds = []
    for a in np.linspace(0, 2 * math.pi, 46, endpoint=False):
        ds.append((0.80 + 0.20 * math.cos(a), 0.24 + 0.058 * math.sin(a), mw(0.008, 0.004)))
    dm = rot(dots(ds), 18, 0.80, 0.24)
    cv.add('#ffe8a0', dm * 0.85)
    # threads of light to distant habitats
    for (hx, hy) in ((0.12, 0.18), (0.22, 0.40), (0.30, 0.10)):
        cv.add('#9ab8ff', line([(0.44, 0.56), (hx, hy)], mw(0.006, 0.003), soft=1.0) * 0.6)
        mini_hab(cv, hx, hy, 0.022, 'sphere')
    # the floating lyceum: rock base, stylobate, columns, pediment
    cx, base = 0.46, 0.70
    cv.shape(poly([(cx - 0.30, base + 0.02), (cx + 0.30, base + 0.02), (cx + 0.12, base + 0.20), (cx - 0.02, base + 0.24), (cx - 0.16, base + 0.16)]),
             '#6a6058', bevel=0.03, gloss=0.2, shadow=0, outline=0.6)
    cv.shape(rect(cx - 0.32, base - 0.04, cx + 0.32, base + 0.025), '#f2efe6', bevel=0.012, gloss=0.4, shadow=0.3, outline=0.6)
    cv.glow(rect(cx - 0.24, base - 0.30, cx + 0.24, base - 0.04), '#3a64f0', 0.05, 0.7)
    cv.over('#1a2a6a', rect(cx - 0.25, base - 0.30, cx + 0.25, base - 0.04))
    cv.add('#3a64f0', rect(cx - 0.25, base - 0.30, cx + 0.25, base - 0.04) * 0.4)
    colm = rects([(cx - 0.26 + i * 0.1, base - 0.30, cx - 0.21 + i * 0.1, base - 0.04) for i in range(6)])
    cv.shape(colm, '#f6f2e8', bevel=0.012, gloss=0.5, shadow=0.35, outline=0.6)
    cv.shape(rect(cx - 0.30, base - 0.36, cx + 0.30, base - 0.30), '#f2efe6', bevel=0.01, gloss=0.4, shadow=0.3, outline=0.6)
    cv.shape(poly([(cx - 0.31, base - 0.36), (cx + 0.31, base - 0.36), (cx, base - 0.47)]), '#f6f2e8', bevel=0.014, gloss=0.5, shadow=0.3, outline=0.6)
    cv.over('#e8b830', poly([(cx - 0.22, base - 0.375), (cx + 0.22, base - 0.375), (cx, base - 0.44)]) * 0.75)
    mark(cv, 'academy')
    return fin(cv, 'steel')


# ============================================================== BG: SHIPYARD LINE (cyan)
@reg
def hz_maglev_hull_cradles():
    cv = Canvas(9121)
    cv.fill(vgrad('#0a1016', '#1e2a36'))
    # floor in perspective
    fl = band(0.70, 1.1)
    cv.over(vgrad('#2a3440', '#141a22', 0.70, 1.0), fl)
    gl = [((0.5 + (0.5 - 0.0) * 0.0 + k * 0.06, 0.70), (0.5 + k * 0.30, 1.05)) for k in range(-6, 7)]
    cv.add('#3a5060', lines(gl, mw(0.006, 0.003)) * fl * 0.6)
    # ribbed hall wall
    cv.add('#24323e', lines([((x, 0.0), (x, 0.70)) for x in np.arange(0.06, 1.0, 0.12)], mw(0.014, 0.008)) * 0.6)
    # a row of glowing ring coils
    xs = [0.18, 0.34, 0.50, 0.66, 0.82]
    for x in xs:
        rm = ring(x, 0.62, 0.05, 0.10, mw(0.024, 0.013))
        cv.glow(rm, '#18d8f0', 0.03, 0.8)
        cv.shape(rm, agrad('#c8f8ff', '#108aa8', 30), bevel=0.008, gloss=0.6, shadow=0.3, outline=0.55)
        cv.shape(rect(x - 0.025, 0.70, x + 0.025, 0.76), '#4a5868', bevel=0.006, gloss=0.3, shadow=0.3, outline=0.55)
    # the hull floating a hand's breadth above, lit cyan from below
    hm = capsule(0.47, 0.425, 0.74, 0.15, 0.0, 0.55)
    cv.shape(hm, cyl_col('#f2f4f8', 0.47, 0.425, 0, 0.15, -1, 0.35), bevel=0.012, gloss=0.5, shadow=0.0, outline=0.6, grad=0)
    cv.add('#3ae0ff', hm * blur(band(0.46, 0.51), 0.02) * 0.6)
    cv.over('#18c6dc', rect(0.14, 0.415, 0.80, 0.432) * hm * 0.85)
    cv.add('#7ff0ff', blur(band(0.505, 0.515) * rect(0.12, 0, 0.86, 1), 0.008) * 0.8)
    # riggers in work suits
    person(cv, 0.08, 0.92, 0.26, 1, body='#f0a030', hair=None, arm=(120, 150))
    person(cv, 0.62, 0.95, 0.24, -1, body='#f0a030', hair=None, arm=(140, 160))
    mark(cv, 'shipyard')
    return fin(cv, 'steel')


def edge(m, w):
    k = max(2, int(w * U))
    return np.clip(m - ndi.minimum_filter(m, size=k), 0, 1)


@reg
def hz_evolved_hull_design_bureau():
    cv = Canvas(9122)
    cv.fill(vgrad('#1a1e24', '#0c0e12'))
    scr = rrect(0.08, 0.07, 0.92, 0.86, 0.025)
    cv.shape(sub(rrect(0.06, 0.05, 0.94, 0.88, 0.03), scr), '#3a4250', bevel=0.012, gloss=0.4, shadow=0.4, outline=0.6)
    cv.over(vgrad('#26323a', '#1a242a', 0.07, 0.86), scr)
    cv.add('#18c6dc', np.clip(rrect(0.06, 0.05, 0.94, 0.88, 0.03) - rrect(0.065, 0.055, 0.935, 0.875, 0.03), 0, 1) * 0.9)
    grid = lines([((x, 0.07), (x, 0.86)) for x in np.arange(0.12, 0.92, 0.06)] + [((0.08, y), (0.92, y)) for y in np.arange(0.11, 0.86, 0.06)], mw(0.004, 0.002))
    cv.add('#3a5a5a', grid * scr * 0.35)
    g = '#5aff8a'
    W_ = mw(0.012, 0.006)
    # generations of hull outlines: from a plain capsule to an oddly branched hull
    rows = [[(0.50, 0.15)], [(0.30, 0.33), (0.70, 0.33)], [(0.18, 0.51), (0.42, 0.51), (0.66, 0.51), (0.86, 0.51)]]
    links = [((0.50, 0.19), (0.30, 0.29)), ((0.50, 0.19), (0.70, 0.29)), ((0.30, 0.37), (0.18, 0.47)), ((0.30, 0.37), (0.42, 0.47)),
             ((0.70, 0.37), (0.66, 0.47)), ((0.70, 0.37), (0.86, 0.47)), ((0.42, 0.55), (0.50, 0.66))]
    cv.add(g, lines(links, mw(0.008, 0.004)) * 0.5)
    for gi, row in enumerate(rows):
        for (x, y) in row:
            L = 0.15
            m = capsule(x, y, L, 0.045 + 0.008 * gi, 0, 0.6)
            if gi >= 1:
                m = union(m, line([(x - 0.02, y), (x - 0.05, y - 0.03 - 0.01 * gi)], 0.012), line([(x - 0.02, y), (x - 0.05, y + 0.03 + 0.01 * gi)], 0.012))
            if gi >= 2:
                m = union(m, ell(x - 0.06, y - 0.045, 0.015), ell(x - 0.06, y + 0.045, 0.015))
            cv.add(g, edge(m, W_) * 0.75)
    # the finished, oddly branched hull glows at the bottom
    fx, fy = 0.50, 0.73
    fm = union(capsule(fx, fy, 0.34, 0.07, 0, 0.6),
               lines([((fx - 0.06, fy), (fx - 0.14, fy - 0.08)), ((fx - 0.06, fy), (fx - 0.14, fy + 0.08)), ((fx + 0.02, fy), (fx - 0.04, fy - 0.09)),
                      ((fx + 0.02, fy), (fx - 0.04, fy + 0.09))], 0.016),
               ells([(fx - 0.15, fy - 0.09, 0.025, 0.025), (fx - 0.15, fy + 0.09, 0.025, 0.025), (fx - 0.045, fy - 0.10, 0.018, 0.018), (fx - 0.045, fy + 0.10, 0.018, 0.018)]))
    cv.glow(fm, g, 0.04, 0.8)
    cv.shape(fm, agrad('#d8ffe0', '#2aa860', 60), bevel=0.012, gloss=0.6, shadow=0.2, outline=0.55)
    mark(cv, 'shipyard')
    return fin(cv, 'steel')


@reg
def hz_light_sail_loft():
    cv = Canvas(9123)
    vx, vy = 0.5, 0.30
    cv.fill(vgrad('#2a2e36', '#14161c'))
    # far window: the Sun and a statite sail hanging bright before it
    win = rect(0.38, 0.17, 0.62, 0.38)
    cv.over('#03040a', win)
    wall_stars(cv, win, 10)
    sun(cv, 0.575, 0.21, 0.035, size=0.06)
    cv.shape(rot(rect(0.44, 0.25, 0.52, 0.33), 30, 0.48, 0.29) * win, '#fff4d0', bevel=0.004, gloss=0.8, shadow=0, outline=0.3)
    cv.shape(sub(rect(0.36, 0.15, 0.64, 0.40), win), '#4a505a', bevel=0.008, gloss=0.3, shadow=0, outline=0.5)
    # hall walls converging and the ceiling light strips
    for sg in (-1, 1):
        cv.shape(poly([(0.5 + sg * 0.14, 0.15), (0.5 + sg * 0.80, -0.2), (0.5 + sg * 0.80, 1.2), (0.5 + sg * 0.14, 0.40)]), '#3a3e48', bevel=0, shadow=0, outline=0.4)
        cv.add('#d8f4ff', line([(0.5 + sg * 0.10, 0.16), (0.5 + sg * 0.55, -0.05)], mw(0.014, 0.008)) * 0.6)
    # the vast silver film on the floor, seams running to the window
    film = poly([(0.36, 0.42), (0.64, 0.42), (1.2, 1.1), (-0.2, 1.1)])
    n = noise(cv.rng, 6, 3)
    sil = np.clip(vgrad('#8a929e', '#e8eef6', 0.42, 1.0) * (0.75 + 0.5 * n[..., None]), 0, 1)
    cv.over(sil, film)
    cv.add('#ffffff', film * np.clip((n - 0.55) * 4, 0, 1) * 0.6)
    cv.add('#fff0c0', film * blur(poly([(0.47, 0.42), (0.53, 0.42), (0.62, 1.1), (0.38, 1.1)]), 0.03) * 0.35)
    seams = lines([((0.5 + k * 0.045, 0.42), (0.5 + k * 0.30, 1.1)) for k in (-2, -1, 1, 2)], mw(0.008, 0.004))
    cv.over('#18a8c0', seams * film * 0.75)
    # sailmakers kneeling along the seams
    for (x, b, s) in ((0.30, 0.74, 0.16), (0.66, 0.66, 0.13), (0.42, 0.56, 0.10)):
        m, hand, (hx, hy), hr = fig(x, b, s, 1, arm=(110, 150), lean=0.8)
        m = m * (YN < b - s * 0.25)
        cv.shape(m, '#2a3a48', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.6)
        cv.shape(ell(x, b - s * 0.18, s * 0.17, s * 0.09), '#2a3a48', bevel=0.004, gloss=0.2, shadow=0, outline=0.6)
    mark(cv, 'shipyard')
    return fin(cv, 'steel')


@reg
def hz_series_hull_line():
    cv = Canvas(9124)
    K.space(cv, '#060810', nstars=50)
    K.planet(cv, 0.86, 0.86, 0.30, 'moon', light=(-0.7, -0.5))
    # long gantry along the row
    p0, p1 = (0.06, 0.86), (0.96, 0.18)
    cv.shape(truss(p0, p1, 0.035, 12, mw(0.011, 0.006)), '#6a727e', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.55, ow=mw(0.007, 0.004))
    for i, t in enumerate((0.10, 0.30, 0.50, 0.70)):
        x, y = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
        s = 1.0 - 0.18 * i
        L, D = 0.22 * s, 0.07 * s
        cy = y - 0.075 * s
        # open cradle: U-frame
        cr = lines([((x - L * 0.45, cy - D * 0.9), (x - L * 0.45, cy + D * 0.8), (x + L * 0.45, cy + D * 0.8), (x + L * 0.45, cy - D * 0.9))], mw(0.012, 0.007))
        cv.shape(cr, '#8a929e', bevel=0.004, gloss=0.3, shadow=0.25, outline=0.55, ow=mw(0.007, 0.004))
        hm = capsule(x, cy, L, D, -37, 0.5)
        frac = (i + 1) / 4.0
        lu, lv = local(x, cy, -37)
        plated = hm * smooth((frac - 0.5) * L - lu, -0.004, 0.004) if i < 3 else hm
        ribs = edge(hm, mw(0.012, 0.006))
        for k in range(1, 6):
            ribs = union(ribs, hm * np.clip(1 - np.abs(lu - (-L / 2 + L * k / 6)) / mw(0.006, 0.003), 0, 1))
        cv.over('#9aa4b0', ribs * 0.9)
        cv.shape(plated, cyl_col('#e8ecf0', x, cy, -37, D, -1, 0.35), bevel=0.006, gloss=0.4, shadow=0.2, outline=0.55, grad=0)
        cv.glow(ell(x - L * 0.45, cy - D, 0.008), '#ffb040', 0.02, 0.9)
        cv.add('#ffe0a0', ell(x - L * 0.45, cy - D, mw(0.010, 0.005)))
    # the finished ship departs at the upper right
    hx, hy = 0.84, 0.12
    flare(cv, hx - 0.07 * math.cos(math.radians(37)), hy + 0.07 * math.sin(math.radians(37)), 143, 0.14, 0.022, '#40e8ff')
    hm = capsule(hx, hy, 0.16, 0.055, 37, 0.5)
    cv.shape(hm, cyl_col('#f4f6fa', hx, hy, 37, 0.055, -1, 0.35), bevel=0.006, gloss=0.5, shadow=0.2, outline=0.6, grad=0)
    cv.over('#18c6dc', hm * np.clip(1 - np.abs(local(hx, hy, 37)[1]) / 0.008, 0, 1) * 0.9)
    mark(cv, 'shipyard')
    return fin(cv, 'steel')


# ============================================================== BG: GRANARY LINE (gold)
def hab_sky(cv, top='#9ec8f0', bottom='#e8f0f8', far='#7aa860', strip=0.10, y1=0.6):
    """Daylit habitat sky: far side of the habitat overhead (land upside down) and a bright light strip."""
    cv.fill(vgrad(top, bottom, 0.0, y1))
    n = noise(cv.rng, 14, 2)
    cv.over(np.clip(C(far) * (0.8 + 0.4 * n[..., None]), 0, 1), band(-0.1, strip - 0.03) * 0.7)
    cv.add('#fffef0', blur(band(strip - 0.015, strip), 0.006) * 0.9)
    cv.glow(band(strip - 0.015, strip), '#fff8d8', 0.03, 0.4)


@reg
def hz_grown_root_terraces():
    cv = Canvas(9131)
    hab_sky(cv, '#a8c8e8', '#f0eedc', '#8aa868', 0.09)
    curve = 1.3
    rng = cv.rng
    tiers = [0.36, 0.48, 0.61, 0.75, 0.90]
    for i, yb in enumerate(tiers):
        topm = blur((YN > yb - curve * (XN - 0.5) ** 2).astype(np.float32), 0.002)
        # root wall (front face of the step above)
        wall = topm * (YN < yb + 0.055 - curve * (XN - 0.5) ** 2)
        crop = '#e8c040' if i % 2 else '#5ab040'
        cv.shape(topm, np.clip(C(crop) * (0.85 + 0.3 * noise(rng, 30, 2)[..., None]), 0, 1), bevel=0, shadow=0.3, outline=0.5, grad=0)
        cv.over('#6a4426', wall * 0.95)
        rl = []
        for k in range(26):
            x0 = -0.2 + k * 0.06 + rng.random() * 0.03
            y0 = yb - curve * (x0 - 0.5) ** 2
            rl.append(((x0, y0 + 0.002), (x0 + 0.02, y0 + 0.03), (x0 - 0.01, y0 + 0.055)))
            rl.append(((x0, y0 + 0.02), (x0 + 0.05, y0 + 0.025), (x0 + 0.06, y0 + 0.04)))
        cv.over('#a87a48', lines(rl, mw(0.010, 0.005)) * wall * 0.8)
        cv.mul(lines(rl, mw(0.004, 0.002)) * wall, 0.3)
    # water trickling down channels between the terraces
    for xc in (0.30, 0.66):
        pts = []
        for yb in tiers:
            y0 = yb - curve * (xc - 0.5) ** 2
            pts += [(xc, y0 - 0.005), (xc + 0.004, y0 + 0.06)]
        wm = line(pts, mw(0.020, 0.010))
        cv.glow(wm, '#9ae0ff', 0.01, 0.5)
        cv.shape(wm, '#5ac0f0', bevel=0.004, gloss=0.8, shadow=0, outline=0.4, ow=0.005)
    mark(cv, 'granary')
    return fin(cv, 'steel')


def vial(cv, x, y, s, liquid):
    cv.shape(line([(x, y - s * 0.9), (x, y - s * 0.45)], mw(0.006, 0.003)), '#5a4030', bevel=0, shadow=0, outline=0.3, ow=0.004)
    body = union(ell(x, y, s * 0.33, s * 0.38), rect(x - s * 0.1, y - s * 0.55, x + s * 0.1, y - s * 0.2))
    cv.shape(body, '#e8f4f8', bevel=s * 0.12, gloss=0.8, shadow=0.25, outline=0.55, ow=mw(0.007, 0.004))
    cv.over(liquid, ell(x, y + s * 0.06, s * 0.27, s * 0.28) * 0.9)
    cv.add('#ffffff', ell(x - s * 0.12, y - s * 0.1, s * 0.07, s * 0.12) * 0.7)


@reg
def hz_phytochemical_orchards():
    cv = Canvas(9132)
    hab_sky(cv, '#b0d4f0', '#f6f2e0', '#7aa058', 0.08)
    base, curve = 0.74, 1.0
    gm = blur((YN > base - curve * (XN - 0.5) ** 2).astype(np.float32), 0.002)
    cv.shape(gm, np.clip(vgrad('#8ac860', '#4a8a3a', 0.4, 1.0) * (0.9 + 0.2 * noise(cv.rng, 12, 2)[..., None]), 0, 1), bevel=0, shadow=0, outline=0.4, grad=0)
    # a small tree far off, and the big tree in front
    K.tree(cv, 0.86, base - curve * 0.36 ** 2 + 0.02, 0.24, leaf='#3f8a3c')
    tx, tb = 0.40, 0.82
    cv.shape(line([(tx, tb), (tx - 0.01, tb - 0.30)], 0.05), '#6a4a2a', bevel=0.015, gloss=0.3, shadow=0.3, outline=0.6)
    can = union(ell(tx, 0.34, 0.30, 0.20), ell(tx - 0.20, 0.42, 0.14, 0.12), ell(tx + 0.20, 0.42, 0.14, 0.12))
    cv.shape(can, agrad('#6ac050', '#2a6a2a', 60), bevel=0.05, depth=1.2, gloss=0.3, shadow=0.35, outline=0.6)
    tex(cv, can, 0.12, 30)
    for (x, y) in ((0.24, 0.40), (0.52, 0.30), (0.34, 0.24)):
        cv.shape(ell(x, y, 0.028), '#f0a030', bevel=0.012, gloss=0.7, shadow=0.25, outline=0.55)
    for (x, y, c) in ((0.30, 0.50, '#a050e0'), (0.47, 0.52, '#f0b020'), (0.58, 0.47, '#c040c0'), (0.18, 0.50, '#e88a20')):
        vial(cv, x, y, 0.09, c)
    # gardener with a basket of vials
    person(cv, 0.70, 0.90, 0.34, -1, body='#e8c040', hair='#4a2a1a', arm=(60, 90))
    bk = poly([(0.56, 0.66), (0.66, 0.66), (0.645, 0.73), (0.575, 0.73)])
    cv.shape(bk, '#b88a4a', bevel=0.01, gloss=0.3, shadow=0.3, outline=0.6)
    cv.shape(ells([(0.585, 0.655, 0.014, 0.014), (0.61, 0.65, 0.014, 0.014), (0.635, 0.655, 0.014, 0.014)]), '#a050e0', bevel=0.006, gloss=0.7, shadow=0, outline=0.5)
    mark(cv, 'granary')
    return fin(cv, 'steel')


@reg
def hz_living_larder():
    cv = Canvas(9133)
    cv.fill(vgrad('#0c2a2a', '#06181a'))
    # cavern walls of living green tissue
    cav = union(ell(0.5, 0.64, 0.42, 0.58) * band(-1, 0.64), rect(0.08, 0.64, 0.92, 1.1))
    n = noise(cv.rng, 12, 3)
    tissue = np.clip(mix('#2a9a4a', '#8af098', 0.5) * (0.6 + 0.9 * n[..., None]), 0, 1)
    cv.over(tissue, sub(band(-1, 1.1), cav))
    cv.over(vgrad('#123a3a', '#0a2224', 0.0, 1.0), cav)
    cv.add('#c8ffb0', sub(band(-1, 1.1), cav) * np.clip((n - 0.58) * 4, 0, 1) * 0.5)
    wallm = sub(band(-1, 1.1), cav)
    vs = []
    for k in range(14):
        x0, y0 = cv.rng.random() * 1.6 - 0.3, cv.rng.random()
        vs.append([(x0, y0), (x0 + 0.05 * (cv.rng.random() - 0.5), y0 + 0.08), (x0 + 0.08 * (cv.rng.random() - 0.5), y0 + 0.16)])
    cv.mul(lines(vs, mw(0.012, 0.006)) * wallm, 0.45)
    bl = dots([(x, y, 0.016 + 0.02 * r) for (x, y, r) in zip(cv.rng.random(70) * 1.6 - 0.3, cv.rng.random(70), cv.rng.random(70))])
    cv.shape(bl * wallm, '#6ae080', bevel=0.012, gloss=0.7, shadow=0.25, outline=0.5, ow=0.006)
    cv.glow(bl * wallm, '#9affa0', 0.01, 0.3)
    cv.mul(np.clip(blur(cav, 0.03) - cav, 0, 1), 0.6)
    # the fish tank at the back
    tk = rrect(0.30, 0.16, 0.70, 0.48, 0.03)
    cv.shape(tk, vgrad('#2ac0c8', '#0a5a6a', 0.16, 0.48), bevel=0.012, gloss=0.8, shadow=0.4, outline=0.65)
    for (x, y, d) in ((0.42, 0.28, 1), (0.56, 0.36, -1), (0.48, 0.40, 1), (0.60, 0.24, -1)):
        fish = union(ell(x, y, 0.035, 0.016), poly([(x - d * 0.03, y), (x - d * 0.055, y - 0.018), (x - d * 0.055, y + 0.018)]))
        cv.shape(fish, '#ff9a3a', bevel=0.006, gloss=0.6, shadow=0, outline=0.45, ow=0.005)
    cv.add('#ffffff', rect(0.33, 0.18, 0.36, 0.46) * 0.15)
    # racks of dormant seedlings under soft light
    for sx in (0.04, 0.78):
        for k in range(3):
            y = 0.30 + k * 0.14
            cv.shape(rect(sx, y, sx + 0.18, y + 0.018), '#6a7a7a', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.5)
            cv.glow(rect(sx + 0.02, y - 0.06, sx + 0.16, y - 0.05), '#c8a0ff', 0.02, 0.4)
            sp = [((sx + 0.025 + j * 0.035, y), (sx + 0.025 + j * 0.035, y - 0.035)) for j in range(5)]
            cv.over('#8ae070', lines(sp, mw(0.012, 0.006)) * 0.95)
    # baskets of fresh produce at the front
    for (x, w, cols) in ((0.26, 0.20, ('#f07a20', '#e8b030', '#f05a30')), (0.56, 0.22, ('#5ac040', '#c83a2a', '#f0a030'))):
        heap = ells([(x - w * 0.25, 0.80, 0.035, 0.035), (x, 0.785, 0.037, 0.037), (x + w * 0.25, 0.80, 0.035, 0.035), (x - w * 0.12, 0.77, 0.03, 0.03), (x + w * 0.12, 0.77, 0.03, 0.03)])
        cv.shape(heap, cols[0], bevel=0.015, gloss=0.6, shadow=0.3, outline=0.55)
        cv.shape(ells([(x, 0.785, 0.037, 0.037), (x + w * 0.12, 0.77, 0.03, 0.03)]), cols[1], bevel=0.015, gloss=0.6, shadow=0, outline=0.55)
        cv.shape(ell(x - w * 0.12, 0.77, 0.03), cols[2], bevel=0.012, gloss=0.6, shadow=0, outline=0.55)
        bm = poly([(x - w / 2, 0.80), (x + w / 2, 0.80), (x + w * 0.4, 0.92), (x - w * 0.4, 0.92)])
        cv.shape(bm, '#c8964a', bevel=0.012, gloss=0.3, shadow=0.4, outline=0.6)
        cv.mul(lines([((x - w / 2, 0.84), (x + w / 2, 0.84)), ((x - w / 2, 0.88), (x + w / 2, 0.88))], mw(0.006, 0.003)) * bm, 0.35)
    mark(cv, 'granary')
    return fin(cv, 'steel')


@reg
def hz_closed_loop_granary():
    cv = Canvas(9134)
    K.space(cv, '#060c1c', nstars=50)
    K.planet(cv, 0.14, 0.16, 0.08, 'earth')
    cx, y0, y1, r = 0.42, 0.12, 0.86, 0.19
    ry = 0.05
    body = union(rect(cx - r, y0, cx + r, y1), ell(cx, y1, r, ry), ell(cx, y0, r, ry))
    cv.over('#0a2a3a', body * 0.85)
    # stacked farm terraces inside
    for k in range(7):
        y = y0 + 0.07 + k * 0.105
        disc = ell(cx, y, r * 0.95, ry * 0.9)
        cv.shape(disc, '#e8c040' if k % 2 else '#5ab848', bevel=0.012, gloss=0.3, shadow=0.25, outline=0.5)
        cv.shape(rect(cx - r * 0.95, y, cx + r * 0.95, y + 0.022) * body, '#6a7a86', bevel=0.004, gloss=0.3, shadow=0, outline=0.4)
        cv.glow(ell(cx, y - 0.03, r * 0.7, 0.01), '#fff0a0', 0.02, 0.35)
    # glass wall with reflections
    cv.add('#bfe8ff', body * hgrad('#ffffff', '#000000', cx - r, cx - r * 0.3)[..., 0] * 0.35)
    cv.add('#bfe8ff', np.clip(body - shift(body, 0.012, 0), 0, 1) * 0.6)
    cv.shape(ring(cx, y0, r, ry, mw(0.018, 0.01)), '#c8d4dc', bevel=0.004, gloss=0.6, shadow=0, outline=0.5)
    cv.shape(arc(cx, y1, r, ry, 0, 180, mw(0.018, 0.01)), '#c8d4dc', bevel=0.004, gloss=0.6, shadow=0, outline=0.5)
    # the loop: a pipe from the base back round to the top, water running along it
    loop = [(cx + r * 0.7, y1 + 0.03), (0.80, y1 + 0.04), (0.90, 0.62), (0.90, 0.36), (0.80, y0 - 0.04), (cx + r * 0.7, y0 - 0.02)]
    from icons_r3_oh import bez as bez3
    path = bez3(loop[0], (0.98, y1 + 0.10), (0.98, y0 - 0.10), loop[-1], 40)
    pm = line(path, mw(0.04, 0.025))
    cv.shape(pm, '#8a98a6', bevel=0.012, gloss=0.6, shadow=0.35, outline=0.6)
    ds = [(path[i][0], path[i][1], mw(0.011, 0.006)) for i in range(2, 38, 4)]
    wd = dots(ds)
    cv.glow(wd, '#5ad0ff', 0.01, 0.7)
    cv.add('#c8f0ff', wd)
    ax, ay = path[20]
    bx, by = path[23]
    ang = math.atan2(by - ay, bx - ax)
    tip = (bx + math.cos(ang) * 0.03, by + math.sin(ang) * 0.03)
    cv.shape(poly([tip, (bx + math.cos(ang + 2.4) * 0.04, by + math.sin(ang + 2.4) * 0.04), (bx + math.cos(ang - 2.4) * 0.04, by + math.sin(ang - 2.4) * 0.04)]),
             '#5ad0ff', bevel=0.006, gloss=0.7, shadow=0.2, outline=0.5)
    mark(cv, 'granary')
    return fin(cv, 'steel')


# ============================================================== BG: FREE PORT LINE (red)
@reg
def hz_vacuum_freight_tube():
    cv = Canvas(9141)
    K.space(cv, '#04081a', nstars=60)
    K.planet(cv, 0.84, 0.16, 0.07, 'earth')
    # the habitat hull: a huge curved surface in the lower left
    hx, hy, hr = -0.05, 1.25, 0.90
    hull = ell(hx, hy, hr)
    cv.shape(hull, sph('#d8dce2', hx, hy, hr, (-0.2, -0.9), 0.15, 0.3, 10), bevel=0, shadow=0, outline=0.6, grad=0)
    pl = Z()
    for k in range(1, 9):
        pl = union(pl, arc(hx, hy, hr * (1 - k * 0.06), hr * (1 - k * 0.06), 240, 360, mw(0.006, 0.003)))
    for a in range(250, 360, 9):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        pl = union(pl, line([(hx + hr * ca, hy + hr * sa), (hx + hr * 0.5 * ca, hy + hr * 0.5 * sa)], mw(0.006, 0.003)))
    cv.mul(pl * hull, 0.3)
    # the tube follows the hull just above it, on short pylons
    tr = hr + 0.09
    for a in range(258, 360, 14):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        cv.shape(line([(hx + hr * ca, hy + hr * sa), (hx + (tr - 0.04) * ca, hy + (tr - 0.04) * sa)], mw(0.016, 0.009)), '#8a929c', bevel=0.004, gloss=0.3, shadow=0.2, outline=0.5)
    tube = ring(hx, hy, tr, tr, 0.085) * band(-1, 1.0)
    cv.over('#5a9ac8', tube * 0.35)
    # the capsule and its streak
    ac = 302
    cx_, cy_ = hx + tr * math.cos(math.radians(ac)), hy + tr * math.sin(math.radians(ac))
    streak = arc(hx, hy, tr, tr, 262, ac - 3, 0.05)
    d = np.sqrt((XN - cx_) ** 2 + (YN - cy_) ** 2)
    cv.add('#ffd070', blur(streak, 0.012) * np.clip(1 - d / 0.45, 0, 1) * 0.8)
    rr = ac + 90 - 360
    cap = rot(union(ell(cx_, cy_, 0.10, 0.032), ell(cx_ + 0.07, cy_, 0.06, 0.026)), -rr, cx_, cy_)
    cv.glow(cap, '#ffc040', 0.03, 0.6)
    cv.shape(cap, agrad('#fff0b0', '#b07a18', 60), bevel=0.014, gloss=0.8, shadow=0.2, outline=0.6)
    cv.over('#e8382c', cap * rot(rect(cx_ + 0.05, cy_ - 0.05, cx_ + 0.07, cy_ + 0.05), -rr, cx_, cy_) * 0.9)
    edges = np.clip(ring(hx, hy, tr - 0.042, tr - 0.042, mw(0.014, 0.007)) + ring(hx, hy, tr + 0.042, tr + 0.042, mw(0.014, 0.007)), 0, 1) * band(-1, 1.0)
    cv.add('#e8f6ff', edges * 0.85)
    cv.add('#ffffff', ring(hx, hy, tr + 0.022, tr + 0.022, mw(0.008, 0.004)) * band(-1, 1.0) * 0.45)
    # red marker lights along the tube
    for a in range(262, 360, 12):
        x, y = hx + (tr + 0.042) * math.cos(math.radians(a)), hy + (tr + 0.042) * math.sin(math.radians(a))
        glowdot(cv, x, y, mw(0.009, 0.005), '#ff3a2a', 3.0, 0.8)
    mark(cv, 'free_port')
    return fin(cv, 'steel')


@reg
def hz_colonists_outfitters():
    cv = Canvas(9142)
    cv.fill(vgrad('#5a3a24', '#2e1e14'))
    # shelves and a porthole on the back wall
    for y in (0.20, 0.36):
        cv.shape(rect(0.04, y, 0.62, y + 0.02), '#7a5030', bevel=0.004, gloss=0.3, shadow=0.35, outline=0.5)
        for k in range(6):
            x = 0.07 + k * 0.09
            cv.shape(rect(x, y - 0.07, x + 0.07, y), ['#b8a878', '#8a7a5a', '#c8b488'][k % 3], bevel=0.008, gloss=0.2, shadow=0.2, outline=0.5)
    pw = ell(0.82, 0.24, 0.11)
    cv.over('#02040e', pw)
    wall_stars(cv, pw, 14)
    K.planet(cv, 0.86, 0.29, 0.04, 'mars')
    cv.shape(ring(0.82, 0.24, 0.11, 0.11, 0.025), '#b08a4a', bevel=0.01, gloss=0.6, shadow=0.35, outline=0.6)
    # the counter, bundles, a folded pressure suit with helmet
    cv.shape(rect(XMIN - 0.1, 0.62, XMAX + 0.1, 1.1), vgrad('#a8743c', '#5a3a1e', 0.62, 1.0), bevel=0.014, gloss=0.4, shadow=0.45, outline=0.6)
    cv.over('#d89a54', band(0.62, 0.645) * 0.8)
    for (x, y, w, h) in ((0.10, 0.46, 0.18, 0.16), (0.28, 0.50, 0.15, 0.12), (0.18, 0.37, 0.13, 0.10)):
        b = rrect(x, y, x + w, y + h, 0.03)
        cv.shape(b, '#c8b07a', bevel=0.02, gloss=0.2, shadow=0.4, outline=0.6)
        cv.over('#e8382c', b * union(rect(x + w * 0.25, y, x + w * 0.33, y + h), rect(x + w * 0.67, y, x + w * 0.75, y + h)) * 0.9)
    cv.shape(rrect(0.46, 0.52, 0.66, 0.62, 0.02), '#e8ecf0', bevel=0.02, gloss=0.4, shadow=0.4, outline=0.6)
    cv.shape(ell(0.56, 0.46, 0.07, 0.065), '#f0f2f4', bevel=0.025, gloss=0.6, shadow=0.35, outline=0.6)
    cv.shape(ell(0.57, 0.465, 0.045, 0.035), agrad('#ffd060', '#7a4a10', 50), bevel=0.01, gloss=0.9, shadow=0, outline=0.5)
    # settler with a long list, clerk at the scales
    person(cv, 0.14, 1.02, 0.42, 1, body='#4a6a8a', hair='#2a1a10', arm=(70, 110))
    lst = poly([(0.20, 0.70), (0.27, 0.69), (0.29, 0.96), (0.22, 0.97)])
    cv.shape(lst, '#f6eedc', bevel=0.006, gloss=0.2, shadow=0.3, outline=0.55)
    cv.over('#6a5438', lines([((0.215, y), (0.27, y - 0.004)) for y in np.arange(0.73, 0.95, 0.03)], mw(0.006, 0.003)) * lst * 0.6)
    X.scales(cv, 0.76, 0.52, 0.30, '#d8a840')
    crates(cv, [(0.70, 0.555, 0.035)], '#a87a40')
    mark(cv, 'free_port')
    return fin(cv, 'steel')


def awning(cv, x0, x1, y, h, c1, c2, n=5):
    m = poly([(x0, y), (x1, y), (x1 + 0.02, y + h), (x0 - 0.02, y + h)])
    cv.shape(m, c1, bevel=0.01, gloss=0.4, shadow=0.35, outline=0.6)
    st = Z()
    for k in range(n):
        if k % 2:
            a = x0 + (x1 - x0) * k / n
            b = x0 + (x1 - x0) * (k + 1) / n
            st = union(st, poly([(a, y), (b, y), (b + 0.02 * (2 * (k + 1) / n - 1), y + h), (a + 0.02 * (2 * k / n - 1), y + h)]))
    cv.over(c2, st * m)
    sc = Z()
    for k in range(n):
        sc = union(sc, ell(x0 - 0.02 + (x1 - x0 + 0.04) * (k + 0.5) / n, y + h, (x1 - x0 + 0.04) / n / 2, 0.018))
    cv.shape(sc * band(y + h, 2), c1, bevel=0.006, gloss=0.3, shadow=0.2, outline=0.5)


@reg
def hz_swarm_rotation_fair():
    cv = Canvas(9143)
    cv.fill(vgrad('#14204a', '#2a2050'))
    # window on the glittering swarm round the Sun
    wm = rect(0.48, 0.06, 0.94, 0.36)
    cv.over('#02030a', wm)
    sun(cv, 0.71, 0.21, 0.035, size=0.05)
    gl = []
    rng = cv.rng
    for _ in range(70):
        a = rng.random() * 2 * math.pi
        rr = 0.06 + 0.16 * rng.random()
        gl.append((0.71 + rr * math.cos(a), 0.21 + rr * 0.55 * math.sin(a), mw(0.005, 0.003) * (1 + rng.random())))
    gm = dots(gl) * wm
    cv.glow(gm, '#ffd060', 0.006, 0.6)
    cv.add('#fff0b0', gm)
    cv.shape(sub(rect(0.46, 0.04, 0.96, 0.38), wm), '#3a3a5a', bevel=0.008, gloss=0.3, shadow=0.3, outline=0.55)
    # the big hatch, crews in tending suits arriving
    cv.shape(ell(0.20, 0.30, 0.15), '#6a6a80', bevel=0.02, gloss=0.5, shadow=0.4, outline=0.6)
    cv.over('#e8ecf0', ell(0.20, 0.30, 0.11) * 0.95)
    cv.add('#fff8e0', ell(0.20, 0.30, 0.11) * 0.3)
    for (x, s) in ((0.17, 0.17), (0.25, 0.15)):
        person(cv, x, 0.39, s, 1, body='#e8e8ec', skin='#c8d4e0', hair=None, arm=(40, 60))
    # pennants
    pen = []
    for k in range(9):
        x = 0.02 + k * 0.11
        pen.append([(x, 0.42), (x + 0.10, 0.42), (x + 0.05, 0.50)])
    pm = polys(pen)
    cv.shape(pm, '#e8382c', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.5)
    cv.over('#f2c22a', pm * polys(pen[1::2]) * 0.95)
    cv.over('#3a2a20', line([(XMIN, 0.42), (XMAX, 0.42)], mw(0.008, 0.004)))
    # stalls with striped awnings, and the crowd
    for (x0, x1, c1, c2) in ((0.02, 0.32, '#e8382c', '#f6efe0'), (0.36, 0.64, '#f2c22a', '#3a64f0'), (0.68, 0.98, '#e8382c', '#f2c22a')):
        cv.shape(rect(x0 + 0.02, 0.62, x1 - 0.02, 0.78), '#8a5a30', bevel=0.008, gloss=0.3, shadow=0.35, outline=0.6)
        cv.shape(ells([(x0 + 0.06 + k * 0.05, 0.62, 0.02, 0.018) for k in range(int((x1 - x0 - 0.06) / 0.05))]), ['#f07a20', '#5ac040', '#c84ae0'][int(x0 * 3)], bevel=0.008, gloss=0.6, shadow=0, outline=0.5)
        awning(cv, x0, x1, 0.53, 0.07, c1, c2)
    heads = []
    for k in range(13):
        x = 0.04 + k * 0.075 + (rng.random() - 0.5) * 0.02
        heads.append((x, 0.86 + (rng.random() - 0.5) * 0.03))
    for i, (x, y) in enumerate(heads):
        cv.shape(union(ell(x, y, 0.028), ell(x, y + 0.09, 0.045, 0.06)), ['#c86a4a', '#4a7ac8', '#e8c040', '#5aa050', '#a85ac0'][i % 5], bevel=0.012, gloss=0.3, shadow=0.3, outline=0.6)
        cv.shape(ell(x, y - 0.012, 0.024, 0.02), ['#2a1a10', '#8a5a2a', '#1a1a1a'][i % 3], bevel=0.006, gloss=0.2, shadow=0, outline=0.4)
    mark(cv, 'free_port')
    return fin(cv, 'steel')


@reg
def hz_commons_free_exchange():
    cv = Canvas(9144)
    K.space(cv, '#040a24', nstars=60)
    for (x, y, s, k) in ((0.18, 0.16, 0.03, 'wheel'), (0.80, 0.12, 0.025, 'cyl'), (0.62, 0.26, 0.018, 'sphere'), (0.30, 0.34, 0.02, 'sphere')):
        mini_hab(cv, x, y, s, k)
    # glass dome ribs
    dm = ell(0.5, 0.72, 0.62, 0.70) * band(-1, 0.72)
    rib = Z()
    for k in range(-4, 5):
        rib = union(rib, arc(0.5, 0.72, 0.62 * abs(k) / 4.0 + 0.002, 0.70, 180, 360, mw(0.010, 0.005)))
    for yy in (0.30, 0.48):
        hw = 0.62 * math.sqrt(max(0.0, 1 - ((0.72 - yy) / 0.70) ** 2))
        rib = union(rib, line([(0.5 - hw, yy), (0.5 + hw, yy)], mw(0.010, 0.005)))
    cv.add('#a8c8ff', dm * 0.06)
    cv.over('#c8d8f0', rib * dm * 0.7)
    # the trading floor and the Sun divided into shares
    cv.shape(ell(0.5, 0.80, 0.50, 0.17), vgrad('#e8e0cc', '#a89878', 0.63, 0.97), bevel=0.015, gloss=0.3, shadow=0.4, outline=0.6)
    cx, cy, rx, ry = 0.5, 0.74, 0.22, 0.085
    cv.glow(ell(cx, cy, rx, ry), '#ffc040', 0.06, 0.9)
    sd = ell(cx, cy, rx, ry)
    ang = np.degrees(np.arctan2((YN - cy) / ry, (XN - cx) / rx)) % 360
    sl = (np.floor(ang / 45) % 2)
    cv.over(np.clip(rgrad(cx, cy, rx, '#fffbe0', '#ffb020') * (0.8 + 0.25 * sl[..., None]), 0, 1), sd)
    cv.mul(sd * lines([((cx, cy), (cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)))) for a in range(0, 360, 45)], mw(0.008, 0.004)), 0.5)
    cv.shape(ring(cx, cy, rx, ry, mw(0.014, 0.008)), '#c8901a', bevel=0.004, gloss=0.6, shadow=0, outline=0.5)
    # traders round the disc
    for (x, b, s, d, c) in ((0.16, 0.86, 0.26, 1, '#e8382c'), (0.30, 0.70, 0.18, 1, '#3a64f0'), (0.72, 0.70, 0.18, -1, '#e8382c'), (0.66, 0.96, 0.26, -1, '#f2efe6')):
        person(cv, x, b, s, d, body=c, arm=(80, 100))
    mark(cv, 'free_port')
    return fin(cv, 'steel')


# ============================================================== BG: RETREAT LINE (violet)
@reg
def hz_hub_hermitage():
    cv = Canvas(9151)
    cv.fill(rgrad(0.5, 0.30, 0.8, '#2a1c5a', '#0a0818'))
    # the glowing axis, seen end-on, and the ring of cells round it
    cx, cy, R = 0.5, 0.30, 0.22
    cv.glow(ell(cx, cy, 0.03), '#d8c8ff', 0.08, 1.0)
    cv.add('#ffffff', ell(cx, cy, 0.022, soft=2.0))
    cv.add('#a890ff', ring(cx, cy, R, R * 0.55, mw(0.010, 0.005)) * 0.4)
    cells = []
    for k in range(10):
        a = 2 * math.pi * k / 10
        cells.append((cx + R * math.cos(a), cy + R * 0.55 * math.sin(a), math.sin(a)))
    cells.sort(key=lambda c: c[2])
    for (x, y, d) in cells:
        if d > 0.75:
            continue
        r = 0.05 * (1 + 0.25 * d)
        cv.add('#8a7ae0', line([(cx, cy), (x, y)], mw(0.008, 0.004)) * 0.35)
        ball(cv, x, y, r, '#c8c8d8')
        cv.add('#ffcf70', ell(x + r * 0.2, y + r * 0.1, r * 0.3) * 0.8)
    # one cell open: a writer floats at a tiny desk by lamplight before a round window of stars
    ox, oy, orr = 0.5, 0.70, 0.25
    cv.shape(ell(ox, oy, orr + 0.03), '#b8b8c8', bevel=0.03, gloss=0.6, shadow=0.5, outline=0.65)
    cv.over(rgrad(0.40, 0.72, 0.30, '#7a5a3a', '#2a1a20'), ell(ox, oy, orr))
    win = ell(0.60, 0.62, 0.09)
    cv.over('#04040e', win)
    wall_stars(cv, win, 14)
    cv.shape(ring(0.60, 0.62, 0.09, 0.09, 0.016), '#8a7a6a', bevel=0.006, gloss=0.4, shadow=0.2, outline=0.5)
    cv.shape(rot(rect(0.32, 0.76, 0.50, 0.79), 8, 0.41, 0.78), '#8a5a30', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.55)
    cv.glow(ell(0.36, 0.71, 0.02), '#ffc060', 0.08, 1.0)
    cv.shape(ell(0.36, 0.72, 0.018, 0.022), '#fff0b0', bevel=0.006, gloss=0.8, shadow=0, outline=0.4)
    m, hand, (hx, hy), hr = fig(0.47, 0.82, 0.22, -1, arm=(100, 140), lean=0.3)
    cv.shape(rot(m, 25, 0.47, 0.72), '#5a4ab0', bevel=0.008, gloss=0.3, shadow=0.3, outline=0.55)
    cv.add('#ffc060', rot(m, 25, 0.47, 0.72) * hgrad('#ffffff', '#000000', 0.38, 0.52)[..., 0] * 0.3)
    mark(cv, 'retreat')
    return fin(cv, 'steel')


@reg
def hz_cylinder_valley_preserve():
    cv = Canvas(9152)
    g = cyl_cast(cam=(0.0, -0.62), f=0.48, vx=0.5, vy=0.36, L=12.0)
    phi, z = g['phi'], g['z']
    t1 = ptex(cv.rng, g, 30, 30, 2.4, 0.9)
    t2 = ptex(cv.rng, g, 70, 50, 6.0, 0.7)
    meadow, wood, heather = C('#7ac050'), C('#1e5a24'), C('#a868d8')
    wm = smooth(t1 + 0.1 * np.sin(z * 7.0), 0.50, 0.58)[..., None]
    col = meadow * (1 - wm) + wood * wm
    hm = (smooth(t2, 0.66, 0.74) * (1 - wm[..., 0]))[..., None]
    col = col * (1 - hm) + heather * hm
    col = col * (0.82 + 0.36 * t2[..., None])
    # stream and footpath along the valley floor (phi near -90)
    pc = -90 + 9 * np.sin(z * 3.0)
    dd = np.abs(((phi - pc + 180) % 360) - 180)
    riv = smooth(0.30 + 0.30 * np.minimum(z, 3.0) - dd, 0.0, 0.25)[..., None]
    pp = -90 + 16 + 5 * np.sin(z * 2.2 + 1)
    path = smooth(0.18 + 0.15 * np.minimum(z, 3.0) - np.abs(((phi - pp + 180) % 360) - 180), 0.0, 0.15)[..., None]
    col = col * (1 - path) + C('#e8d8a8') * path
    col = col * (1 - riv) + vgrad('#a8dcff', '#4a9ae0', 0.4, 1.0) * riv
    # three valleys and three long windows
    wins = (phiband(phi, 0, 40) + phiband(phi, 120, 160) + phiband(phi, 240, 280)).clip(0, 1)
    sky = C('#6aa8f0')
    col = col * (1 - wins[..., None]) + sky * wins[..., None]
    col = haze(col, g, '#c8def4', 3.0, 0.85)
    col = col * (1 - g['cap'][..., None]) + C('#dceaf8') * g['cap'][..., None]
    cv.fill(np.clip(col, 0, 1))
    sunline(cv, g, 0.009, vp_glow=0.4)
    for (x, y, s) in ((0.20, 0.92, 0.22), (0.78, 0.90, 0.20)):
        K.tree(cv, x, y, s, leaf='#2a6a2a')
    mark(cv, 'retreat')
    return fin(cv, 'steel')


@reg
def hz_shifting_pavilions():
    cv = Canvas(9153)
    cv.fill(vgrad('#e8f0fa', '#bcd0e8'))
    cv.add('#ffffff', blur(band(0.0, 0.06), 0.02) * 0.6)
    # white truss framework
    xs = [0.10, 0.36, 0.64, 0.90]
    ys = [0.10, 0.38, 0.64, 0.92]
    segs = [((x, ys[0]), (x, ys[-1])) for x in xs] + [((xs[0], y), (xs[-1], y)) for y in ys]
    segs += [((xs[i], ys[j]), (xs[i + 1], ys[j + 1])) for i in range(3) for j in range(3) if (i + j) % 2 == 0]
    cv.shape(lines(segs, mw(0.016, 0.009)), '#f8fafc', bevel=0.005, gloss=0.5, shadow=0.35, outline=0.5, ow=mw(0.007, 0.004))
    # panels and platforms, some caught mid-move (ghost of where they were)
    plats = [(0.12, 0.30, 0.34, 0.35, '#e8302c', (0.0, 0.06)), (0.38, 0.18, 0.62, 0.23, '#f2c22a', (0.05, 0.0)),
             (0.66, 0.46, 0.88, 0.51, '#2a64e0', (0.0, -0.07)), (0.14, 0.60, 0.40, 0.65, '#30b050', (-0.04, 0.0)),
             (0.56, 0.78, 0.80, 0.83, '#a868f0', (0.04, 0.0))]
    for (x0, y0, x1, y1, c, (gx, gy)) in plats:
        cv.over(c, rect(x0 + gx, y0 + gy, x1 + gx, y1 + gy) * 0.22)
        cv.shape(rect(x0, y0, x1, y1), c, bevel=0.012, gloss=0.5, shadow=0.4, outline=0.6)
    cv.shape(rot(rect(0.70, 0.14, 0.86, 0.30), 12, 0.78, 0.22), '#ff8ac0', bevel=0.01, gloss=0.5, shadow=0.35, outline=0.6)
    # people: a dancer, a painter at an easel, a swimmer in a floating pool
    person(cv, 0.50, 0.18, 0.15, 1, body='#2a64e0', arm=160, arm2=(150, 120), stride=0.25)
    person(cv, 0.20, 0.30, 0.14, 1, body='#f2efe6', arm=(80, 100))
    cv.shape(lines([((0.29, 0.30), (0.31, 0.19)), ((0.33, 0.30), (0.31, 0.19))], mw(0.010, 0.005)), '#8a5a30', bevel=0, shadow=0.2, outline=0.5)
    cv.shape(rect(0.285, 0.19, 0.335, 0.25), '#f6f0e0', bevel=0.004, gloss=0.2, shadow=0.2, outline=0.5)
    cv.over('#30b050', rect(0.29, 0.21, 0.31, 0.24) * 0.8)
    cv.shape(rect(0.67, 0.38, 0.87, 0.46), '#5ac8f0', bevel=0.01, gloss=0.8, shadow=0.3, outline=0.55)
    cv.shape(ell(0.74, 0.40, 0.018), '#c89a74', bevel=0.006, gloss=0.3, shadow=0, outline=0.5)
    cv.shape(line([(0.76, 0.41), (0.80, 0.395)], mw(0.012, 0.006)), '#c89a74', bevel=0.003, shadow=0, outline=0.4)
    person(cv, 0.26, 0.60, 0.15, -1, body='#e8302c', arm=150, arm2=150)
    mark(cv, 'retreat')
    return fin(cv, 'steel')


@reg
def hz_planetoid_pleasance():
    cv = Canvas(9154)
    K.space(cv, '#0a0820', neb='#3a2a6a', nstars=60)
    cyl_hab(cv, 0.84, 0.16, 0.30, 0.09, -30, petals=True, plen=0.6, nwin=2)
    cx, cy, r = 0.44, 0.56, 0.30
    n = noise(cv.rng, 4.0 / r, 4)
    land = np.clip((n - 0.47) * 8, 0, 1)
    hills = np.clip((n - 0.6) * 5, 0, 1)
    col = full3('#2a6ad8') * (1 - land[..., None]) + C('#6ac050') * land[..., None]
    col = col * (1 - hills[..., None] * 0.5) + C('#3a8a3a') * hills[..., None] * 0.5
    lk = ell(cx + 0.06, cy - 0.04, 0.05, 0.03, soft=3.0) * land
    col = col * (1 - lk[..., None]) + C('#5ab0ff') * lk[..., None]
    cn = np.clip((noise(cv.rng, 9.0, 3) - 0.6) * 4, 0, 1)[..., None] * 0.7
    col = col * (1 - cn) + cn
    orb(cv, cx, cy, r, np.clip(col, 0, 1), light=(-0.65, -0.55, 0.5), amb=0.05, atmo='#8ac8ff', atmo_s=1.2)
    # the ferry approaching from the habitat, a violet wake behind it
    fx, fy = 0.80, 0.42
    cv.add('#c890ff', blur(line([(0.82, 0.22), (0.83, 0.32), (fx, fy)], 0.012), 0.008) * 0.7)
    cv.shape(rot(union(ell(fx, fy, 0.045, 0.02), ell(fx - 0.03, fy, 0.02, 0.025)), 75, fx, fy), '#f2efe6', bevel=0.01, gloss=0.6, shadow=0.2, outline=0.55)
    glowdot(cv, fx + 0.01, fy + 0.035, mw(0.010, 0.005), '#a868f0', 3.0, 0.9)
    mark(cv, 'retreat')
    return fin(cv, 'steel')


# ============================================================== BG: BASTION LINE (green)
@reg
def hz_coil_interceptor_battery():
    cv = Canvas(9161)
    K.space(cv, '#030510', nstars=60)
    # the tumbling rock far off, and the slug streaking at it
    lump(cv, 0.86, 0.13, 0.05, '#7a6e64', seed=5)
    cv.add('#9ad8ff', blur(line([(0.62, 0.36), (0.82, 0.17)], 0.008), 0.004) * 0.9)
    glowdot(cv, 0.80, 0.19, mw(0.012, 0.006), '#c8f0ff', 3.0, 1.0)
    # outer hull at the bottom
    hull = ell(0.5, 1.60, 1.05, 0.90)
    cv.shape(hull, vgrad('#9aa2ac', '#4a525c', 0.7, 1.0), bevel=0.02, gloss=0.4, shadow=0, outline=0.6)
    cv.mul(lines([((x, 0.6), (x * 0.9 + 0.05, 1.0)) for x in np.arange(-0.1, 1.2, 0.12)], mw(0.006, 0.003)) * hull, 0.3)
    # three long barrels wound with glowing coils
    for (bx, by, L, a) in ((0.14, 0.86, 0.62, 40), (0.30, 0.86, 0.56, 40), (0.46, 0.86, 0.46, 40)):
        ra = math.radians(a)
        ex, ey = bx + L * math.cos(ra), by - L * math.sin(ra)
        cv.shape(rrect(bx - 0.07, by - 0.03, bx + 0.07, by + 0.05, 0.02), '#5a626c', bevel=0.012, gloss=0.4, shadow=0.4, outline=0.6)
        cv.shape(line([(bx, by), (ex, ey)], 0.030), agrad('#d8dee4', '#5a626c', 130), bevel=0.012, gloss=0.6, shadow=0.4, outline=0.6)
        for k in range(1, 8):
            t = 0.12 + k * 0.105
            x, y = bx + L * t * math.cos(ra), by - L * t * math.sin(ra)
            cm = rot(rrect(x - 0.012, y - 0.03, x + 0.012, y + 0.03, 0.008), a, x, y)
            cv.glow(cm, '#4ab8ff', 0.012, 0.35)
            cv.shape(cm, agrad('#ffc890', '#a85a20', 40), bevel=0.006, gloss=0.7, shadow=0.15, outline=0.5, ow=0.005)
        cv.glow(ell(ex, ey, 0.012), '#9ad8ff', 0.02, 0.7)
        glowdot(cv, bx + 0.045, by + 0.01, mw(0.009, 0.005), '#3ae070', 2.5, 0.9)
    mark(cv, 'bastion')
    return fin(cv, 'steel')


@reg
def hz_pressure_citadel():
    cv = Canvas(9162)
    cv.fill(vgrad('#0c1416', '#18242a'))
    # the habitat's frame all round
    segs = []
    for k in range(-2, 8):
        segs.append(((k * 0.16, 0.0), (k * 0.16 + 0.30, 1.0)))
        segs.append(((k * 0.16 + 0.30, 0.0), (k * 0.16, 1.0)))
    cv.add('#2a3a40', lines(segs, mw(0.016, 0.009)) * 0.6)
    cv.add('#2a3a40', lines([((XMIN, y), (XMAX, y)) for y in (0.12, 0.88)], mw(0.03, 0.02)) * 0.8)
    # heavy round vaults joined by short hatches
    vaults = [(0.34, 0.40, 0.17), (0.68, 0.34, 0.14), (0.62, 0.70, 0.15), (0.24, 0.74, 0.11), (0.86, 0.60, 0.08)]
    links = [(0, 1), (0, 2), (1, 2), (0, 3), (2, 4)]
    for (i, j) in links:
        (x0, y0, r0), (x1, y1, r1) = vaults[i], vaults[j]
        cv.shape(line([(x0, y0), (x1, y1)], 0.06), '#4a565c', bevel=0.02, gloss=0.4, shadow=0.35, outline=0.6)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        ang = math.degrees(math.atan2(-(y1 - y0), x1 - x0))
        cv.shape(rot(rect(mx - 0.012, my - 0.04, mx + 0.012, my + 0.04), ang, mx, my), '#6a7880', bevel=0.006, gloss=0.5, shadow=0.2, outline=0.5)
    for (x, y, r) in vaults:
        ball(cv, x, y, r, '#5a6870', light=(-0.6, -0.65), amb=0.18)
        bolts = [(x + r * 0.82 * math.cos(a), y + r * 0.82 * math.sin(a), r * 0.05, r * 0.05) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)]
        cv.over('#2a3236', ells(bolts) * 0.7)
        for (px, py) in ((x - r * 0.3, y - r * 0.05), (x + r * 0.25, y + r * 0.15)):
            pr = r * 0.17
            cv.glow(ell(px, py, pr), '#3affb8', 0.02, 0.6)
            cv.shape(ell(px, py, pr), rgrad(px - pr * 0.3, py - pr * 0.3, pr * 1.2, '#c8fff0', '#1a9a78'), bevel=pr * 0.3, gloss=0.8, shadow=0, outline=0.6, ow=0.006)
    mark(cv, 'bastion')
    return fin(cv, 'steel')


@reg
def hz_regolith_casemates():
    cv = Canvas(9163)
    # outside (top): space; inside (bottom): warm habitat light
    cv.fill(vgrad('#02030a', '#0a0e1c', 0.0, 0.3))
    K.stars(cv, 40, region=lambda x, y: y < 0.22)
    cv.over(vgrad('#c88a4a', '#6a4426', 0.78, 1.0), band(0.80, 1.1))
    # the thick wall of compacted rock, in section
    top = 0.22 + 0.04 * ((XN - 0.5) / 0.75) ** 2
    wall = ((YN > top) & (YN < 0.82)).astype(np.float32)
    wall = blur(wall, 0.002)
    n = noise(cv.rng, 16, 3)
    rock = np.clip(C('#8e8e8a') * (0.7 + 0.5 * n[..., None]), 0, 1)
    cv.shape(wall, rock, bevel=0.015, gloss=0.15, shadow=0, outline=0.6, grad=0)
    lay = lines([((XMIN, y), (XMAX, y + 0.01)) for y in np.arange(0.30, 0.80, 0.06)], mw(0.006, 0.003))
    cv.mul(lay * wall, 0.18)
    # arched galleries with warm light and slit windows
    for (x, w) in ((0.27, 0.22), (0.70, 0.24)):
        g = union(rect(x - w / 2, 0.52, x + w / 2, 0.74), ell(x, 0.52, w / 2, 0.08) * band(-1, 0.52))
        cv.shape(g, vgrad('#ffcf80', '#c8783a', 0.44, 0.74), bevel=0.012, depth=-1.2, gloss=0, shadow=0, outline=0.6)
        person(cv, x - 0.04, 0.74, 0.14, 1, body='#3a4a3a')
        crates(cv, [(x + 0.06, 0.71, 0.03)], '#8a7a5a')
    for x in (0.14, 0.48, 0.88):
        cv.shape(rect(x - 0.012, 0.34, x + 0.012, 0.44), '#ffd890', bevel=0.004, depth=-1, gloss=0, shadow=0, outline=0.6)
        cv.glow(rect(x - 0.012, 0.34, x + 0.012, 0.44), '#ffb040', 0.015, 0.5)
    # small laser turret on the outer face, its beam clearing a drifting fragment
    tx, ty = 0.56, 0.235
    cv.shape(ell(tx, ty, 0.06, 0.045) * band(-1, ty), '#c8ccd2', bevel=0.012, gloss=0.6, shadow=0.3, outline=0.6)
    cv.shape(line([(tx, ty - 0.02), (tx + 0.09, ty - 0.08)], 0.018), '#9aa0a8', bevel=0.006, gloss=0.5, shadow=0.2, outline=0.55)
    cv.glow(line([(tx + 0.09, ty - 0.08), (0.84, 0.06)], 0.008), '#3aff7a', 0.01, 0.8)
    cv.add('#c8ffd8', line([(tx + 0.09, ty - 0.08), (0.84, 0.06)], mw(0.008, 0.004)))
    lump(cv, 0.86, 0.05, 0.022, '#8a7a6a', seed=3)
    glint(cv, 0.845, 0.065, 0.04, '#c8ffd8')
    mark(cv, 'bastion')
    return fin(cv, 'steel')


@reg
def hz_bastion_staff_college():
    cv = Canvas(9164)
    cv.fill(rgrad(0.5, 0.6, 0.8, '#1a2448', '#060a18'))
    # officers leaning over the table (behind)
    for (x, b, s, d) in ((0.20, 0.60, 0.40, 1), (0.50, 0.50, 0.32, 1), (0.80, 0.60, 0.40, -1)):
        m, hand, (hx, hy), hr = person(cv, x, b, s, d, body='#2a3a5a', hair='#1a1410', arm=(110, 140), lean=0.7)
        cv.add('#d8e0ea', ell(x + d * s * 0.06, b - s * 0.70, s * 0.03) * 0.95)
    # the map table glowing amber: the Sun ringed by the swarm
    cx, cy, rx, ry = 0.5, 0.66, 0.42, 0.20
    cv.shape(ell(cx, cy + 0.03, rx + 0.03, ry + 0.03), '#2a2a34', bevel=0.02, gloss=0.4, shadow=0.5, outline=0.65)
    cv.over(rgrad(cx, cy, rx, '#5a3a10', '#1a1006'), ell(cx, cy, rx, ry))
    cv.glow(ell(cx, cy, 0.05, 0.03), '#ffb030', 0.06, 1.0)
    cv.add('#fff0b0', ell(cx, cy, 0.035, 0.022, soft=2.0))
    for k, f in enumerate((0.35, 0.58, 0.82)):
        cv.add('#ffb030', ring(cx, cy, rx * f, ry * f, mw(0.006, 0.003)) * 0.45)
        ds = [(cx + rx * f * math.cos(a), cy + ry * f * math.sin(a), mw(0.007, 0.004)) for a in np.linspace(0, 2 * math.pi, 18 + 8 * k, endpoint=False) + k]
        cv.add('#ffd070', dots(ds) * 0.85)
    # markers being moved
    for (x, y) in ((cx + rx * 0.58, cy - 0.02), (cx - rx * 0.35, cy + 0.06), (cx + 0.05, cy - ry * 0.82)):
        cv.shape(union(ell(x, y, 0.02, 0.012), rect(x - 0.008, y - 0.04, x + 0.008, y)), '#3ad870', bevel=0.006, gloss=0.6, shadow=0.3, outline=0.55)
    mark(cv, 'bastion')
    return fin(cv, 'steel')


# ============================================================== BG: FOUNDRY LINE (orange)
@reg
def hz_helium3_fusion_forge():
    cv = Canvas(9171)
    cv.fill(rgrad(0.5, 0.5, 0.8, '#2a1a30', '#08060c'))
    # crucible of molten metal (lower right)
    kx, ky = 0.62, 0.74
    cv.glow(ell(kx, ky - 0.04, 0.16, 0.05), '#ff8a20', 0.06, 0.9)
    cr = union(ell(kx, ky, 0.17, 0.12) * band(ky - 0.02, 2), rect(kx - 0.17, ky - 0.05, kx + 0.17, ky))
    cv.shape(cr, agrad('#8a8e96', '#2a2c32', 60), bevel=0.02, gloss=0.5, shadow=0.5, outline=0.65)
    cv.shape(ell(kx, ky - 0.05, 0.15, 0.035), rgrad(kx, ky - 0.05, 0.15, '#fff6c0', '#ff6a10'), bevel=0.006, gloss=0.5, shadow=0, outline=0.5)
    # the ring reactor (upper left) and its violet plasma jet
    rx_, ry_ = 0.30, 0.28
    cv.glow(ell(rx_, ry_, 0.2, 0.08), '#a050ff', 0.06, 0.5)
    tor = rot(sub(ell(rx_, ry_, 0.20, 0.10), ell(rx_, ry_, 0.10, 0.045)), 15, rx_, ry_)
    cv.shape(tor, agrad('#d8dce4', '#4a4e58', 60), bevel=0.04, depth=1.5, gloss=0.6, shadow=0.4, outline=0.65)
    cv.add('#c890ff', rot(ring(rx_, ry_, 0.15, 0.072, mw(0.010, 0.005)), 15, rx_, ry_) * 0.7)
    jet = poly([(rx_ + 0.01, ry_ - 0.01), (rx_ + 0.05, ry_ + 0.02), (kx + 0.04, ky - 0.06), (kx - 0.03, ky - 0.06)], soft=2.0)
    cv.glow(jet, '#b060ff', 0.04, 0.9)
    cv.add('#e0c0ff', blur(jet, 0.008))
    cv.add('#ffffff', blur(line([(rx_ + 0.03, ry_ + 0.01), (kx, ky - 0.06)], 0.010), 0.004) * 0.9)
    # sparks off the melt
    sp = [((kx, ky - 0.06), (kx + 0.04 * math.cos(a), ky - 0.06 - 0.06 * abs(math.sin(a)))) for a in np.linspace(0.3, 2.8, 8)]
    cv.add('#ffd080', lines(sp, mw(0.006, 0.003)) * 0.8)
    # helium-3 canister with a simple atom sign
    cv.shape(rrect(0.10, 0.62, 0.24, 0.90, 0.03), agrad('#e8ecf0', '#7a828c', 60), bevel=0.02, gloss=0.6, shadow=0.45, outline=0.6)
    cv.shape(rect(0.13, 0.59, 0.21, 0.63), '#5a626c', bevel=0.006, gloss=0.4, shadow=0.2, outline=0.5)
    ac = (0.17, 0.76)
    at = union(*[rot(ring(ac[0], ac[1], 0.045, 0.016, mw(0.008, 0.004)), a, ac[0], ac[1]) for a in (0, 60, 120)])
    cv.over('#a050ff', at * 0.95)
    cv.over('#ff7418', ell(ac[0], ac[1], 0.012) * 0.95)
    mark(cv, 'foundry')
    return fin(cv, 'steel')


@reg
def hz_space_frame_node_forge():
    cv = Canvas(9172)
    cv.fill(vgrad('#1a1614', '#0a0808'))
    # finished nodes forming the corner of a lattice (left and right)
    nodes = [(0.10, 0.22), (0.10, 0.52), (0.24, 0.36), (0.90, 0.24), (0.88, 0.56), (0.76, 0.40), (0.12, 0.84)]
    tubes = [(0, 1), (0, 2), (1, 2), (3, 4), (3, 5), (4, 5), (1, 6)]
    cv.shape(lines([(nodes[i], nodes[j]) for i, j in tubes], 0.026), agrad('#c8ccd2', '#5a5e66', 60), bevel=0.01, gloss=0.6, shadow=0.35, outline=0.6)
    for (x, y) in nodes:
        ball(cv, x, y, 0.035, '#a8b0b8')
    # the press dies
    cv.shape(poly([(0.28, 0.0), (0.72, 0.0), (0.64, 0.22), (0.36, 0.22)]), agrad('#6a6e76', '#2a2c30', 70), bevel=0.02, gloss=0.4, shadow=0.45, outline=0.65)
    cv.shape(rect(0.42, 0.22, 0.58, 0.27), '#4a4e56', bevel=0.01, gloss=0.4, shadow=0.3, outline=0.6)
    cv.shape(poly([(0.30, 0.70), (0.70, 0.70), (0.78, 0.86), (0.22, 0.86)]), agrad('#6a6e76', '#2a2c30', 70), bevel=0.02, gloss=0.4, shadow=0.45, outline=0.65)
    cv.shape(rect(0.42, 0.65, 0.58, 0.70), '#4a4e56', bevel=0.01, gloss=0.4, shadow=0.3, outline=0.6)
    # the glowing node, drilled with sockets
    cx, cy, r = 0.5, 0.46, 0.17
    cv.glow(ell(cx, cy, r), '#ff7a20', 0.08, 0.9)
    cv.shape(ell(cx, cy, r), rgrad(cx - 0.05, cy - 0.06, r * 1.4, '#fff4c0', '#e05a10'), bevel=0.05, depth=1.2, gloss=0.4, shadow=0.3, outline=0.6)
    for (u, v) in ((0, 0), (0.55, 0.0), (-0.55, 0.0), (0.0, 0.55), (0.0, -0.55), (0.4, 0.4), (-0.4, 0.4), (0.4, -0.4), (-0.4, -0.4)):
        sx, sy = cx + u * r, cy + v * r
        k = math.sqrt(max(0.15, 1 - u * u - v * v))
        sr = r * 0.16
        sock = ell(sx, sy, sr * (k if abs(u) > 0.1 else 1), sr * (k if abs(v) > 0.1 else 1))
        cv.shape(sock, '#5a1a06', bevel=0.004, depth=-1, gloss=0, shadow=0, outline=0.5, ow=0.005)
        cv.add('#ffb060', np.clip(sock - shift(sock, 0.006, 0.006), 0, 1) * 0.6)
    mark(cv, 'foundry')
    return fin(cv, 'steel')


@reg
def hz_megacasting_floor():
    cv = Canvas(9173)
    cv.fill(vgrad('#0c0806', '#1a0e0a'))
    cv.add('#3a1a10', blur(band(0.30, 0.60), 0.1) * 0.5)
    cx, cy, R, k = 0.5, 0.44, 0.40, 0.36
    # faint magnetic field lines looping round the ring
    fl = Z()
    for a in np.linspace(200, 340, 7):
        px, py = cx + R * math.cos(math.radians(a)), cy + R * k * math.sin(math.radians(a))
        fl = union(fl, ring(px, py, 0.05, 0.08, mw(0.006, 0.003)))
    for a in np.linspace(20, 160, 7):
        px, py = cx + R * math.cos(math.radians(a)), cy + R * k * math.sin(math.radians(a))
        fl = union(fl, ring(px, py, 0.06, 0.09, mw(0.006, 0.003)))
    cv.add('#6ab8ff', fl * 0.35)
    rm = sub(ell(cx, cy, R + 0.035, R * k + 0.03), ell(cx, cy, R - 0.035, R * k - 0.03))
    cv.glow(rm, '#ff5a10', 0.08, 1.0)
    n = noise(cv.rng, 20, 2)
    cv.shape(rm, np.clip(agrad('#fff2b0', '#e83a08', 75) * (0.85 + 0.3 * n[..., None]), 0, 1), bevel=0.02, depth=1.3, gloss=0.7, shadow=0, outline=0.4)
    # red glow on the floor and a gallery of tiny watchers
    cv.add('#ff4a10', blur(ell(cx, 0.86, 0.5, 0.06), 0.04) * 0.4)
    cv.shape(rect(XMIN - 0.1, 0.80, XMAX + 0.1, 0.83), '#3a2e2a', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.6)
    cv.shape(lines([((x, 0.80), (x, 0.88)) for x in np.arange(-0.2, 1.3, 0.08)], mw(0.008, 0.004)), '#3a2e2a', bevel=0, shadow=0, outline=0.4)
    for x in (0.12, 0.20, 0.30, 0.62, 0.70):
        m, hand, (hx, hy), hr = fig(x, 0.86, 0.12, 1)
        cv.shape(m, '#1a1210', bevel=0, shadow=0, outline=0.3)
        cv.add('#ff7a30', np.clip(m - shift(m, 0, 0.006), 0, 1) * 0.6)
    cv.shape(rect(XMIN - 0.1, 0.88, XMAX + 0.1, 1.1), '#1e1612', bevel=0.006, gloss=0.2, shadow=0.3, outline=0.6)
    mark(cv, 'foundry')
    return fin(cv, 'steel')


@reg
def hz_makers_conservatory():
    cv = Canvas(9174)
    cv.fill(vgrad('#f4ecd8', '#c8b490'))
    # the great window: the Sun ringed by a dense glittering swarm
    wm = rect(0.16, 0.06, 0.84, 0.46)
    cv.over('#06081a', wm)
    sun(cv, 0.5, 0.26, 0.05, size=0.07)
    rng = cv.rng
    gl = []
    for _ in range(150):
        a = rng.random() * 2 * math.pi
        rr = 0.08 + 0.22 * rng.random() ** 0.8
        gl.append((0.5 + rr * math.cos(a), 0.26 + rr * 0.6 * math.sin(a), mw(0.004, 0.002) * (1 + 1.5 * rng.random())))
    gm = dots(gl) * wm
    cv.glow(gm, '#ffd060', 0.005, 0.5)
    cv.add('#fff4c0', gm)
    mull = union(rect(0.495, 0.06, 0.505, 0.46), rect(0.16, 0.255, 0.84, 0.265), sub(rect(0.14, 0.04, 0.86, 0.48), wm))
    cv.shape(mull, '#e8dcc0', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.55)
    cv.add('#fffef0', blur(poly([(0.16, 0.46), (0.84, 0.46), (1.0, 1.0), (0.0, 1.0)]), 0.05) * 0.25)
    # makers at the bench: a glassblower, a smith, a child with a plane
    person(cv, 0.22, 0.80, 0.34, 1, body='#4a7a9a', hair='#e8e8e8', arm=(80, 70))
    cv.shape(line([(0.27, 0.56), (0.40, 0.52)], mw(0.012, 0.006)), '#5a5a62', bevel=0, shadow=0.2, outline=0.5)
    cv.glow(ell(0.42, 0.515, 0.03), '#ff8a20', 0.03, 0.9)
    cv.shape(ell(0.42, 0.515, 0.03), rgrad(0.41, 0.505, 0.03, '#fff4c0', '#ff7418'), bevel=0.01, gloss=0.8, shadow=0, outline=0.4)
    person(cv, 0.62, 0.80, 0.36, -1, body='#8a4a2a', hair='#2a1a10', arm=(150, 160))
    cv.shape(line([(0.60, 0.43), (0.58, 0.38)], mw(0.016, 0.009)), '#6a4a2a', bevel=0, shadow=0.2, outline=0.5)
    cv.shape(rect(0.555, 0.355, 0.605, 0.385), '#7a7e86', bevel=0.004, gloss=0.5, shadow=0.2, outline=0.5)
    person(cv, 0.86, 0.80, 0.22, -1, body='#e8b040', hair='#5a3a1a', arm=(90, 100))
    cv.shape(rect(XMIN - 0.1, 0.66, XMAX + 0.1, 0.74), vgrad('#c8884a', '#8a5a2a', 0.66, 0.74), bevel=0.012, gloss=0.4, shadow=0.45, outline=0.6)
    cv.shape(rect(XMIN - 0.1, 0.74, XMAX + 0.1, 1.1), '#6a4426', bevel=0.004, gloss=0.2, shadow=0, outline=0.5)
    cv.shape(rect(0.52, 0.62, 0.66, 0.66), '#3a3a40', bevel=0.006, gloss=0.5, shadow=0.3, outline=0.55)
    cv.shape(rect(0.80, 0.63, 0.92, 0.66), '#e8c890', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.5)
    mark(cv, 'foundry')
    return fin(cv, 'steel')


# ============================================================== BG: FORUM LINE (magenta)
@reg
def hz_hall_of_attestation():
    cv = Canvas(9181)
    cv.fill(vgrad('#8a929c', '#4a525c'))
    cv.add('#c8d0d8', lines([((x, 0), (x, 1)) for x in np.arange(0.05, 1.0, 0.15)], mw(0.008, 0.004)) * 0.2)
    # soft scanning light on the two who stand before the desk
    beam = poly([(0.18, -0.05), (0.38, -0.05), (0.50, 0.92), (0.04, 0.92)], soft=3.0)
    cv.add('#c8f4ff', blur(beam, 0.02) * 0.30)
    cv.add('#e8ffff', blur(band(0.55, 0.565) * rect(0.04, 0, 0.50, 1), 0.004) * 0.7)
    person(cv, 0.17, 0.92, 0.46, 1, body='#e8ecf0', skin='#c89a74', hair='#3a2a1a')
    m, hand, (hx, hy), hr = fig(0.34, 0.92, 0.46, 1)
    cv.shape(m, agrad('#e8eef4', '#7a8490', 40), bevel=0.012, gloss=0.8, shadow=0.3, outline=0.55)
    cv.shape(ell(hx, hy, hr), agrad('#f0f4f8', '#8a96a2', 40), bevel=0.012, gloss=0.9, shadow=0, outline=0.5)
    cv.add('#7af0ff', ells([(hx + 0.012, hy - 0.004, 0.006, 0.004)]) * 0.9)
    # the notary at the high desk, pressing a large seal on a document
    person(cv, 0.74, 0.62, 0.40, -1, body='#3a2a3a', hair='#d8d8d8', arm=(150, 120))
    desk = rect(0.52, 0.44, 0.98, 1.1)
    cv.shape(desk, vgrad('#e8d0a8', '#a8885a', 0.44, 1.0), bevel=0.014, gloss=0.4, shadow=0.5, outline=0.65)
    cv.shape(rect(0.50, 0.42, 1.0, 0.46), '#f0dcb8', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.6)
    cv.shape(rot(rect(0.56, 0.385, 0.72, 0.425), 3, 0.64, 0.40), '#f8f2e4', bevel=0.004, gloss=0.2, shadow=0.2, outline=0.5)
    cv.shape(union(rect(0.615, 0.25, 0.645, 0.37), ell(0.63, 0.24, 0.035, 0.02)), '#5a3a2a', bevel=0.008, gloss=0.5, shadow=0.3, outline=0.6)
    cv.shape(rect(0.60, 0.365, 0.66, 0.39), '#c8a050', bevel=0.006, gloss=0.6, shadow=0.2, outline=0.55)
    seal(cv, 0.68, 0.42, 0.03, ACC['forum'], tails=False)
    mark(cv, 'forum')
    return fin(cv, 'steel')


@reg
def hz_geodesic_moot():
    cv = Canvas(9182)
    cv.fill(vgrad('#0a1028', '#1a2448'))
    # the dome overhead, seen from inside: triangular panels, some showing stars
    cx, cy, R = 0.5, 0.78, 0.86
    rings_ = [0.30, 0.52, 0.72, 0.90]
    pts = {}
    for i, f in enumerate(rings_):
        n = 6 + 6 * i
        for j in range(n + 1):
            a = math.pi + math.pi * j / n + (math.pi / n * 0.5 if i % 2 else 0)
            pts[(i, j)] = (cx + R * f * math.cos(a), cy + R * f * 0.95 * math.sin(a))
    segs = []
    for i, f in enumerate(rings_):
        n = 6 + 6 * i
        segs.append([pts[(i, j)] for j in range(n + 1)])
        if i:
            m = 6 + 6 * (i - 1)
            for j in range(n + 1):
                t = j / n
                jj = int(round(t * m))
                segs.append((pts[(i, j)], pts[(i - 1, min(jj, m))]))
                jj2 = min(m, int(math.floor(t * m)))
                segs.append((pts[(i, j)], pts[(i - 1, jj2)]))
    segs += [((cx, cy - R * 0.3 * 0.95), pts[(0, j)]) for j in range(7)]
    dome = ell(cx, cy, R * 0.92, R * 0.92 * 0.95) * band(-1, cy)
    cv.over(vgrad('#e8f0ff', '#a8b8d8', 0.0, 0.7), dome * 0.9)
    starp = Z()
    for (x, y) in ((0.24, 0.16), (0.70, 0.10), (0.84, 0.36), (0.40, 0.06)):
        starp = union(starp, regpoly(x, y, 0.07, 3, rot=0.5))
    cv.over('#0a1030', starp * dome)
    wall_stars(cv, starp * dome, 10)
    cv.shape(lines(segs, mw(0.012, 0.006)) * dome, '#ffffff', bevel=0.003, gloss=0.4, shadow=0.15, outline=0.5, ow=mw(0.006, 0.003))
    # tiers of people facing the speaker's platform
    rng = cv.rng
    for i, (ry, rx, y0) in enumerate(((0.10, 0.48, 0.70), (0.08, 0.40, 0.66))):
        cv.shape(arc(0.5, y0, rx + 0.08, ry + 0.25, 200, 340, 0.035), '#6a5a4a', bevel=0.01, gloss=0.3, shadow=0.3, outline=0.55)
    crowd = []
    cols = ['#e8a050', '#c85a3a', '#e8c070', '#a85a3a', '#f0d0a0', '#7a4a3a']
    for i, (rx, ry, yc, n) in enumerate(((0.44, 0.20, 0.96, 16), (0.38, 0.16, 0.90, 13), (0.30, 0.12, 0.84, 10))):
        for k in range(n):
            a = math.radians(180 + 180 * (k + 0.5) / n)
            x, y = 0.5 + rx * 1.05 * math.cos(a), yc + ry * math.sin(a) * -1 * -1
            y = yc - ry * abs(math.sin(a)) * 0.0 + (abs(math.cos(a)) * -0.06)
            crowd.append((x, y, cols[int(rng.integers(0, len(cols)))], 0.022 - 0.003 * i))
    for (x, y, c, r) in sorted(crowd, key=lambda t: t[1]):
        cv.shape(union(ell(x, y, r), ell(x, y + r * 2.0, r * 1.5, r * 1.3)), c, bevel=0.006, gloss=0.3, shadow=0.25, outline=0.55, ow=mw(0.007, 0.004))
    cv.glow(ell(0.5, 0.80, 0.08, 0.025), ACC['forum'], 0.04, 0.8)
    cv.shape(ell(0.5, 0.80, 0.08, 0.025), '#e8dcc8', bevel=0.008, gloss=0.5, shadow=0.3, outline=0.55)
    person(cv, 0.5, 0.80, 0.14, 1, body=ACC['forum'], arm=150)
    mark(cv, 'forum')
    return fin(cv, 'steel')


@reg
def hz_charter_review_commission():
    cv = Canvas(9183)
    cv.fill(vgrad('#c8a87a', '#8a6a48'))
    tex(cv, band(0, 1), 0.1, 20)
    cv.mul(lines([((XMIN, y), (XMAX, y)) for y in (0.12, 0.24)], mw(0.006, 0.003)), 0.25)
    # citizens round the far side of the table, young and old
    for (x, s, c, hair) in ((0.12, 0.40, '#4a6a8a', '#e8e8e8'), (0.32, 0.36, '#8a3a5a', '#2a1a10'), (0.54, 0.40, '#3a7a5a', '#8a5a2a'),
                            (0.76, 0.34, '#c8883a', '#1a1a1a'), (0.92, 0.40, '#5a4a7a', '#d8d8d8')):
        person(cv, x, 0.62, s, 1 if x < 0.5 else -1, body=c, hair=hair, arm=(110, 130), lean=0.5)
    tab = poly([(XMIN - 0.1, 0.52), (XMAX + 0.1, 0.52), (XMAX + 0.1, 1.1), (XMIN - 0.1, 1.1)])
    cv.shape(tab, vgrad('#7a4a2a', '#4a2a16', 0.52, 1.0), bevel=0.01, gloss=0.4, shadow=0.4, outline=0.6)
    # the eight charters lie open side by side; one is being amended
    keys = ['academy', 'shipyard', 'granary', 'free_port', 'retreat', 'bastion', 'foundry', 'forum']
    xs = [0.06, 0.20, 0.80, 0.94]
    for x, k in zip(xs, ('academy', 'shipyard', 'bastion', 'foundry')):
        plate_slab(cv, x - 0.065, 0.55, x + 0.065, 0.70, ACC[k], tilt=6 if x < 0.5 else -6, lines_n=2, sealr=0.026)
    for x, k in zip((0.20, 0.80), ('granary', 'retreat')):
        plate_slab(cv, x - 0.08, 0.70, x + 0.08, 0.88, ACC[k], tilt=4 if x < 0.5 else -4, lines_n=3, sealr=0.03)
    plate_slab(cv, 0.34, 0.60, 0.66, 0.94, ACC['forum'], lines_n=4, sealr=0.05, glow=0.3)
    # the pen amending a line
    cv.shape(line([(0.56, 0.70), (0.70, 0.50)], 0.024), '#2a2a3a', bevel=0.008, gloss=0.6, shadow=0.4, outline=0.6)
    cv.shape(poly([(0.555, 0.705), (0.545, 0.725), (0.568, 0.712)]), '#d8b040', bevel=0.003, gloss=0.6, shadow=0, outline=0.5)
    cv.over('#c83a2a', line([(0.42, 0.705), (0.545, 0.715)], mw(0.010, 0.005)) * 0.9)
    mark(cv, 'forum')
    return fin(cv, 'steel')


@reg
def hz_hall_of_open_counsel():
    cv = Canvas(9184)
    cv.fill(vgrad('#f4f6f8', '#d8dce2'))
    # the transparent wall and the machines working behind it
    gw = rect(0.06, 0.06, 0.94, 0.66)
    cv.over('#c8dcec', gw * 0.6)
    for (x, y, r, t, c) in ((0.28, 0.30, 0.17, 12, '#e8a030'), (0.56, 0.42, 0.12, 9, '#c8883a'), (0.76, 0.22, 0.13, 10, '#d8a040'), (0.10, 0.54, 0.09, 8, '#b8803a')):
        cv.shape(K.gear(x, y, r, t, 0.3) * gw, agrad(lighten(c, 0.3), darken(c, 0.3), 50), bevel=0.02, gloss=0.6, shadow=0.35, outline=0.6)
    cv.shape(rect(0.62, 0.50, 0.92, 0.56) * gw, '#8a96a2', bevel=0.01, gloss=0.6, shadow=0.3, outline=0.55)
    cv.shape(rect(0.66, 0.44, 0.70, 0.62) * gw, '#6a7682', bevel=0.006, gloss=0.6, shadow=0.3, outline=0.55)
    cv.add('#ffffff', gw * blur(poly([(0.10, 0.06), (0.20, 0.06), (0.12, 0.66), (0.02, 0.66)]), 0.01) * 0.6)
    cv.add('#ffffff', gw * blur(poly([(0.60, 0.06), (0.64, 0.06), (0.56, 0.66), (0.52, 0.66)]), 0.006) * 0.5)
    frame = sub(rect(0.04, 0.04, 0.96, 0.68), gw)
    frame = union(frame, rect(0.495, 0.06, 0.505, 0.66))
    cv.shape(frame, '#f8f8fa', bevel=0.006, gloss=0.5, shadow=0.3, outline=0.55)
    cv.shape(rect(XMIN - 0.1, 0.68, XMAX + 0.1, 1.1), vgrad('#e8e0d0', '#b8ac98', 0.68, 1.0), bevel=0.004, gloss=0.3, shadow=0, outline=0.5)
    # citizens with lamps and ledgers
    for (x, s, d, c, lamp) in ((0.16, 0.36, 1, '#5a7a9a', True), (0.40, 0.32, 1, '#9a5a7a', False), (0.66, 0.38, -1, '#7a8a4a', True)):
        m, hand, h, hr = person(cv, x, 0.96, s, d, body=c, arm=(150, 130) if lamp else (80, 110))
        if hand is not None:
            hx, hy = hand
            if lamp:
                cv.glow(ell(hx, hy - 0.03, 0.02), '#ffb030', 0.05, 0.9)
                cv.shape(rrect(hx - 0.018, hy - 0.06, hx + 0.018, hy - 0.01, 0.006), '#ffe0a0', bevel=0.006, gloss=0.8, shadow=0.2, outline=0.55)
            else:
                cv.shape(rect(hx - 0.03, hy - 0.02, hx + 0.035, hy + 0.025), '#7a3a4a', bevel=0.006, gloss=0.3, shadow=0.2, outline=0.55)
                cv.over('#f6eee0', rect(hx - 0.025, hy - 0.015, hx + 0.03, hy + 0.0) * 0.9)
    cv.add(ACC['forum'], blur(rect(0.04, 0.665, 0.96, 0.685), 0.004) * 0.8)
    mark(cv, 'forum')
    return fin(cv, 'steel')


# ============================================================== BR: MAP RESOURCES OF OPEN SPACE (medallions)
ZONE = dict(near='silver', inner='gold', outer='copper', tno='violet')


def lode(seed, zone, field=('#020308', '#0a1024'), nst=110):
    """Resource medallion: rim colour by zone, a field of black space inside the disc."""
    cv = Canvas(seed)
    K.interior(cv, '#0e121c', '#2a3448')
    d = K.token(cv, '#05070e', ZONE[zone])
    cv.over(vgrad(field[0], field[1], 0.1, 0.9), d)
    starfield(cv, nst, 0.8, mask=d, big=2)
    return cv, d


def inside(cv, d, fn):
    """Run fn() and keep its strokes only inside the medallion disc."""
    old = cv.img.copy()
    fn()
    m = np.clip(d, 0, 1)[..., None]
    cv.img = old * (1 - m) + cv.img * m


def lode_fin(cv, d):
    cv.mul(d * np.clip(1 - ell(0.5, 0.5, 0.36, soft=8.0), 0, 1), 0.45)
    cv.add('#ffffff', np.clip(d - shift(d, 0.01, 0.014), 0, 1) * 0.12)
    return fin(cv, 'steel', vig=0.15)


def minisat(cv, x, y, s, ang, body='#e8c050', wing='#2a5ad0', dim=1.0):
    """Tiny satellite: box body and two flat wings along ang (deg, CCW)."""
    for sg in (-1, 1):
        wx, wy = x + sg * s * 1.05 * math.cos(math.radians(ang)), y - sg * s * 1.05 * math.sin(math.radians(ang))
        cv.shape(rot(rect(wx - s * 0.7, wy - s * 0.32, wx + s * 0.7, wy + s * 0.32), ang, wx, wy), np.clip(C(wing) * dim, 0, 1), bevel=0.004, gloss=0.6, shadow=0.15, outline=0.6, ow=mw(0.007, 0.004))
    cv.shape(rot(rect(x - s * 0.38, y - s * 0.38, x + s * 0.38, y + s * 0.38), ang, x, y), np.clip(C(body) * dim, 0, 1), bevel=0.006, gloss=0.7, shadow=0.15, outline=0.6, ow=mw(0.007, 0.004))


@reg
def hz_bonus_geostationary_arc():
    cv, d = lode(9201, 'near')

    def draw():
        K.planet(cv, 0.5, 1.10, 0.50, 'earth', light=(-0.3, -0.9))
        R = 0.74
        am = arc(0.5, 1.10, R, R, 205, 335, mw(0.026, 0.013))
        cv.glow(am, '#ffe8a0', 0.02, 0.8)
        cv.add('#fffbe8', am)
        for a in (253, 287):
            x, y = 0.5 + R * math.cos(math.radians(a)), 1.10 + R * math.sin(math.radians(a))
            minisat(cv, x, y, 0.072, -(a - 270))
            glint(cv, x - 0.01, y - 0.012, 0.03)
    inside(cv, d, draw)
    return lode_fin(cv, d)


@reg
def hz_bonus_lagrange_point():
    cv, d = lode(9202, 'near')

    def draw():
        ex, ey = 0.42, 0.50
        D = 0.30
        cv.add('#8a9ab8', dashed_arc(ex, ey, D, D, 0, 360, mw(0.008, 0.004), n=28) * 0.55)
        K.planet(cv, ex, ey, 0.10, 'earth')
        K.planet(cv, ex + D, ey, 0.045, 'moon')
        for (x, y) in ((ex + D * 0.80, ey), (ex + D * 1.24, ey), (ex - D, ey)):
            glowdot(cv, x, y, mw(0.016, 0.008), '#ffffff', 2.5, 0.9)
        for sg in (-1, 1):
            x, y = ex + D * 0.5, ey + sg * D * 0.866
            rm = ring(x, y, 0.055, 0.055, mw(0.022, 0.012))
            cv.glow(rm, '#3aff7a', 0.03, 1.0)
            cv.shape(rm, '#9affb0', bevel=0.004, gloss=0.6, shadow=0, outline=0.4, ow=0.005)
            cv.add('#d8ffe0', ell(x, y, 0.012) * 0.9)
    inside(cv, d, draw)
    return lode_fin(cv, d)


@reg
def hz_bonus_minimoon():
    cv, d = lode(9203, 'near')

    def draw():
        K.planet(cv, 0.31, 0.33, 0.085, 'earth')
        pts = []
        for i in range(181):
            t = 4 * math.pi * i / 180
            pts.append((0.31 + 0.19 * math.cos(t) + 0.06 * math.cos(2.4 * t), 0.33 + 0.13 * math.sin(t) + 0.05 * math.sin(2.4 * t)))
        segs = [pts[i:i + 4] for i in range(0, 178, 7)]
        cv.add('#c8d8ff', lines(segs, mw(0.009, 0.005)) * 0.75)
        lump(cv, 0.62, 0.64, 0.15, '#8e8880', seed=11, light=(-0.75, -0.55), rim=0.6)
        mm = lump(cv, 0.62, 0.64, 0.15, seed=11, shape_only=True)
        tex(cv, mm, 0.25, 40)
        for (x, y) in ((0.58, 0.58), (0.66, 0.70), (0.55, 0.70)):
            cv.mul(ell(x, y, 0.022, 0.016), 0.35)
        cv.add('#e8eeff', arc(0.62, 0.64, 0.22, 0.10, 200, 250, mw(0.010, 0.005)) * 0.7)
        cv.add('#e8eeff', arc(0.62, 0.64, 0.22, 0.10, 20, 70, mw(0.010, 0.005)) * 0.7)
    inside(cv, d, draw)
    return lode_fin(cv, d)


def oldsat(cv, x, y, s, ang, kind, col='#8a7a5a', lit=0.0, broken=False):
    """A derelict satellite: 'drum' (cylinder with wing), 'box' (box with two wings), 'ball' (sphere with whips)."""
    P = T(x, y, ang)
    if kind == 'ball':
        for a in (30, 80, 150, 210, 260, 320):
            cv.shape(line([(x, y), (x + s * 2.2 * math.cos(math.radians(a + ang)), y + s * 2.2 * math.sin(math.radians(a + ang)))], mw(0.008, 0.004)), '#9a9488', bevel=0, shadow=0, outline=0.4, ow=0.004)
        ball(cv, x, y, s, col)
        return
    wings = []
    if kind == 'drum':
        wings = [(-1, 1.0)] if not broken else [(-1, 0.55)]
        body = lpoly(P, [(-s * 0.9, -s * 0.55), (s * 0.9, -s * 0.55), (s * 0.9, s * 0.55), (-s * 0.9, s * 0.55)])
    else:
        wings = [(-1, 1.0), (1, 1.0 if not broken else 0.4)]
        body = lpoly(P, [(-s * 0.55, -s * 0.55), (s * 0.55, -s * 0.55), (s * 0.55, s * 0.55), (-s * 0.55, s * 0.55)])
    for (sg, L) in wings:
        u0 = sg * s * (0.9 if kind == 'drum' else 0.55)
        wm = lpoly(P, [(u0, -s * 0.35), (u0 + sg * s * 1.6 * L, -s * 0.35), (u0 + sg * s * 1.6 * L, s * 0.35), (u0, s * 0.35)])
        cv.shape(wm, '#3a4660', bevel=0.004, gloss=0.4, shadow=0.15, outline=0.6, ow=mw(0.007, 0.004))
        cv.over('#6a7a98', wm * 0.25)
    cv.shape(body, cyl_col(col, x, y, ang, s * 1.1, -1, 0.25) if kind == 'drum' else col, bevel=s * 0.15, gloss=0.5, shadow=0.15, outline=0.65, grad=0)
    if lit:
        cv.add('#fff4d8', np.clip(body - shift(body, 0.012, 0.016), 0, 1) * lit)
        glint(cv, x - s * 0.4, y - s * 0.4, s * 0.9, '#ffffff')


@reg
def hz_bonus_graveyard_orbit():
    cv, d = lode(9204, 'near')

    def draw():
        cv.add('#2a6ad8', blur(ell(0.5, 1.02, 0.6, 0.12), 0.05) * 0.5)
        oldsat(cv, 0.36, 0.36, 0.105, 25, 'drum', '#8a6a3a', broken=True)
        oldsat(cv, 0.62, 0.64, 0.12, -15, 'box', '#c8b088', lit=0.9, broken=True)
    inside(cv, d, draw)
    return lode_fin(cv, d)


@reg
def hz_bonus_low_energy_corridor():
    cv, d = lode(9205, 'outer')

    def draw():
        from icons_r3_oh import bez as bez3
        paths = [bez3((0.02, 0.30), (0.30, 0.10), (0.60, 0.80), (0.98, 0.62), 40),
                 bez3((0.08, 0.80), (0.40, 0.70), (0.55, 0.25), (0.92, 0.18), 40),
                 bez3((0.40, 0.02), (0.60, 0.35), (0.30, 0.65), (0.58, 0.98), 40)]
        for i, p in enumerate(paths):
            m = line(p, 0.07)
            cv.add(['#3ad8ff', '#5ab8ff', '#3affd8'][i], blur(m, 0.02) * 0.35)
            cv.add('#c8f8ff', line(p, mw(0.010, 0.005)) * 0.75)
        glowdot(cv, 0.475, 0.48, 0.03, '#ffffff', 3.0, 1.0)
        cv.glow(ell(0.475, 0.48, 0.05), '#7ff0ff', 0.06, 0.8)
        px, py = paths[0][10]
        qx, qy = paths[0][12]
        ang = math.degrees(math.atan2(-(qy - py), qx - px))
        cv.shape(rot(union(ell(px, py, 0.05, 0.022), rect(px - 0.06, py - 0.012, px - 0.03, py + 0.012)), ang, px, py), '#e8b040', bevel=0.01, gloss=0.7, shadow=0.2, outline=0.6)
    inside(cv, d, draw)
    return lode_fin(cv, d)


@reg
def hz_bonus_extinct_comet():
    cv, d = lode(9206, 'inner', field=('#0a0c1a', '#1c2036'))

    def draw():
        cv.add('#ffd890', blur(ell(0.10, 0.10, 0.25), 0.08) * 0.5)
        comet_tail(cv, 0.58, 0.60, 32, 0.40, 0.04, '#e0d8c8', 0.45)
        m = rot(lumpy(0.46, 0.52, 0.11, 7, k=0.20, sx=2.1), 28, 0.46, 0.52)
        old = cv.LIGHT
        cv.LIGHT = (-0.7, -0.7)
        cv.shape(m, '#26221f', bevel=0.05, depth=1.3, gloss=0.1, shadow=0, outline=0.7)
        cv.LIGHT = old
        tex(cv, m, 0.3, 50)
        cv.add('#f0dcb8', np.clip(m - shift(m, 0.016, 0.02), 0, 1) * 0.9)
        cv.over('#6a625a', rot(ell(0.40, 0.48, 0.05, 0.012), 28, 0.40, 0.48) * m * 0.6)
    inside(cv, d, draw)
    return lode_fin(cv, d)


@reg
def hz_bonus_carbonaceous_asteroid():
    cv, d = lode(9207, 'inner', field=('#08091a', '#181c30'))

    def draw():
        cv.add('#ffe0a0', blur(ell(0.05, 0.40, 0.2), 0.08) * 0.45)
        top = poly([(0.20, 0.52), (0.36, 0.34), (0.50, 0.25), (0.64, 0.33), (0.80, 0.50), (0.64, 0.68), (0.50, 0.78), (0.35, 0.69)])
        top = np.clip(blur(top, 0.02) * 1.6 - 0.3, 0, 1)
        old = cv.LIGHT
        cv.LIGHT = (-0.85, -0.35)
        cv.shape(top, '#45403c', bevel=0.10, depth=1.2, gloss=0.1, shadow=0, outline=0.7)
        cv.LIGHT = old
        tex(cv, top, 0.25, 40)
        ridge = line([(0.21, 0.52), (0.40, 0.555), (0.60, 0.545), (0.79, 0.505)], mw(0.016, 0.008))
        cv.add('#a8a098', ridge * top * 0.5)
        rng = cv.rng
        bs = []
        for _ in range(20):
            x, y = 0.25 + 0.5 * rng.random(), 0.30 + 0.45 * rng.random()
            bs.append((x, y, 0.008 + 0.018 * rng.random() ** 2))
        bm = dots(bs) * top
        cv.shape(bm, '#6a6460', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.5, ow=0.005)
        cv.add('#f0d8b0', np.clip(top - shift(top, 0.018, 0.008), 0, 1) * 0.8)
    inside(cv, d, draw)
    return lode_fin(cv, d)


@reg
def hz_bonus_earth_trojan():
    cv, d = lode(9208, 'inner', field=('#04060e', '#1a1406'))

    def draw():
        cv.add('#ffb040', blur(ell(0.5, 1.15, 0.5, 0.25), 0.08) * 0.6)
        R, cx, cy = 0.95, 0.5, 1.35
        cv.add('#d8e0ff', dashed_arc(cx, cy, R, R, 245, 295, mw(0.010, 0.005), n=12) * 0.7)
        ex, ey = cx + R * math.cos(math.radians(254)), cy + R * math.sin(math.radians(254))
        glowdot(cv, ex, ey, 0.03, '#5aa8ff', 3.5, 1.0)
        K.planet(cv, ex, ey, 0.028, 'earth')
        tx, ty = cx + R * math.cos(math.radians(281)), cy + R * math.sin(math.radians(281))
        lump(cv, tx, ty, 0.13, '#9a948c', seed=21, light=(-0.6, -0.6), rim=0.5)
        mm = lump(cv, tx, ty, 0.13, seed=21, shape_only=True)
        tex(cv, mm, 0.2, 40)
        cv.add('#a8c8ff', np.clip(mm - shift(mm, -0.012, 0.004), 0, 1) * 0.7)
    inside(cv, d, draw)
    return lode_fin(cv, d)


@reg
def hz_bonus_trojan_swarm():
    cv, d = lode(9209, 'outer')

    def draw():
        K.planet(cv, 0.68, 0.30, 0.10, 'jupiter')
        rng = np.random.default_rng(9)
        rocks = []
        for i in range(16):
            x, y = 0.15 + 0.7 * rng.random(), 0.18 + 0.68 * rng.random()
            r = 0.016 + 0.05 * rng.random() ** 2
            if math.hypot(x - 0.68, y - 0.30) < 0.13 and r < 0.04:
                continue
            rocks.append((r, x, y, i))
        rocks += [(0.085, 0.36, 0.62, 99), (0.06, 0.62, 0.70, 98), (0.045, 0.24, 0.38, 97)]
        for (r, x, y, i) in sorted(rocks):
            lump(cv, x, y, r, ['#8a5a40', '#9a6448', '#7a4e3a'][i % 3], seed=30 + i, light=(-0.6, -0.6), rim=0.45)
    inside(cv, d, draw)
    return lode_fin(cv, d)


@reg
def hz_bonus_centaur_planetoid():
    cv, d = lode(9210, 'outer')

    def draw():
        K.planet(cv, 0.22, 0.30, 0.05, 'saturn', base='#e8dcc0')
        K.planet(cv, 0.80, 0.72, 0.035, 'neptune')
        cx, cy, r = 0.52, 0.52, 0.16
        cv.add('#c8d8ff', blur(ell(cx, cy, r * 1.6), 0.06) * 0.45)
        n = noise(cv.rng, 18, 3)
        col = full3('#a85a40') * (0.8 + 0.4 * n[..., None])
        frost = np.clip((noise(cv.rng, 10, 3) - 0.58) * 6, 0, 1)[..., None]
        col = col * (1 - frost * 0.8) + C('#f0f4ff') * frost * 0.8
        orb(cv, cx, cy, r, np.clip(col, 0, 1), light=(-0.6, -0.5, 0.6), amb=0.06)
        cv.add('#e0e8ff', blur(ell(cx, cy, r * 1.25), 0.03) * np.clip(1 - ell(cx, cy, r * 0.95, soft=4.0), 0, 1) * 0.35)
    inside(cv, d, draw)
    return lode_fin(cv, d)


@reg
def hz_bonus_jupiter_family_comet():
    cv, d = lode(9211, 'outer')

    def draw():
        cv.add('#ffe0a0', blur(ell(0.05, 0.95, 0.25), 0.08) * 0.5)
        comet_tail(cv, 0.52, 0.48, -40, 0.45, 0.05, '#c8e0ff', 0.55, w1=0.16)
        m = union(lumpy(0.42, 0.60, 0.13, 3, k=0.12, sx=1.15), lumpy(0.59, 0.43, 0.09, 4, k=0.12), rot(rect(0.46, 0.47, 0.56, 0.56), 45, 0.51, 0.515))
        old = cv.LIGHT
        cv.LIGHT = (-0.6, 0.6)
        cv.shape(m, '#34302c', bevel=0.06, depth=1.3, gloss=0.1, shadow=0, outline=0.7)
        cv.LIGHT = old
        tex(cv, m, 0.3, 45)
        cv.add('#f0e0c8', np.clip(m - shift(m, 0.016, -0.016), 0, 1) * 0.8)
        for (x, y, a, L) in ((0.32, 0.66, 205, 0.20), (0.38, 0.72, 235, 0.18), (0.52, 0.52, 190, 0.16)):
            ra = math.radians(a)
            jm = poly([(x, y), (x + L * math.cos(ra) - 0.02 * math.sin(ra), y - L * math.sin(ra) - 0.02 * math.cos(ra)),
                       (x + L * math.cos(ra) + 0.02 * math.sin(ra), y - L * math.sin(ra) + 0.02 * math.cos(ra))], soft=2.0)
            cv.add('#ffffff', blur(jm, 0.006) * 0.85)
    inside(cv, d, draw)
    return lode_fin(cv, d)


@reg
def hz_bonus_scattered_disc_object():
    cv, d = lode(9212, 'tno', field=('#020208', '#08081a'))

    def draw():
        sunstar(cv, 0.22, 0.22, 0.010, spikes=4, slen=0.08, halo=5.0)
        cx, cy, r = 0.57, 0.57, 0.25
        n = noise(cv.rng, 12, 3)
        col = full3('#e4e8f0') * (0.85 + 0.25 * n[..., None])
        dk = np.clip((noise(cv.rng, 5, 3) - 0.55) * 5, 0, 1)[..., None] * 0.35
        col = col * (1 - dk) + C('#a8a0a8') * dk
        orb(cv, cx, cy, r, np.clip(col, 0, 1), light=(-0.7, -0.7, 0.35), amb=0.03, gamma=0.8)
        cv.add('#fffef8', np.clip(ell(cx, cy, r) - shift(ell(cx, cy, r), 0.015, 0.015), 0, 1) * 0.6)
    inside(cv, d, draw)
    return lode_fin(cv, d)


@reg
def hz_bonus_gravitational_focus():
    cv, d = lode(9213, 'tno', field=('#020208', '#0a0818'))

    def draw():
        cx, cy = 0.44, 0.44
        fl = line([(cx, cy), (0.95, 0.95)], mw(0.010, 0.005))
        cv.add('#ffe8b0', blur(fl, 0.004) * 0.55)
        cv.add('#ffe8b0', line([(cx, cy), (0.05, 0.05)], mw(0.006, 0.003)) * 0.2)
        cv.over('#000000', ell(cx, cy, 0.13))
        rm = ring(cx, cy, 0.165, 0.165, mw(0.024, 0.012))
        ang = np.arctan2(YN - cy, XN - cx)
        br = 0.6 + 0.4 * np.cos(2 * (ang - 0.6)) ** 2
        cv.glow(rm, '#ffd070', 0.03, 0.9)
        cv.add('#fff4d0', rm * br)
        cv.add('#4a4a5a', ring(cx, cy, 0.13, 0.13, mw(0.008, 0.004)) * 0.5)
    inside(cv, d, draw)
    return lode_fin(cv, d)


@reg
def hz_bonus_heliopause():
    cv, d = lode(9214, 'tno', field=('#03030c', '#0c0a20'))

    def draw():
        cx, cy, R = 1.05, 0.55, 0.60
        dist = np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2) - R
        blue = np.clip(1 - dist / 0.16, 0, 1) * (dist > 0)
        vio = np.clip(1 + dist / 0.16, 0, 1) * (dist <= 0)
        cv.add('#3a7aff', blue ** 1.5 * 0.85)
        cv.add('#a050ff', vio ** 1.5 * 0.85)
        cv.add('#e8e0ff', np.clip(1 - np.abs(dist) / mw(0.014, 0.007), 0, 1) * 0.9)
        n = noise(cv.rng, 10, 2)
        cv.add('#c8b8ff', np.clip(1 - np.abs(dist) / 0.08, 0, 1) * np.clip((n - 0.5) * 2, 0, 1) * 0.4)
        sunstar(cv, 0.84, 0.50, 0.006, spikes=0, halo=4.0, strength=0.7)
        px, py = 0.48, 0.32
        cv.add('#ffffff', line([(px + 0.01, py + 0.01), (px + 0.14, py + 0.08)], mw(0.006, 0.003)) * 0.3)
        cv.shape(rot(ell(px, py, 0.045, 0.03), 30, px, py), '#f2efe6', bevel=0.01, gloss=0.6, shadow=0, outline=0.6)
        cv.shape(line([(px + 0.01, py + 0.015), (px + 0.05, py + 0.05)], mw(0.012, 0.006)), '#8a8478', bevel=0, shadow=0, outline=0.4)
        cv.shape(line([(px - 0.03, py + 0.02), (px - 0.08, py + 0.07)], mw(0.008, 0.004)), '#8a8478', bevel=0, shadow=0, outline=0.4)
    inside(cv, d, draw)
    return lode_fin(cv, d)


# ============================================================== BR: TILE IMPROVEMENTS (the worked plot at a slant)
@reg
def hz_impr_geostationary_platform():
    cv = Canvas(9301)
    K.space(cv, '#040818', nstars=50)
    K.planet(cv, 0.5, 1.30, 0.66, 'earth', light=(-0.4, -0.85))
    # the beam down to the Earth
    cv.add('#ffe0a0', blur(poly([(0.48, 0.50), (0.52, 0.50), (0.60, 0.80), (0.40, 0.80)]), 0.02) * 0.3)
    tm = truss((0.08, 0.36), (0.92, 0.30), 0.045, 12, mw(0.012, 0.007))
    for (x, y) in ((0.20, 0.25), (0.34, 0.24), (0.66, 0.22), (0.80, 0.21)):
        panel(cv, x, y, 0.12, 0.12, -4, '#2a4fb3', grid=4)
    for (x, y) in ((0.20, 0.42), (0.34, 0.41), (0.66, 0.39), (0.80, 0.38)):
        panel(cv, x, y, 0.12, 0.10, -4, '#2a4fb3', grid=4)
    cv.shape(tm, '#c8ccd2', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.55, ow=mw(0.008, 0.004))
    cv.shape(rrect(0.43, 0.27, 0.57, 0.40, 0.015), '#e8ecf0', bevel=0.015, gloss=0.6, shadow=0.35, outline=0.6)
    cv.over('#e8b030', rect(0.43, 0.33, 0.57, 0.345) * 0.9)
    cv.shape(rect(0.49, 0.40, 0.51, 0.44), '#8a929c', bevel=0.004, gloss=0.4, shadow=0.2, outline=0.5)
    dish = sub(ell(0.5, 0.47, 0.09, 0.05), shift(ell(0.5, 0.47, 0.09, 0.05), 0, 0.022))
    cv.shape(dish, '#f2f4f6', bevel=0.012, gloss=0.6, shadow=0.3, outline=0.6)
    cv.shape(line([(0.5, 0.47), (0.5, 0.53)], mw(0.010, 0.005)), '#9aa0a8', bevel=0, shadow=0, outline=0.4)
    glowdot(cv, 0.5, 0.535, mw(0.010, 0.006), '#ffd070', 2.5, 0.8)
    return fin(cv, 'steel')


@reg
def hz_impr_lagrange_depot():
    cv = Canvas(9302)
    K.space(cv, '#050814', nstars=60)
    K.planet(cv, 0.88, 0.90, 0.34, 'moon', light=(-0.7, -0.6))
    K.planet(cv, 0.12, 0.14, 0.045, 'earth')
    cx, cy = 0.46, 0.46
    items = [(0.20, 0.34, 'tank'), (0.72, 0.28, 'sphere'), (0.76, 0.58, 'crate'), (0.24, 0.70, 'sphere'), (0.50, 0.18, 'crate'), (0.50, 0.76, 'tank')]
    cv.add('#c8ccd2', lines([((cx, cy), (x, y)) for (x, y, k) in items], mw(0.007, 0.004)) * 0.7)
    for (x, y, k) in items:
        if k == 'tank':
            hm = capsule(x, y, 0.20, 0.08, 15, 0.5)
            cv.shape(hm, cyl_col('#f2f4f6', x, y, 15, 0.08, -1, 0.3), bevel=0.01, gloss=0.6, shadow=0.3, outline=0.6, grad=0)
            cv.over('#e8a030', hm * np.clip(1 - np.abs(local(x, y, 15)[0]) / 0.012, 0, 1) * 0.8)
        elif k == 'sphere':
            ball(cv, x, y, 0.065, '#f0f2f4', sh=0.3)
        else:
            crates(cv, [(x, y, 0.05)], '#c8a050')
    cv.shape(rrect(cx - 0.07, cy - 0.05, cx + 0.07, cy + 0.05, 0.015), '#d8dce2', bevel=0.015, gloss=0.6, shadow=0.35, outline=0.6)
    cv.over('#2a4060', rect(cx - 0.05, cy - 0.025, cx + 0.05, cy + 0.0) * 0.9)
    glowdot(cv, cx + 0.06, cy - 0.05, mw(0.010, 0.005), '#ff4a3a', 3.0, 0.9)
    glowdot(cv, cx - 0.06, cy + 0.05, mw(0.010, 0.005), '#3aff7a', 3.0, 0.9)
    return fin(cv, 'steel')


@reg
def hz_impr_capture_rig():
    cv = Canvas(9303)
    K.space(cv, '#050814', nstars=60)
    K.planet(cv, 0.15, 0.17, 0.07, 'earth')
    rx, ry, r = 0.44, 0.58, 0.22
    lump(cv, rx, ry, r, '#8a847c', seed=41, light=(-0.6, -0.6), rim=0.5)
    m = lump(cv, rx, ry, r, seed=41, shape_only=True)
    tex(cv, m, 0.2, 40)
    # the bag of netting
    net = Z()
    for k in range(-8, 9):
        net = union(net, line([(rx + k * 0.05 - 0.4, ry - 0.4), (rx + k * 0.05 + 0.4, ry + 0.4)], mw(0.008, 0.004)),
                    line([(rx + k * 0.05 + 0.4, ry - 0.4), (rx + k * 0.05 - 0.4, ry + 0.4)], mw(0.008, 0.004)))
    big = np.clip(blur(m, 0.01) * 2, 0, 1)
    cv.add('#e8eef6', net * big * 0.55)
    cv.add('#c8d0dc', np.clip(big - m, 0, 1) * 0.5)
    # cinch lines up to the craft
    for (x, y) in ((0.30, 0.42), (0.50, 0.38), (0.62, 0.48)):
        cv.add('#e8eef6', line([(x, y), (0.70, 0.24)], mw(0.008, 0.004)) * 0.85)
    flare(cv, 0.86, 0.15, -30, 0.08, 0.014, '#5ab8ff')
    flare(cv, 0.88, 0.22, 10, 0.07, 0.012, '#5ab8ff')
    cv.shape(rot(rrect(0.68, 0.14, 0.86, 0.24, 0.02), 15, 0.77, 0.19), '#e8b040', bevel=0.015, gloss=0.6, shadow=0.35, outline=0.6)
    cv.shape(rot(rect(0.72, 0.16, 0.78, 0.20), 15, 0.75, 0.18), '#2a4060', bevel=0.004, gloss=0.6, shadow=0, outline=0.4)
    return fin(cv, 'steel')


@reg
def hz_impr_salvage_tender():
    cv = Canvas(9304)
    K.space(cv, '#04060e', nstars=60)
    cv.add('#2a6ad8', blur(ell(0.5, 1.15, 0.8, 0.2), 0.06) * 0.5)
    oldsat(cv, 0.34, 0.62, 0.11, 25, 'drum', '#8a7048', broken=True)
    # the tender and its two arms
    tx, ty = 0.70, 0.30
    for (p, q) in (((0.64, 0.36), (0.50, 0.44)), ((0.70, 0.40), (0.52, 0.62))):
        el = ((p[0] + q[0]) / 2 + 0.04, (p[1] + q[1]) / 2 + 0.03)
        cv.shape(line([p, el, q], 0.024), '#e8a030', bevel=0.008, gloss=0.6, shadow=0.35, outline=0.6)
        ball(cv, el[0], el[1], 0.018, '#8a929c')
        cv.shape(lines([(q, (q[0] - 0.03, q[1] - 0.02)), (q, (q[0] - 0.03, q[1] + 0.02))], 0.012), '#5a626c', bevel=0, shadow=0, outline=0.5)
    cv.shape(rrect(tx - 0.10, ty - 0.08, tx + 0.10, ty + 0.08, 0.025), '#f0c040', bevel=0.02, gloss=0.6, shadow=0.4, outline=0.65)
    cv.shape(rrect(tx - 0.06, ty - 0.05, tx + 0.02, ty + 0.0, 0.01), '#2a4060', bevel=0.006, gloss=0.8, shadow=0, outline=0.5)
    flare(cv, tx + 0.10, ty - 0.04, -20, 0.06, 0.012, '#7ff0ff')
    # sparks of the cutter
    sx, sy = 0.50, 0.46
    cv.glow(ell(sx, sy, 0.02), '#ffb050', 0.05, 1.0)
    glint(cv, sx, sy, 0.06, '#fff4c0')
    sp = [((sx, sy), (sx + 0.08 * math.cos(a), sy + 0.06 * math.sin(a))) for a in np.linspace(0.3, 2.6, 9)]
    cv.add('#ffc860', lines(sp, mw(0.007, 0.004)) * 0.9)
    return fin(cv, 'steel')


def crossing_paths(cv, cx, cy, cols=('#3ad8ff', '#5ab8ff', '#3affd8'), a=0.35):
    from icons_r3_oh import bez as bez3
    paths = [bez3((XMIN, cy - 0.25), (cx - 0.25, cy - 0.30), (cx + 0.10, cy + 0.20), (XMAX, cy + 0.10), 40),
             bez3((XMIN, cy + 0.30), (cx - 0.20, cy + 0.20), (cx + 0.25, cy - 0.30), (XMAX, cy - 0.30), 40),
             bez3((cx - 0.05, -0.05), (cx + 0.20, cy - 0.10), (cx - 0.20, cy + 0.10), (cx + 0.10, 1.05), 40)]
    for i, p in enumerate(paths):
        cv.add(cols[i % len(cols)], blur(line(p, 0.06), 0.02) * a)
        cv.add('#c8f8ff', line(p, mw(0.008, 0.004)) * a * 1.8)
    return paths


@reg
def hz_impr_corridor_beacon():
    cv = Canvas(9305)
    K.space(cv, '#030612', nstars=60)
    crossing_paths(cv, 0.5, 0.52)
    # the beacon spindle with its turning light and three antennas
    cv.shape(lines([((0.5, 0.40), (0.30, 0.30)), ((0.5, 0.42), (0.72, 0.34)), ((0.5, 0.62), (0.68, 0.72))], mw(0.010, 0.005)), '#c8ccd2', bevel=0, shadow=0.2, outline=0.5)
    for (x, y) in ((0.30, 0.30), (0.72, 0.34), (0.68, 0.72)):
        ball(cv, x, y, 0.016, '#e8ecf0')
    sp = union(poly([(0.47, 0.24), (0.53, 0.24), (0.545, 0.80), (0.5, 0.88), (0.455, 0.80)]), ell(0.5, 0.52, 0.05, 0.03))
    cv.shape(sp, agrad('#f4f6f8', '#6a727c', 15), bevel=0.02, gloss=0.6, shadow=0.35, outline=0.6)
    cv.over('#e8b030', rect(0.45, 0.55, 0.55, 0.57) * sp * 0.9)
    beam = poly([(0.5, 0.20), (0.05, 0.08), (0.05, 0.20)], soft=3.0)
    cv.add('#fff4c0', blur(beam, 0.02) * 0.45)
    beam2 = poly([(0.5, 0.20), (0.95, 0.24), (0.95, 0.34)], soft=3.0)
    cv.add('#fff4c0', blur(beam2, 0.02) * 0.3)
    cv.shape(rrect(0.465, 0.15, 0.535, 0.25, 0.02), '#fff0b0', bevel=0.01, gloss=0.9, shadow=0.2, outline=0.55)
    cv.glow(ell(0.5, 0.20, 0.03), '#ffe080', 0.06, 1.0)
    return fin(cv, 'steel')


@reg
def hz_impr_asteroid_processing_rig():
    cv = Canvas(9306)
    K.space(cv, '#04050c', nstars=50)
    cv.add('#ffd890', blur(ell(-0.05, -0.05, 0.25), 0.1) * 0.8)
    lump(cv, 0.58, 0.92, 0.40, '#3c3834', seed=51, light=(-0.6, -0.6), rim=0.4)
    m = lump(cv, 0.58, 0.92, 0.40, seed=51, shape_only=True)
    tex(cv, m, 0.25, 30)
    hx, hy = 0.60, 0.56
    # the sunlight focused by the mirror on to the hood
    cv.add('#fff4c8', blur(poly([(0.16, 0.18), (0.36, 0.34), (hx + 0.03, hy - 0.03), (hx - 0.03, hy - 0.05)]), 0.02) * 0.55)
    cv.shape(ell(hx, hy + 0.02, 0.13, 0.10) * band(-1, hy + 0.02), agrad('#f0f2f4', '#7a828c', 50), bevel=0.03, gloss=0.7, shadow=0.4, outline=0.6)
    cv.glow(ell(hx - 0.02, hy - 0.04, 0.03), '#ff9a30', 0.04, 0.9)
    cv.add('#fff0c0', ell(hx - 0.02, hy - 0.045, 0.02, soft=2.0))
    cv.shape(rect(hx - 0.14, hy + 0.015, hx + 0.14, hy + 0.04), '#5a626c', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.6)
    # the mirror
    mm = rot(ell(0.24, 0.24, 0.15, 0.07), -40, 0.24, 0.24)
    cv.shape(mm, agrad('#ffffff', '#8a96a8', 40), bevel=0.02, gloss=0.9, shadow=0.3, outline=0.6)
    cv.add('#ffffff', rot(ell(0.21, 0.21, 0.07, 0.02, soft=4.0), -40, 0.21, 0.21) * 0.6)
    cv.shape(line([(0.30, 0.30), (hx - 0.08, hy - 0.02)], mw(0.012, 0.006)), '#8a929c', bevel=0, shadow=0.2, outline=0.4)
    return fin(cv, 'steel')


@reg
def hz_impr_volatile_extraction_rig():
    cv = Canvas(9307)
    cv.fill(vgrad('#010208', '#0a0e1c', 0.0, 0.58))
    K.stars(cv, 40, region=lambda x, y: y < 0.55)
    sunstar(cv, 0.84, 0.14, 0.012, spikes=4, slen=0.07, halo=5.0)
    gr = band(0.58, 1.1)
    n = noise(cv.rng, 8, 3)
    cv.over(np.clip(mix('#b8a49a', '#dce4ec', 0.5) * (0.75 + 0.5 * n[..., None]), 0, 1) * 1.0, gr)
    cv.add('#ffffff', gr * np.clip((n - 0.6) * 4, 0, 1) * 0.5)
    cv.mul(gr * vgrad('#000000', '#ffffff', 0.58, 1.0)[..., 0], 0.2)
    # vapour from the borehole into the tank
    bx, by = 0.36, 0.82
    for (x, y, s, a) in ((0.36, 0.70, 0.06, 0.6), (0.40, 0.58, 0.08, 0.5), (0.46, 0.46, 0.09, 0.4)):
        cv.over('#f4f8ff', blur(ell(x, y, s), 0.03) * a)
    K.mast(cv, bx, by, 0.52, '#c8ccd2', beacon='#ff5a4a')
    cv.shape(ell(bx, by, 0.06, 0.02), '#3a3a40', bevel=0.004, gloss=0, shadow=0, outline=0.5)
    cv.shape(line([(bx + 0.02, by - 0.02), (0.56, by - 0.06), (0.62, by - 0.06)], mw(0.016, 0.009)), '#8a929c', bevel=0.004, gloss=0.5, shadow=0.3, outline=0.55)
    K.tank(cv, 0.66, 0.88, 0.22, '#e8ecf0', '#3a8ad8')
    # reactor module with glowing radiator fins
    cv.shape(rrect(0.78, 0.70, 0.90, 0.84, 0.015), '#8a929c', bevel=0.012, gloss=0.5, shadow=0.35, outline=0.6)
    for k in range(3):
        fm = rect(0.76 + k * 0.05, 0.50, 0.785 + k * 0.05, 0.70)
        cv.glow(fm, '#ff5a20', 0.02, 0.4)
        cv.shape(fm, vgrad('#ff8a40', '#a83a10', 0.5, 0.7), bevel=0.004, gloss=0.4, shadow=0.2, outline=0.55)
    return fin(cv, 'steel')


@reg
def hz_impr_trojan_mining_station():
    cv = Canvas(9308)
    K.space(cv, '#060610', nstars=60)
    K.planet(cv, 0.86, 0.14, 0.06, 'jupiter')
    rocks = [(0.16, 0.28, 0.07), (0.82, 0.56, 0.09), (0.22, 0.78, 0.10), (0.64, 0.86, 0.06), (0.50, 0.14, 0.05)]
    cx, cy = 0.48, 0.50
    paths = Z()
    for (x, y, r) in rocks:
        paths = union(paths, dashed_arc((cx + x) / 2, (cy + y) / 2, math.hypot(x - cx, y - cy) / 2, 0.03, 0, 180, mw(0.008, 0.004), n=7, tilt=-math.degrees(math.atan2(y - cy, x - cx))))
    cv.add('#c8d8ff', paths * 0.6)
    for i, (x, y, r) in enumerate(rocks):
        lump(cv, x, y, r, ['#8a5a40', '#9a6448', '#7a4e3a'][i % 3], seed=60 + i, light=(-0.6, -0.6), rim=0.45)
    for (x, y) in ((0.33, 0.39), (0.65, 0.53), (0.36, 0.66)):
        cv.shape(rrect(x - 0.022, y - 0.014, x + 0.022, y + 0.014, 0.006), '#f0f2f4', bevel=0.006, gloss=0.6, shadow=0.2, outline=0.6)
        glowdot(cv, x - 0.026, y, mw(0.008, 0.004), '#7ff0ff', 2.5, 0.8)
    wheel(cv, cx, cy, 0.12, k=0.5, tilt=-10, tube=0.022, col='#e8ecf0', spokes=4, hub=0.035, win='#ffd890', nwin=6)
    panel(cv, cx, cy - 0.10, 0.12, 0.04, -10, '#2a4fb3', grid=3)
    return fin(cv, 'steel')


@reg
def hz_impr_ice_dwarf_station():
    cv = Canvas(9309)
    cv.fill(vgrad('#000000', '#04040c', 0.0, 0.64))
    K.stars(cv, 50, region=lambda x, y: y < 0.62)
    gr = band(0.64, 1.1)
    n = noise(cv.rng, 7, 3)
    cv.over(np.clip(vgrad('#c8ccd4', '#f4f6fa', 0.64, 1.0) * (0.9 + 0.2 * n[..., None]), 0, 1), gr)
    for _ in range(6):
        x, y = cv.rng.random(), 0.70 + 0.25 * cv.rng.random()
        cv.mul(ell(x, y, 0.06, 0.012, soft=2.0), 0.15)
    sunstar(cv, 0.82, 0.62, 0.010, spikes=4, slen=0.10, halo=6.0)
    K.dome_hab(cv, 0.40, 0.84, 0.44, glass='#bfe8ff', inner='#3a6a8a')
    K.mast(cv, 0.70, 0.86, 0.62, '#d8dce2', beacon='#ff5a4a')
    cv.shape(sub(ell(0.70, 0.30, 0.06, 0.04), shift(ell(0.70, 0.30, 0.06, 0.04), 0.0, 0.015)), '#f2f4f6', bevel=0.008, gloss=0.6, shadow=0.2, outline=0.55)
    return fin(cv, 'steel')


@reg
def hz_impr_focal_station():
    cv = Canvas(9310)
    K.space(cv, '#020208', nstars=70)
    sx, sy = 0.20, 0.22
    sunstar(cv, sx, sy, 0.008, spikes=4, slen=0.06, halo=4.0)
    rm = ring(sx, sy, 0.065, 0.065, mw(0.012, 0.006))
    cv.glow(rm, '#ffd070', 0.02, 0.8)
    cv.add('#fff4d0', rm * 0.9)
    bowl(cv, 0.64, 0.62, 0.26, k=0.72, ang=-35, col='#eef0f4', axis=(0.5, 0.45), feed=False)
    # the black occulting disc on its boom, between the dish and the Sun
    ox, oy = 0.38, 0.40
    cv.shape(line([(0.64, 0.62), (ox, oy)], mw(0.014, 0.008)), '#8a929c', bevel=0.004, gloss=0.4, shadow=0.2, outline=0.5)
    om = rot(ell(ox, oy, 0.09, 0.06), -35, ox, oy)
    cv.shape(om, '#14161c', bevel=0.012, gloss=0.4, shadow=0.3, outline=0.7)
    cv.add('#8a96aa', np.clip(om - shift(om, 0.01, 0.01), 0, 1) * 0.6)
    return fin(cv, 'steel')


@reg
def hz_impr_heliopause_station():
    cv = Canvas(9311)
    K.space(cv, '#020210', nstars=60)
    # the glowing curtain of the boundary behind
    n = noise(cv.rng, 3, 2)
    xs = XN + (n - 0.5) * 0.3
    folds = 0.5 + 0.5 * np.sin(xs * 22)
    curtain = np.clip(1 - np.abs(YN - 0.45 - 0.08 * np.sin(XN * 4)) / 0.32, 0, 1) ** 1.2
    cv.add('#4a8aff', curtain * folds * 0.45 * (1 - np.clip(XN, 0, 1))[...])
    cv.add('#a060ff', curtain * folds * 0.45 * np.clip(XN, 0, 1))
    cv.add('#e8e0ff', curtain * np.clip(folds - 0.8, 0, 1) * 1.2)
    # the lone station and its long sensor booms
    cx, cy = 0.5, 0.56
    cv.shape(lines([((cx, cy), (0.06, 0.40)), ((cx, cy), (0.94, 0.74)), ((cx, cy), (0.62, 0.95)), ((cx, cy), (0.40, 0.18))], mw(0.010, 0.005)), '#c8ccd2', bevel=0, shadow=0.2, outline=0.45)
    for (x, y) in ((0.06, 0.40), (0.94, 0.74), (0.40, 0.18)):
        cv.shape(rect(x - 0.02, y - 0.012, x + 0.02, y + 0.012), '#e8b040', bevel=0.004, gloss=0.5, shadow=0, outline=0.5)
    cv.shape(rrect(cx - 0.07, cy - 0.06, cx + 0.07, cy + 0.06, 0.015), '#e8ecf0', bevel=0.015, gloss=0.6, shadow=0.35, outline=0.6)
    cv.over('#e8b030', rect(cx - 0.07, cy - 0.005, cx + 0.07, cy + 0.01) * 0.8)
    bowl(cv, cx - 0.02, cy - 0.12, 0.08, k=0.6, ang=20, col='#f2f4f6', axis=(0.3, 0.6), feed=True)
    return fin(cv, 'steel')


# ============================================================== BR: BUILDINGS
@reg
def hz_geostationary_power_relay():
    cv = Canvas(9401)
    K.space(cv, '#04081a', nstars=50)
    K.planet(cv, 0.14, 0.16, 0.08, 'earth')
    # the habitat hull in perspective, the rectenna spread on it
    hull = poly([(XMIN - 0.1, 0.56), (XMAX + 0.1, 0.56), (XMAX + 0.1, 1.1), (XMIN - 0.1, 1.1)])
    cv.shape(hull, vgrad('#7a828c', '#c8ccd2', 0.56, 1.0), bevel=0.006, gloss=0.3, shadow=0, outline=0.6)
    cv.mul(lines([((0.5 + k * 0.10, 0.56), (0.5 + k * 0.5, 1.1)) for k in range(-9, 10)], mw(0.006, 0.003)) * hull, 0.25)
    rect_ = poly([(0.30, 0.60), (0.70, 0.60), (0.94, 0.94), (0.06, 0.94)])
    cv.shape(rect_, '#3a3226', bevel=0.004, gloss=0.2, shadow=0.35, outline=0.65)
    gl = [((0.30 + 0.4 * k / 10, 0.60), (0.06 + 0.88 * k / 10, 0.94)) for k in range(11)]
    gl += [((0.30 - 0.24 * t, 0.60 + 0.34 * t), (0.70 + 0.24 * t, 0.60 + 0.34 * t)) for t in (0.08, 0.2, 0.34, 0.5, 0.68, 0.88)]
    cv.over('#d8a860', lines(gl, mw(0.008, 0.004)) * rect_ * 0.85)
    # the microwave beam from the bright point above
    beam = poly([(0.49, 0.12), (0.51, 0.12), (0.78, 0.80), (0.22, 0.80)], soft=3.0)
    cv.add('#ffb0a0', blur(beam, 0.03) * 0.28)
    for k in range(5):
        y = 0.26 + k * 0.11
        hw = 0.02 + (y - 0.12) * 0.40
        cv.add('#ffd0c0', arc(0.5, y, hw, 0.02 + k * 0.005, 0, 180, mw(0.008, 0.004)) * 0.5)
    glowdot(cv, 0.5, 0.11, 0.02, '#fff0e0', 4.0, 1.0)
    glint(cv, 0.5, 0.11, 0.06, '#ffffff')
    return fin(cv, 'steel')


@reg
def hz_kordylewski_dust_survey():
    cv = Canvas(9402)
    K.space(cv, '#060410', nstars=60)
    n = noise(cv.rng, 4, 4)
    cv.add('#c84a3a', np.clip((n - 0.40) * 2.0, 0, 1) * 0.40)
    cv.add('#ff9a7a', np.clip((noise(cv.rng, 9, 3) - 0.55) * 3, 0, 1) * 0.18)
    K.planet(cv, 0.84, 0.18, 0.06, 'earth')
    K.planet(cv, 0.72, 0.12, 0.022, 'moon')
    # the sweeper and its wide collector grid
    gx = [(0.28, 0.30), (0.86, 0.42), (0.80, 0.80), (0.20, 0.66)]
    grid = polys([gx])
    cv.add('#6af0ff', grid * 0.10)
    gl = []
    for t in np.linspace(0, 1, 7):
        gl.append(((gx[0][0] + (gx[1][0] - gx[0][0]) * t, gx[0][1] + (gx[1][1] - gx[0][1]) * t), (gx[3][0] + (gx[2][0] - gx[3][0]) * t, gx[3][1] + (gx[2][1] - gx[3][1]) * t)))
        gl.append(((gx[0][0] + (gx[3][0] - gx[0][0]) * t, gx[0][1] + (gx[3][1] - gx[0][1]) * t), (gx[1][0] + (gx[2][0] - gx[1][0]) * t, gx[1][1] + (gx[2][1] - gx[1][1]) * t)))
    gm = lines(gl, mw(0.008, 0.004))
    cv.glow(gm, '#6af0ff', 0.015, 0.6)
    cv.add('#d8ffff', gm * 0.85)
    cv.shape(lines([(gx[3], (0.14, 0.82)), (gx[2], (0.14, 0.82))], mw(0.010, 0.005)), '#c8ccd2', bevel=0, shadow=0.2, outline=0.5)
    cv.shape(rot(rrect(0.04, 0.76, 0.20, 0.88, 0.02), 20, 0.12, 0.82), '#e8ecf0', bevel=0.015, gloss=0.6, shadow=0.35, outline=0.6)
    flare(cv, 0.05, 0.88, 160, 0.06, 0.012, '#7ff0ff')
    return fin(cv, 'steel')


@reg
def hz_minimoon_ore_works():
    cv = Canvas(9403)
    cv.fill(vgrad('#2a1a14', '#140c0a'))
    # furnaces at the back
    for x in (0.22, 0.78):
        body = union(rect(x - 0.14, 0.12, x + 0.14, 0.50), ell(x, 0.12, 0.14, 0.06))
        cv.shape(body, '#4a3a34', bevel=0.02, gloss=0.3, shadow=0.4, outline=0.6)
        mouth = union(rect(x - 0.07, 0.30, x + 0.07, 0.46), ell(x, 0.30, 0.07, 0.05) * band(-1, 0.30))
        cv.glow(mouth, '#ff7a20', 0.05, 0.9)
        cv.over(vgrad('#fff4c0', '#ff6a10', 0.25, 0.46), mouth)
    # conveyor belt carrying ore lumps down to the crusher
    belt = poly([(0.0, 0.40), (0.06, 0.36), (0.56, 0.60), (0.52, 0.66)])
    cv.shape(belt, '#2a2a2e', bevel=0.01, gloss=0.4, shadow=0.45, outline=0.65)
    cv.shape(lines([((0.0, 0.40), (0.52, 0.66))], mw(0.014, 0.008)), '#6a6e76', bevel=0.004, gloss=0.4, shadow=0, outline=0.4)
    for (x, y, r, s) in ((0.12, 0.40, 0.035, 1), (0.24, 0.46, 0.04, 2), (0.36, 0.52, 0.035, 3), (0.50, 0.70, 0.035, 4), (0.53, 0.78, 0.03, 5)):
        lump(cv, x, y - 0.025, r, '#8a8680', seed=70 + s, rim=0.4)
    # the crusher: two toothed rollers
    for x in (0.44, 0.60):
        gm = K.gear(x, 0.88, 0.085, 10, 0.25)
        cv.shape(gm, agrad('#c8ccd2', '#5a5e66', 50), bevel=0.015, gloss=0.6, shadow=0.4, outline=0.6)
    cv.shape(rect(0.30, 0.80, 0.74, 0.82), '#3a3a40', bevel=0.004, gloss=0.3, shadow=0.2, outline=0.5)
    return fin(cv, 'steel')


@reg
def hz_derelict_heritage_survey():
    cv = Canvas(9404)
    cv.fill(vgrad('#1a2028', '#0c1014'))
    # spotlight cone
    cone = poly([(0.44, -0.02), (0.56, -0.02), (0.80, 0.78), (0.20, 0.78)], soft=3.0)
    cv.add('#fff4dc', blur(cone, 0.04) * 0.22)
    cv.add('#fff4dc', blur(ell(0.5, 0.80, 0.28, 0.05), 0.02) * 0.3)
    # pedestal and the blank label plate
    cv.shape(rect(0.34, 0.66, 0.66, 0.96), vgrad('#4a525c', '#2a3038', 0.66, 0.96), bevel=0.012, gloss=0.4, shadow=0.4, outline=0.6)
    cv.shape(ell(0.5, 0.66, 0.16, 0.035), '#6a727c', bevel=0.008, gloss=0.5, shadow=0, outline=0.55)
    cv.shape(rect(0.42, 0.76, 0.58, 0.82), '#d8b060', bevel=0.006, gloss=0.6, shadow=0.2, outline=0.55)
    cv.shape(line([(0.5, 0.66), (0.5, 0.52)], mw(0.012, 0.006)), '#8a929c', bevel=0, shadow=0.2, outline=0.5)
    # the small, old spherical satellite with long thin antennas
    cx, cy = 0.5, 0.40
    for a in (200, 225, 250, 290, 315, 340):
        ra = math.radians(a)
        cv.shape(line([(cx, cy), (cx + 0.40 * math.cos(ra), cy + 0.30 * math.sin(ra) + 0.10)], mw(0.010, 0.005)), '#c8ccd2', bevel=0, shadow=0.2, outline=0.45)
    ball(cv, cx, cy, 0.09, '#dfe4ea', light=(-0.5, -0.8))
    cv.add('#ffffff', ell(cx - 0.03, cy - 0.04, 0.025, soft=3.0) * 0.7)
    cv.over('#2a4060', ells([(cx - 0.02, cy + 0.03, 0.025, 0.016), (cx + 0.04, cy + 0.0, 0.018, 0.022)]) * 0.6)
    return fin(cv, 'steel')


@reg
def hz_corridor_toll_house():
    cv = Canvas(9405)
    K.space(cv, '#030612', nstars=60)
    from icons_r3_oh import bez as bez3
    p1 = bez3((XMIN, 0.92), (0.20, 0.80), (0.60, 0.40), (XMAX, 0.18), 40)
    p2 = bez3((XMIN, 0.26), (0.20, 0.36), (0.60, 0.70), (XMAX, 0.86), 40)
    for p, c in ((p1, '#3ad8ff'), (p2, '#ffc040')):
        cv.add(c, blur(line(p, 0.07), 0.02) * 0.40)
        cv.add('#ffffff', line(p, mw(0.008, 0.004)) * 0.6)
    glowdot(cv, 0.45, 0.555, 0.022, '#ffffff', 3.0, 1.0)
    # slow cargo pods queued on one path
    for i in (6, 10, 14):
        x, y = p1[i]
        cv.shape(rot(rrect(x - 0.035, y - 0.02, x + 0.035, y + 0.02, 0.008), 30, x, y), '#d8a040', bevel=0.008, gloss=0.6, shadow=0.2, outline=0.6)
    # the toll office and its counter display
    ox, oy = 0.74, 0.40
    cv.shape(rrect(ox - 0.11, oy - 0.07, ox + 0.11, oy + 0.08, 0.02), '#e8ecf0', bevel=0.015, gloss=0.6, shadow=0.35, outline=0.6)
    cv.shape(rect(ox - 0.08, oy - 0.03, ox + 0.08, oy + 0.03), '#ffd890', bevel=0.004, gloss=0.5, shadow=0, outline=0.5)
    cv.over('#5a3a20', rect(ox - 0.08, oy + 0.0, ox + 0.08, oy + 0.03) * 0.5)
    cv.shape(rect(ox - 0.10, oy - 0.20, ox + 0.10, oy - 0.10), '#1a2030', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.6)
    cv.shape(line([(ox, oy - 0.10), (ox, oy - 0.07)], mw(0.012, 0.006)), '#8a929c', bevel=0, shadow=0, outline=0.4)
    for k, h in enumerate((0.05, 0.075, 0.035, 0.06, 0.045)):
        bm = rect(ox - 0.085 + k * 0.036, oy - 0.115 - h, ox - 0.06 + k * 0.036, oy - 0.115)
        cv.add(['#3affd8', '#ffc040'][k % 2], bm * 0.9)
    return fin(cv, 'steel')


@reg
def hz_comet_water_works():
    cv = Canvas(9406)
    cv.fill(vgrad('#c8d8e4', '#7a8ea0'))
    # heated tank of melting comet ice at the bottom
    cv.glow(rect(0.06, 0.92, 0.94, 0.98), '#ff7a20', 0.04, 0.8)
    tk = rect(0.06, 0.70, 0.94, 0.94)
    cv.shape(tk, '#5a646e', bevel=0.012, gloss=0.4, shadow=0.4, outline=0.6)
    cv.over('#2a5a8a', rect(0.09, 0.73, 0.91, 0.80) * 0.9)
    for (x, s) in ((0.20, 1), (0.42, 2), (0.66, 3), (0.84, 4)):
        lump(cv, x, 0.745, 0.05, '#2a2624', seed=80 + s, rim=0.3)
    cv.add('#e8f4ff', rect(0.09, 0.72, 0.91, 0.735) * 0.4)
    # tall clear distillation columns with blue water
    for i, x in enumerate((0.24, 0.50, 0.76)):
        cm = rrect(x - 0.075, 0.06, x + 0.075, 0.70, 0.04)
        lvl = (0.40, 0.25, 0.15)[i]
        cv.over('#e8f6ff', cm * 0.35)
        wm = cm * band(lvl, 1.0)
        cv.over(vgrad('#6ac8ff', '#1a6ad0', lvl, 0.70), wm * 0.9)
        bub = dots([(x + (cv.rng.random() - 0.5) * 0.09, lvl + 0.05 + cv.rng.random() * (0.6 - lvl), mw(0.008, 0.004)) for _ in range(8)])
        cv.add('#ffffff', bub * wm * 0.8)
        cv.add('#ffffff', cm * blur(rect(x - 0.05, 0.08, x - 0.03, 0.68), 0.006) * 0.6)
        cv.shape(np.clip(cm - ndi.minimum_filter(cm, size=int(mw(0.012, 0.006) * U)), 0, 1), '#e8f4ff', bevel=0, shadow=0.25, outline=0.4, ow=0.005)
        cv.shape(rect(x - 0.085, 0.04, x + 0.085, 0.08), '#8a96a2', bevel=0.006, gloss=0.5, shadow=0.3, outline=0.55)
    cv.shape(lines([((0.32, 0.20), (0.42, 0.20)), ((0.58, 0.14), (0.68, 0.14))], 0.025), '#5ab0f0', bevel=0.008, gloss=0.7, shadow=0.3, outline=0.55)
    return fin(cv, 'steel')


@reg
def hz_carbon_feedstock_works():
    cv = Canvas(9407)
    cv.fill(vgrad('#262226', '#121014'))
    # hopper of black crumbly rock
    cv.shape(poly([(0.02, 0.14), (0.30, 0.14), (0.24, 0.36), (0.08, 0.36)]), '#5a5e66', bevel=0.012, gloss=0.4, shadow=0.4, outline=0.6)
    rng = cv.rng
    cr = dots([(0.05 + 0.22 * rng.random(), 0.08 + 0.08 * rng.random(), 0.014 + 0.012 * rng.random()) for _ in range(16)])
    cv.shape(cr, '#1e1c1c', bevel=0.008, gloss=0.3, shadow=0.2, outline=0.6)
    cv.shape(line([(0.16, 0.36), (0.30, 0.46)], 0.04), '#4a4e56', bevel=0.012, gloss=0.4, shadow=0.3, outline=0.6)
    # the hot retort
    rm = union(ell(0.48, 0.50, 0.20, 0.22), rect(0.42, 0.20, 0.54, 0.32))
    cv.glow(rm, '#ff5a10', 0.05, 0.6)
    cv.shape(rm, agrad('#8a8e96', '#3a3c42', 60), bevel=0.04, depth=1.3, gloss=0.6, shadow=0.45, outline=0.65)
    win = ell(0.48, 0.52, 0.10, 0.08)
    cv.over(rgrad(0.48, 0.52, 0.10, '#fff0b0', '#ff5010'), win)
    cv.shape(ring(0.48, 0.52, 0.10, 0.08, 0.016), '#5a5e66', bevel=0.004, gloss=0.5, shadow=0, outline=0.5)
    cv.glow(ell(0.48, 0.80, 0.14, 0.03), '#ff6a20', 0.04, 0.6)
    cv.shape(rect(0.36, 0.70, 0.60, 0.80), '#3a3c42', bevel=0.01, gloss=0.3, shadow=0.3, outline=0.6)
    # dark liquid pouring into a vat, spools of black fibre
    cv.shape(line([(0.66, 0.46), (0.80, 0.46), (0.80, 0.56)], 0.03), '#5a5e66', bevel=0.01, gloss=0.5, shadow=0.3, outline=0.6)
    cv.shape(union(rect(0.795, 0.56, 0.805, 0.70), ell(0.80, 0.70, 0.012)), '#141214', bevel=0.004, gloss=0.9, shadow=0, outline=0.4)
    cv.shape(rect(0.70, 0.70, 0.90, 0.82), '#4a4e56', bevel=0.01, gloss=0.4, shadow=0.35, outline=0.6)
    cv.shape(ell(0.80, 0.70, 0.10, 0.02), '#0e0c0e', bevel=0.004, gloss=0.9, shadow=0, outline=0.5)
    for (x, y) in ((0.14, 0.78), (0.26, 0.86)):
        cv.shape(ell(x, y, 0.08, 0.06), '#1a1a1c', bevel=0.02, gloss=0.5, shadow=0.4, outline=0.65)
        wl = lines([((x - 0.07, y + k * 0.02), (x + 0.07, y + k * 0.02 - 0.01)) for k in range(-2, 3)], mw(0.006, 0.003))
        cv.add('#6a6a72', wl * ell(x, y, 0.08, 0.06) * 0.5)
        cv.shape(ell(x + 0.07, y, 0.015, 0.06), '#c8ccd2', bevel=0.004, gloss=0.5, shadow=0, outline=0.5)
    return fin(cv, 'steel')


@reg
def hz_trojan_waystation():
    cv = Canvas(9408)
    K.space(cv, '#04060e', nstars=60)
    glowdot(cv, 0.16, 0.18, 0.018, '#5aa8ff', 4.0, 1.0)
    cv.add('#ffd890', blur(ell(1.1, 0.0, 0.3), 0.1) * 0.5)
    lump(cv, 0.38, 0.66, 0.24, '#8e8880', seed=91, light=(-0.4, -0.8), rim=0.5)
    m = lump(cv, 0.38, 0.66, 0.24, seed=91, shape_only=True)
    tex(cv, m, 0.2, 40)
    # the station docked on its top
    cv.shape(line([(0.46, 0.46), (0.54, 0.38)], 0.03), '#8a929c', bevel=0.008, gloss=0.4, shadow=0.3, outline=0.6)
    hm = capsule(0.62, 0.32, 0.26, 0.08, 20, 0.4)
    cv.shape(hm, cyl_col('#e8ecf0', 0.62, 0.32, 20, 0.08, -1, 0.3), bevel=0.01, gloss=0.6, shadow=0.35, outline=0.6, grad=0)
    cv.over('#ffd890', hm * np.clip(1 - np.abs(local(0.62, 0.32, 20)[1]) / 0.01, 0, 1) * 0.8)
    panel(cv, 0.66, 0.18, 0.18, 0.05, 20, '#2a4fb3')
    # a ship waiting beside it
    sx, sy = 0.80, 0.62
    hm2 = capsule(sx, sy, 0.20, 0.06, -15, 0.6)
    cv.shape(hm2, cyl_col('#f4f6f8', sx, sy, -15, 0.06, -1, 0.3), bevel=0.008, gloss=0.6, shadow=0.3, outline=0.6, grad=0)
    glowdot(cv, sx - 0.10, sy - 0.03, mw(0.010, 0.005), '#7ff0ff', 2.5, 0.7)
    return fin(cv, 'steel')


def spider_craft(cx, cy, s):
    legs = []
    for sg in (-1, 1):
        for k, a in enumerate((25, 0, -25)):
            ra = math.radians(a)
            kx, ky = cx + sg * s * 0.6 * math.cos(ra), cy - s * 0.35 - s * 0.3 * math.sin(ra)
            legs.append(((cx + sg * s * 0.2, cy - s * 0.05 * k), (kx, ky), (kx + sg * s * 0.25, cy + s * 0.45)))
    return union(lines(legs, mw(0.010, 0.005)), edge(ell(cx, cy - 0.01, s * 0.28, s * 0.20), mw(0.012, 0.006)))


@reg
def hz_trojan_claims_survey():
    cv = Canvas(9409)
    cv.fill(vgrad('#3a3430', '#1e1a18'))
    board = rect(0.06, 0.06, 0.94, 0.72)
    cv.shape(sub(rect(0.04, 0.04, 0.96, 0.74), board), '#8a6a44', bevel=0.012, gloss=0.4, shadow=0.4, outline=0.6)
    cv.over(vgrad('#14204a', '#0a1430', 0.06, 0.72), board)
    cv.add('#3a5a9a', lines([((x, 0.06), (x, 0.72)) for x in np.arange(0.12, 0.94, 0.08)] + [((0.06, y), (0.94, y)) for y in np.arange(0.12, 0.72, 0.08)], mw(0.004, 0.002)) * board * 0.35)
    rng = np.random.default_rng(5)
    pts = [(0.10 + 0.50 * rng.random(), 0.12 + 0.54 * rng.random(), 0.010 + 0.014 * rng.random()) for _ in range(30)]
    cv.shape(dots(pts) * board, '#c8784a', bevel=0.004, gloss=0.5, shadow=0, outline=0.5, ow=0.005)
    for (x, y, r) in pts[:6]:
        cv.shape(line([(x, y), (x, y - 0.07)], mw(0.008, 0.004)), '#e8e0d0', bevel=0, shadow=0, outline=0.4)
        cv.shape(poly([(x, y - 0.07), (x + 0.045, y - 0.055), (x, y - 0.04)]), ['#f2c22a', '#3ad870'][int(x * 10) % 2], bevel=0.004, gloss=0.5, shadow=0, outline=0.5)
    # the prospector drawn beside a copy of itself
    for x in (0.72, 0.86):
        cv.add('#e8f0ff', spider_craft(x, 0.36, 0.11) * 0.9)
    cv.add('#e8f0ff', line([(0.765, 0.30), (0.815, 0.30)], mw(0.008, 0.004)) * 0.7)
    cv.add('#e8f0ff', poly([(0.815, 0.285), (0.83, 0.30), (0.815, 0.315)]) * 0.7)
    person(cv, 0.24, 1.02, 0.40, 1, body='#6a8a4a', hair='#2a1a10', arm=(150, 170))
    return fin(cv, 'steel')


@reg
def hz_centaur_tholin_works():
    cv = Canvas(9410)
    cv.fill(vgrad('#2a3030', '#141818'))
    cv.add('#fff0d0', blur(band(0.0, 0.05), 0.02) * 0.3)
    # heap of brick-red crust and a tipping shovel
    cv.shape(ell(0.14, 0.86, 0.16, 0.12) * band(-1, 0.88), '#a8442a', bevel=0.03, gloss=0.2, shadow=0.4, outline=0.6)
    tex(cv, ell(0.14, 0.86, 0.16, 0.12), 0.3, 40)
    cv.shape(line([(0.08, 0.66), (0.28, 0.44)], 0.022), '#7a5030', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.6)
    sh = rot(rrect(0.27, 0.36, 0.37, 0.43, 0.02), -30, 0.32, 0.40)
    cv.shape(sh, '#9aa0a8', bevel=0.01, gloss=0.6, shadow=0.3, outline=0.6)
    fall = dots([(0.38 + 0.02 * cv.rng.random(), 0.42 + 0.12 * cv.rng.random(), 0.010) for _ in range(10)])
    cv.shape(fall, '#b84a2a', bevel=0.004, gloss=0.3, shadow=0, outline=0.5)
    # glowing culture vats
    for x in (0.44, 0.64):
        cv.glow(ell(x, 0.58, 0.08, 0.03), '#9aff60', 0.04, 0.7)
        body = union(rect(x - 0.09, 0.58, x + 0.09, 0.80), ell(x, 0.80, 0.09, 0.03))
        cv.shape(body, cyl_col('#9aa4aa', x, 0.69, 90, 0.18, -1, 0.3), bevel=0.012, gloss=0.5, shadow=0.4, outline=0.6, grad=0)
        cv.shape(ell(x, 0.58, 0.085, 0.028), rgrad(x, 0.58, 0.09, '#e0ffb0', '#5ab830'), bevel=0.004, gloss=0.6, shadow=0, outline=0.5)
        cv.over('#c84a2a', ell(x - 0.02, 0.58, 0.025, 0.01) * 0.7)
    # dark soil out into green beds
    cv.shape(poly([(0.72, 0.72), (0.98, 0.70), (0.98, 0.98), (0.70, 0.98)]), '#3a2618', bevel=0.012, gloss=0.2, shadow=0.4, outline=0.6)
    tex(cv, rect(0.70, 0.70, 0.98, 0.98), 0.4, 50)
    sp = []
    for r_ in range(3):
        for c_ in range(4):
            x, y = 0.75 + c_ * 0.06, 0.78 + r_ * 0.07
            sp += [((x, y), (x - 0.015, y - 0.035)), ((x, y), (x + 0.015, y - 0.035))]
    cv.shape(lines(sp, mw(0.012, 0.006)), '#6ae040', bevel=0, shadow=0.2, outline=0.4, ow=0.005)
    cv.shape(line([(0.62, 0.48), (0.76, 0.48), (0.80, 0.66)], 0.022), '#6a7078', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.55)
    return fin(cv, 'steel')


@reg
def hz_comet_rendezvous_works():
    cv = Canvas(9411)
    K.space(cv, '#04060e', nstars=60)
    cv.add('#ffe0a0', blur(ell(-0.05, 0.95, 0.25), 0.1) * 0.6)
    # the dark nucleus with its bright jets
    m = union(lumpy(0.44, 0.66, 0.26, 13, k=0.14, sx=1.3), lumpy(0.66, 0.46, 0.14, 14, k=0.12))
    old = cv.LIGHT
    cv.LIGHT = (-0.6, 0.5)
    cv.shape(m, '#36322e', bevel=0.08, depth=1.3, gloss=0.1, shadow=0, outline=0.7)
    cv.LIGHT = old
    tex(cv, m, 0.3, 40)
    cv.add('#f0e0c8', np.clip(m - shift(m, 0.02, -0.02), 0, 1) * 0.6)
    for (x, y, a, L) in ((0.22, 0.62, 160, 0.22), (0.30, 0.80, 200, 0.22), (0.62, 0.40, 120, 0.25)):
        ra = math.radians(a)
        jm = poly([(x, y), (x + L * math.cos(ra) - 0.03 * math.sin(ra), y - L * math.sin(ra) - 0.03 * math.cos(ra)),
                   (x + L * math.cos(ra) + 0.03 * math.sin(ra), y - L * math.sin(ra) + 0.03 * math.cos(ra))], soft=2.0)
        cv.add('#ffffff', blur(jm, 0.01) * 0.8)
    # small craft landing beside the jets
    for (x, y, a) in ((0.42, 0.40, 0), (0.52, 0.56, 10), (0.30, 0.48, -10)):
        flare(cv, x, y + 0.03, 90 + a, 0.06, 0.012, '#7ff0ff')
        cv.shape(rot(rrect(x - 0.035, y - 0.022, x + 0.035, y + 0.022, 0.008), a, x, y), '#e8ecf0', bevel=0.008, gloss=0.6, shadow=0.3, outline=0.6)
        cv.shape(lines([((x - 0.03, y + 0.02), (x - 0.045, y + 0.045)), ((x + 0.03, y + 0.02), (x + 0.045, y + 0.045))], mw(0.008, 0.004)), '#9aa0a8', bevel=0, shadow=0, outline=0.4)
    # the calendar of orbits in the corner
    ox, oy, orr = 0.80, 0.18, 0.11
    cv.shape(ring(ox, oy, orr, orr, 0.016), '#d8b040', bevel=0.004, gloss=0.6, shadow=0.3, outline=0.55)
    cv.add('#f0d080', lines([((ox + orr * 0.80 * math.cos(a), oy + orr * 0.80 * math.sin(a)), (ox + orr * 0.92 * math.cos(a), oy + orr * 0.92 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)], mw(0.008, 0.004)))
    cv.add('#f0d080', rot(ring(ox + 0.02, oy, 0.055, 0.03, mw(0.008, 0.004)), 25, ox, oy) * 0.8)
    glowdot(cv, ox - 0.03, oy + 0.01, mw(0.010, 0.006), '#ffffff', 2.5, 0.9)
    return fin(cv, 'steel')


@reg
def hz_cryovolatile_works():
    cv = Canvas(9412)
    cv.fill(vgrad('#2a4a6a', '#0e1e30'))
    n = noise(cv.rng, 30, 2)
    # frosted tanks and pipes
    for (x, base, w, h) in ((0.26, 0.92, 0.26, 0.66), (0.62, 0.92, 0.22, 0.52)):
        body = union(rect(x - w / 2, base - h, x + w / 2, base), ell(x, base - h, w / 2, w * 0.15), ell(x, base, w / 2, w * 0.15))
        cv.shape(body, cyl_col('#e8f0f8', x, base - h / 2, 90, w, -1, 0.35), bevel=0.02, gloss=0.6, shadow=0.45, outline=0.6, grad=0)
        cv.add('#ffffff', body * np.clip((n - 0.55) * 3, 0, 1) * 0.6)
    ball(cv, 0.86, 0.74, 0.11, '#e8f0f8', sh=0.4)
    cv.add('#ffffff', ell(0.86, 0.74, 0.11) * np.clip((n - 0.55) * 3, 0, 1) * 0.6)
    pm = union(line([(0.39, 0.40), (0.51, 0.40)], 0.035), line([(0.73, 0.56), (0.80, 0.62)], 0.035), line([(0.26, 0.26), (0.26, 0.10), (0.62, 0.10), (0.62, 0.40)], 0.03))
    cv.shape(pm, '#c8d4e0', bevel=0.012, gloss=0.6, shadow=0.35, outline=0.6)
    cv.add('#ffffff', pm * np.clip((n - 0.5) * 3, 0, 1) * 0.5)
    # glitter of ice
    for (x, y) in ((0.20, 0.40), (0.32, 0.70), (0.58, 0.60), (0.84, 0.70), (0.66, 0.80), (0.44, 0.10)):
        glint(cv, x, y, 0.035, '#ffffff')
    # the valve and its curl of pale blue vapour
    cv.shape(union(rect(0.43, 0.36, 0.47, 0.44), rect(0.40, 0.33, 0.50, 0.35)), '#c84a3a', bevel=0.006, gloss=0.6, shadow=0.3, outline=0.6)
    for (x, y, s, a) in ((0.46, 0.28, 0.035, 0.6), (0.50, 0.21, 0.05, 0.5), (0.47, 0.13, 0.06, 0.4), (0.40, 0.08, 0.06, 0.3)):
        cv.over('#c8eaff', blur(ell(x, y, s), 0.02) * a)
    return fin(cv, 'steel')


@reg
def hz_focal_relay_exchange():
    cv = Canvas(9413)
    cv.fill(vgrad('#0e141e', '#06080e'))
    # screen: a ring of light round a dark disc
    scr = rect(0.16, 0.06, 0.84, 0.46)
    cv.shape(sub(rect(0.13, 0.03, 0.87, 0.49), scr), '#3a4250', bevel=0.01, gloss=0.4, shadow=0.4, outline=0.6)
    cv.over('#04060c', scr)
    wall_stars(cv, scr, 14)
    rm = ring(0.5, 0.26, 0.12, 0.12, mw(0.022, 0.012))
    cv.glow(rm, '#ffd070', 0.03, 0.9)
    cv.add('#fff4d0', rm)
    cv.add('#3a8aff', line([(0.62, 0.26), (0.82, 0.26)], mw(0.008, 0.004)) * 0.6)
    # the switchboard with glowing jacks and patch cords
    sb = poly([(0.04, 0.62), (0.96, 0.62), (1.04, 1.04), (-0.04, 1.04)])
    cv.shape(sb, vgrad('#2a3240', '#161a22', 0.62, 1.0), bevel=0.012, gloss=0.4, shadow=0.4, outline=0.6)
    jacks = []
    for r_ in range(3):
        for c_ in range(10):
            x = 0.10 + c_ * 0.088 + r_ * 0.0
            y = 0.68 + r_ * 0.08
            jacks.append((x - (y - 0.62) * 0.1 * (0.5 - c_ / 9), y))
    cols = ['#3affb0', '#ffc040', '#5ab8ff', '#ff5a6a']
    for i, (x, y) in enumerate(jacks):
        glowdot(cv, x, y, mw(0.011, 0.006), cols[(i * 7) % 4], 2.5, 0.8)
    from icons_r3_oh import bez as bez3
    for (a, b, c) in ((3, 14, '#ffc040'), (7, 22, '#3affb0'), (11, 25, '#5ab8ff')):
        (x0, y0), (x1, y1) = jacks[a], jacks[b]
        cv.shape(line(bez3((x0, y0), (x0, y0 + 0.12), (x1, y1 + 0.12), (x1, y1), 20), mw(0.014, 0.008)), c, bevel=0.004, gloss=0.6, shadow=0.3, outline=0.55)
    # operators seen from behind
    for (x, c) in ((0.24, '#3a5a7a'), (0.74, '#6a3a5a')):
        human(cv, x, 0.92, 0.42, 1, body=c, back=True, hair='#2a1a10', arm=(40, 60))
    return fin(cv, 'steel')


@reg
def hz_heliopause_watch():
    cv = Canvas(9414)
    cv.fill(vgrad('#06060e', '#020206'))
    # the wall-sized display: the Sun's boundary round a tiny Sun
    disp = rect(XMIN - 0.1, 0.04, XMAX + 0.1, 0.70)
    cv.over(vgrad('#0a0a28', '#14103a', 0.04, 0.70), disp)
    cx, cy, R = 0.30, 0.38, 0.42
    dist = np.sqrt(((XN - cx) / 1.0) ** 2 + ((YN - cy) / 0.75) ** 2) - R
    glowb = np.clip(1 - np.abs(dist) / 0.10, 0, 1) ** 2
    cv.add('#5a7aff', glowb * (dist < 0) * 0.6 * disp)
    cv.add('#b060ff', glowb * (dist >= 0) * 0.6 * disp)
    cv.add('#f0e8ff', np.clip(1 - np.abs(dist) / mw(0.014, 0.007), 0, 1) * disp * 0.9)
    sunstar(cv, cx, cy, 0.010, spikes=4, slen=0.06, halo=5.0)
    cv.add('#ffe8a0', ring(cx, cy, 0.12, 0.09, mw(0.006, 0.003)) * 0.25)
    cv.shape(rect(XMIN - 0.1, 0.70, XMAX + 0.1, 0.725), '#2a2a38', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.6)
    # people watching in the darkened hall, seen from behind
    for (x, s, c) in ((0.12, 0.40, '#1a1a2a'), (0.36, 0.46, '#20202e'), (0.62, 0.42, '#1a1a2a'), (0.86, 0.48, '#20202e')):
        m, hand, (hx, hy), hr = fig(x, 1.08, s, 1, arm=0, arm2=0)
        cv.shape(m, c, bevel=0.006, gloss=0.2, shadow=0, outline=0.5)
        cv.add('#8a7aff', np.clip(m - shift(m, 0, 0.008), 0, 1) * 0.8)
    return fin(cv, 'steel')


# ============================================================== BA: THE LODES SURVEY (event picture, 256 px)
EVENTS = ['hz_ba_lodes_survey']


@reg
def hz_ba_lodes_survey():
    cv = Canvas(9501)
    K.space(cv, '#03040a', nstars=0)
    starfield(cv, 150, 0.7, big=3)
    sunstar(cv, 0.10, 0.16, 0.012, spikes=4, slen=0.10, halo=6.0)
    # far off: a rotating habitat and the bright line of a cargo tether
    cv.add('#fff4e0', line([(0.60, 0.05), (0.98, 0.30)], 0.006, soft=1.0) * 0.8)
    wheel(cv, 0.80, 0.18, 0.10, k=0.45, tilt=-12, tube=0.014, col='#dfe3ea', spokes=4, hub=0.018, win='#ffe0a0', nwin=6)
    # the transfer path drawn across the black like a chart overlay
    cv.add('#9ae8e0', dashed_arc(0.52, 1.25, 0.95, 0.95, 205, 300, 0.006, n=26, duty=0.45) * 0.55)
    for a in (220, 286):
        x, y = 0.52 + 0.95 * math.cos(math.radians(a)), 1.25 + 0.95 * math.sin(math.radians(a))
        cv.add('#9ae8e0', ring(x, y, 0.016, 0.016, 0.005) * 0.7)
    # the rock, a few hundred metres across, lit hard from the left
    rx, ry, r = 0.62, 0.60, 0.27
    m = lump(cv, rx, ry, r, seed=95, shape_only=True)
    n = noise(cv.rng, 14, 3)
    rust = np.clip(mix('#3a3430', '#7a4a30', 0.0) * (0.75 + 0.5 * n[..., None]), 0, 1)
    rp = np.clip((noise(cv.rng, 6, 3) - 0.5) * 4, 0, 1)[..., None]
    rock = rust * (1 - rp * 0.6) + C('#8a5236') * rp * 0.6
    old = cv.LIGHT
    cv.LIGHT = (-0.9, -0.35)
    cv.shape(m, np.clip(rock, 0, 1), bevel=0.14, depth=1.4, gloss=0.08, shadow=0, outline=0.6, grad=0)
    cv.LIGHT = old
    cv.mul(m * np.clip((XN - rx + 0.02) / 0.22, 0, 1) ** 1.2, 0.75)
    cv.add('#f4f0e8', np.clip(m - shift(m, 0.014, 0.004), 0, 1) * 0.85)
    for (x, y, rr) in ((0.52, 0.52, 0.035), (0.58, 0.70, 0.028), (0.47, 0.64, 0.02), (0.66, 0.46, 0.022)):
        cm = ell(x, y, rr, rr * 0.75)
        cv.mul(cm * m, 0.45)
        cv.add('#e8e0d0', np.clip(shift(cm, 0.006, 0.0) - cm, 0, 1) * m * 0.5)
    # the prospecting craft with its folded survey boom
    cx, cy = 0.22, 0.52
    cv.shape(lines([((cx + 0.02, cy - 0.02), (cx + 0.10, cy - 0.07), (cx + 0.03, cy - 0.10))], 0.012), '#b8bcc4', bevel=0.003, gloss=0.4, shadow=0.2, outline=0.55)
    cv.shape(ell(cx + 0.03, cy - 0.10, 0.014), '#e8ecf0', bevel=0.005, gloss=0.6, shadow=0, outline=0.5)
    panel(cv, cx - 0.09, cy + 0.01, 0.09, 0.05, 10, '#2a4fb3', grid=3)
    body = rot(rrect(cx - 0.05, cy - 0.035, cx + 0.05, cy + 0.035, 0.012), 10, cx, cy)
    cv.shape(body, agrad('#f2f4f6', '#6a727c', 20), bevel=0.014, gloss=0.6, shadow=0.3, outline=0.6)
    cv.over('#1ab8b0', rot(rect(cx - 0.05, cy + 0.005, cx + 0.05, cy + 0.018), 10, cx, cy) * body * 0.95)
    glowdot(cv, cx + 0.05, cy + 0.0, 0.007, '#2ae0d0', 3.0, 0.9)
    cv.add('#ffffff', np.clip(body - shift(body, 0.006, 0.004), 0, 1) * 0.5)
    return fin(cv)


# ============================================================== MAIN
_K = list(ICONS.keys())
_BG0 = [k for k in _K if not (k.startswith('hz_bonus_') or k.startswith('hz_impr_'))][:40]
_BG = sum([[_BG0[i]] + _BG0[8 + 4 * i:12 + 4 * i] for i in range(8)], [])
_BR = [k for k in _K if k not in _BG and k not in EVENTS]
SHEETS = [('icon_1', _BG[0:15]), ('icon_2', _BG[15:30]), ('icon_3', _BG[30:40]),
          ('icon_4', [k for k in _BR if k.startswith('hz_bonus_')]), ('icon_5', [k for k in _BR if k.startswith('hz_impr_')]),
          ('icon_6', [k for k in _BR if not (k.startswith('hz_bonus_') or k.startswith('hz_impr_'))])]


def make_sheets(groups, outdir):
    from PIL import Image, ImageDraw
    outs = []
    cols = 5
    cw, chh = 208, 292
    for name, keys in groups:
        ok = [k for k in keys if os.path.exists(os.path.join(outdir, 'big', k + '.png'))]
        if not ok:
            continue
        rows = int(math.ceil(len(ok) / float(cols)))
        sh = Image.new('RGB', (cols * cw + 8, rows * chh + 8), (40, 40, 44))
        d = ImageDraw.Draw(sh)
        for i, k in enumerate(ok):
            x, y = 8 + (i % cols) * cw, 8 + (i // cols) * chh
            sh.paste(Image.open(os.path.join(outdir, 'big', k + '.png')).convert('RGB'), (x, y))
            sm = Image.open(os.path.join(outdir, 'png', k + '.png')).convert('RGB')
            sh.paste(sm, (x, y + 198))
            sh.paste(sm.resize((32, 32), Image.LANCZOS), (x + 72, y + 230))
            sh.paste(sm.resize((48, 48), Image.LANCZOS), (x + 112, y + 214))
            d.text((x, y + 266), k[:32], fill=(220, 220, 220))
        p = os.path.join(outdir, 'r9_charter_%s.png' % name)
        sh.save(p)
        outs.append(p)
    return outs


if __name__ == '__main__':
    from multiprocessing import Pool
    from sheet import _work
    HERE = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(HERE, 'out')
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    keys = [k for k in args if k in ICONS] or (EVENTS if MODE == 'event' else [k for k in ICONS if k not in EVENTS])
    if '--sheets' not in sys.argv:
        procs = int(os.environ.get('PAINT_PROCS', '2'))
        with Pool(max(1, min(procs, len(keys)))) as p:
            res = p.map(_work, [('icons_r9_charter', k, out) for k in keys], chunksize=1)
        for k, e in res:
            if e:
                print('ERROR in', k, '\n', e)
        print('rendered %d, errors %d' % (sum(1 for k, e in res if not e), sum(1 for k, e in res if e)))
    if MODE == 'event':
        from PIL import Image, ImageDraw
        ok = [k for k in EVENTS if os.path.exists(os.path.join(out, 'event', k + '.png'))]
        sh = Image.new('RGB', (len(ok) * 264 + 8 + 136, 288), (40, 40, 44))
        d = ImageDraw.Draw(sh)
        for i, k in enumerate(ok):
            im = Image.open(os.path.join(out, 'event', k + '.png')).convert('RGB')
            sh.paste(im, (8 + i * 264, 8))
            sh.paste(im.resize((128, 128), Image.LANCZOS), (8 + len(ok) * 264, 8))
            d.text((8 + i * 264, 268), k, fill=(220, 220, 220))
        p_ = os.path.join(out, 'r9_charter_event_1.png')
        sh.save(p_)
        print(p_)
        print('DONE')
        sys.exit(0)
    if args:
        groups = [('fix_%d' % (i // 15 + 1), keys[i:i + 15]) for i in range(0, len(keys), 15)]
    else:
        groups = [(n, ks) for n, ks in (SHEETS or [('icon_%d' % (i // 15 + 1), keys[i:i + 15]) for i in range(0, len(keys), 15)])]
    for p in make_sheets(groups, out):
        print(p)
    print('DONE')
