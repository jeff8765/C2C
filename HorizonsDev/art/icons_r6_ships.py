"""Horizons round 6 "Atlas" - painter "ships".

Batch AX (worldships): the Worldship Yard (National Wonder, icon + splash), six worldship unit buttons, six Departure
Halls, the Depart mission button and eight "letters" event pictures.
Batch AB (generic landmark buildings): seven ordinary buildings beside a natural wonder.
Batch AY (the Great Survey): one event picture.

One hull design for every worldship (`worldship()`): a broad pusher plate on shock absorbers at the stern, a long white
cylinder with a line of lit windows, two habitat rings near the bow and a round dust shield at the bow.  Each of the six
ships has a livery colour (habitat rings and the target reticle) and its target star drawn as an emblem
(`target_star()`): Alpha Centauri a yellow-white pair, Barnard's Star a dim red runaway with a trail, Epsilon Eridani an
orange star in a dusty ring, Ross 128 a steady red star with cross spikes, Tau Ceti a pale yellow Sun-like star with a
corona, Teegarden's Star a tiny red speck in a double reticle.  The halls repeat the star emblem in their window and
the livery in their banners, so a ship and its hall belong together.

Render:  PAINT_MODE=<icon|splash|event> python build_art.py render <ids>
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import kit as K
import kit_extra as X
from icons_r2_ev import (rects, lines, ells, polys, hmask, vmask, rmask, rim, bez, ribbon, sag, sparkles, fig, head,
                         person, sitter)
from icons_r3_oe import habitat, hproj, wproj, axis_pt, crowd, SKINS

ICONS = {}

HULLC = '#e6eaf0'
PLATE = '#9c8e7c'
STRUT = '#a8b0bc'
WARM = '#ffd98a'


def reg(f):
    ICONS[f.__name__] = f
    return f


def P(cx, cy, ang, u, v):
    """Point (u along the axis, v across it, +v = down before rotation) of a frame rotated ang deg CCW about (cx, cy)."""
    a = math.radians(ang)
    return (cx + u * math.cos(a) + v * math.sin(a), cy - u * math.sin(a) + v * math.cos(a))


def starpt(cv, x, y, r, col, glow=1.0, core=0.7):
    """A star: soft halo, coloured disc, white-hot core."""
    cv.glow(ell(x, y, r * 1.4), col, r * 2.8, 0.9 * glow)
    cv.add(col, ell(x, y, r, soft=1.0))
    cv.add(lighten(col, 0.75), ell(x, y, r * 0.55, soft=1.0) * core)


def glint(cv, x, y, r=0.03, col='#ffffff', a=0.9):
    m = union(line([(x - r, y), (x + r, y)], r * 0.14, soft=1.0), line([(x, y - r), (x, y + r)], r * 0.14, soft=1.0))
    cv.glow(ell(x, y, r * 0.3), col, r * 0.6, 0.8)
    cv.add(col, m * a)


def note(cx, cy, s, ang=0.0, double=False):
    """Mask of a musical note (head, stem, flag)."""
    m = union(rot(ell(cx, cy, s * 0.30, s * 0.21), 25, cx, cy), rect(cx + s * 0.22, cy - s * 1.05, cx + s * 0.30, cy - s * 0.05))
    if double:
        m = union(m, rot(ell(cx + s * 0.7, cy - s * 0.15, s * 0.30, s * 0.21), 25, cx + s * 0.7, cy - s * 0.15),
                  rect(cx + s * 0.92, cy - s * 1.2, cx + s * 1.0, cy - s * 0.2),
                  poly([(cx + s * 0.22, cy - s * 1.05), (cx + s * 1.0, cy - s * 1.2), (cx + s * 1.0, cy - s * 1.0), (cx + s * 0.22, cy - s * 0.85)]))
    else:
        m = union(m, poly([(cx + s * 0.26, cy - s * 1.05), (cx + s * 0.62, cy - s * 0.72), (cx + s * 0.55, cy - s * 0.55), (cx + s * 0.28, cy - s * 0.78)]))
    return rot(m, ang, cx, cy) if ang else m


# ============================================================== the six destinations
STARS = {
    'alpha_centauri': dict(star='#fff0c0', livery='#f2c636', bg='#0a1232', glyph='pair'),
    'barnards_star': dict(star='#d42c24', livery='#d43838', bg='#1c0810', glyph='streak'),
    'epsilon_eridani': dict(star='#ff9a38', livery='#f07a1c', bg='#160c06', glyph='disk'),
    'ross_128': dict(star='#ff5a40', livery='#b44ad0', bg='#140a26', glyph='spikes'),
    'tau_ceti': dict(star='#fff2b0', livery='#38a8f2', bg='#061830', glyph='corona'),
    'teegardens_star': dict(star='#e8483a', livery='#3cc874', bg='#041610', glyph='bullseye'),
}
ORDER = ('alpha_centauri', 'barnards_star', 'epsilon_eridani', 'ross_128', 'tau_ceti', 'teegardens_star')


def target_star(cv, key, x, y, s, reticle=True, glow=1.0):
    """The target star of a ship drawn as its emblem, inside a reticle of radius s in the livery colour."""
    st = STARS[key]
    c, lv, g = st['star'], st['livery'], st['glyph']
    if reticle:
        rm = ring(x, y, s, s, s * 0.09)
        ticks = lines([((x - s * 1.32, y), (x - s * 0.98, y)), ((x + s * 0.98, y), (x + s * 1.32, y)),
                       ((x, y - s * 1.32), (x, y - s * 0.98)), ((x, y + s * 0.98), (x, y + s * 1.32))], s * 0.09)
        rm = union(rm, ticks)
        if g == 'bullseye':
            rm = union(rm, ring(x, y, s * 0.62, s * 0.62, s * 0.07))
        cv.glow(rm, lv, s * 0.25, 0.6)
        cv.add(lighten(lv, 0.3), rm * 0.95)
    if g == 'pair':
        starpt(cv, x - s * 0.22, y + s * 0.10, s * 0.24, c, glow)
        starpt(cv, x + s * 0.30, y - s * 0.16, s * 0.17, '#ffdc8a', glow)
    elif g == 'streak':
        # Barnard's Star, the runaway: a dim red star dragging a trail of its own past positions
        tr = poly([(x - s * 0.02, y - s * 0.20), (x - s * 0.90, y + s * 0.30), (x - s * 0.90, y + s * 0.46), (x + s * 0.02, y + s * 0.20)], soft=2.0)
        cv.add(lighten(c, 0.35), tr * np.clip(1 - np.sqrt((XN - x) ** 2 + (YN - y) ** 2) / (s * 1.0), 0, 1) ** 0.8 * 0.9)
        for k, t in enumerate((0.45, 0.68)):
            cv.add(lighten(c, 0.2), ell(x - s * 0.9 * t, y + s * 0.38 * t, s * (0.13 - 0.03 * k), soft=1.0) * (0.7 - 0.25 * k))
        cv.glow(ell(x, y, s * 0.5), '#8a1010', s * 0.6, 0.7)
        starpt(cv, x, y, s * 0.24, c, glow, core=0.45)
    elif g == 'disk':
        dm = rot(sub(ell(x, y, s * 0.66, s * 0.26), ell(x, y, s * 0.40, s * 0.15)), 18, x, y)
        cv.add('#c88a50', blur(dm, s * 0.06) * 0.85)
        cv.add('#ffd0a0', blur(dm, s * 0.02) * 0.25 * noise(cv.rng, 30, 2))
        starpt(cv, x, y, s * 0.22, c, glow)
        cv.add('#e0a060', blur(dm * (YN > y), s * 0.03) * 0.55)          # the near side of the ring passes in front
    elif g == 'spikes':
        sp = lines([((x - s * 0.80, y), (x + s * 0.80, y)), ((x, y - s * 0.80), (x, y + s * 0.80))], s * 0.09, soft=1.0)
        cv.add(lighten(c, 0.3), sp * np.clip(1 - np.sqrt((XN - x) ** 2 + (YN - y) ** 2) / (s * 0.85), 0, 1) ** 0.7)
        starpt(cv, x, y, s * 0.19, c, glow)
    elif g == 'corona':
        cv.glow(star(x, y, s * 0.55, 12, 0.5, soft=1.5), c, s * 0.12, 0.8)
        cv.add(c, star(x, y, s * 0.50, 12, 0.5, soft=1.5) * 0.5)
        starpt(cv, x, y, s * 0.26, c, glow)
    elif g == 'bullseye':
        starpt(cv, x, y, s * 0.12, c, glow * 0.8, core=0.4)


# ============================================================== the worldship hull
def worldship(cv, cx, cy, L, h, livery, ang=0.0, flash=0.0, rings=(0.24, 0.37), skel=None, shield=True, windows=True,
              hullc=HULLC, shade=0.38):
    """Generation ship side-on: stern (pusher plate on shock absorbers) at -x, bow (dust shield) at +x before the
    rotation by ang degrees (counter-clockwise).  h = half-height of the hull cylinder.  skel = fraction of L after
    which only the skeleton exists (a ship still being built).  Returns the hull mask."""
    R = (lambda m: rot(m, ang, cx, cy)) if ang else (lambda m: m)
    x0, x1 = cx - L / 2, cx + L / 2
    xa = x0 + h * 2.0                      # hull starts
    xb = x1 - h * 0.5                      # hull ends (under the shield)
    xe = xb if skel is None else x0 + L * skel
    if flash:
        fx, fy = P(cx, cy, ang, -L / 2 - h * 1.3, 0)
        cv.glow(ell(fx, fy, h * 0.9), '#bfe0ff', h * 2.8, flash)
        cv.add('#ffffff', ell(fx, fy, h * 0.4, soft=1.5) * flash)
    # shock absorbers and plate
    xs = x0 + h * 0.5
    st = lines([((xs, cy - h * 1.75), (xa + h * 0.2, cy - h * 0.62)), ((xs, cy + h * 1.75), (xa + h * 0.2, cy + h * 0.62)),
                ((xs, cy - h * 0.75), (xa + h * 0.2, cy - h * 0.25)), ((xs, cy + h * 0.75), (xa + h * 0.2, cy + h * 0.25))], h * 0.30)
    cv.shape(R(st), STRUT, bevel=h * 0.12, shadow=0.25, outline=0.55, gloss=0.5)
    pm = R(ell(x0, cy, h * 0.8, h * 2.8))
    cv.shape(pm, rgrad(*P(cx, cy, ang, -L / 2 - h * 0.3, -h * 1.4), h * 3.4, lighten(PLATE, 0.3), darken(PLATE, 0.5)),
             bevel=h * 0.3, depth=1.4, gloss=0.45, grad=0)
    cv.mul(R(ring(x0 - h * 0.05, cy, h * 0.45, h * 1.6, h * 0.12)) * pm, 0.35)
    cv.add('#fff0d0', R(ell(x0 - h * 0.15, cy - h * 1.3, h * 0.2, h * 0.7, soft=2.0)) * pm * 0.35)
    # hull cylinder
    body = R(rrect(xa, cy - h, xe, cy + h, h * 0.45))
    cv.shape(body, hullc, bevel=h * 0.65, depth=1.5, gloss=0.55)
    cv.mul(R(blur(rect(x0 - 1, cy + h * 0.15, x1 + 1, cy + h * 3), h * 0.15)) * body, shade)
    seams = Z()
    k = 0
    xx = xa + L * 0.09
    while xx < xe - h * 0.4:
        seams = union(seams, rect(xx - h * 0.05, cy - h, xx + h * 0.05, cy + h))
        xx += L * 0.09
    cv.mul(R(seams) * body, 0.3)
    cv.over(livery, R(rect(xa + h * 0.2, cy + h * 0.30, xe - h * 0.2, cy + h * 0.52)) * body * 0.85)
    if windows:
        es = []
        n = int((xe - xa) / (h * 0.42))
        for i in range(1, n):
            es.append((xa + i * h * 0.42, cy - h * 0.30, h * 0.11, h * 0.13))
        wm = R(ells(es, soft=1.0)) * body
        cv.glow(wm, WARM, h * 0.35, 0.5)
        cv.add('#fff4c8', wm)
    # skeleton of the unbuilt part
    if skel is not None:
        sk = Z()
        xx = xe
        while xx < xb:
            sk = union(sk, ring(xx, cy, h * 0.28, h * 0.98, h * 0.14))
            xx += h * 1.1
        sk = union(sk, lines([((xe, cy - h * 0.95), (xb, cy - h * 0.95)), ((xe, cy + h * 0.95), (xb, cy + h * 0.95)),
                              ((xe, cy - h * 0.2), (xb, cy - h * 0.2))], h * 0.12))
        cv.shape(R(sk), '#8a929e', bevel=h * 0.05, shadow=0.2, outline=0.5, ow=0.004, gloss=0.4)
    # habitat rings near the bow
    for u in rings:
        rx = x1 - L * u
        if skel is not None and rx > xe:
            rm = R(ring(rx, cy, h * 0.3, h * 1.7, h * 0.16))
            cv.shape(rm, '#9aa2ae', bevel=h * 0.06, shadow=0.2, outline=0.5, ow=0.004, gloss=0.4)
            continue
        rm = R(rrect(rx - h * 0.55, cy - h * 1.7, rx + h * 0.55, cy + h * 1.7, h * 0.4))
        cv.shape(rm, livery, bevel=h * 0.4, depth=1.4, gloss=0.55)
        cv.mul(R(blur(rect(x0 - 1, cy + h * 0.2, x1 + 1, cy + h * 3), h * 0.2)) * rm, shade * 0.8)
        es = [(rx, cy - h * 1.1 + i * h * 0.55, h * 0.12, h * 0.12) for i in range(3)]
        wm = R(ells(es, soft=1.0)) * rm
        cv.add('#fff4c8', wm * 0.8)
    # bow shield
    if shield and skel is None:
        sm = R(ell(x1 - h * 0.15, cy, h * 0.6, h * 2.5))
        cv.shape(sm, rgrad(*P(cx, cy, ang, L / 2 - h * 0.5, -h * 1.3), h * 3.4, '#f0ece4', '#5a5850'), bevel=h * 0.3,
                 depth=1.4, gloss=0.5, grad=0)
        cv.over(livery, R(sub(ell(x1 - h * 0.15, cy, h * 0.6, h * 2.5), ell(x1 - h * 0.05, cy, h * 0.45, h * 2.28))) * 0.8)
    return body


# ============================================================== 1. AX: the Worldship Yard (National Wonder)
def girder(p0, p1, d, w, n):
    """Truss: two rails (p0-p1 and the same shifted by d across) with a zigzag web of n bays."""
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0)
    nx, ny = -(y1 - y0) / L * d, (x1 - x0) / L * d
    segs = [((x0, y0), (x1, y1)), ((x0 + nx, y0 + ny), (x1 + nx, y1 + ny))]
    zz = []
    for i in range(n + 1):
        t = i / float(n)
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        zz.append((x + nx, y + ny) if i % 2 else (x, y))
    return union(lines(segs, w), line(zz, w * 0.7))


def pod(cv, x, y, s, d=1, col='#f0b030', jet='#7fd8ff'):
    cv.glow(ell(x - d * s * 0.8, y, s * 0.3), jet, s * 0.8, 0.9)
    cv.shape(rrect(x - s * 0.55, y - s * 0.32, x + s * 0.55, y + s * 0.32, s * 0.2), col, bevel=s * 0.18, gloss=0.6, shadow=0.25)
    cv.add('#bfe8ff', ell(x + d * s * 0.25, y - s * 0.05, s * 0.14, s * 0.12, soft=1.0) * 0.9)


@reg
def hz_worldship_yard():
    cv = Canvas(6601)
    K.space(cv, '#070b1c', nstars=60)
    if WIDE:
        # the Sun a hard bright point far to the left, the great curved hull of the orbital city behind on the right
        sx, sy = -0.14, 0.16
        cv.add('#fff0c8', rmask(sx, sy, 0.5) ** 2.5 * 0.55)
        K.rays(cv, sx, sy, '#fff4d0', n=8, strength=0.18, length=0.4)
        starpt(cv, sx, sy, 0.018, '#fff6dc', 1.2)
        hc = (0.95, -1.05)
        hr = 1.32
        hull = ell(hc[0], hc[1], hr * 1.15, hr)
        cv.shape(hull, rgrad(0.40, -0.2, 1.4, '#e8ecf2', '#3a404c'), bevel=0.05, depth=1.2, gloss=0.3, grad=0, shadow=0.5)
        # window strips and ribs along the hull, lights in rows
        for k, a in enumerate((0.12, 0.24)):
            m = sub(ell(hc[0], hc[1], hr * 1.15 * (1 - a * 0.25), hr * (1 - a * 0.25)), ell(hc[0], hc[1], hr * 1.15 * (1 - a * 0.25) - 0.02, hr * (1 - a * 0.25) - 0.02)) * hull
            cv.over('#7fc8f0', m * 0.85)
            cv.glow(m, '#9fe0ff', 0.01, 0.3)
        rib = Z()
        for a in np.linspace(-60, 60, 13):
            t = math.radians(90 + a * 0.55)
            rib = union(rib, line([(hc[0] + math.cos(t) * hr * 0.85, hc[1] + math.sin(t) * hr * 0.7), (hc[0] + math.cos(t) * hr * 1.3, hc[1] + math.sin(t) * hr * 1.1)], 0.006))
        cv.mul(rib * hull, 0.25)
        es = [(x, -1.05 + math.sqrt(max(0, hr * hr - ((x - hc[0]) / 1.15) ** 2)) - 0.03, 0.004, 0.004) for x in np.arange(0.0, 1.3, 0.03)]
        lm = ells(es, soft=1.0)
        cv.glow(lm, WARM, 0.01, 0.6)
        cv.add('#fff4c8', lm)
        # Earth: a small blue crescent, lower right
        ex, ey, er = 1.175, 0.86, 0.06
        disc = K.planet(cv, ex, ey, er, 'earth', light=(0.9, -0.3))
        cv.mul(ell(ex - er * 0.45, ey + er * 0.05, er * 0.98) * disc, 0.92)
        # tugs far out
        pod(cv, -0.17, 0.66, 0.03, 1)
        pod(cv, 1.17, 0.46, 0.028, -1)
    else:
        K.ring_station(cv, 0.79, 0.17, 0.30, tilt=-14)
        ex, ey, er = 0.15, 0.89, 0.06
        disc = K.planet(cv, ex, ey, er, 'earth', light=(-0.3, -0.9))
    # the cage and the ship: in the wide splash the whole yard is drawn larger, spanning the picture
    if WIDE:
        xl, xr, yt, yb, h = -0.10, 1.02, 0.31, 0.88, 0.088
        dx, dy = 0.06, -0.07
    else:
        xl, xr, yt, yb, h = 0.09, 0.86, 0.35, 0.82, 0.07
        dx, dy = 0.05, -0.06                # depth offset of the back of the cage
    span = xr - xl
    cy = (yt + yb) / 2 + 0.005
    cx, L, skel = (xl + xr) / 2 - 0.005, span * 1.04, 0.68
    mids = (xl + span * 0.34, xl + span * 0.68)
    back = '#5a6272'
    bm = union(girder((xl + dx, yt + dy), (xr + dx, yt + dy), 0.025, 0.008, 14), girder((xl + dx, yb + dy), (xr + dx, yb + dy), -0.025, 0.008, 14))
    for x in (xl,) + mids + (xr,):
        bm = union(bm, line([(x + dx, yt + dy), (x + dx, yb + dy)], 0.009))
    cv.shape(bm, back, bevel=0.003, shadow=0.15, outline=0.45, ow=0.004, gloss=0.2)
    # the ship: complete stern with its broad pusher plate, skeleton bow
    worldship(cv, cx, cy, L, h, '#e0a030', ang=0, skel=skel, rings=(0.10, 0.22))
    # sparks at the build front
    fx = cx - L / 2 + L * skel
    k = h / 0.07
    for (ox, oy, r) in ((0.0, -0.065, 0.045), (0.015, 0.06, 0.034), (0.06, -0.015, 0.024), (-0.01, 0.015, 0.02)):
        glint(cv, fx + ox * k, cy + oy * k, r * k, '#fff2a0', 1.0)
    sparkles(cv, 14, fx - 0.03 * k, cy - 0.10 * k, fx + 0.10 * k, cy + 0.09 * k, '#ffd860', 0.002, 0.006, 0.9, 0.6)
    # front of the cage
    front = '#b4bece'
    fm = union(girder((xl, yt), (xr, yt), 0.03, 0.011, 14), girder((xl, yb), (xr, yb), -0.03, 0.011, 14))
    for x in (xl, xr):
        fm = union(fm, line([(x, yt), (x, yb)], 0.015), line([(x, yt), (x + dx, yt + dy)], 0.009), line([(x, yb), (x + dx, yb + dy)], 0.009))
    for x in mids:
        fm = union(fm, line([(x, yt), (x + dx, yt + dy)], 0.008), line([(x, yb), (x + dx, yb + dy)], 0.008))
    cv.shape(fm, front, bevel=0.005, shadow=0.3, outline=0.6, ow=0.005, gloss=0.5)
    # two gantry arms reaching down to the bow skeleton
    for (gf, gd) in ((0.77, 0.0), (0.89, 0.04)):
        gx, gl = xl + span * gf, cy - h * 1.9 + gd
        arm = union(line([(gx - 0.04, yt), (gx, gl)], 0.013), line([(gx + 0.03, yt), (gx, gl)], 0.013))
        cv.shape(arm, '#e8a828', bevel=0.005, shadow=0.2, outline=0.55, ow=0.004, gloss=0.5)
        cv.glow(ell(gx, gl + 0.004, 0.014), WARM, 0.025, 0.9)
    # work lights along the girders
    es = [(x, yt, 0.008, 0.008) for x in np.arange(xl + 0.04, xr, 0.08)] + [(x, yb, 0.008, 0.008) for x in np.arange(xl + 0.08, xr, 0.08)]
    lm = ells(es, soft=1.0)
    cv.glow(lm, '#ffcf60', 0.022, 0.9)
    cv.add('#fff6d0', lm)
    if WIDE:
        pod(cv, 0.22, 0.17, 0.034, 1)
        pod(cv, 0.62, 0.95, 0.030, -1)
        pod(cv, 0.86, 0.20, 0.026, -1)
    else:
        pod(cv, 0.32, 0.27, 0.034, 1)
        pod(cv, 0.70, 0.90, 0.030, -1)
        pod(cv, 0.55, 0.24, 0.026, -1)
    return fin(cv, 'silver', 'silver')


# ============================================================== 2. AX: the six worldships (units)
def ship_button(key, seed):
    st = STARS[key]
    cv = Canvas(seed)
    K.space(cv, st['bg'], nstars=55)
    cv.add(st['livery'], rmask(0.78, 0.22, 0.55) ** 2 * 0.18)
    target_star(cv, key, 0.775, 0.215, 0.11)
    worldship(cv, 0.44, 0.63, 0.72, 0.056, st['livery'], ang=20, rings=(0.24, 0.37), flash=0.35)
    return fin(cv, 'jade')


@reg
def hz_worldship_alpha_centauri():
    return ship_button('alpha_centauri', 6611)


@reg
def hz_worldship_barnards_star():
    return ship_button('barnards_star', 6612)


@reg
def hz_worldship_epsilon_eridani():
    return ship_button('epsilon_eridani', 6613)


@reg
def hz_worldship_ross_128():
    return ship_button('ross_128', 6614)


@reg
def hz_worldship_tau_ceti():
    return ship_button('tau_ceti', 6615)


@reg
def hz_worldship_teegardens_star():
    return ship_button('teegardens_star', 6616)


# ============================================================== 3. AX: the six Departure Halls (memorials)
def small_dish(cv, cx, base, s, col='#2a3244', ang=-35, rimc=None):
    """Dish antenna on a pedestal: the concave face of the bowl seen at an angle (tilted toward ang degrees from
    straight up; negative = toward the right), a feed horn on a tripod in front of it."""
    cv.shape(poly([(cx - s * 0.14, base), (cx - s * 0.05, base - s * 0.40), (cx + s * 0.05, base - s * 0.40), (cx + s * 0.14, base)]),
             col, bevel=0.006, shadow=0, outline=0.45, ow=0.004, gloss=0.2)
    px, py = cx, base - s * 0.52
    a = math.radians(ang)
    sa, ca = math.sin(a), math.cos(a)
    bowl = rot(ell(px, py, s * 0.52, s * 0.22), ang, px, py)
    bx, by = px + s * 0.08 * sa, py + s * 0.08 * ca
    back = rot(ell(bx, by, s * 0.50, s * 0.24), ang, bx, by)
    cv.shape(union(back, bowl), darken(col, 0.35), bevel=0.008, shadow=0.2, outline=0.5, ow=0.004, gloss=0.2)
    cv.shape(bowl, rgrad(px - s * 0.15, py - s * 0.08, s * 0.6, lighten(col, 0.25), darken(col, 0.15)), bevel=0.006, depth=-1,
             shadow=0, outline=0.45, ow=0.004, gloss=0.3, grad=0)
    fx, fy = px - s * 0.42 * sa, py - s * 0.42 * ca
    legs = lines([((px + s * 0.42 * ca, py - s * 0.42 * sa), (fx, fy)), ((px - s * 0.42 * ca, py + s * 0.42 * sa), (fx, fy)),
                  ((px, py), (fx, fy))], s * 0.035)
    cv.shape(legs, darken(col, 0.2), bevel=0.002, shadow=0, outline=0.35, ow=0.003)
    cv.shape(ell(fx, fy, s * 0.05), darken(col, 0.1), bevel=0.004, gloss=0.5, shadow=0, outline=0.4)
    if rimc:
        rim(cv, union(back, bowl), rimc, -0.6, -1, 0.6, 0.006)


def telescope_sil(cv, cx, base, s, col='#2a3244', ang=40):
    """Refractor on a tripod, silhouette; tube rising at ang degrees."""
    a = math.radians(ang)
    px, py = cx, base - s * 0.55
    tube = line([(px - math.cos(a) * s * 0.35, py + math.sin(a) * s * 0.35), (px + math.cos(a) * s * 0.55, py - math.sin(a) * s * 0.55)], s * 0.12)
    legs = lines([((px, py), (cx - s * 0.3, base)), ((px, py), (cx + s * 0.3, base)), ((px, py), (cx + s * 0.02, base))], s * 0.05)
    cv.shape(union(tube, legs), col, bevel=0.005, shadow=0, outline=0.4, ow=0.004, gloss=0.3)


def hall(key, seed):
    st = STARS[key]
    lv, sc = st['livery'], st['star']
    cv = Canvas(seed)
    cv.fill(vgrad('#1c2848', '#0a1020', 0.0, 0.8))
    # curved wall of names: stone panels, rows of engraved names (short silver dashes), bending with the round wall
    wall = rect(0.06, 0.06, 0.94, 0.78)
    cv.over(vgrad('#34446a', '#1e2a46', 0.06, 0.78), wall)
    nm = []
    rng = cv.rng
    for yy in np.arange(0.11, 0.74, 0.042):
        x = 0.08
        while x < 0.92:
            w = 0.03 + 0.05 * rng.random()
            if x + w > 0.92:
                break
            bend = 0.035 * ((x + w / 2 - 0.5) / 0.44) ** 2
            nm.append((x, yy - bend, x + w, yy - bend + 0.011))
            x += w + 0.018
    names = rects(nm, soft=0.8)
    cv.add('#c8d6ec', names * 0.42)
    cv.mul(shift(names, 0.0, 0.006) * (1 - names), 0.25)
    for x in (0.25, 0.75):
        cv.mul(rect(x - 0.004, 0.06, x + 0.004, 0.78), 0.4)
    cv.mul(np.clip(np.abs(XN - 0.5) / 0.46, 0, 1) ** 2.2, 0.55)          # the wall curves away at the sides
    # the tall window on space
    wx0, wx1, wy0, wy1 = 0.345, 0.655, 0.11, 0.72
    win = union(rect(wx0, wy0 + 0.13, wx1, wy1), ell(0.5, wy0 + 0.13, (wx1 - wx0) / 2, 0.13))
    cv.shape(win, '#c8b080', bevel=0.012, depth=-1, gloss=0.3, shadow=0.4, outline=0.6)
    inner = union(rect(wx0 + 0.02, wy0 + 0.13, wx1 - 0.02, wy1 - 0.02), ell(0.5, wy0 + 0.13, (wx1 - wx0) / 2 - 0.02, 0.11))
    old = cv.img.copy()
    cv.fill(vgrad('#02040c', '#0a1430', wy0, wy1))
    K.stars(cv, 70)
    tx, ty = 0.5, 0.32
    g = st['glyph']
    if key == 'ross_128':
        # the red star seen in a telescope eyepiece: a round bright field with a cross-hair
        er = 0.105
        cv.over('#141c30', ell(tx, ty, er))
        cv.add('#2a3a5a', ell(tx, ty, er) * rmask(tx, ty, er))
        target_star(cv, key, tx, ty, 0.085, reticle=False, glow=0.9)
        cv.add('#9ab0d0', union(rect(tx - er, ty - 0.002, tx + er, ty + 0.002), rect(tx - 0.002, ty - er, tx + 0.002, ty + er)) * 0.5)
        cv.shape(ring(tx, ty, er + 0.004, er + 0.004, 0.02), '#8a92a4', bevel=0.006, shadow=0, outline=0.5, ow=0.004, gloss=0.5)
    elif key == 'teegardens_star':
        # a faint red speck on the telescope's screen
        cv.shape(rrect(tx - 0.115, ty - 0.085, tx + 0.115, ty + 0.085, 0.012), '#06281c', bevel=0.008, shadow=0, outline=0.6, gloss=0.2)
        gr = Z()
        for k in range(1, 4):
            gr = union(gr, rect(tx - 0.105, ty - 0.085 + k * 0.0425 - 0.0015, tx + 0.105, ty - 0.085 + k * 0.0425 + 0.0015),
                       rect(tx - 0.115 + k * 0.0575 - 0.0015, ty - 0.075, tx - 0.115 + k * 0.0575 + 0.0015, ty + 0.075))
        cv.add('#3ac874', gr * rrect(tx - 0.11, ty - 0.08, tx + 0.11, ty + 0.08, 0.01) * 0.35)
        target_star(cv, key, tx + 0.025, ty - 0.012, 0.07, reticle=True, glow=0.9)
    else:
        target_star(cv, key, tx, ty, 0.10 if g != 'pair' else 0.105, reticle=False, glow=1.1)
    # outside, on the roof: the dish (or the telescope) turned toward the star
    if key == 'barnards_star':
        telescope_sil(cv, 0.43, wy1 - 0.02, 0.20, col='#5a6680', ang=48)
        small_dish(cv, 0.585, wy1 - 0.02, 0.13, col='#5a6680', ang=-30, rimc='#8aa0c8')
    else:
        small_dish(cv, 0.56, wy1 - 0.02, 0.16, col='#5a6680', ang=-28, rimc='#8aa0c8')
    cv.shape(rect(wx0, wy1 - 0.035, wx1, wy1), '#141a28', bevel=0.004, shadow=0, outline=0.3)
    m = np.clip(inner, 0, 1)[..., None]
    cv.img = old * (1 - m) + cv.img * m
    # banners in the ship's livery flank the window
    for (x0, x1) in ((0.215, 0.315), (0.685, 0.785)):
        bm = poly([(x0, 0.07), (x1, 0.07), (x1, 0.60), ((x0 + x1) / 2, 0.66), (x0, 0.60)])
        cv.shape(bm, vgrad(lighten(lv, 0.12), darken(lv, 0.35), 0.07, 0.66), bevel=0.012, gloss=0.35, shadow=0.35, outline=0.55)
        cv.mul(rect((x0 + x1) / 2 - 0.004, 0.07, (x0 + x1) / 2 + 0.004, 0.62) * bm, 0.25)
        cv.shape(rect(x0 - 0.012, 0.06, x1 + 0.012, 0.085), '#c8a050', bevel=0.006, gloss=0.6, shadow=0.2)
    # floor
    cv.shape(band(0.78, 1.1), vgrad('#5a4634', '#2a1e16', 0.78, 1.0), bevel=0, shadow=0.4, outline=0.5)
    cv.add(sc, blur(rect(0.40, 0.80, 0.60, 0.96), 0.04) * 0.10)
    # the lamp kept burning: bronze bowl on a pedestal
    lx, lb = 0.5, 0.95
    cv.glow(ell(lx, 0.82, 0.11), '#ffb040', 0.08, 0.55)
    cv.shape(poly([(lx - 0.035, lb), (lx - 0.018, 0.86), (lx + 0.018, 0.86), (lx + 0.035, lb)]), '#a87838', bevel=0.01, gloss=0.5, shadow=0.3)
    cv.shape(ell(lx, 0.86, 0.065, 0.028) * band(0.85, 1), '#c89448', bevel=0.012, gloss=0.6, shadow=0.2)
    K.flame(cv, lx, 0.86, 0.10, glow=True)
    # a few people reading the names
    lit = ('#ffcf80', 0.2, -1, 0.5)
    person(cv, 0.135, 1.0, 0.33, '#4a5a7a', skin='#c8906a', d=-1, arm=(60, 120), arm2=10, hat='hair', hatc='#1a120c', lit=lit, sh=0.3)
    person(cv, 0.87, 0.99, 0.31, '#6a5070', skin='#e8b890', d=1, arm=20, arm2=10, hat='bun', hatc='#3a2a1a', lit=lit, sh=0.3)
    return fin(cv, 'bronze')


@reg
def hz_departure_alpha_centauri():
    return hall('alpha_centauri', 6621)


@reg
def hz_departure_barnards_star():
    return hall('barnards_star', 6622)


@reg
def hz_departure_epsilon_eridani():
    return hall('epsilon_eridani', 6623)


@reg
def hz_departure_ross_128():
    return hall('ross_128', 6624)


@reg
def hz_departure_tau_ceti():
    return hall('tau_ceti', 6625)


@reg
def hz_departure_teegardens_star():
    return hall('teegardens_star', 6626)


# ============================================================== 4. AX: the Depart action button
@reg
def hz_depart():
    cv = Canvas(6631)
    cv.fill(rgrad(0.42, 0.55, 0.85, '#22449a', '#060e2c'))
    K.stars(cv, 30)
    # the destination star, upper right
    sx, sy = 0.79, 0.19
    cv.glow(ell(sx, sy, 0.05), '#fff2c0', 0.08, 0.9)
    cv.add('#ffffff', star(sx, sy, 0.09, 4, 0.18, soft=1.0))
    cv.add('#ffffff', ell(sx, sy, 0.025, soft=1.0))
    # the curved gold arrow sweeping away toward it
    pts = bez((0.10, 0.80), (0.72, 0.98), (0.76, 0.40), 30)
    arr = ribbon(pts, 0.05, 0.075)
    hx, hy = 0.765, 0.34
    head_ = poly([(hx - 0.085, 0.43), (hx + 0.085, 0.42), (hx + 0.01, 0.29)])
    am = union(arr, head_)
    cv.shape(am, vgrad('#fff0a0', '#c88a20', 0.3, 0.95), bevel=0.025, gloss=0.7, shadow=0.45, outline=0.6)
    # the ship from behind and a little to the side, leaving: big pusher plate with the bright exhaust point
    ang = 38
    cx, cy = 0.40, 0.48
    a = math.radians(ang)
    ux, uy = math.cos(a), -math.sin(a)
    sxs, sys_ = cx - ux * 0.13, cy - uy * 0.13            # stern (near)
    bx, by = cx + ux * 0.17, cy + uy * 0.17               # bow (far)
    nx, ny = -uy, ux
    body = poly([(sxs + nx * 0.07, sys_ + ny * 0.07), (bx + nx * 0.035, by + ny * 0.035), (bx - nx * 0.035, by - ny * 0.035), (sxs - nx * 0.07, sys_ - ny * 0.07)])
    body = union(body, ell(bx, by, 0.035))
    cv.shape(body, '#eef2f8', bevel=0.03, depth=1.4, gloss=0.6)
    cv.mul(blur(poly([(sxs, sys_), (bx, by), (bx - nx * 0.05, by - ny * 0.05), (sxs - nx * 0.09, sys_ - ny * 0.09)]), 0.01) * body, 0.35)
    for t in (0.35, 0.6):
        rx_, ry_ = sxs + (bx - sxs) * t, sys_ + (by - sys_) * t
        w = 0.07 + (0.035 - 0.07) * t
        cv.shape(rot(ell(rx_, ry_, w * 0.35, w * 1.45), -ang, rx_, ry_), '#ffd040', bevel=0.012, gloss=0.6, shadow=0.2)
    plate = rot(ell(sxs, sys_, 0.06, 0.15), -ang, sxs, sys_)
    cv.shape(plate, rgrad(sxs - 0.04, sys_ - 0.05, 0.2, '#ffffff', '#8a94a8'), bevel=0.025, depth=1.4, gloss=0.6, grad=0, shadow=0.4)
    ex, ey = sxs - ux * 0.03, sys_ - uy * 0.03
    cv.glow(ell(ex, ey, 0.04), '#9fd8ff', 0.07, 1.0)
    cv.add('#ffffff', ell(ex, ey, 0.026, soft=1.2))
    return fin(cv, 'violet')


# ============================================================== 5. AX: the eight letters (event pictures)
def ship_windows(cv, H, n=90, seed=0):
    """Stars in the dark window strips of a ship's habitat view."""
    m = Z()
    es = []
    for _ in range(n):
        es.append((XMIN + (XMAX - XMIN) * cv.rng.random(), cv.rng.random(), 0.0025 + 0.003 * cv.rng.random() ** 2, 0))
    es = [(x, y, r, r) for (x, y, r, _) in es]
    cv.add('#ffffff', ells(es, soft=1.0) * H.win * np.clip(H.D / 2.0, 0.3, 1.0))


@reg
def hz_ax_first_child():
    cv = Canvas(6641)
    H = habitat(cv, 'gold', eye=0.10, vy=0.40, f=0.55, city=0.08, forest=0.14, water=0.06, seed=21,
                windows=((180, 12), (62, 8), (298, 8)), over=dict(win='#060a1a', win2='#0c1634', haze='#f4dca8'),
                hmax=0.62, haze=3.8, ribs=0.6, glow=0.15)
    ship_windows(cv, H, 160)
    # wheat all round the bench
    cv.shape(band(0.66, 1.1), vgrad('#e8c060', '#a87a28', 0.66, 1.0), bevel=0, shadow=0.3, outline=0.4)
    stalks = []
    for y in np.arange(0.68, 1.0, 0.03):
        for x in np.arange(XMIN, XMAX, 0.018 + (y - 0.66) * 0.02):
            xx = x + (cv.rng.random() - 0.5) * 0.01
            hh = 0.03 + (y - 0.66) * 0.18
            stalks.append(((xx, y), (xx + 0.004, y - hh)))
    sm = lines(stalks, 0.004, soft=0.8)
    cv.add('#fff0b0', sm * 0.35)
    cv.mul(shift(sm, 0.003, 0.004) * (1 - sm), 0.25)
    # the bench
    cv.shape(rect(0.30, 0.765, 0.70, 0.79), '#8a5a30', bevel=0.008, gloss=0.4, shadow=0.35)
    cv.shape(rects([(0.32, 0.79, 0.34, 0.86), (0.66, 0.79, 0.68, 0.86)]), '#6a4424', bevel=0.004, shadow=0.3)
    # crew gathering round, smiling (behind the bench)
    lit = ('#fff0c0', -0.3, -1, 0.55)
    for (x, b, s, c, d, arm, hat, hc, sk) in ((0.16, 0.86, 0.32, '#5a7aa0', 1, (40, 100), 'cap', '#3a4a5a', 0),
                                              (0.30, 0.74, 0.30, '#7a8a5a', 1, 160, 'hair', '#2a1a10', 2),
                                              (0.71, 0.74, 0.31, '#a06a4a', -1, (50, 110), 'bun', '#1a1008', 4),
                                              (0.86, 0.87, 0.33, '#4a6a8a', -1, 20, 'hair', '#6a4a2a', 5)):
        person(cv, x, b, s, c, skin=SKINS[sk], d=d, arm=arm, arm2=15, hat=hat, hatc=hc, lit=lit, sh=0.3)
    # the young mother on the bench with the newborn in a blue blanket
    hand, m, hh = sitter(cv, 0.47, 0.775, 0.30, '#c8584a', skin=SKINS[1], d=1, arm='fwd', hat='hair', hatc='#3a2414', lit=lit)
    cv.shape(lines([((0.56, 0.75), (0.585, 0.86))], 0.035), '#c8584a', bevel=0.008, shadow=0.25, outline=0.5)
    bx, by = 0.565, 0.645
    cv.glow(ell(bx, by, 0.06, 0.045), '#bfe0ff', 0.04, 0.5)
    cv.shape(rot(ell(bx, by, 0.075, 0.048), 18, bx, by), '#2f6fe0', bevel=0.022, gloss=0.4, shadow=0.35, outline=0.6)
    cv.shape(ell(bx + 0.04, by - 0.02, 0.022), SKINS[5], bevel=0.01, gloss=0.3, shadow=0, outline=0.5)
    cv.shape(lines([((0.47, 0.60), (0.53, 0.66)), ((0.53, 0.66), (0.60, 0.665))], 0.02), '#c8584a', bevel=0.006, shadow=0.15, outline=0.45)
    return fin(cv)


@reg
def hz_ax_heliopause():
    cv = Canvas(6642)
    cv.fill(vgrad('#05030c', '#0a0618', 0, 1))
    # the boundary: a huge curved shimmer centred on the far-away Sun at the left
    sx, sy = -0.55, 0.62
    d = np.sqrt((XN - sx) ** 2 + (YN - sy) ** 2)
    R0 = 1.02
    inside = np.clip((R0 - d) / 0.4, 0, 1)
    cv.add('#3a1840', inside * 0.55)
    ang = np.arctan2(YN - sy, XN - sx)
    n = noise(cv.rng, 6, 3)
    stri = 0.5 + 0.5 * np.sin(ang * 90 + n * 6)
    shell = np.exp(-((d - R0) / 0.035) ** 2)
    cv.add('#ff70c8', shell * (0.45 + 0.4 * stri) * 0.8)
    cv.add('#a070ff', np.exp(-((d - R0 + 0.06) / 0.08) ** 2) * 0.45)
    cv.add('#ffd0f0', np.exp(-((d - R0) / 0.008) ** 2) * 0.5)
    # dim stars inside the bubble, sharp ones beyond it
    es_in, es_out = [], []
    for _ in range(160):
        x, y = cv.rng.random() * 1.0, cv.rng.random()
        r = 0.002 + 0.004 * cv.rng.random() ** 3
        if math.hypot(x - sx, y - sy) < R0:
            es_in.append((x, y, r, r))
        else:
            es_out.append((x, y, r * 1.2, r * 1.2))
    cv.add('#c8b8d8', ells(es_in, soft=1.2) * 0.45)
    mo = ells(es_out, soft=0.8)
    cv.glow(mo, '#dfe8ff', 0.006, 0.5)
    cv.add('#ffffff', mo)
    # the Sun: a tiny brilliant point far behind
    px, py = 0.14, 0.70
    starpt(cv, px, py, 0.009, '#fff4d0', 1.3)
    cv.add('#ffffff', star(px, py, 0.04, 4, 0.12, soft=1.0) * 0.9)
    # the ship, small, crossing the boundary
    worldship(cv, 0.53, 0.40, 0.34, 0.025, '#e8c040', ang=6, flash=0.4, shade=0.5)
    return fin(cv)


@reg
def hz_ax_the_vote():
    cv = Canvas(6643)
    cv.fill(rgrad(0.5, 0.55, 0.85, '#6a4c32', '#120c0a'))
    # the tray wall: cold metal racks, wilted wheat at the left, green rows at the right
    cv.shape(rect(0.10, 0.10, 0.90, 0.44), '#3c4652', bevel=0.012, gloss=0.3, shadow=0.4)
    for y in (0.20, 0.31, 0.42):
        cv.add('#e8f4ff', rect(0.12, y - 0.10, 0.88, y - 0.092) * 0.6)
        cv.glow(rect(0.12, y - 0.10, 0.88, y - 0.092), '#e8f4ff', 0.01, 0.4)
        cv.shape(rect(0.11, y - 0.012, 0.89, y + 0.005), '#7a8898', bevel=0.005, gloss=0.5, shadow=0.2)
        dead, live = [], []
        for x in np.arange(0.13, 0.875, 0.017):
            hh = 0.055 + 0.015 * cv.rng.random()
            if x < 0.5:
                tip = (x + 0.02 + 0.01 * cv.rng.random(), y - hh * 0.55)
                dead.append(((x, y - 0.012), (x + 0.004, y - hh * 0.8), tip))
            else:
                live.append(((x, y - 0.012), (x + (cv.rng.random() - 0.5) * 0.008, y - 0.012 - hh)))
        cv.shape(lines(dead, 0.006), '#a08a50', bevel=0, shadow=0, outline=0.3, ow=0.003)
        cv.shape(lines(live, 0.007), '#5ab848', bevel=0, shadow=0, outline=0.3, ow=0.003)
    cv.add('#c8e8ff', rect(0.5, 0.10, 0.9, 0.44) * 0.05)
    # curved tiers left and right
    for k in range(3):
        cv.shape(arc(0.5, 1.12, 0.40 + k * 0.10, 0.50 + k * 0.08, 180, 360, 0.022), '#5a4a3c', bevel=0.006, gloss=0.3, shadow=0.3)
    cols = ['#c84a3a', '#3a7ac8', '#d8a030', '#4a9a5a', '#8a5ab8', '#e07a3a', '#5aa8b8', '#b8b0a0']
    lit = ('#ffd8a0', 0.0, -1, 0.5)
    rng = cv.rng
    tiers = ((0.44, 0.10, (0.07, 0.17, 0.27, 0.73, 0.83, 0.93)), (0.52, 0.13, (0.04, 0.15, 0.85, 0.96)))
    i = 0
    for (yb, s, xs) in tiers:
        for x in xs:
            yy = yb + 0.25 * (x - 0.5) ** 2 + 0.12
            up = rng.random() < 0.8
            person(cv, x, yy, s * 1.9, cols[i % len(cols)], skin=SKINS[i % 6], d=1 if x < 0.5 else -1,
                   arm=165 if up else (70, 100), arm2=10, hat='hair', hatc='#2a1a10', lit=lit, sh=0.25)
            i += 1
    # the table with the sealed seed vault
    cv.shape(ell(0.5, 0.70, 0.17, 0.045), '#7a5030', bevel=0.012, gloss=0.4, shadow=0.4)
    cv.shape(rect(0.36, 0.70, 0.64, 0.77), '#5a3a22', bevel=0.01, gloss=0.2, shadow=0.3)
    v = rrect(0.43, 0.56, 0.57, 0.69, 0.012)
    cv.shape(v, vgrad('#c8d4e0', '#5a6676', 0.56, 0.69), bevel=0.02, gloss=0.7, shadow=0.45)
    cv.shape(ring(0.5, 0.625, 0.035, 0.035, 0.010), '#e8eef4', bevel=0.004, gloss=0.8, shadow=0, outline=0.4)
    cv.shape(lines([((0.475, 0.625), (0.525, 0.625)), ((0.5, 0.60), (0.5, 0.65))], 0.007), '#e8eef4', bevel=0.003, gloss=0.6, shadow=0, outline=0.4)
    cv.add('#ffffff', rect(0.44, 0.57, 0.47, 0.68) * v * 0.15)
    # two still arguing at the table
    person(cv, 0.30, 0.86, 0.30, '#7a3a2a', skin=SKINS[2], d=1, arm=(80, 95), arm2=20, hat='cap', hatc='#2a2a2a', lit=lit, sh=0.3)
    person(cv, 0.70, 0.86, 0.30, '#2a4a6a', skin=SKINS[0], d=-1, arm=(70, 60), arm2=(30, 120), hat='bun', hatc='#4a2a14', lit=lit, sh=0.3)
    # front row, seen from behind, hands raised
    for (x, c, up) in ((0.10, '#3a5a8a', 1), (0.22, '#8a4a3a', 1), (0.50, '#4a6a4a', 0), (0.78, '#6a4a7a', 1), (0.91, '#a07a3a', 1)):
        m, hnd = fig(x, 1.12, 0.42, 1 if x < 0.5 else -1, 168 if up else 10, 10)
        cv.shape(m, darken(c, 0.35), bevel=0.01, gloss=0.2, shadow=0.3, outline=0.6)
        cv.shape(ell(x, 1.12 - 0.42 * 0.9, 0.036), '#2a1a10', bevel=0.01, gloss=0.2, shadow=0, outline=0.5)
        rim(cv, m, '#ffd8a0', 0, -1, 0.5, 0.007)
    return fin(cv)


@reg
def hz_ax_first_harvest():
    cv = Canvas(6644)
    cv.fill(vgrad('#5a5244', '#a8946a', 0, 0.55))
    curve = lambda x, y0, k: y0 - k * (x - 0.5) ** 2
    # the ceiling: ribs and rows of growing lamps, bending up with the deck, light pouring down
    for x0 in np.arange(-0.1, 1.1, 0.12):
        cv.mul(line([(x0, 0.0), (0.5 + (x0 - 0.5) * 0.55, 0.40)], 0.01), 0.25)
    for (y0, k) in ((0.08, 1.0), (0.15, 0.95), (0.22, 0.9), (0.29, 0.85), (0.36, 0.8)):
        pts = [(x, curve(x, y0, k)) for x in np.linspace(-0.05, 1.05, 30)]
        lm = line(pts, 0.018 - (y0 - 0.08) * 0.03)
        cv.shape(line(pts, 0.03 - (y0 - 0.08) * 0.04), '#3a3630', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.5)
        cv.glow(lm, '#fff0c0', 0.035, 0.85)
        cv.add('#fffbe8', lm)
    cv.add('#fff0c0', vmask(0.6, 0.0) * 0.12)
    # the far deck rises at both ends
    pts = [(x, curve(x, 0.52, 1.3)) for x in np.linspace(-0.05, 1.05, 40)]
    deck = poly(pts + [(1.05, 1.1), (-0.05, 1.1)])
    cv.shape(deck, vgrad('#9a8a50', '#6a5a30', 0.2, 0.7), bevel=0, shadow=0.3, outline=0.4)
    # golden wheat following the curve
    wheat = poly([(x, curve(x, 0.50, 1.3) - 0.01) for x in np.linspace(-0.05, 1.05, 40)] +
                 [(x, curve(x, 0.70, 1.0)) for x in np.linspace(1.05, -0.05, 40)])
    cv.shape(wheat, vgrad('#f0cc60', '#c08a28', 0.3, 0.7), bevel=0.01, gloss=0.3, shadow=0.2, outline=0.4)
    st = []
    for x in np.arange(-0.03, 1.03, 0.012):
        y = curve(x, 0.50, 1.3)
        st.append(((x, y + 0.01), (x + 0.004, y - 0.025)))
    cv.add('#fff4c0', lines(st, 0.004) * 0.5)
    # cut stubble band in the centre with sheaves
    cut = poly([(x, curve(x, 0.60, 1.1)) for x in np.linspace(0.30, 0.72, 12)] + [(x, curve(x, 0.70, 1.0)) for x in np.linspace(0.72, 0.30, 12)])
    cv.shape(cut, '#c8a050', bevel=0.004, shadow=0, outline=0.2)
    for (x, s) in ((0.36, 0.06), (0.62, 0.055)):
        y = curve(x, 0.69, 1.0)
        X.wheat(cv, x, y, s * 1.6, col='#f0c050')
    # crew with sickles and a small machine
    lit = ('#fff0c0', 0, -1, 0.5)
    for (x, c, d) in ((0.20, '#3a6a9a', 1), (0.80, '#9a4a3a', -1), (0.12, '#6a8a3a', 1)):
        y = curve(x, 0.66, 1.1)
        hand, m, hh = person(cv, x, y, 0.20, c, skin=SKINS[int(x * 20) % 6], d=d, arm=(80, 140), arm2=30, lean=0.3, hat='cap', hatc='#e0c070', lit=lit, sh=0.2)
        hx, hy = hand
        cv.shape(arc(hx + d * 0.018, hy - 0.004, 0.022, 0.022, 200 if d > 0 else -20, 340 if d > 0 else 160, 0.006), '#d8dce0', bevel=0.002, gloss=0.8, shadow=0, outline=0.4)
    mx, my = 0.70, curve(0.70, 0.64, 1.1)
    cv.shape(rrect(mx - 0.06, my - 0.05, mx + 0.04, my, 0.01), '#c8382a', bevel=0.012, gloss=0.6, shadow=0.3)
    cv.shape(rect(mx - 0.08, my - 0.02, mx - 0.06, my + 0.005), '#e0c040', bevel=0.004, shadow=0.2)
    cv.shape(ells([(mx - 0.035, my, 0.016, 0.016), (mx + 0.02, my, 0.016, 0.016)]), '#2a2a2e', bevel=0.005, shadow=0, outline=0.4)
    # the long table and the one big round loaf
    cv.shape(poly([(0.02, 0.80), (0.98, 0.80), (1.04, 0.92), (-0.04, 0.92)]), '#8a5a30', bevel=0.012, gloss=0.4, shadow=0.45)
    cv.shape(rect(-0.04, 0.92, 1.04, 0.96), '#5a3a1e', bevel=0.006, shadow=0.3)
    lx, ly = 0.5, 0.80
    cv.glow(ell(lx, ly, 0.09, 0.05), '#ffc070', 0.04, 0.6)
    cv.shape(ell(lx, ly, 0.10, 0.062) * band(-1, ly + 0.03), vgrad('#e8a850', '#9a5a1e', ly - 0.06, ly + 0.03), bevel=0.03, gloss=0.5, shadow=0.4)
    cv.mul(lines([((lx - 0.06, ly - 0.03), (lx + 0.04, ly - 0.045)), ((lx - 0.04, ly - 0.005), (lx + 0.06, ly - 0.025))], 0.006), 0.4)
    cv.shape(rot(ell(0.64, 0.835, 0.04, 0.025), 20, 0.64, 0.835), '#d89850', bevel=0.012, gloss=0.4, shadow=0.3)
    # people at the table reaching for the bread
    cols = ['#c84a3a', '#3a7ac8', '#d8a030', '#4a9a5a', '#8a5ab8', '#e07a3a']
    for i, (x, d) in enumerate(((0.10, 1), (0.24, 1), (0.36, 1), (0.66, -1), (0.79, -1), (0.92, -1))):
        arm = (75, 85) if x in (0.36, 0.66) else (40, 110)
        person(cv, x, 1.08, 0.36, cols[i], skin=SKINS[i], d=d, arm=arm, arm2=15, hat=('hair', 'bun', 'cap', 'hair', 'pony', 'hair')[i],
               hatc='#2a1a10', lit=lit, sh=0.3)
    return fin(cv)


@reg
def hz_ax_sun_a_star():
    cv = Canvas(6645)
    cv.fill(vgrad('#05070f', '#0a1024', 0, 1))
    # the long curved window
    top = [(x, 0.10 + 0.12 * (x - 0.5) ** 2 * 4) for x in np.linspace(-0.05, 1.05, 30)]
    bot = [(x, 0.66 - 0.10 * (x - 0.5) ** 2 * 4) for x in np.linspace(1.05, -0.05, 30)]
    win = poly(top + bot)
    old = cv.img.copy()
    cv.fill(vgrad('#000002', '#03050e', 0.1, 0.7))
    cv.add('#1a1a3a', np.clip(1 - np.abs(YN - (0.55 - 0.4 * XN)) / 0.18, 0, 1) * noise(cv.rng, 8, 3) * 0.5)
    es = []
    for _ in range(260):
        r = 0.0018 + 0.004 * cv.rng.random() ** 4
        es.append((cv.rng.random() * 1.1 - 0.05, cv.rng.random() * 0.7, r, r))
    sm = ells(es, soft=0.9)
    cv.add('#e8eeff', sm)
    cv.glow(sm, '#c8d8ff', 0.004, 0.4)
    # the Sun: a little brighter and yellower than the rest, nothing more
    sx, sy = 0.5, 0.34
    cv.glow(ell(sx, sy, 0.012), '#ffd860', 0.035, 0.9)
    cv.add('#ffe8a0', ell(sx, sy, 0.009, soft=1.0))
    cv.add('#ffffff', ell(sx, sy, 0.004, soft=1.0))
    m = win[..., None]
    cv.img = old * (1 - m) + cv.img * m
    # mullions and the frame
    mm = Z()
    for x in (0.08, 0.30, 0.70, 0.92):
        mm = union(mm, line([(x, 0.10 + 0.48 * (x - 0.5) ** 2), (x, 0.66 - 0.40 * (x - 0.5) ** 2)], 0.012))
    mm = union(mm, line(top, 0.02), line(bot, 0.025))
    cv.shape(mm, '#1a2034', bevel=0.006, gloss=0.3, shadow=0.3, outline=0.6)
    cv.add('#5a6a9a', rim_mask(mm) * 0.4)
    # the dark deck, silhouettes with their lamps switched off, one pointing
    cv.shape(poly(bot[::-1] + [(1.05, 1.1), (-0.05, 1.1)]), vgrad('#0e1428', '#05070e', 0.6, 1.0), bevel=0, shadow=0.4, outline=0.5)
    cols = '#0c1020'
    lit = ('#5a6a9a', 0.0, -1, 0.35)
    for (x, b, s, d, arm, hat) in ((0.10, 1.02, 0.42, 1, 15, 'hair'), (0.27, 0.99, 0.36, 1, (60, 40), 'bun'), (0.40, 1.05, 0.46, 1, (150, 150), 'hair'),
                                   (0.62, 1.00, 0.34, -1, 10, 'cap'), (0.78, 1.02, 0.40, -1, (70, 50), 'hair'), (0.92, 0.97, 0.28, -1, 20, 'pony')):
        hand, m, hh = person(cv, x, b, s, cols, skin='#141828', d=d, arm=arm, arm2=10, hat=hat, hatc='#080a14', sh=0.2, ol=0.6)
        rim(cv, m, '#6a7aaa', 0.0, -1, 0.45, 0.006)
        if hat in ('bun', 'cap'):
            # a hand lamp, switched off
            hx, hy = hand
            cv.shape(rrect(hx - 0.012, hy, hx + 0.012, hy + 0.03, 0.004), '#2a3040', bevel=0.004, gloss=0.4, shadow=0, outline=0.5)
    return fin(cv, vig=0.45)


def rim_mask(m, w=0.004):
    return np.clip(sub(m, shift(m, 0.0, w)), 0, 1)


@reg
def hz_ax_old_songs():
    cv = Canvas(6646)
    H = habitat(cv, 'evening', eye=0.16, vy=0.36, f=0.55, city=0.45, forest=0.1, water=0.08, seed=33,
                windows=((180, 14), (62, 9), (298, 9)), over=dict(win='#141a44', win2='#2a2a6a', haze='#f0b880'),
                hmax=0.55, haze=4.2, glow=0.12)
    ship_windows(cv, H, 140)
    # the hall with its great dish turned up to the window strip overhead
    cv.shape(rect(0.04, 0.42, 0.42, 0.64), '#e8d8c0', bevel=0.012, gloss=0.3, shadow=0.4)
    cv.shape(poly([(0.0, 0.43), (0.23, 0.36), (0.46, 0.43)]), '#b8604a', bevel=0.012, gloss=0.3, shadow=0.3)
    cv.add('#ffd890', rects([(0.08 + i * 0.08, 0.48, 0.12 + i * 0.08, 0.56) for i in range(4)]) * 0.9)
    small_dish(cv, 0.23, 0.37, 0.24, col='#e8ecf2', ang=-22)
    # bunting across the plaza
    bun = Z()
    cols = ['#ff4a4a', '#ffd040', '#4ab0ff', '#50e080', '#ff70d0', '#ffffff']
    pts = sag(0.42, 0.44, 1.02, 0.40, 0.05, 24)
    cv.shape(line(pts, 0.004), '#3a2a20', bevel=0, shadow=0, outline=0.2)
    for i in range(0, 24, 2):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        tri = poly([(x0, y0), (x1, y1), ((x0 + x1) / 2, (y0 + y1) / 2 + 0.04)])
        cv.shape(tri, cols[(i // 2) % 6], bevel=0.004, gloss=0.4, shadow=0.2, outline=0.4)
    # the plaza and the singing crowd
    cv.shape(band(0.66, 1.1), vgrad('#e8c89a', '#a87a50', 0.66, 1.0), bevel=0, shadow=0.4, outline=0.5)
    pc = ['#e04848', '#f0b030', '#3a8ad8', '#38a860', '#c858b0', '#f07828', '#7a5ad0', '#f2f0e8']
    lit = ('#fff0c0', -0.3, -1, 0.5)
    crowd(cv, np.arange(0.0, 1.04, 0.05), 0.80, 0.16, pc, cv.rng, arms=(120, 175), lit=lit)
    crowd(cv, np.arange(0.03, 1.04, 0.085), 0.93, 0.26, pc[3:] + pc[:3], cv.rng, arms=(130, 178), lit=lit)
    # front: a drummer and a fiddler, mouths open
    for (x, d, c, hat) in ((0.18, 1, '#c83a3a', 'hair'), (0.80, -1, '#3a6ac8', 'bun')):
        hand, m, (hx, hy, hr) = person(cv, x, 1.12, 0.44, c, skin=SKINS[1 if d > 0 else 3], d=d, arm=(70, 30), arm2=(40, 120), hat=hat, hatc='#2a1a10', lit=lit, sh=0.3)
        cv.shape(ell(hx + d * hr * 0.5, hy + hr * 0.45, hr * 0.28, hr * 0.32), '#4a1a14', bevel=0.003, shadow=0, outline=0.3)
    cv.shape(ell(0.27, 0.90, 0.06, 0.035) * band(0.9, 2), '#c8a050', bevel=0.004, shadow=0.2, outline=0.5)
    cv.shape(rect(0.21, 0.84, 0.33, 0.90), '#c84a3a', bevel=0.01, gloss=0.4, shadow=0.3)
    cv.shape(ell(0.27, 0.84, 0.06, 0.02), '#f0e8d8', bevel=0.006, gloss=0.4, shadow=0, outline=0.4)
    cv.shape(rot(ell(0.70, 0.80, 0.025, 0.05), -35, 0.70, 0.80), '#a0582a', bevel=0.01, gloss=0.6, shadow=0.2)
    cv.shape(line([(0.67, 0.83), (0.62, 0.70)], 0.004), '#e8e0d0', bevel=0, shadow=0, outline=0.3)
    # notes in the air
    for (x, y, s, a, dbl, c) in ((0.50, 0.50, 0.035, -10, False, '#ffd040'), (0.62, 0.42, 0.03, 12, True, '#ffffff'), (0.38, 0.40, 0.028, 5, False, '#ff8ac8'),
                                 (0.74, 0.54, 0.032, -15, False, '#7ad0ff'), (0.88, 0.46, 0.026, 8, True, '#ffd040'), (0.56, 0.60, 0.024, 0, False, '#ffffff')):
        nm = note(x, y, s, a, dbl)
        cv.glow(nm, c, 0.01, 0.5)
        cv.shape(nm, c, bevel=0.004, gloss=0.5, shadow=0.2, outline=0.5, ow=0.004)
    return fin(cv)


@reg
def hz_ax_silence():
    cv = Canvas(6647)
    H = habitat(cv, 'night', eye=0.14, vy=0.34, f=0.55, city=0.55, forest=0.1, water=0.08, seed=41,
                windows=((180, 12), (62, 8), (298, 8)), axis=False, glow=0.08)
    # the hall: dark facade, great dish on the roof
    small_dish(cv, 0.48, 0.40, 0.32, col='#c8d0dc', ang=-25, rimc='#8aa0d8')
    cv.shape(rect(0.18, 0.40, 0.82, 0.76), '#2a3048', bevel=0.012, gloss=0.2, shadow=0.4)
    cv.shape(rect(0.15, 0.38, 0.85, 0.42), '#3a4260', bevel=0.008, gloss=0.3, shadow=0.3)
    # the lit window: operator jumping up from the console, one green spike on the dark screen
    wx0, wy0, wx1, wy1 = 0.44, 0.46, 0.78, 0.70
    cv.shape(rect(wx0, wy0, wx1, wy1), '#ffd890', bevel=0.006, depth=-1, shadow=0, outline=0.6)
    cv.over(vgrad('#ffe0a0', '#d89850', wy0, wy1), rect(wx0 + 0.01, wy0 + 0.01, wx1 - 0.01, wy1 - 0.01))
    cv.glow(rect(wx0, wy0, wx1, wy1), '#ffc060', 0.05, 0.5)
    sx0, sy0, sx1, sy1 = 0.57, 0.50, 0.75, 0.62
    cv.shape(rect(sx0, sy0, sx1, sy1), '#06120c', bevel=0.005, gloss=0.3, shadow=0.3, outline=0.6)
    gp = [(sx0 + 0.01, 0.585), (0.645, 0.585), (0.655, 0.515), (0.665, 0.585), (sx1 - 0.01, 0.585)]
    gl = line(gp, 0.004, soft=0.8)
    cv.glow(gl, '#40ff80', 0.012, 0.9)
    cv.add('#b0ffc8', gl)
    cv.shape(rect(0.55, 0.62, 0.77, 0.66), '#5a5a62', bevel=0.004, shadow=0.2)
    person(cv, 0.505, 0.69, 0.20, '#3a5a8a', skin=SKINS[2], d=1, arm=(160, 175), arm2=(150, 170), hat='hair', hatc='#1a120c', sh=0.2)
    # door and steps with rows of vigil lamps
    cv.shape(rect(0.24, 0.52, 0.36, 0.76), '#141828', bevel=0.006, shadow=0, outline=0.5)
    for k in range(3):
        y = 0.76 + k * 0.045
        cv.shape(rect(0.22 - k * 0.04, y, 0.78 + k * 0.04, y + 0.045), '#5a5e6e', bevel=0.006, gloss=0.2, shadow=0.3)
        es = [(x, y + 0.012, 0.009, 0.009) for x in np.arange(0.25 - k * 0.04, 0.76 + k * 0.04, 0.045)]
        lm = ells(es, soft=1.0)
        cv.glow(lm, '#ffa040', 0.02, 0.8)
        cv.add('#fff0b0', lm)
    # people asleep on the benches beside the steps, wrapped in blankets
    for (bx, d, c) in ((0.115, 1, '#8a4a9a'), (0.885, -1, '#3a8a6a')):
        cv.shape(rect(bx - 0.075, 0.845, bx + 0.075, 0.865), '#8a5a34', bevel=0.004, gloss=0.3, shadow=0.3)
        cv.shape(rects([(bx - 0.065, 0.865, bx - 0.052, 0.91), (bx + 0.052, 0.865, bx + 0.065, 0.91)]), '#5a3a20', bevel=0.002, shadow=0.2)
        sl = rrect(bx - 0.06 if d > 0 else bx - 0.035, 0.808, bx + 0.035 if d > 0 else bx + 0.06, 0.847, 0.018)
        cv.shape(sl, c, bevel=0.01, gloss=0.3, shadow=0.25, outline=0.55)
        hx = bx - d * 0.05
        cv.shape(ell(hx, 0.822, 0.02), SKINS[1 if d > 0 else 4], bevel=0.008, gloss=0.2, shadow=0, outline=0.5)
        cv.shape(ell(hx - d * 0.006, 0.812, 0.02, 0.012), '#2a1a10', bevel=0.004, shadow=0, outline=0.3)
        cv.add('#ffb060', union(sl, ell(hx, 0.822, 0.02)) * 0.15)
    return fin(cv, vig=0.4)


@reg
def hz_ax_the_focus():
    cv = Canvas(6648)
    K.space(cv, '#04040a', nstars=50)
    # the Sun, a bright star behind the ship, and its Einstein ring of bent starlight
    sx, sy = 0.40, 0.42
    starpt(cv, sx, sy, 0.016, '#fff4d0', 1.3)
    cv.add('#ffffff', star(sx, sy, 0.07, 4, 0.10, soft=1.0) * 0.8)
    rr = ring(sx, sy, 0.19, 0.19, 0.006, soft=1.0)
    cv.glow(rr, '#ffd890', 0.012, 0.9)
    cv.add('#fff8e0', rr)
    cv.add('#ffd070', ring(sx, sy, 0.19, 0.19, 0.03, soft=3.0) * 0.18)
    # the ship, tiny, far out in front
    worldship(cv, 0.68, 0.76, 0.26, 0.019, '#e8c040', ang=-8, shade=0.5)
    # inset: the first blurred picture through the lens
    ix, iy, ir = 0.79, 0.20, 0.125
    cv.mul(blur(ell(ix + 0.008, iy + 0.01, ir + 0.01), 0.01), 0.6)
    old = cv.img.copy()
    cv.fill(rgrad(ix, iy, ir, '#141020', '#04040a'))
    es = [(ix + (cv.rng.random() - 0.5) * ir * 1.8, iy + (cv.rng.random() - 0.5) * ir * 1.8, 0.004 + 0.004 * cv.rng.random(), 0) for _ in range(16)]
    cv.add('#e8e0ff', blur(ells([(x, y, r, r) for (x, y, r, _) in es], soft=1.0), 0.004) * 1.4)
    gx, gy = ix + 0.02, iy + 0.01
    gal = rot(ell(gx, gy, 0.055, 0.02), 25, gx, gy)
    cv.add('#d8c8ff', blur(gal, 0.012) * 0.8)
    cv.add('#fff0d0', blur(ell(gx, gy, 0.012), 0.006) * 0.9)
    m = ell(ix, iy, ir)[..., None]
    cv.img = old * (1 - m) + cv.img * m
    cv.shape(ring(ix, iy, ir, ir, 0.016), vgrad('#fff0a0', '#b07a1c', iy - ir, iy + ir), bevel=0.006, gloss=0.7, shadow=0.3, outline=0.5)
    return fin(cv)


# ============================================================== 6. AB: generic landmark buildings
@reg
def hz_pilgrims_rest():
    cv = Canvas(6651)
    cv.fill(vgrad('#1e2a5a', '#d8a8a8', 0.0, 0.72))
    K.stars(cv, 12, region=lambda x, y: y < 0.25)
    # the sacred peak
    pk = poly([(0.02, 0.72), (0.30, 0.38), (0.50, 0.12), (0.66, 0.32), (1.0, 0.70)])
    cv.shape(pk, vgrad('#6a6a92', '#3a3e60', 0.12, 0.72), bevel=0.02, gloss=0.1, shadow=0.2)
    cv.flat(poly([(0.50, 0.12), (0.66, 0.32), (1.0, 0.70), (0.56, 0.70)]) * pk, '#2a2c4a', 0.45)
    snow = poly([(0.30, 0.38), (0.50, 0.12), (0.66, 0.32), (0.60, 0.34), (0.55, 0.30), (0.50, 0.37), (0.44, 0.31), (0.38, 0.40)])
    cv.shape(snow, vgrad('#fff4f4', '#d8c8e0', 0.12, 0.40), bevel=0.01, gloss=0.3, shadow=0, outline=0.3)
    cv.add('#ffc8b0', poly([(0.30, 0.38), (0.50, 0.12), (0.46, 0.38)]) * snow * 0.25)
    K.hills(cv, 0.64, '#3a4a4a', amp=0.03)
    cv.shape(band(0.80, 1.1), vgrad('#6a6448', '#3a3424', 0.8, 1.0), bevel=0, shadow=0.3, outline=0.4)
    # the low whitewashed guest house
    hb = rect(0.14, 0.56, 0.86, 0.86)
    cv.shape(hb, vgrad('#f4f0e6', '#c8c0b0', 0.56, 0.86), bevel=0.014, gloss=0.2, shadow=0.4)
    cv.mul(noise(cv.rng, 30, 2) * hb, 0.08)
    cv.shape(rect(0.11, 0.53, 0.89, 0.575), '#b8a890', bevel=0.008, gloss=0.2, shadow=0.35)
    cv.shape(rect(0.62, 0.43, 0.70, 0.54), '#e8e0d0', bevel=0.008, shadow=0.2)
    # wide doorway full of warm light
    door = union(rect(0.40, 0.68, 0.60, 0.86), ell(0.50, 0.68, 0.10, 0.06))
    cv.shape(door, vgrad('#ffd88a', '#e08a30', 0.62, 0.86), bevel=0.01, depth=-1, gloss=0.1, shadow=0, outline=0.6)
    cv.glow(door, '#ffb050', 0.05, 0.5)
    for x in (0.22, 0.74):
        cv.shape(rect(x - 0.03, 0.63, x + 0.03, 0.70), '#ffcf70', bevel=0.005, depth=-1, shadow=0, outline=0.6)
        cv.glow(rect(x - 0.03, 0.63, x + 0.03, 0.70), '#ffb050', 0.02, 0.4)
    # lantern by the door
    cv.shape(line([(0.66, 0.60), (0.66, 0.635)], 0.006), '#3a2a1a', bevel=0, shadow=0, outline=0.3)
    cv.glow(ell(0.66, 0.66, 0.02), '#ffc040', 0.04, 0.9)
    cv.shape(rrect(0.645, 0.635, 0.675, 0.685, 0.006), '#ffd060', bevel=0.006, gloss=0.6, shadow=0.2, outline=0.6)
    # three walking staffs leaning by the door
    for (xb, xt) in ((0.28, 0.33), (0.31, 0.37), (0.345, 0.385)):
        cv.shape(line([(xb, 0.87), (xt, 0.58)], 0.016), '#8a5a2c', bevel=0.005, gloss=0.4, shadow=0.35, outline=0.55)
        cv.shape(ell(xt, 0.58, 0.012), '#6a4220', bevel=0.005, gloss=0.4, shadow=0, outline=0.5)
    return fin(cv, 'bronze')


@reg
def hz_landscape_painters_colony():
    cv = Canvas(6652)
    cv.fill(vgrad('#5a96d0', '#f6dca0', 0.0, 0.6))
    # a deep cleft: rugged cliffs on both sides and the tall waterfall plunging between them
    rng = cv.rng
    def crag(xs_out, x_edge, y0, y1, side):
        pts = [(xs_out, y0)]
        for y in np.linspace(y0, y1, 11):
            pts.append((x_edge + side * (rng.random() - 0.3) * 0.05, y))
        pts.append((xs_out, y1 + 0.1))
        return poly(pts)
    lc = crag(-0.06, 0.40, 0.05, 0.70, -1)
    rc = crag(1.06, 0.60, 0.03, 0.70, 1)
    back = poly([(0.36, 0.14), (0.64, 0.12), (0.64, 0.70), (0.36, 0.70)])
    cv.shape(back, vgrad('#7a5a40', '#4a3424', 0.12, 0.7), bevel=0, shadow=0, outline=0)
    fall = poly([(0.445, 0.12), (0.555, 0.12), (0.575, 0.70), (0.425, 0.70)])
    n = noise(cv.rng, 40, 2)
    stripes = 0.6 + 0.4 * np.sin(XN * 170 + n * 4)
    cv.over(vgrad('#f4faff', '#bcd8f0', 0.12, 0.70) * stripes[..., None] + (1 - stripes[..., None]) * C('#ffffff'), fall)
    cv.glow(fall, '#ffffff', 0.02, 0.3)
    for m, lit in ((lc, 0.9), (rc, 0.5)):
        cv.shape(m, vgrad('#c89a64', '#6a4a30', 0.05, 0.7) if lit > 0.6 else vgrad('#9a7450', '#4a3222', 0.05, 0.7),
                 bevel=0.03, gloss=0.15, shadow=0.35)
        strata = Z()
        for y in np.arange(0.12, 0.70, 0.07):
            strata = union(strata, line([(-0.1, y), (0.3, y + 0.01), (0.7, y - 0.01), (1.1, y + 0.01)], 0.006))
        cv.mul(strata * m, 0.28)
        cv.mul(m * noise(cv.rng, 14, 3), 0.25)
    cv.shape(union(ell(0.10, 0.06, 0.20, 0.05), ell(0.30, 0.07, 0.12, 0.04), ell(0.80, 0.04, 0.16, 0.045), ell(0.96, 0.05, 0.12, 0.05)),
             '#5a8a3a', bevel=0.02, gloss=0.2, shadow=0.3)
    cv.over('#ffffff', blur(ell(0.50, 0.70, 0.18, 0.07), 0.03) * 0.9)
    # the grassy ledge
    ledge = poly([(-0.05, 0.70), (0.30, 0.66), (0.70, 0.70), (1.05, 0.66), (1.05, 1.1), (-0.05, 1.1)])
    cv.shape(ledge, vgrad('#8ab84a', '#4a7a2a', 0.66, 1.0), bevel=0.01, gloss=0.1, shadow=0.35)
    # the easel with its half-finished canvas, echoing the view
    legs = lines([((0.12, 0.97), (0.25, 0.30)), ((0.40, 0.97), (0.28, 0.30)), ((0.265, 0.93), (0.265, 0.40))], 0.02)
    cv.shape(legs, '#8a5a2c', bevel=0.006, gloss=0.4, shadow=0.35, outline=0.6)
    cx0, cy0, cx1, cy1 = 0.10, 0.36, 0.42, 0.64
    cv.shape(rect(cx0, cy0, cx1, cy1), '#f4ecd8', bevel=0.008, gloss=0.2, shadow=0.45, outline=0.7)
    old = cv.img.copy()
    cv.fill(vgrad('#6aa0d8', '#f0dca8', cy0, cy1))
    cv.over('#a87850', poly([(cx0, cy0 + 0.03), (0.235, cy0 + 0.05), (0.245, cy1), (cx0, cy1)]))
    cv.over('#7a5838', poly([(0.30, cy0 + 0.03), (cx1, cy0 + 0.02), (cx1, cy1), (0.295, cy1)]))
    cv.over('#ffffff', poly([(0.245, cy0 + 0.05), (0.29, cy0 + 0.05), (0.30, cy1 - 0.05), (0.235, cy1 - 0.05)]))
    cv.over('#ffffff', ell(0.27, cy1 - 0.045, 0.05, 0.02))
    cv.over('#f4ecd8', poly([(0.34, cy0 + 0.12), (cx1, cy0 + 0.07), (cx1, cy1), (0.32, cy1)]))     # still unpainted
    cv.over('#6aa040', rect(cx0, cy1 - 0.04, 0.32, cy1))
    m = rect(cx0 + 0.014, cy0 + 0.014, cx1 - 0.014, cy1 - 0.014)[..., None]
    cv.img = old * (1 - m) + cv.img * m
    cv.shape(rect(0.08, 0.635, 0.44, 0.66), '#7a4a24', bevel=0.006, gloss=0.4, shadow=0.35)
    # palette hooked on the front leg
    px, py = 0.40, 0.80
    pal = sub(rot(ell(px, py, 0.075, 0.05), -20, px, py), ell(px - 0.04, py + 0.01, 0.012))
    cv.shape(pal, '#c8a070', bevel=0.012, gloss=0.4, shadow=0.4)
    for (dx, dy, c) in ((0.0, -0.025, '#d83a2a'), (0.03, -0.012, '#3a7ad8'), (0.035, 0.015, '#f0c030'), (0.005, 0.025, '#3aa050'), (-0.03, -0.005, '#ffffff')):
        cv.shape(ell(px + dx, py + dy, 0.011), c, bevel=0.005, gloss=0.6, shadow=0, outline=0.4)
    cv.add('#ffe0a0', rmask(0.0, 0.0, 0.9) * 0.12)
    return fin(cv, 'bronze')


@reg
def hz_scenic_railway():
    cv = Canvas(6653)
    K.sky(cv, 'day', horizon=0.5, clouds=0.25)
    K.mountains(cv, 0.42, '#7a86a8', n=4, height=0.28)
    # the gorge: green slopes falling to a dark bottom
    cv.shape(poly([(-0.05, 0.36), (0.30, 0.44), (0.50, 0.98), (-0.05, 1.1)]), vgrad('#5a9a48', '#1e4a24', 0.36, 1.0), bevel=0.02, gloss=0.1, shadow=0.2)
    cv.shape(poly([(1.05, 0.34), (0.70, 0.40), (0.52, 0.98), (1.05, 1.1)]), vgrad('#4a8a40', '#18401e', 0.34, 1.0), bevel=0.02, gloss=0.1, shadow=0.2)
    for _ in range(18):
        x = cv.rng.random()
        y = 0.45 + cv.rng.random() * 0.45
        if abs(x - 0.5) > 0.08 + (0.9 - y) * 0.15:
            K.tree(cv, x, y, 0.06, kind='pine', leaf='#2a6a34')
    # the curved stone viaduct climbing from lower left to upper right
    deck = lambda x: 0.80 - 0.42 * x - 0.06 * math.sin(math.pi * x)
    xs = np.linspace(-0.05, 1.05, 60)
    top = [(x, deck(x)) for x in xs]
    via = poly(top + [(1.05, 1.15), (-0.05, 1.15)])
    holes = Z()
    piers = [-0.04, 0.14, 0.30, 0.44, 0.57, 0.68, 0.78, 0.87, 0.95, 1.03]
    for a, b in zip(piers[:-1], piers[1:]):
        pw = (b - a) * 0.16
        mid = (a + b) / 2
        hw = (b - a) / 2 - pw
        yt = deck(mid) + 0.03 + (b - a) * 0.08 + hw
        holes = union(holes, rect(mid - hw, yt, mid + hw, 1.2), ell(mid, yt, hw, hw * 0.95))
    cv.shape(sub(via, holes), vgrad('#e0d0b0', '#9a8a70', 0.3, 1.0), bevel=0.012, gloss=0.2, shadow=0.45)
    cv.shape(line(top, 0.022), '#c8b898', bevel=0.006, gloss=0.3, shadow=0.3)
    # the little red train with a plume of white smoke
    def P2(x, dy=0.0):
        return x, deck(x) - 0.012 + dy
    slope = math.degrees(math.atan(0.42 + 0.06 * math.pi * math.cos(math.pi * 0.55)))
    for (x0, x1, col) in ((0.36, 0.46, '#a83028'), (0.47, 0.57, '#a83028')):
        cx = (x0 + x1) / 2
        cxp, cyp = P2(cx, -0.03)
        car = rot(rrect(cx - 0.05, cyp - 0.03, cx + 0.05, cyp + 0.03, 0.008), slope, cx, cyp)
        cv.shape(car, col, bevel=0.01, gloss=0.5, shadow=0.3)
        cv.add('#ffe8a0', rot(rect(cx - 0.035, cyp - 0.018, cx + 0.035, cyp - 0.004), slope, cx, cyp) * 0.8)
    ex, ey = P2(0.645, -0.035)
    eng = union(rrect(ex - 0.055, ey - 0.022, ex + 0.04, ey + 0.032, 0.01), rect(ex - 0.06, ey - 0.06, ex - 0.02, ey + 0.032),
                rect(ex + 0.018, ey - 0.06, ex + 0.034, ey - 0.02))
    eng = rot(eng, slope, ex, ey)
    cv.shape(eng, '#d02a22', bevel=0.012, gloss=0.6, shadow=0.35)
    fx, fy = P(ex, ey, slope, 0.026, -0.06)
    K.puff(cv, fx - 0.03, fy - 0.05, 0.07, n=6, drift=(-0.07, -0.02), col='#fafafa', a=0.9)
    return fin(cv, 'steel')


@reg
def hz_visitor_centre():
    cv = Canvas(6654)
    K.sky(cv, 'day', horizon=0.27, clouds=0.2)
    # the canyon beyond: the far rim, violet depth, a butte in the middle, stepped walls falling to a thread of river
    cv.over(vgrad('#e0c0a8', '#c89a80', 0.25, 0.31), band(0.255, 0.31))
    cv.over(vgrad('#a07888', '#3a2038', 0.30, 0.68), band(0.30, 0.72))

    def wall(pts, col, lit):
        m = poly(pts)
        cv.shape(m, vgrad(lighten(col, 0.15 * lit), darken(col, 0.35), 0.28, 0.70), bevel=0.008, gloss=0.1, shadow=0.3, outline=0.45)
        st = ndi.gaussian_filter((np.sin(YN * 260) > 0.5).astype(np.float32), 0.8)
        cv.mul(st * m, 0.14)
        ledge = Z()
        for (a, b), (c, d) in zip(pts[:-1], pts[1:]):
            if abs(b - d) < 0.015:                     # flat ledges catch the light
                ledge = union(ledge, line([(a, b), (c, d)], 0.008))
        cv.add('#fff0c8', ledge * m * 0.5 * lit)
        return m
    wall([(0.46, 0.52), (0.49, 0.43), (0.53, 0.43), (0.545, 0.37), (0.63, 0.37), (0.645, 0.43), (0.68, 0.43), (0.71, 0.52)], '#d89a80', 0.6)
    cv.over('#b8a0c0', poly([(0.46, 0.52), (0.49, 0.43), (0.53, 0.43), (0.545, 0.37), (0.63, 0.37), (0.645, 0.43), (0.68, 0.43), (0.71, 0.52)]) * 0.3)
    wall([(-0.10, 0.30), (0.12, 0.30), (0.15, 0.37), (0.28, 0.375), (0.31, 0.45), (0.43, 0.455), (0.46, 0.55), (0.55, 0.555), (0.585, 0.68), (-0.10, 0.72)],
         '#e08a50', 1.0)
    wall([(1.10, 0.30), (0.93, 0.30), (0.90, 0.38), (0.82, 0.385), (0.79, 0.47), (0.72, 0.475), (0.69, 0.57), (0.64, 0.575), (0.61, 0.68), (1.10, 0.72)],
         '#a85040', 0.35)
    rv = line([(0.585, 0.60), (0.598, 0.64), (0.592, 0.68)], 0.008)
    cv.add('#8ac8f0', rv * 0.8)
    # the overlook rim and the park grass
    cv.shape(poly([(-0.05, 0.67), (1.05, 0.65), (1.05, 1.1), (-0.05, 1.1)]), vgrad('#8aa858', '#5a7a38', 0.65, 1.0), bevel=0.01, gloss=0.1, shadow=0.35)
    # low timber-and-glass hall with a broad roof
    cv.shape(rect(0.07, 0.68, 0.47, 0.86), '#8a5a34', bevel=0.012, gloss=0.3, shadow=0.4)
    gl = rect(0.10, 0.71, 0.44, 0.84)
    cv.shape(gl, vgrad('#bfe4f8', '#5a8ab0', 0.71, 0.84), bevel=0.006, gloss=0.6, shadow=0, outline=0.5)
    cv.mul(rects([(x - 0.004, 0.71, x + 0.004, 0.84) for x in (0.185, 0.27, 0.355)]) * gl, 0.55)
    cv.add('#ffe8b0', rect(0.19, 0.76, 0.27, 0.84) * 0.45)
    cv.shape(poly([(0.02, 0.685), (0.52, 0.685), (0.49, 0.625), (0.05, 0.625)]), '#6a4024', bevel=0.014, gloss=0.35, shadow=0.45)
    cv.shape(rect(0.02, 0.68, 0.52, 0.70), '#a87848', bevel=0.004, gloss=0.4, shadow=0)
    # flagpole with a plain park pennant
    cv.shape(rect(0.545, 0.42, 0.555, 0.88), '#d8dce0', bevel=0.004, gloss=0.6, shadow=0.3)
    cv.shape(poly([(0.555, 0.43), (0.65, 0.455), (0.555, 0.48)]), '#3a9a4a', bevel=0.006, gloss=0.4, shadow=0.25)
    # the information board with a stylised map
    cv.shape(rects([(0.70, 0.76, 0.715, 0.92), (0.865, 0.76, 0.88, 0.92)]), '#6a4024', bevel=0.004, shadow=0.3)
    bd = rect(0.665, 0.60, 0.915, 0.79)
    cv.shape(bd, '#6a4024', bevel=0.01, gloss=0.3, shadow=0.4)
    mp = rect(0.68, 0.615, 0.90, 0.775)
    cv.shape(mp, '#f0e4c4', bevel=0.004, shadow=0, outline=0.4)
    cv.over('#8ac060', ell(0.72, 0.66, 0.05, 0.035) * mp)
    cv.over('#d8884a', ell(0.84, 0.735, 0.06, 0.035) * mp)
    cv.shape(line([(0.685, 0.74), (0.75, 0.70), (0.80, 0.66), (0.895, 0.64)], 0.008) * mp, '#3a7ac8', bevel=0, shadow=0, outline=0)
    cv.shape(line([(0.70, 0.635), (0.79, 0.72), (0.88, 0.76)], 0.005) * mp, '#c83a2a', bevel=0, shadow=0, outline=0)
    cv.shape(ell(0.79, 0.72, 0.014), '#e02a2a', bevel=0.004, gloss=0.5, shadow=0, outline=0.4)
    return fin(cv, 'steel')


@reg
def hz_field_research_station():
    cv = Canvas(6655)
    cv.fill(vgrad('#2f6eb8', '#d8ecf6', 0.0, 0.56))
    # the glacier-capped volcano in the distance
    vo = poly([(0.28, 0.58), (0.56, 0.20), (0.66, 0.20), (1.05, 0.56), (1.05, 0.60), (0.28, 0.60)])
    cv.shape(vo, vgrad('#7a8494', '#4a5262', 0.2, 0.6), bevel=0.014, gloss=0.1, shadow=0.15)
    cap = poly([(0.47, 0.32), (0.56, 0.20), (0.66, 0.20), (0.79, 0.34), (0.74, 0.36), (0.72, 0.43), (0.67, 0.35), (0.62, 0.40), (0.58, 0.34), (0.53, 0.41), (0.50, 0.34)])
    cv.shape(cap, vgrad('#ffffff', '#c8e0f0', 0.2, 0.42), bevel=0.01, gloss=0.4, shadow=0, outline=0.3)
    cv.flat(poly([(0.66, 0.20), (1.05, 0.56), (0.80, 0.56)]) * vo, '#2a3040', 0.3)
    K.hills(cv, 0.58, '#4a7a54', amp=0.02)
    cv.shape(band(0.64, 1.1), vgrad('#6aa058', '#3a6a38', 0.64, 1.0), bevel=0, shadow=0.3, outline=0.4)
    # ring of instrument posts in the grass (back half)
    ring_pts = [(0.48 + 0.40 * math.cos(t), 0.82 + 0.09 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 15, endpoint=False)]
    back = [p for p in ring_pts if p[1] < 0.82]
    front = [p for p in ring_pts if p[1] >= 0.82]
    def posts(pts):
        m = rects([(x - 0.007, y - 0.05, x + 0.007, y) for (x, y) in pts])
        cv.shape(m, '#e8ecf0', bevel=0.003, gloss=0.4, shadow=0.3, outline=0.5)
        cv.shape(rects([(x - 0.011, y - 0.058, x + 0.011, y - 0.044) for (x, y) in pts]), '#e8603a', bevel=0.003, gloss=0.5, shadow=0, outline=0.4)
    posts(back)
    # the hut on stilts
    hx0, hy0, hx1, hy1 = 0.16, 0.50, 0.54, 0.70
    cv.shape(rects([(hx0 + 0.03, hy1, hx0 + 0.05, 0.82), (hx1 - 0.05, hy1, hx1 - 0.03, 0.82), (0.34, hy1, 0.36, 0.80)]), '#6a7080', bevel=0.004, shadow=0.35)
    cv.shape(rect(hx0, hy0, hx1, hy1), vgrad('#f07040', '#c04a24', hy0, hy1), bevel=0.014, gloss=0.4, shadow=0.45)
    cv.shape(rect(hx0 - 0.02, hy0 - 0.025, hx1 + 0.02, hy0 + 0.01), '#e8ecf0', bevel=0.008, gloss=0.5, shadow=0.3)
    cv.mul(rects([(x - 0.003, hy0, x + 0.003, hy1) for x in (0.26, 0.36, 0.46)]), 0.25)
    cv.shape(rect(0.39, 0.56, 0.49, 0.64), '#ffd880', bevel=0.004, depth=-1, shadow=0, outline=0.6)
    cv.glow(rect(0.39, 0.56, 0.49, 0.64), '#ffc050', 0.02, 0.5)
    cv.shape(rect(0.21, 0.56, 0.29, 0.70), '#7a3018', bevel=0.004, shadow=0, outline=0.5)
    cv.shape(lines([((0.19, 0.84), (0.25, 0.70))], 0.012), '#6a7080', bevel=0.003, shadow=0.3)
    # satellite dish on the roof, solar panel beside the hut
    X.dish(cv, 0.24, hy0 - 0.02, 0.17, col='#f2f4f6', ang=-35)
    cv.shape(line([(0.63, 0.82), (0.63, 0.70)], 0.012), '#6a7080', bevel=0.003, shadow=0.3)
    sp = poly([(0.56, 0.70), (0.70, 0.64), (0.74, 0.72), (0.60, 0.78)])
    cv.shape(sp, '#2a4fb3', bevel=0.006, gloss=0.7, shadow=0.35)
    cv.add('#9ac8ff', lines([((0.60, 0.68), (0.64, 0.76)), ((0.65, 0.66), (0.69, 0.74))], 0.003) * sp * 0.6)
    # weather mast with a spinning anemometer
    mx = 0.83
    cv.shape(line([(mx, 0.86), (mx, 0.32)], 0.012), '#d8dce0', bevel=0.004, gloss=0.6, shadow=0.35)
    cv.shape(lines([((mx, 0.40), (mx + 0.07, 0.40)), ((mx, 0.48), (mx - 0.06, 0.48))], 0.006), '#d8dce0', bevel=0.002, shadow=0.2)
    cv.shape(poly([(mx + 0.07, 0.38), (mx + 0.10, 0.40), (mx + 0.07, 0.42)]), '#e8603a', bevel=0.003, shadow=0.2)
    ay = 0.31
    cv.shape(lines([((mx - 0.06, ay), (mx + 0.06, ay)), ((mx - 0.03, ay + 0.02), (mx + 0.03, ay - 0.02))], 0.006), '#c8ccd4', bevel=0.002, shadow=0.2)
    cv.shape(ells([(mx - 0.065, ay, 0.018, 0.013), (mx + 0.065, ay, 0.018, 0.013), (mx + 0.03, ay - 0.024, 0.014, 0.010)]), '#e8603a', bevel=0.006, gloss=0.6, shadow=0.25)
    cv.add('#ffffff', arc(mx, ay, 0.08, 0.035, 200, 320, 0.004) * 0.6)
    posts(front)
    return fin(cv, 'steel')


@reg
def hz_rover_trail():
    cv = Canvas(6656)
    hz = 0.50
    cv.fill(vgrad('#02030a', '#0a0d1c', 0.0, hz))
    K.stars(cv, 55, region=lambda x, y: y < hz)
    K.planet(cv, 0.79, 0.43, 0.085, 'earth', light=(-0.5, -0.6))
    K.land(cv, '#a2a29c', hz, haze_col=None, rough=0.35)
    # the bright crater rim at the end of the trail
    # the crater ahead: a low raised lip, a dark floor, and its far inner wall blazing in the sunlight
    cx, cy, crx, cry = 0.40, 0.61, 0.27, 0.045
    lip = sub(ell(cx, cy - 0.003, crx + 0.025, cry + 0.01), ell(cx, cy, crx, cry))
    cv.over('#b8b8b0', blur(lip, 0.004) * 0.7)
    bowl = ell(cx, cy, crx, cry)
    cv.over(vgrad('#4a4a4c', '#1e1e20', cy - cry, cy + cry), bowl)
    farwall = bowl * sub(bowl, ell(cx + 0.01, cy + cry * 0.45, crx * 1.02, cry * 0.95))
    cv.over('#fbfbf2', farwall)
    cv.glow(farwall, '#ffffff', 0.01, 0.3)
    cv.mul(sub(ell(cx, cy + 0.006, crx + 0.01, cry + 0.008), ell(cx, cy - 0.004, crx, cry)) * (YN > cy), 0.35)
    # twin wheel tracks curving from the foreground to the crater
    def tr(off):
        return [(0.66 + off * 1.6, 1.02), (0.56 + off * 1.1, 0.80), (0.47 + off * 0.6, 0.70), (0.45 + off * 0.4, 0.665)]
    tm = Z()
    for off in (-0.035, 0.035):
        pts = bez(*tr(off)[:3], 20) + [tr(off)[3]]
        tm = union(tm, line(pts, 0.016))
    cv.mul(tm, 0.55)
    cv.add('#ffffff', shift(tm, 0.0, 0.006) * (1 - tm) * 0.15)
    # beacon posts along the trail
    for (x, y, s) in ((0.86, 0.94, 0.07), (0.74, 0.76, 0.05), (0.62, 0.69, 0.035), (0.40, 0.88, 0.065), (0.29, 0.73, 0.045)):
        cv.shape(rect(x - s * 0.08, y - s, x + s * 0.08, y), '#c8ccd4', bevel=0.003, gloss=0.4, shadow=0.3, outline=0.5)
        cv.glow(ell(x, y - s, s * 0.22), '#ffb040', s * 0.5, 1.0)
        cv.add('#fff0b0', ell(x, y - s, s * 0.14, soft=1.0))
    # the six-wheeled pressurised rover on the trail
    rx, ry = 0.52, 0.80
    for k in range(3):
        wx = rx - 0.11 + k * 0.11
        cv.shape(ell(wx, ry, 0.035), '#3a3a40', bevel=0.012, gloss=0.3, shadow=0.35)
        cv.shape(ell(wx, ry, 0.014), '#9aa0aa', bevel=0.004, gloss=0.5, shadow=0, outline=0.4)
    body = union(rrect(rx - 0.16, ry - 0.11, rx + 0.15, ry - 0.025, 0.035), rrect(rx - 0.18, ry - 0.07, rx - 0.10, ry - 0.025, 0.015))
    cv.shape(body, vgrad('#f4f6f8', '#a8b0bc', ry - 0.11, ry - 0.02), bevel=0.02, gloss=0.6, shadow=0.4)
    cv.shape(rect(rx - 0.16, ry - 0.045, rx + 0.15, ry - 0.03), '#e0a030', bevel=0.004, gloss=0.5, shadow=0)
    win = rects([(rx - 0.12 + k * 0.055, ry - 0.095, rx - 0.085 + k * 0.055, ry - 0.065) for k in range(5)])
    cv.glow(win, '#ffc860', 0.012, 0.6)
    cv.shape(win, '#ffe090', bevel=0.003, gloss=0.6, shadow=0, outline=0.5)
    cv.add('#fff8d0', ell(rx - 0.185, ry - 0.045, 0.012, soft=1.0))
    return fin(cv, 'steel')


@reg
def hz_planetary_park():
    cv = Canvas(6657)
    hz = 0.36
    cv.fill(vgrad('#9a6a44', '#e8b884', 0.0, hz))
    sx, sy = 0.82, 0.12
    cv.add('#fff0d8', rmask(sx, sy, 0.12) ** 2 * 0.5)
    cv.add('#fffaf0', ell(sx, sy, 0.016, soft=1.0))
    cv.shape(band(hz, 1.1), vgrad('#c88a5a', '#8a4a2c', hz, 1.0), bevel=0, shadow=0.2, outline=0.3)
    cv.over('#e8b884', np.clip(1 - np.abs(YN - hz) / 0.06, 0, 1) * 0.5)
    # the ring of boundary markers round the volcano's foot (ellipse on the plain); far half first
    vx, rcy, rrx, rry = 0.50, 0.66, 0.46, 0.16
    tt = np.linspace(0, 2 * math.pi, 30, endpoint=False)
    pts = [(vx + rrx * math.cos(t), rcy + rry * math.sin(t)) for t in tt]

    def markers(sel):
        es = []
        for (x, y) in sel:
            s = 0.008 + 0.010 * (y - (rcy - rry)) / (2 * rry)
            es.append((x - s * 0.45, y - s * 2.6, x + s * 0.45, y))
        mk = rects(es, soft=0.8)
        cv.glow(mk, '#ffffff', 0.02, 0.7)
        cv.shape(mk, '#ffffff', bevel=0.003, gloss=0.6, shadow=0.3, outline=0.45)
    rl = ring(vx, rcy, rrx, rry, 0.004)
    cv.add('#fff4ea', rl * (YN < rcy) * 0.5)
    markers([p for p in pts if p[1] < rcy])
    # the vast shield volcano: a broad low dome with a cliff skirt and a nested caldera
    base_y, top_y, half, scarp = 0.665, 0.43, 0.43, 0.05
    def hgt(u):
        a = abs(u)
        cliff = scarp * min(1.0, max(0.0, (1.0 - a) / 0.05))
        return cliff + (base_y - top_y - scarp) * max(0.0, 1 - (a / 0.95) ** 1.5) ** 1.4 - 0.012 * math.exp(-(u / 0.07) ** 2)
    prof = [(vx + half * u, base_y - hgt(u)) for u in np.linspace(-1, 1, 81)]
    body = union(poly(prof + [(vx + half, base_y + 0.03), (vx - half, base_y + 0.03)]), ell(vx, base_y, half, 0.045))
    cv.shape(body, hgrad('#eaa676', '#86422a', vx - half * 0.8, vx + half), bevel=0.04, depth=0.8, gloss=0.1, grad=0, shadow=0.35)
    cv.add('#fff0d8', body * np.clip(1 - np.abs(XN - (vx - 0.12)) / 0.2, 0, 1) * vmask(base_y, top_y) * 0.18)
    cliffm = body * vmask(base_y - scarp - 0.01, base_y - scarp + 0.006)
    cv.over(hgrad('#a0583a', '#5a2614', vx - half, vx + half), cliffm * 0.85)
    cv.mul(cliffm * ndi.gaussian_filter((np.sin(XN * 220) > 0.3).astype(np.float32), 1.0), 0.25)
    flows = Z()
    for k in np.linspace(-0.85, 0.85, 11):
        flows = union(flows, line([(vx + k * 0.06, top_y + 0.02), (vx + k * half * 0.92, base_y - scarp)], 0.006))
    cv.mul(flows * body, 0.12)
    cm = ell(vx, top_y + 0.012, 0.06, 0.012)
    cv.shape(cm, '#6a301c', bevel=0.004, depth=-1, gloss=0, shadow=0, outline=0.5)
    # near half of the ring, in front of the volcano's foot
    cv.glow(rl * (YN >= rcy), '#ffffff', 0.01, 0.35)
    cv.add('#fff4ea', rl * (YN >= rcy) * 0.55)
    markers([p for p in pts if p[1] >= rcy])
    # a tiny domed settlement far outside the ring
    dx, db = 0.86, 0.92
    cv.shape(ell(dx, db, 0.05, 0.04) * band(-1, db), '#d8e8f0', bevel=0.012, gloss=0.7, shadow=0.3)
    cv.shape(ell(dx + 0.06, db, 0.028, 0.024) * band(-1, db), '#d8e8f0', bevel=0.008, gloss=0.7, shadow=0.3)
    cv.add('#ffd890', ell(dx, db - 0.012, 0.02, 0.008, soft=1.0) * 0.9)
    return fin(cv, 'copper')


# ============================================================== 7. AY: the Great Survey
@reg
def hz_great_survey():
    cv = Canvas(6661)
    # the table: warm planks
    cv.fill(vgrad('#6a4428', '#3a2414', 0, 1))
    pl = Z()
    for y in np.arange(0.0, 1.05, 0.16):
        pl = union(pl, rect(-0.1, y - 0.004, 1.1, y + 0.004))
    cv.mul(pl, 0.45)
    grain = noise(cv.rng, 4, 3)
    cv.img = np.clip(cv.img * (0.85 + 0.3 * (0.5 + 0.5 * np.sin(YN * 140 + grain * 8)))[..., None], 0, 1)
    # the great map, half finished
    q = [(0.10, 0.17), (0.80, 0.11), (0.87, 0.70), (0.15, 0.77)]
    mp = poly(q)
    cv.shape(mp, rgrad(0.45, 0.40, 0.6, '#f2e2b8', '#c8a870'), bevel=0.01, gloss=0.1, shadow=0.5, outline=0.4)
    cv.mul(noise(cv.rng, 12, 3) * mp, 0.12)
    # coastline, rivers, mountains: drawn on the left two thirds; the right third still blank but for a guide line
    ink = '#4a2e1a'
    coast = [(0.16, 0.24), (0.26, 0.22), (0.34, 0.28), (0.44, 0.24), (0.55, 0.30), (0.58, 0.40), (0.52, 0.48), (0.56, 0.58), (0.46, 0.66), (0.34, 0.62), (0.24, 0.68), (0.18, 0.56), (0.20, 0.44), (0.15, 0.34)]
    land = poly(coast)
    cv.over('#d8c890', land * 0.55)
    cv.shape(line(coast + [coast[0]], 0.007), ink, bevel=0, shadow=0, outline=0)
    cv.shape(lines([((0.30, 0.34), (0.34, 0.44), (0.30, 0.52), (0.34, 0.63)), ((0.46, 0.30), (0.42, 0.40), (0.45, 0.48))], 0.004), '#3a5a7a', bevel=0, shadow=0, outline=0)
    mts = []
    for (x, y) in ((0.24, 0.32), (0.27, 0.36), (0.40, 0.42), (0.44, 0.38), (0.48, 0.55)):
        mts.append(((x - 0.02, y + 0.015), (x, y - 0.015), (x + 0.02, y + 0.015)))
    cv.shape(lines(mts, 0.004), ink, bevel=0, shadow=0, outline=0)
    # woods, a few settlements, and dotted routes running out from the drawn coast toward the marvels in the margin
    cv.shape(ells([(x, y, 0.011, 0.011) for (x, y) in ((0.36, 0.30), (0.385, 0.315), (0.37, 0.335), (0.26, 0.50), (0.285, 0.52), (0.25, 0.53))]),
             '#6a8a4a', bevel=0.003, shadow=0, outline=0.5, ow=0.003)
    cv.shape(rects([(x - 0.009, y - 0.009, x + 0.009, y + 0.009) for (x, y) in ((0.42, 0.52), (0.22, 0.40), (0.50, 0.36))]), '#a8402a', bevel=0.002, shadow=0, outline=0.5, ow=0.003)
    routes = []
    for (p0, p1) in (((0.50, 0.36), (0.63, 0.25)), ((0.57, 0.42), (0.70, 0.40)), ((0.53, 0.56), (0.65, 0.56)), ((0.30, 0.64), (0.30, 0.66))):
        n_ = max(2, int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 0.018))
        routes += [(p0[0] + (p1[0] - p0[0]) * i / n_, p0[1] + (p1[1] - p0[1]) * i / n_, 0.0035, 0.0035) for i in range(n_ + 1)]
    cv.over(ink, ells(routes, soft=1.0) * 0.8)
    guide = lines([((0.62, 0.62), (0.80, 0.60)), ((0.60, 0.18), (0.62, 0.66))], 0.003)
    cv.over('#a08860', guide * 0.35)
    # marvels sketched in the margins: rock pillar, waterfall, steaming spring, striped red mountain
    def vign(x, y, s):
        m = rrect(x - s, y - s, x + s, y + s, s * 0.2)
        cv.shape(m, '#f4e8c8', bevel=0.004, gloss=0.1, shadow=0.15, outline=0.5, ow=0.004)
        return m
    s = 0.055
    v = vign(0.68, 0.24, s)
    cv.shape(poly([(0.665, 0.285), (0.67, 0.20), (0.69, 0.195), (0.695, 0.285)]), '#9a7a5a', bevel=0.004, shadow=0, outline=0.5, ow=0.004)
    cv.over('#7a9a5a', rect(0.63, 0.28, 0.73, 0.29) * v)
    v = vign(0.75, 0.40, s)
    cv.shape(union(poly([(0.70, 0.36), (0.735, 0.36), (0.735, 0.45), (0.70, 0.45)]), poly([(0.765, 0.36), (0.80, 0.36), (0.80, 0.45), (0.765, 0.45)])) * v, '#8a6a4a', bevel=0.003, shadow=0, outline=0.4)
    cv.over('#a8d0f0', rect(0.737, 0.36, 0.763, 0.44) * v)
    cv.over('#ffffff', ell(0.75, 0.44, 0.03, 0.01) * v)
    v = vign(0.70, 0.56, s)
    cv.shape(ell(0.70, 0.585, 0.035, 0.012), '#4aa0c8', bevel=0.003, shadow=0, outline=0.4)
    cv.shape(lines([((0.69, 0.57), (0.685, 0.545), (0.695, 0.52)), ((0.71, 0.57), (0.715, 0.545), (0.705, 0.52))], 0.004) * v, '#9ab0c0', bevel=0, shadow=0, outline=0)
    v = vign(0.30, 0.71, s)
    rm = poly([(0.255, 0.745), (0.30, 0.675), (0.345, 0.745)])
    cv.shape(rm, '#d0583a', bevel=0.003, shadow=0, outline=0.4)
    cv.over('#f0c050', rm * (np.sin(YN * 260) > 0.2))
    # brush and ink
    cv.shape(ell(0.55, 0.85, 0.045, 0.03), '#2a2a2e', bevel=0.012, gloss=0.5, shadow=0.45)
    cv.shape(ell(0.55, 0.845, 0.03, 0.017), '#08080a', bevel=0.006, gloss=0.8, shadow=0, outline=0.3)
    cv.shape(line([(0.47, 0.92), (0.68, 0.79)], 0.012), '#a87a3a', bevel=0.004, gloss=0.5, shadow=0.4)
    cv.shape(line([(0.68, 0.79), (0.72, 0.77)], 0.016), '#1a1410', bevel=0.004, gloss=0.3, shadow=0.2)
    # a pair of dusty sandals
    for (x, y, a) in ((0.13, 0.86, 14), (0.25, 0.875, -8)):
        so = rot(union(ell(x, y - 0.045, 0.042, 0.05), ell(x, y + 0.05, 0.036, 0.045), rect(x - 0.036, y - 0.045, x + 0.036, y + 0.05)), a, x, y)
        cv.shape(so, '#b07a44', bevel=0.012, gloss=0.25, shadow=0.45, outline=0.6)
        straps = rot(union(line([(x - 0.04, y - 0.05), (x + 0.04, y - 0.02)], 0.014), line([(x + 0.04, y - 0.05), (x - 0.04, y - 0.02)], 0.014),
                           rect(x - 0.04, y + 0.02, x + 0.04, y + 0.036)), a, x, y)
        cv.shape(straps, '#5a3418', bevel=0.004, gloss=0.3, shadow=0.25, outline=0.5)
        cv.add('#e8d8b0', so * np.clip(noise(cv.rng, 30, 2) - 0.45, 0, 1) * 0.5)
    # the traveller's staff across the table
    cv.shape(line([(0.62, 1.03), (1.04, 0.66)], 0.026), '#7a4e26', bevel=0.01, gloss=0.4, shadow=0.5)
    cv.shape(line([(0.94, 0.75), (0.97, 0.725)], 0.032), '#c8a060', bevel=0.008, gloss=0.5, shadow=0.2)
    # the oil lamp and its warm light
    lx, ly = 0.855, 0.16
    cv.add('#ffb050', rmask(lx, ly, 0.9) ** 1.6 * 0.35)
    cv.shape(union(ell(lx, ly + 0.02, 0.06, 0.035), ell(lx - 0.07, ly + 0.01, 0.025, 0.014)), '#b86a3a', bevel=0.014, gloss=0.4, shadow=0.45)
    K.flame(cv, lx - 0.085, ly, 0.06, glow=True)
    cv.mul(vmask(0.3, 1.2) * hmask(0.6, -0.2), 0.25)          # the far corner from the lamp falls into shadow
    return fin(cv, vig=0.45)
