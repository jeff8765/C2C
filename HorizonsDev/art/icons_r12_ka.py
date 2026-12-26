"""Round 12 "Worldwright" - painter r12-art-c: batch KA (staging/KA/art_KA.tsv), the map works.

Eight BUILD buttons (actions a worker takes every few turns), the two canal improvement buttons and the two unit
buttons. A build button sits in the worker's action row beside the live builds (road, mine, farm ... full-bleed
landscape photos in a rounded frame), so every work here is painted as a landscape too, but each one is told apart
by its WATER: a band of clear blue that is being dug, dammed, cut, filled or led into dry land - the one thing the
live builds never show - plus the tool or machine that does the work. Steel frame (the pack's improvement buttons
since round 8, icons_r11_wn); the units in the jade unit frame.

    python icons_r12_ka.py [ids] [--procs 4]     -> art/out/r12_ka/icon, big, sheets, lint
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_world_b import tufts, blob

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05


def work(seed=None):
    """A build / improvement button: the body paints the whole picture; steel frame."""
    def deco(body):
        name = body.__name__

        def scene():
            cv = Canvas(seed if seed is not None else seed_of(name))
            body(cv)
            return fin(cv, 'steel')
        scene.__name__ = name
        ICONS[name] = scene
        return scene
    return deco


# ===================================================================================== helpers
def sky(cv, top, bottom, hz, clouds=0.3):
    cv.fill(vgrad(top, bottom, 0.0, hz))
    if clouds:
        n = noise(cv.rng, 5, 3)
        cv.over('#ffffff', np.clip((n - 0.55) * 2.4, 0, 1) * clouds * np.clip(1.15 - YN / max(hz, 0.01), 0, 1))


def land(cv, y, top, bottom, rough=0.25, scale=14, m=None):
    g = vgrad(top, bottom, y, 1.0)
    n = noise(cv.rng, scale, 3)
    cv.over(np.clip(g * (1 - rough / 2 + rough * n[..., None]), 0, 1), band(y, 1.05) if m is None else m)


def water(cv, m, top='#7cc4ec', bottom='#1e6aa8', y0=0.3, y1=1.0, ripple=0.35, scale=22):
    """Clear water in mask m: a vertical gradient, soft ripples and a light rim along its edges."""
    cv.over(vgrad(top, bottom, y0, y1), m)
    n = noise(cv.rng, scale, 2)
    cv.add('#ffffff', np.clip((n - 0.62) * 3.0, 0, 1) * m * ripple)


def bank(cv, m, col, bv=0.01, gl=0.15):
    S(cv, m, col, bv=bv, gl=gl, sh=0.25, ol=0.45)


def stones(cv, m, col='#9a968c', rows=4, y0=0.0, y1=1.0, a=0.45):
    """Coursed masonry lines inside mask m (horizontal courses + staggered joints)."""
    ys = np.linspace(y0, y1, rows + 1)
    segs = [((XL, y), (XR, y)) for y in ys]
    for i in range(rows):
        off = 0.03 if i % 2 else 0.0
        segs += [((x + off, ys[i]), (x + off, ys[i + 1])) for x in np.arange(XL, XR, 0.06)]
    cv.over(darken(col, 0.45), lines(segs, mw(0.005, 0.002)) * m * a)


def poplar(cv, x, base, h, col='#4a7a34'):
    S(cv, rect(x - h * 0.03, base - h * 0.3, x + h * 0.03, base), '#5a4030', bv=0.003, sh=0.15, ol=0.4)
    S(cv, ell(x, base - h * 0.6, h * 0.13, h * 0.42), vgrad(lighten(col, 0.25), darken(col, 0.25), base - h, base - h * 0.2),
      bv=h * 0.06, gl=0.25, sh=0.25, ol=0.5)


def spoil(cv, pts, col='#8a5a34'):
    """A heap of fresh brown earth along a line of points (x, y, r)."""
    m = union(*[ell(x, y, r, r * 0.55) * band(-9, y + r * 0.25) for x, y, r in pts])
    S(cv, m, vgrad(lighten(col, 0.2), darken(col, 0.25), min(p[1] for p in pts) - 0.08, max(p[1] for p in pts) + 0.04),
      bv=0.02, gl=0.15, sh=0.3, ol=0.45)
    cv.mul(np.clip(noise(cv.rng, 40, 2) - 0.55, 0, 1) * m, 0.5)
    return m


def spade(cv, x, y, s, ang=-12):
    """A wooden spade standing upright (y = top of the handle), blade down in the earth."""
    hm = rot(union(rect(x - s * 0.03, y + s * 0.06, x + s * 0.03, y + s * 0.70), rect(x - s * 0.11, y, x + s * 0.11, y + s * 0.07)), ang, x, y + s * 0.5)
    S(cv, hm, '#b08a54', bv=0.006, gl=0.35, sh=0.3, ol=0.55)
    bl = rot(poly([(x - s * 0.13, y + s * 0.70), (x + s * 0.13, y + s * 0.70), (x + s * 0.11, y + s * 0.98), (x, y + s * 1.04), (x - s * 0.11, y + s * 0.98)]), ang, x, y + s * 0.5)
    S(cv, bl, '#8a8e96', bv=0.01, gl=0.6, sh=0.3, ol=0.55)


def barge(cv, cx, wl, L, d=1, hull='#6a4426', load='#c8b088', cabin=True):
    """A flat wooden canal barge in side view, laden (a heap under a tarpaulin), small cabin aft."""
    hh = L * 0.13
    x0, x1 = cx - L / 2, cx + L / 2
    bow, stern = (x1, x0) if d > 0 else (x0, x1)
    m = poly([(stern, wl - hh), (bow, wl - hh), (bow - d * L * 0.06, wl + hh * 0.4), (stern + d * L * 0.04, wl + hh * 0.4)])
    S(cv, m, vgrad(lighten(hull, 0.15), darken(hull, 0.3), wl - hh, wl + hh * 0.4), bv=0.008, gl=0.3, sh=0.2, ol=0.55)
    D(cv, rect(min(stern, bow), wl - hh * 0.62, max(stern, bow), wl - hh * 0.5) * m, darken(hull, 0.3))
    S(cv, ell(cx + d * L * 0.08, wl - hh, L * 0.30, hh * 1.2) * band(-9, wl - hh + 0.002), vgrad(lighten(load, 0.2), darken(load, 0.2), wl - hh * 2.2, wl - hh),
      bv=0.01, gl=0.2, sh=0.2, ol=0.5)
    if cabin:
        cx_ = stern + d * L * 0.14
        S(cv, rect(cx_ - L * 0.08, wl - hh * 2.0, cx_ + L * 0.08, wl - hh + 0.002), '#7a5a3a', bv=0.006, gl=0.3, sh=0.2, ol=0.5)
        D(cv, rect(cx_ - L * 0.1, wl - hh * 2.2, cx_ + L * 0.1, wl - hh * 1.9), '#3a2a1e')
    cv.add('#ffffff', blur(rect(x0, wl + hh * 0.35, x1, wl + hh * 0.55), 0.006) * 0.3)


def steamship(cv, cx, wl, L, d=1, hull='#1e1e24', funnel='#1e1e24', band_='#c8a030'):
    """A black-hulled cargo steamer with ONE tall funnel amidships, two masts."""
    hh = L * 0.11
    x0, x1 = cx - L / 2, cx + L / 2
    bow, stern = (x1, x0) if d > 0 else (x0, x1)
    m = poly([(stern, wl - hh * 1.1), (bow + d * L * 0.03, wl - hh * 1.3), (bow - d * L * 0.04, wl + hh * 0.4), (stern + d * L * 0.05, wl + hh * 0.4)])
    S(cv, m, vgrad(lighten(hull, 0.2), darken(hull, 0.2), wl - hh, wl + hh * 0.4), bv=0.008, gl=0.5, sh=0.2, ol=0.6)
    D(cv, rect(min(stern, bow), wl + hh * 0.05, max(stern, bow), wl + hh * 0.4) * m, '#8a2a22')
    top = wl - hh * 1.1
    S(cv, rect(cx - L * 0.12, top - hh * 0.9, cx + L * 0.12, top + 0.002), '#f0ebe0', bv=0.005, gl=0.3, sh=0.2, ol=0.5)
    D(cv, ells([(cx - L * 0.09 + i * L * 0.045, top - hh * 0.45, L * 0.009, L * 0.009) for i in range(5)]), '#2a3a4a')
    S(cv, poly([(cx - L * 0.035, top - hh * 0.9), (cx + L * 0.035, top - hh * 0.9), (cx + L * 0.04, top - hh * 3.6), (cx - L * 0.03, top - hh * 3.6)]),
      funnel, bv=0.006, gl=0.5, sh=0.25, ol=0.6)
    D(cv, rect(cx - L * 0.035, top - hh * 3.0, cx + L * 0.04, top - hh * 2.6), band_)
    for mx in (cx - d * L * 0.33, cx + d * L * 0.30):
        thin(cv, line([(mx, top), (mx, top - hh * 3.4)], mw(0.008, 0.003)), '#4a3a2a', sh=0.1)
    smoke_m = union(*[ell(cx - d * L * (0.06 + 0.09 * i), top - hh * (4.0 + 0.6 * i), L * (0.05 + 0.02 * i), soft=3.0) for i in range(4)])
    cv.over('#5a5a5e', smoke_m * 0.6)
    cv.add('#ffffff', blur(rect(x0, wl + hh * 0.35, x1, wl + hh * 0.55), 0.006) * 0.3)


def freighter(cv, cx, wl, L, d=1, hull='#6a7078', deck='#a8aeb4'):
    """A long grey seagoing freighter in side view: bridge aft, holds and cranes along the deck."""
    hh = L * 0.07
    x0, x1 = cx - L / 2, cx + L / 2
    bow, stern = (x1, x0) if d > 0 else (x0, x1)
    m = poly([(stern, wl - hh * 1.2), (bow + d * L * 0.02, wl - hh * 1.4), (bow - d * L * 0.03, wl + hh * 0.4), (stern, wl + hh * 0.4)])
    S(cv, m, vgrad(lighten(hull, 0.2), darken(hull, 0.25), wl - hh, wl + hh * 0.4), bv=0.006, gl=0.4, sh=0.2, ol=0.55)
    D(cv, rect(min(stern, bow), wl + hh * 0.05, max(stern, bow), wl + hh * 0.4) * m, '#8a2a22')
    top = wl - hh * 1.2
    bx = stern + d * L * 0.1
    S(cv, rect(min(bx - d * L * 0.06, bx + d * L * 0.06), top - hh * 2.6, max(bx - d * L * 0.06, bx + d * L * 0.06), top + 0.002), '#f2f0ea', bv=0.005, gl=0.3, sh=0.2, ol=0.5)
    D(cv, rect(min(bx - d * L * 0.05, bx + d * L * 0.05), top - hh * 2.3, max(bx - d * L * 0.05, bx + d * L * 0.05), top - hh * 1.9), '#2a3a4a')
    for k in range(4):
        hx = stern + d * L * (0.28 + 0.15 * k)
        S(cv, rect(hx - L * 0.06, top - hh * 0.6, hx + L * 0.06, top + 0.002), ('#c8642a', '#3a6aa8', '#c8a030', '#5a8a4a')[k], bv=0.004, gl=0.3, sh=0.15, ol=0.45)


def horse_tow(cv, hx, base, u, tow_to, d=1):
    """A draught horse walking along a towpath, a tow line from its collar to the barge."""
    A = horse(cv, hx, base, u, d=d, col='#7a4a28', legs='walk', head='fwd')
    cx, cy = hx + d * u * 0.30, base - u * 0.72
    thin(cv, line([(cx, cy), tow_to], mw(0.008, 0.003)), '#d8c8a0', sh=0.05, ol=0.3)
    return A


# ===================================================================================== eight build buttons
@work()
def hz_build_dig_channel(cv):
    """A new ditch led straight from a river bend into dry green fields: spoil on both banks, the spade in it."""
    sky(cv, '#5a9ad8', '#d8ecf6', 0.24, 0.35)
    K.hills(cv, 0.24, '#7aa860', 0.03)
    land(cv, 0.24, '#9acc5a', '#5a9a34', 0.25, 12)
    # the river bend across the top
    river = blob([(XL, 0.30), (0.2, 0.27), (0.45, 0.31), (0.62, 0.40), (0.85, 0.36), (XR, 0.30), (XR, 0.38), (0.86, 0.45),
                  (0.6, 0.48), (0.42, 0.39), (0.2, 0.36), (XL, 0.39)])
    water(cv, river, '#9ad4f2', '#3a86c0', 0.26, 0.5)
    # field strips (dry: yellow-green), furrows
    for i, (a, b, c) in enumerate(((0.05, 0.42, '#b8c860'), (0.62, 0.95, '#a8c458'))):
        cv.over(c, poly([(a, 0.56), (b, 0.56), (b + 0.05, 1.0), (a - 0.05, 1.0)]) * 0.55)
    tufts(cv, cv.rng, 0.0, 1.0, 0.50, 1.0, 70, 0.03, '#4a8a2a', w=mw(0.006, 0.003))
    # the new channel: from the bend at (0.56, 0.44) straight down to the bottom right, flanked by spoil
    ch = poly([(0.52, 0.43), (0.60, 0.43), (0.86, 1.05), (0.62, 1.05)])
    spoil(cv, [(0.48 + 0.035 * t, 0.50 + 0.10 * t, 0.035 + 0.012 * t) for t in range(6)])
    spoil(cv, [(0.66 + 0.06 * t, 0.50 + 0.10 * t, 0.035 + 0.012 * t) for t in range(6)])
    cv.over('#6a4428', poly([(0.51, 0.43), (0.61, 0.43), (0.89, 1.05), (0.59, 1.05)]))
    water(cv, ch, '#8acdf0', '#2a7ab8', 0.43, 1.0, ripple=0.5)
    # the far end still dry: a stake line marks where the digging goes on
    spade(cv, 0.28, 0.58, 0.34, ang=10)
    spoil(cv, [(0.24, 0.92, 0.07), (0.34, 0.95, 0.06)], '#7a4c2c')


@work()
def hz_build_flood_reservoir(cv):
    """A long grassy earthen bank across a shallow valley holds back a still blue lake; rice fields below."""
    sky(cv, '#4a8ad0', '#d4e8f4', 0.22, 0.3)
    K.hills(cv, 0.22, '#6a8a5a', 0.06)
    land(cv, 0.22, '#7aaa52', '#4a8030', 0.2, 10)
    lake = blob([(XL, 0.40), (0.1, 0.33), (0.35, 0.30), (0.62, 0.30), (0.88, 0.33), (XR, 0.40), (XR, 0.58), (XL, 0.58)])
    water(cv, lake, '#a8d8f4', '#3a88c4', 0.30, 0.58, ripple=0.2)
    cv.add('#ffffff', blur(line([(0.2, 0.38), (0.7, 0.38)], 0.01), 0.01) * 0.35)
    # the stream entering from the hills
    st = line([(0.72, 0.18), (0.70, 0.24), (0.74, 0.28), (0.70, 0.32)], mw(0.022, 0.01))
    water(cv, st, '#9ad4f2', '#5aa0d0', 0.18, 0.34)
    # the bank: a trapezoid with a light crest and a darker downstream face
    crest = 0.56
    face = poly([(XL, crest), (XR, crest), (XR, 0.72), (XL, 0.72)])
    S(cv, face, vgrad('#8aba58', '#4a7a2e', crest, 0.72), bv=0.02, gl=0.2, sh=0.35, ol=0.5)
    D(cv, rect(XL, crest - 0.012, XR, crest + 0.022), '#c8d890')
    cv.over('#3a6a26', lines([((x, crest + 0.03), (x - 0.03, 0.71)) for x in np.arange(XL, XR, 0.05)], mw(0.004, 0.002)) * face * 0.35)
    # the outlet: a small stone spillway in the bank
    S(cv, poly([(0.44, crest), (0.56, crest), (0.58, 0.72), (0.42, 0.72)]), '#b8b0a0', bv=0.008, gl=0.25, sh=0.2, ol=0.5)
    water(cv, poly([(0.47, crest + 0.01), (0.53, crest + 0.01), (0.55, 0.72), (0.45, 0.72)]), '#cfeaf8', '#7ab8e0', crest, 0.72, ripple=0.6)
    # rice paddies below: flooded terraces with bright green rows
    for i, y in enumerate((0.74, 0.82, 0.91)):
        pad = poly([(XL, y), (XR, y), (XR, y + 0.075), (XL, y + 0.075)])
        cv.over(vgrad('#a8d8e8', '#6aa8c8', y, y + 0.075), pad)
        cv.over('#5ab83a', lines([((x, y + 0.012), (x + 0.0, y + 0.07)) for x in np.arange(XL + 0.02 * i, XR, 0.045)], mw(0.012, 0.005)) * pad)
        S(cv, rect(XL, y + 0.068, XR, y + 0.08), '#7a8a4a', bv=0.004, gl=0.1, sh=0.2, ol=0.35)


@work()
def hz_build_barge_canal(cv):
    """A straight barge canal with grey stone banks across flat country; a horse on the towpath tows a laden barge."""
    hz = 0.34
    sky(cv, '#5a98d8', '#e0eef6', hz, 0.3)
    K.hills(cv, hz, '#8aac78', 0.02)
    land(cv, hz, '#8aba58', '#4a8a2c', 0.2, 12)
    vx = 0.60
    # banks (stone) and water, receding to the horizon
    bk = poly([(vx - 0.012, hz), (vx + 0.012, hz), (1.25, 1.05), (0.05, 1.05)])
    S(cv, bk, vgrad('#c8c4b8', '#8a8478', hz, 1.0), bv=0.004, gl=0.1, sh=0.1, ol=0.35)
    wm = poly([(vx - 0.007, hz), (vx + 0.007, hz), (1.12, 1.05), (0.20, 1.05)])
    water(cv, wm, '#bfe2f4', '#2a78b0', hz, 1.0, ripple=0.4)
    stones(cv, sub(bk, wm), '#a8a498', rows=1, y0=hz, y1=1.05, a=0.3)
    # the sandy towpath on the left bank
    cv.over('#d8c89a', poly([(vx - 0.02, hz), (vx - 0.012, hz), (0.05, 1.05), (-0.2, 1.05)]))
    # poplars along the right bank, smaller with distance
    for t in (0.15, 0.3, 0.5, 0.75):
        x = vx + 0.02 + (1.05 - vx) * t
        y = hz + (0.98 - hz) * t * 0.62
        poplar(cv, x, y, 0.10 + 0.30 * t)
    # the barge in the canal, the horse on the towpath ahead of it
    barge(cv, 0.58, 0.72, 0.36, d=-1, load='#7a6a4a')
    horse_tow(cv, 0.22, 0.86, 0.30, (0.42, 0.66), d=-1)


@work()
def hz_build_ship_canal(cv):
    """A deep straight cutting through a green hill: the stone face of the far wall, the water at its foot, a black
    one-funnel steamship passing, a high bridge across the top."""
    sky(cv, '#4a8ad0', '#d8ecf6', 0.30, 0.25)
    # the far side of the cut: grass on top, a tall stone face down to the water
    S(cv, blob([(XL, 0.26), (0.2, 0.20), (0.5, 0.22), (0.8, 0.18), (XR, 0.24), (XR, 0.36), (XL, 0.36)]), vgrad('#8ac458', '#5a9a34', 0.18, 0.36),
      bv=0.02, gl=0.15, sh=0.0, ol=0.4)
    face = rect(XL, 0.33, XR, 0.70)
    cv.over(vgrad('#c8b898', '#7a6e5c', 0.33, 0.70), face)
    stones(cv, face, '#a89a80', rows=7, y0=0.33, y1=0.70, a=0.55)
    cv.mul(blur(rect(XL, 0.62, XR, 0.72), 0.02), 0.35)
    # the water
    wm = rect(XL, 0.70, XR, 1.05)
    water(cv, wm, '#5aa8d8', '#1a5a90', 0.70, 1.0, ripple=0.3)
    # the ship
    steamship(cv, 0.46, 0.80, 0.62, d=1)
    # the near rim of the cut: dark green edge foreground + stone coping
    S(cv, poly([(XL, 0.93), (XR, 0.90), (XR, 1.05), (XL, 1.05)]), '#4a7a30', bv=0.01, gl=0.1, sh=0.3, ol=0.5)
    # the high bridge: a lattice girder deck spanning the top of the cut on two tall piers
    deck = 0.12
    S(cv, rect(XL, deck, XR, deck + 0.04), '#8a3a2a', bv=0.006, gl=0.3, sh=0.3, ol=0.55)
    cv.over('#5a2018', lines([((x, deck + 0.04), (x + 0.04, deck)) for x in np.arange(XL, XR, 0.08)], mw(0.006, 0.0025)) * rect(XL, deck, XR, deck + 0.04))
    for px in (0.12, 0.88):
        S(cv, poly([(px - 0.025, deck + 0.04), (px + 0.025, deck + 0.04), (px + 0.04, 0.30), (px - 0.04, 0.30)]), '#7a3226', bv=0.006, gl=0.2, sh=0.3, ol=0.5)


@work()
def hz_build_empolder(cv):
    """A long grassy dike curving through grey shallow sea, a wooden sluice in it, wet brown marsh on the near side."""
    hz = 0.18
    sky(cv, '#7a96b8', '#d8e0e8', hz, 0.5)
    sea = band(hz, 1.05)
    cv.over(vgrad('#6ab0e0', '#1e5e9e', hz, 0.6), sea)          # art fix r12: blue sea (the grey one read dull at 32 px)
    rng = cv.rng
    cv.add('#e8f0f4', lines([((x, y), (x + 0.04 + 0.03 * rng.random(), y - 0.004)) for x, y in zip(rng.uniform(XL, XR, 70), rng.uniform(hz + 0.02, 0.8, 70))],
                            mw(0.006, 0.0025)) * sea * 0.55)
    # the near side: wet brown marsh land being won, with pools and reed tufts
    marsh = blob([(XL, 0.62), (0.15, 0.58), (0.4, 0.64), (0.62, 0.74), (0.80, 0.86), (XR, 0.98), (XR, 1.1), (XL, 1.1)])
    land(cv, 0.55, '#7aa848', '#5a6a2a', 0.35, 18, marsh)          # art fix r12: the won land already greening
    pools = union(*[ell(x, y, rx, rx * 0.3) for x, y, rx in ((0.18, 0.80, 0.08), (0.42, 0.90, 0.10), (0.10, 0.94, 0.06), (0.62, 0.96, 0.05))]) * marsh
    water(cv, pools, '#9ac8e4', '#4a7ea8', 0.7, 1.0, ripple=0.2)
    tufts(cv, cv.rng, XL, 0.7, 0.66, 1.0, 50, 0.035, '#7a8a3a', w=mw(0.006, 0.003))
    # the dike: a broad green band curving from the left horizon to the bottom right
    path = [(XL, 0.50), (0.10, 0.50), (0.32, 0.54), (0.55, 0.62), (0.74, 0.74), (0.90, 0.90), (1.0, 1.06)]
    dk = taper(path, 0.07, 0.16)
    S(cv, dk, vgrad('#9acc5a', '#5a9434', 0.45, 1.0), bv=0.025, gl=0.2, sh=0.35, ol=0.5)
    S(cv, taper(path, 0.018, 0.04), '#d8d0a8', bv=0.006, gl=0.2, sh=0, ol=0.25)          # the crest road
    # the sluice gate: a small timber gatehouse astride the dike
    gx, gy = 0.55, 0.62
    S(cv, rect(gx - 0.07, gy - 0.10, gx + 0.07, gy + 0.03), '#7a5434', bv=0.006, gl=0.2, sh=0.3, ol=0.55)
    D(cv, union(*[rect(gx - 0.06 + 0.04 * k, gy - 0.09, gx - 0.035 + 0.04 * k, gy + 0.02) for k in range(3)]), '#4a3020')
    S(cv, poly([(gx - 0.085, gy - 0.10), (gx, gy - 0.15), (gx + 0.085, gy - 0.10)]), '#5a3a26', bv=0.006, sh=0.2, ol=0.5)
    # choppy sea beyond: a few white crests
    cv.add('#ffffff', lines([((x, y), (x + 0.05, y - 0.008)) for x, y in ((0.45, 0.32), (0.7, 0.40), (0.85, 0.28), (0.25, 0.27), (0.9, 0.55), (0.68, 0.52))],
                            mw(0.007, 0.003)) * 0.7)


@work()
def hz_build_land_fill(cv):
    """A dredger offshore blows a high arc of sand slurry from its bow onto a pale new beach pushing out into blue sea."""
    hz = 0.26
    sky(cv, '#3a86d8', '#d4eaf8', hz, 0.25)
    sea = band(hz, 1.05)
    cv.over(vgrad('#5ab0e0', '#1a5a9a', hz, 1.0), sea)
    n = noise(cv.rng, 26, 2)
    cv.add('#ffffff', np.clip((n - 0.62) * 3, 0, 1) * sea * 0.35)
    # the new land: a pale fan of sand from the bottom left out into the sea, wet darker rim
    beach = blob([(XL, 0.52), (0.10, 0.54), (0.32, 0.64), (0.46, 0.78), (0.50, 0.92), (0.44, 1.1), (XL, 1.1)])
    cv.over('#c8b080', shift(beach, 0.015, 0.01))
    S(cv, beach, vgrad('#f4e4b8', '#d8c08a', 0.5, 1.0), bv=0.02, gl=0.15, sh=0.15, ol=0.35)
    cv.mul(np.clip(noise(cv.rng, 50, 2) - 0.5, 0, 1) * beach, 0.25)
    # the dredger: hull right of centre, bow towards the beach
    hx, wl, L = 0.74, 0.62, 0.40
    m = poly([(hx + L / 2, wl - 0.05), (hx - L / 2, wl - 0.06), (hx - L / 2 + 0.02, wl + 0.03), (hx + L / 2 - 0.03, wl + 0.03)])
    S(cv, m, vgrad('#d84a2a', '#8a2a1a', wl - 0.06, wl + 0.03), bv=0.01, gl=0.4, sh=0.25, ol=0.55)
    S(cv, rect(hx + 0.05, wl - 0.15, hx + 0.17, wl - 0.05), '#f2f0ea', bv=0.006, gl=0.3, sh=0.2, ol=0.5)
    D(cv, rect(hx + 0.06, wl - 0.13, hx + 0.16, wl - 0.10), '#2a3a4a')
    S(cv, rect(hx - 0.14, wl - 0.10, hx + 0.02, wl - 0.055), '#6a6e74', bv=0.006, gl=0.3, sh=0.2, ol=0.5)      # hopper
    # the bow nozzle and the rainbowing arc of slurry
    nx, ny = hx - L / 2 + 0.03, wl - 0.08
    S(cv, rot(rect(nx - 0.05, ny - 0.012, nx + 0.01, ny + 0.012), -35, nx, ny), '#4a4e56', bv=0.004, sh=0.2, ol=0.5)
    pts = [(nx - 0.03 - 0.40 * t, ny - 0.02 - 0.55 * t + 0.62 * t * t * 1.4) for t in np.linspace(0, 0.75, 16)]
    arcm = taper(pts, 0.022, 0.06)
    cv.over('#c89a5a', arcm * 0.95)
    cv.add('#fff0c8', taper(pts, 0.008, 0.02) * 0.6)
    cv.over('#d8b47a', blur(ell(pts[-1][0], pts[-1][1] + 0.02, 0.07, 0.035), 0.015) * 0.9)
    cv.add('#ffffff', blur(rect(hx - L / 2, wl + 0.02, hx + L / 2, wl + 0.035), 0.006) * 0.4)


def steam_shovel(cv, x, base, s, d=1):
    """A railway steam shovel: boxy cab on a low truck, a tall stack, the boom and dipper reaching out."""
    for k in (-0.25, 0.22):
        wheel(cv, x + k * s, base - s * 0.08, s * 0.08, col='#2a2a2e', spokes=6)
    S(cv, rect(x - s * 0.38, base - s * 0.22, x + s * 0.36, base - s * 0.12), '#2a2a2e', bv=0.006, gl=0.2, sh=0.3, ol=0.55)
    S(cv, rect(x - s * 0.36, base - s * 0.55, x + s * 0.18, base - s * 0.22), '#3a3a40', bv=0.01, gl=0.35, sh=0.3, ol=0.55)
    S(cv, poly([(x - s * 0.40, base - s * 0.55), (x + s * 0.22, base - s * 0.55), (x + s * 0.16, base - s * 0.62), (x - s * 0.34, base - s * 0.62)]), '#5a5a60', bv=0.006, sh=0.2, ol=0.5)
    D(cv, rect(x - s * 0.30, base - s * 0.48, x - s * 0.14, base - s * 0.34), '#ffb040')
    S(cv, rect(x - s * 0.26, base - s * 0.86, x - s * 0.18, base - s * 0.62), '#2a2a2e', bv=0.004, sh=0.2, ol=0.55)
    cv.over('#6a6a6e', union(*[ell(x - s * (0.24 + 0.08 * i), base - s * (0.92 + 0.10 * i), s * (0.06 + 0.03 * i), soft=3.0) for i in range(4)]) * 0.7)
    bx0, by0 = x + d * s * 0.18, base - s * 0.30
    bx1, by1 = x + d * s * 0.70, base - s * 0.85
    S(cv, line([(bx0, by0), (bx1, by1)], s * 0.06), '#5a3a2a', bv=0.006, gl=0.3, sh=0.3, ol=0.55)
    thin(cv, line([(x + d * s * 0.05, base - s * 0.60), (bx1, by1)], mw(0.007, 0.003)), '#2a2a2e', sh=0.1)
    hx, hy = x + d * s * 0.62, base - s * 0.40
    S(cv, line([(x + d * s * 0.42, base - s * 0.58), (hx, hy)], s * 0.045), '#4a3020', bv=0.004, sh=0.2, ol=0.5)
    dip = poly([(hx - s * 0.08, hy - s * 0.06), (hx + s * 0.10, hy - s * 0.08), (hx + s * 0.12, hy + s * 0.10), (hx - s * 0.06, hy + s * 0.12)])
    S(cv, dip, '#4a4e56', bv=0.008, gl=0.4, sh=0.3, ol=0.6)
    S(cv, ell(hx + s * 0.02, hy - s * 0.07, s * 0.09, s * 0.04), '#8a5a34', bv=0.006, sh=0.1, ol=0.4)


@work()
def hz_build_cut_and_fill(cv):
    """A green hill half cut away into a level brown terrace; a steam shovel loads a tipping wagon; the spoil makes a
    flat embankment beside the cut."""
    hz = 0.40
    sky(cv, '#6aa0d8', '#e8eef0', hz, 0.3)
    K.hills(cv, hz, '#9ab088', 0.025)
    land(cv, hz, '#8aba5a', '#5a8a34', 0.2, 12)
    # the hill: green top, sliced by a vertical cut face of layered earth
    hill = blob([(-0.3, 0.80), (-0.1, 0.30), (0.12, 0.16), (0.40, 0.20), (0.62, 0.44), (0.66, 0.80)])
    S(cv, hill, vgrad('#9ad058', '#5a9434', 0.16, 0.8), bv=0.03, gl=0.15, sh=0.3, ol=0.45)
    cutface = poly([(0.30, 0.20), (0.46, 0.26), (0.50, 0.66), (0.30, 0.66)])
    cv.over('#9a6a40', cutface)
    for i, c in enumerate(('#b07a48', '#8a5a34', '#a8784a', '#7a5030')):
        cv.over(c, cutface * band(0.28 + i * 0.1, 0.33 + i * 0.1) * 0.8)
    cv.over('#3a2a1a', line([(0.30, 0.21), (0.30, 0.66)], mw(0.008, 0.003)) * 0.7)
    # the level terrace (brown) at the foot of the cut, rails on it
    terr = poly([(0.30, 0.66), (1.3, 0.66), (1.3, 0.80), (0.20, 0.80)])
    cv.over(vgrad('#b08a5a', '#8a6a40', 0.66, 0.8), terr)
    cv.over('#4a3a2a', lines([((0.22, 0.765), (1.3, 0.765)), ((0.22, 0.785), (1.3, 0.785))], mw(0.006, 0.0025)))
    # the flat embankment of spoil at the right
    emb = poly([(0.70, 0.52), (1.3, 0.52), (1.3, 0.66), (0.62, 0.66)])
    S(cv, emb, vgrad('#c89a64', '#8a6038', 0.52, 0.66), bv=0.01, gl=0.15, sh=0.2, ol=0.45)
    D(cv, rect(0.70, 0.515, 1.3, 0.53), '#d8b07a')
    # the tipping wagon on the rails and the shovel loading it
    S(cv, poly([(0.62, 0.62), (0.90, 0.62), (0.87, 0.73), (0.65, 0.73)]), '#8a8e96', bv=0.008, gl=0.4, sh=0.3, ol=0.55)
    S(cv, ell(0.76, 0.62, 0.13, 0.04) * band(-9, 0.625), '#8a5a34', bv=0.01, sh=0.1, ol=0.4)
    for x in (0.68, 0.84):
        wheel(cv, x, 0.755, 0.025, col='#2a2a2e', spokes=4)
    steam_shovel(cv, 0.36, 0.80, 0.46, d=1)
    # foreground grass edge
    tufts(cv, cv.rng, 0.0, 1.0, 0.84, 1.0, 50, 0.03, '#4a8a2a', w=mw(0.006, 0.003))


@work()
def hz_build_green_the_desert(cv):
    """Yellow dunes on the left, a straight blue irrigation channel down the middle, green fields and rows of young
    trees on the right, a clear sky."""
    hz = 0.30
    sky(cv, '#3a8ae0', '#cfe6f6', hz, 0.0)
    vx = 0.50
    # left: the desert
    left = poly([(XL, hz), (vx, hz), (0.44, 1.05), (XL, 1.05)])
    land(cv, hz, '#f0d088', '#d8a850', 0.15, 10, left)
    for (x, y, w) in ((0.10, 0.45, 0.30), (0.18, 0.66, 0.36), (0.05, 0.88, 0.40)):
        dm = ell(x, y, w * 0.5, w * 0.16) * band(-9, y)
        cv.over('#f8e0a0', dm)
        cv.over('#c08a40', ell(x + w * 0.12, y + 0.002, w * 0.38, w * 0.06) * band(y - w * 0.04, y) * 0.5)
    # right: the green fields with crop rows and rows of young trees
    right = poly([(vx, hz), (XR, hz), (XR, 1.05), (0.56, 1.05)])
    land(cv, hz, '#8ac850', '#3a8a2a', 0.15, 10, right)
    for i in range(8):
        t = (i + 1) / 9.0
        y = hz + (1.0 - hz) * t * t
        cv.over('#2a6a20', line([(vx + 0.02 + 0.06 * t, y), (XR, y - 0.03 * t)], mw(0.006 + 0.004 * t, 0.003)) * right * 0.55)
    for t in (0.18, 0.35, 0.58, 0.88):
        y = hz + (1.0 - hz) * t * 0.9
        for k in range(3):
            x = vx + 0.08 + (0.10 + 0.12 * k) * (0.4 + t)
            if x < 0.95:
                K.tree(cv, x, y, 0.05 + 0.12 * t, kind='round', leaf='#3a8a34')
    # the channel: a straight concrete-lined cut from the horizon to the viewer, bright water
    cm = poly([(vx - 0.012, hz), (vx + 0.012, hz), (0.60, 1.05), (0.40, 1.05)])
    S(cv, cm, '#d8d4c8', bv=0.004, gl=0.1, sh=0.15, ol=0.4)
    water(cv, poly([(vx - 0.006, hz), (vx + 0.006, hz), (0.575, 1.05), (0.425, 1.05)]), '#a8e0f8', '#2a88d0', hz, 1.0, ripple=0.45)


# ===================================================================================== the two canal improvements
@work()
def hz_impr_barge_canal(cv):
    """The canal tile from above at a slant: a straight band of blue water between grey stone banks and a sandy
    towpath, one small barge, green land either side."""
    sky(cv, '#5a98d8', '#d8ecf6', 0.14, 0.2)
    land(cv, 0.14, '#9acc5a', '#4a8a2c', 0.3, 12)
    tufts(cv, cv.rng, XL, XR, 0.2, 1.0, 80, 0.03, '#5a9a2a', w=mw(0.006, 0.003))
    # field hedges for scale
    cv.over('#3a6a26', lines([((XL, 0.40), (0.2, 0.30)), ((0.7, 0.95), (XR, 0.80)), ((0.1, 0.75), (0.32, 0.62))], mw(0.012, 0.005)) * 0.6)
    a = -32
    cx, cy = 0.5, 0.56
    L = 1.6
    def strip(w):
        return rot(rect(cx - L / 2, cy - w / 2, cx + L / 2, cy + w / 2), a, cx, cy)
    S(cv, strip(0.30), '#d8c89a', bv=0.006, gl=0.1, sh=0.2, ol=0.4)              # the towpath (and the far verge)
    S(cv, strip(0.21), '#a8a498', bv=0.01, gl=0.15, sh=0.15, ol=0.45)            # the stone banks
    wm = strip(0.15)
    water(cv, wm, '#8ad0f0', '#2a7ab8', 0.2, 1.0, ripple=0.35)
    cv.over('#6a665c', rot(lines([((x, cy - 0.105), (x, cy - 0.075)) for x in np.arange(cx - L / 2, cx + L / 2, 0.04)] +
                                  [((x, cy + 0.075), (x, cy + 0.105)) for x in np.arange(cx - L / 2, cx + L / 2, 0.04)], mw(0.004, 0.002)), a, cx, cy) * 0.6)
    # the barge seen from above: a long brown hull with a tarpaulined load and a cabin aft
    bm = rot(union(rrect(0.36, cy - 0.04, 0.66, cy + 0.04, 0.03), poly([(0.66, cy - 0.04), (0.72, cy), (0.66, cy + 0.04)])), a, cx, cy)
    S(cv, bm, '#7a4a28', bv=0.012, gl=0.3, sh=0.35, ol=0.55)
    D(cv, rot(rrect(0.44, cy - 0.028, 0.66, cy + 0.028, 0.015), a, cx, cy), '#c8b088')
    D(cv, rot(rect(0.375, cy - 0.025, 0.42, cy + 0.025), a, cx, cy), '#5a3a22')
    cv.add('#ffffff', rot(lines([((0.25, cy - 0.03), (0.35, cy - 0.01)), ((0.25, cy + 0.03), (0.35, cy + 0.01))], mw(0.006, 0.003)), a, cx, cy) * 0.5)
    poplar(cv, 0.20, 0.40, 0.22)
    poplar(cv, 0.86, 0.82, 0.26)


@work()
def hz_impr_ship_canal(cv):
    """A wide straight ship canal from above at a slant: sloped stone banks with navigation lights, a long grey
    freighter in the channel, green banks."""
    hz = 0.16
    sky(cv, '#4a8ad0', '#dcecf6', hz, 0.2)
    land(cv, hz, '#8ac058', '#4a8030', 0.25, 12)
    # the canal runs left-right, slightly receding to the right; sloped banks are bands above and below the water
    top0, top1, bot0, bot1 = 0.46, 0.38, 0.80, 0.62           # water edges at x = XL / XR
    def bandp(y0a, y0b, y1a, y1b):
        return poly([(XL, y0a), (XR, y0b), (XR, y1b), (XL, y1a)])
    S(cv, bandp(top0 - 0.08, top1 - 0.06, top0, top1), vgrad('#c8c2b4', '#8a8478', 0.3, 0.46), bv=0.004, gl=0.1, sh=0.05, ol=0.4)   # far slope
    S(cv, bandp(bot0, bot1, bot0 + 0.10, bot1 + 0.07), vgrad('#b8b2a4', '#d0cabc', 0.62, 0.9), bv=0.004, gl=0.1, sh=0.05, ol=0.4)   # near slope
    stones(cv, union(bandp(top0 - 0.08, top1 - 0.06, top0, top1), bandp(bot0, bot1, bot0 + 0.10, bot1 + 0.07)), '#a8a294', rows=2, y0=0.3, y1=0.9, a=0.25)
    wm = bandp(top0, top1, bot0, bot1)
    water(cv, wm, '#6ab4e0', '#1a5a96', 0.38, 0.80, ripple=0.3)
    # the freighter along the channel (side view, slightly smaller towards the right)
    freighter(cv, 0.50, 0.63, 0.86, d=1)
    # navigation lights on the banks: red on the far side, green on the near side, on short white posts
    for i, x in enumerate((0.10, 0.50, 0.90)):
        yf = top0 + (top1 - top0) * (x - XL) / (XR - XL) - 0.085
        yn = bot0 + (bot1 - bot0) * (x - XL) / (XR - XL) + 0.11
        for (yy, c) in ((yf, '#ff4a3a'), (yn, '#3aff6a')):
            S(cv, rect(x - 0.008, yy - 0.05, x + 0.008, yy), '#f0f0ec', bv=0.003, sh=0.2, ol=0.5)
            glowdot(cv, x, yy - 0.055, 0.012, c)
    tufts(cv, cv.rng, XL, XR, 0.86, 1.0, 40, 0.03, '#3a7a24', w=mw(0.006, 0.003))


# ===================================================================================== the two units
def bucket_chain(cv, p0, p1, w, n=9, col='#7a5030', bucket='#4a4e56'):
    """An inclined ladder (two rails) carrying an endless chain of buckets from p0 (top) to p1 (in the water)."""
    (x0, y0), (x1, y1) = p0, p1
    Lx, Ly = x1 - x0, y1 - y0
    L = math.hypot(Lx, Ly)
    nx, ny = -Ly / L * w / 2, Lx / L * w / 2
    S(cv, union(line([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny)], mw(0.016, 0.006)), line([(x0 - nx, y0 - ny), (x1 - nx, y1 - ny)], mw(0.016, 0.006))),
      col, bv=0.004, gl=0.3, sh=0.25, ol=0.55)
    for i in range(n):
        t = (i + 0.5) / n
        bx, by = x0 + Lx * t - nx * 1.1, y0 + Ly * t - ny * 1.1
        S(cv, rot(poly([(bx - 0.025, by - 0.018), (bx + 0.025, by - 0.018), (bx + 0.018, by + 0.02), (bx - 0.018, by + 0.02)]), -math.degrees(math.atan2(Ly, Lx)) + 90, bx, by),
          bucket, bv=0.005, gl=0.5, sh=0.2, ol=0.55)


@unit('harbour', 'renaissance', water='#6a5a3a', clouds=0.2)
def hz_mud_mill(cv):
    """The mud mill: a flat barge in brown harbour water, a tall timber frame and an inclined ladder of buckets dipping
    into the water, two men turning the big wheel."""
    cv.over(vgrad('#8a7448', '#4a3a22', 0.62, 1.0), band(0.62, 1.05) * 0.75)       # silted brown water
    wl = 0.80
    hull = poly([(0.06, wl - 0.06), (0.94, wl - 0.06), (0.90, wl + 0.04), (0.10, wl + 0.04)])
    S(cv, hull, vgrad('#7a5a38', '#3a2a1a', wl - 0.06, wl + 0.04), bv=0.012, gl=0.25, sh=0.3, ol=0.6)
    D(cv, rect(0.07, wl - 0.045, 0.93, wl - 0.03), '#4a3420')
    # the frame: an A-frame of timber with a head shaft
    top = (0.46, 0.18)
    S(cv, union(line([(0.30, wl - 0.06), top], mw(0.026, 0.01)), line([(0.62, wl - 0.06), top], mw(0.026, 0.01)),
                line([(0.36, 0.50), (0.56, 0.50)], mw(0.018, 0.008))), '#8a6238', bv=0.006, gl=0.3, sh=0.3, ol=0.6)
    # the bucket ladder from the head down over the side into the water
    bucket_chain(cv, (0.44, 0.20), (0.06, 0.92), 0.06, n=8)
    S(cv, ell(0.45, 0.19, 0.04), '#5a5e66', bv=0.008, gl=0.5, sh=0.2, ol=0.6)
    cv.over('#5a4a2a', blur(ell(0.07, 0.90, 0.07, 0.025), 0.01) * 0.8)
    # the treadwheel / capstan wheel and the two men at it
    wheel(cv, 0.72, 0.52, 0.17, col='#7a5030', spokes=8, sh=0.3)
    person(cv, 0.58, wl - 0.06, 0.26, d=1, pose='carry', coat='#6a2a22', legs='#3a2a1e', head='cap', headc='#3a3a40')
    person(cv, 0.88, wl - 0.06, 0.26, d=-1, pose='carry', coat='#2a4a6a', legs='#3a2a1e', head='hair')


@unit('sea', 'atomic', clouds=0.25)
def hz_suction_dredger(cv):
    """A modern red-hulled trailing suction hopper dredger under way: a long suction pipe trailing down its side into
    the sea, a large open hopper amidships, a white bridge aft."""
    wl = 0.70
    x0, x1 = 0.06, 0.95
    hull = poly([(x0, wl - 0.10), (x1 + 0.02, wl - 0.13), (x1 - 0.04, wl + 0.06), (x0 + 0.03, wl + 0.06)])
    S(cv, hull, vgrad('#e04a2a', '#8a1e12', wl - 0.12, wl + 0.06), bv=0.014, gl=0.45, sh=0.3, ol=0.6)
    D(cv, rect(x0, wl + 0.02, x1, wl + 0.06) * hull, '#2a2a2e')
    # the open hopper amidships, full of brown slurry
    S(cv, rect(0.36, wl - 0.16, 0.74, wl - 0.10), '#c8ccd2', bv=0.006, gl=0.3, sh=0.25, ol=0.55)
    D(cv, rect(0.38, wl - 0.15, 0.72, wl - 0.115), '#8a6a3a')
    # the white bridge aft (left), a mast and a short funnel
    S(cv, rect(0.10, wl - 0.36, 0.30, wl - 0.10), '#f4f2ec', bv=0.008, gl=0.35, sh=0.25, ol=0.55)
    D(cv, rect(0.11, wl - 0.33, 0.29, wl - 0.28), '#2a3a4a')
    S(cv, rect(0.07, wl - 0.40, 0.33, wl - 0.36), '#f4f2ec', bv=0.004, gl=0.3, sh=0.2, ol=0.5)
    thin(cv, line([(0.20, wl - 0.40), (0.20, wl - 0.52)], mw(0.01, 0.004)), '#d8dce2')
    S(cv, rect(0.31, wl - 0.24, 0.35, wl - 0.10), '#e8e6e0', bv=0.004, gl=0.3, sh=0.2, ol=0.5)
    D(cv, rect(0.31, wl - 0.24, 0.35, wl - 0.21), '#2a2a2e')
    # the gantry and the suction pipe trailing from the side down into the sea (drawn over the hull)
    S(cv, union(rect(0.78, wl - 0.24, 0.80, wl - 0.10), rect(0.86, wl - 0.24, 0.88, wl - 0.10), rect(0.77, wl - 0.25, 0.89, wl - 0.22)), '#e8b030', bv=0.004, gl=0.3, sh=0.2, ol=0.5)
    pipe = [(0.83, wl - 0.21), (0.64, wl + 0.06)]
    S(cv, line(pipe, mw(0.045, 0.016)), '#3a3e46', bv=0.01, gl=0.5, sh=0.25, ol=0.6)
    for t in (0.3, 0.65):
        D(cv, ell(0.83 + (0.64 - 0.83) * t, wl - 0.21 + 0.27 * t, 0.03, 0.03), '#e8b030')
    under = line([(0.64, wl + 0.06), (0.46, wl + 0.18), (0.28, wl + 0.24)], mw(0.045, 0.016))
    cv.over('#23405a', under * 0.8)                                                  # under water: seen through the sea
    cv.over('#1a2a3a', ell(0.27, wl + 0.245, 0.06, 0.035) * 0.85)                      # the drag head
    cv.add('#ffffff', blur(union(rect(x0, wl + 0.05, x1, wl + 0.07), poly([(x1, wl + 0.0), (x1 + 0.06, wl + 0.07), (x1, wl + 0.07)])), 0.008) * 0.5)


if __name__ == '__main__':
    run('icons_r12_ka', ICONS, 'r12_ka', procs=4)
