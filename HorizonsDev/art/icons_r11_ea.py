"""Round 11 "Grandeur" - painter r11-art-e2: story batch EA (20 story pictures, staging/EA/art_EA.tsv).

Each picture is the one telling moment of its episode, in its real setting and period; figures are the kit's simple
silhouettes (no faces), no text, no flags; the future scenes (Nanotech on) are sober and physically honest.
The first section holds the story helpers that icons_r11_eb.py and icons_r11_ec.py import as well.

    $env:PAINT_MODE='event'; python icons_r11_ea.py [ids] --procs 4; Remove-Item Env:PAINT_MODE
        -> art/out/r11_ea/event/<id>.png and the sheets art/out/r11_ea/r11_ea_event_N.png
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_world_b import cow, tufts, blob, blade, curve, vmask, GP, ridge, haze
from icons_r8_units_a import lightpool
from icons_r11_wm import (figure, crowd, table, smoke, cauldron, basket, sack, thatch_roof, palm_tree, spread_tree,
                          blobm, tex, specks, lens, glint, clipped)

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05


# ===================================================================================== story helpers (shared)
def hall(cv, wall, floor, back=(0.18, 0.12, 0.82, 0.66), vp=(0.5, 0.42), ceil=None, boards=None):
    """A one-point room filling the picture; returns the back-wall rectangle."""
    room(cv, back, vp, wall, floor, ceil=ceil)
    if boards:
        planks(cv, band(back[3], 1.1), vp, back[3], n=12, col=boards, a=0.3)
    return back


def column(cv, x, top, base, w, col, cap=None):
    S(cv, rect(x - w / 2, top, x + w / 2, base), vgrad(lighten(col, 0.1), darken(col, 0.2), top, base), bv=w * 0.35, gl=0.25, sh=0.3)
    S(cv, rect(x - w * 0.75, top - w * 0.4, x + w * 0.75, top), cap or lighten(col, 0.1), bv=0.006, sh=0.2)
    S(cv, rect(x - w * 0.7, base - w * 0.3, x + w * 0.7, base), darken(col, 0.05), bv=0.006, sh=0.2)


def screen(cv, x0, y0, x1, y1, fn, frame='#2a2e36', glow_='#7ac8ff'):
    """A wall screen / monitor: frame, then fn(cv) painted inside, then a faint glass sheen."""
    S(cv, rrect(x0 - 0.012, y0 - 0.012, x1 + 0.012, y1 + 0.012, 0.01), frame, bv=0.006, gl=0.4, sh=0.35)
    m = rect(x0, y0, x1, y1)
    inside(cv, m, fn)
    cv.add('#ffffff', m * blur(poly([(x0, y0), (x0 + (x1 - x0) * 0.5, y0), (x0, y1)]), 0.01) * 0.08)
    cv.glow(m, glow_, 0.03, 0.15)
    return m


def clock(cv, x, y, r, face='#f4f0e4', rim='#3a3a40', h1=-60, h2=30):
    S(cv, ell(x, y, r), face, bv=r * 0.2, gl=0.4, sh=0.3)
    S(cv, ring(x, y, r, r, r * 0.16), rim, bv=0.004, gl=0.5, sh=0)
    cv.over('#2a2a2a', ells([(x + r * 0.78 * math.cos(a), y + r * 0.78 * math.sin(a), r * 0.05, r * 0.05) for a in np.linspace(0, 2 * math.pi, 13)[:-1]]))
    cv.over('#1a1a1a', union(line([(x, y), (x + r * 0.5 * math.cos(math.radians(h1)), y + r * 0.5 * math.sin(math.radians(h1)))], r * 0.12),
                             line([(x, y), (x + r * 0.75 * math.cos(math.radians(h2)), y + r * 0.75 * math.sin(math.radians(h2)))], r * 0.08)))


def starsky(cv, m, n=80, seed_shift=0, big=0.004):
    rng = cv.rng
    for _ in range(n):
        x, y = XMIN + (XMAX - XMIN) * rng.random(), rng.random()
        r = big * (0.3 + rng.random() ** 3)
        cv.add('#ffffff', ell(x, y, r, soft=0.8) * m * (0.5 + 0.5 * rng.random()))


def window_lit(cv, x0, y0, x1, y1, col='#ffd88a', frame='#3a2a1c', bars=True):
    m = rect(x0, y0, x1, y1)
    cv.over(vgrad(lighten(col, 0.2), col, y0, y1), m)
    cv.glow(m, col, 0.03, 0.4)
    if bars:
        D(cv, lines([(((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)), ((x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2))], mw(0.01, 0.006)), frame)
    D(cv, sub(rect(x0 - 0.01, y0 - 0.01, x1 + 0.01, y1 + 0.01), m), frame)


def galley_ship(cv, cx, wl, L, d=1, hull='#2a2420', sail='#e8dcc0', oars=True, mast=True):
    """A Greek oared galley (penteconter): long low dark hull, ram, upswept stern, one square sail."""
    Q = lambda a, b: (cx + d * a * L, wl + b * L)
    S(cv, poly([Q(0.52, 0.02), Q(0.40, -0.03), Q(-0.40, -0.04), Q(-0.50, -0.16), Q(-0.46, -0.03), Q(-0.40, 0.03), Q(0.42, 0.03)]), hull, bv=0.008, gl=0.3, sh=0.2)
    D(cv, poly([Q(0.36, -0.025), Q(0.44, -0.01), Q(0.36, 0.0)]), '#f0ece0')            # painted eye
    if oars:
        thin(cv, lines([(Q(-0.34 + 0.06 * k, 0.0), Q(-0.37 + 0.06 * k, 0.08)) for k in range(12)], mw(0.006, 0.003)), '#5a4228')
    if mast:
        thin(cv, line([Q(0.0, -0.03), Q(0.0, -0.46)], mw(0.008, 0.004)), '#4a3420')
        S(cv, poly([Q(-0.14, -0.42), Q(0.14, -0.42), Q(0.15, -0.16), Q(-0.15, -0.16)]), sail, bv=0.008, gl=0.2, sh=0.2)
        thin(cv, line([Q(-0.17, -0.43), Q(0.17, -0.43)], mw(0.008, 0.004)), '#4a3420')


def statue_fig(cv, cx, base, s, col, d=1):
    """A standing statue on a plinth (the kit figure in one material)."""
    S(cv, rect(cx - s * 0.16, base - s * 0.08, cx + s * 0.16, base), darken(col, 0.25), bv=0.006, sh=0.3)
    figure(cv, cx, base - s * 0.08, s * 0.92, d=d, pose='stand', coat=col, legs=col, skin=col, robe=col, hat='skull', hatc=darken(col, 0.1))


def lantern(cv, x, y, s, lit=True, col='#3a3028'):
    S(cv, rect(x - s * 0.3, y - s * 0.5, x + s * 0.3, y + s * 0.5), '#fff0b0' if lit else '#6a6a6a', bv=0.008, gl=0.6, sh=0.3)
    S(cv, union(poly([(x - s * 0.4, y - s * 0.5), (x, y - s * 0.85), (x + s * 0.4, y - s * 0.5)]), rect(x - s * 0.38, y + s * 0.45, x + s * 0.38, y + s * 0.58)), col, bv=0.006, sh=0.2)
    if lit:
        cv.glow(ell(x, y, s * 0.3), '#ffcc66', s * 1.5, 0.9)


def spacesuit(cv, cx, base, s, d=1, pose='stand', col='#eef0f2'):
    return figure(cv, cx, base, s, d=d, pose=pose, coat=col, legs=darken(col, 0.05), skin=col, hat='spacehelm')


def station_window(cv, x0, y0, x1, y1, people=2, col='#ffe0a0'):
    window_lit(cv, x0, y0, x1, y1, col, frame='#5a6068', bars=False)
    for k in range(people):
        x = x0 + (x1 - x0) * (k + 0.5) / people
        cv.over('#2a2a30', union(ell(x, y1 - (y1 - y0) * 0.55, (x1 - x0) * 0.07, (y1 - y0) * 0.16),
                                 ell(x, y1, (x1 - x0) * 0.14, (y1 - y0) * 0.35)) * rect(x0, y0, x1, y1))


# ===================================================================================== the 20 stories
@event('harbour', 'ancient', tod='noon', horizon=0.42, water='#1e74b0')
def hz_ea_chosen_by_lot(cv):
    ridge(cv, [(XL, 0.40), (0.1, 0.30), (0.3, 0.34), (0.5, 0.26), (0.7, 0.33), (XR, 0.36)], '#d8c070', '#b89a50')   # dry yellow island
    for (x, y, w) in ((0.36, 0.37, 0.05), (0.42, 0.36, 0.04), (0.47, 0.375, 0.05), (0.58, 0.38, 0.04)):
        S(cv, rect(x - w / 2, y - 0.03, x + w / 2, y + 0.02), '#f6f2ea', bv=0.004, sh=0.2)
    cv.over(vgrad('#3a8cc8', '#14507a', 0.40, 0.7), band(0.40, 0.70))
    galley_ship(cv, 0.30, 0.56, 0.46, d=1, sail='#e8dcc0')
    galley_ship(cv, 0.72, 0.50, 0.38, d=-1, sail='#c03024')
    S(cv, poly([(XL, 0.70), (XR, 0.66), (XR, 1.05), (XL, 1.05)]), vgrad('#f2ece0', '#c8c0b0', 0.66, 1.0), bv=0.01, sh=0.3)   # white rock quay
    cv.over('#a8a090', lines([((x, 0.68), (x - 0.02, 1.0)) for x in np.arange(0.0, 1.0, 0.12)], mw(0.004, 0.002)) * 0.4)
    crowd(cv, 0.68, 0.98, 0.84, 0.09, ['#8a3a2a', '#e8dcc0', '#3a5a7a', '#7a6a3a'], hats=('hair', 'veil', 'long'))
    figure(cv, 0.16, 0.92, 0.28, d=-1, pose='walk', coat='#e8dcc0', legs='#a87454', skin=SKINS[2])      # young men going aboard
    figure(cv, 0.06, 0.90, 0.27, d=-1, pose='walk', coat='#d8c8a0', legs='#a87454', skin=SKINS[3])
    P = figure(cv, 0.48, 0.96, 0.36, d=1, pose='offer', coat='#f0ece0', robe='#e8e0d0', skin=SKINS[2], hat='hair', hatc='#e8e8e4')   # the old man with the jar
    hx, hy = P['a1'][1]
    S(cv, union(ell(hx + 0.03, hy + 0.01, 0.05, 0.06), rect(hx + 0.005, hy - 0.06, hx + 0.055, hy - 0.04)), '#b8603a', bv=0.02, gl=0.3, sh=0.3)
    figure(cv, 0.62, 0.95, 0.32, d=-1, pose='offer', coat='#e8dcc0', legs='#a87454', skin=SKINS[3])          # the hand drawing a pebble
    S(cv, ell(0.555, 0.735, 0.012), '#f8f8f4', bv=0.004, gl=0.6, sh=0.1)


@event('hall', 'ancient')
def hz_ea_gold_like_dust(cv):
    hall(cv, '#d8c08a', vgrad('#c8a870', '#8a6a40', 0.66, 1.0), back=(0.14, 0.10, 0.86, 0.66), ceil='#2a3a7a')
    for x in (0.20, 0.80):
        column(cv, x, 0.12, 0.66, 0.08, '#2a4a9a', cap=GOLD)
    cv.over('#2a4a9a', band(0.10, 0.14))
    cv.over(GOLD, lines([((x, 0.12), (x + 0.03, 0.12)) for x in np.arange(0.14, 0.86, 0.06)], mw(0.01, 0.006)) * 0.8)
    statue_fig(cv, 0.40, 0.70, 0.50, '#e8b83a', d=1)                                    # two life-size gilded statues
    statue_fig(cv, 0.60, 0.70, 0.50, '#e8b83a', d=-1)
    D(cv, poly([(0.55, 0.62), (0.58, 0.58), (0.60, 0.63), (0.63, 0.59), (0.65, 0.62), (0.64, 0.66), (0.56, 0.66)]), '#e8d8b0', depth=-1)  # the crack: pale wood
    cv.over('#7a5a3a', lines([((0.58, 0.60), (0.58, 0.66)), ((0.61, 0.61), (0.61, 0.66))], mw(0.004, 0.002)) * 0.6)
    figure(cv, 0.86, 0.96, 0.40, d=-1, pose='point', coat='#7a2a3a', robe='#4a5a7a', skin=SKINS[1], hat='hair', hatc='#1a1410')   # the envoy
    P = figure(cv, 0.22, 0.96, 0.36, d=1, pose='kneel', coat='#f0ece0', robe='#f0ece0', skin=SKINS[3], hat='skull')   # the scribe
    hx, hy = P['a1'][1]
    S(cv, rrect(hx - 0.02, hy - 0.05, hx + 0.05, hy + 0.01, 0.01), '#b88a5a', bv=0.006, gl=0.2, sh=0.25)
    cv.over('#6a4a2a', lines([((hx - 0.01, hy - 0.035 + 0.012 * k), (hx + 0.04, hy - 0.035 + 0.012 * k)) for k in range(3)], mw(0.004, 0.002)) * 0.7)


@event('hall', 'classical')
def hz_ea_poorer_by_a_kiss(cv):
    hall(cv, '#7a2a20', vgrad('#5a3020', '#2a160e', 0.62, 1.0), back=(0.10, 0.08, 0.90, 0.62), ceil='#3a1a10')
    cv.mul(band(-1, 2), 0.35)
    for x in (0.16, 0.84):                                                       # bronze lamps on stands
        S(cv, rect(x - 0.008, 0.30, x + 0.008, 0.62), '#8a6a3a', bv=0.003, sh=0.2)
        S(cv, ell(x, 0.30, 0.04, 0.015), '#b8904a', bv=0.006, gl=0.6, sh=0.2)
        K.flame(cv, x, 0.26, 0.06)
        lightpool(cv, x, 0.30, 0.45, '#ffb060', 0.35)
    S(cv, rect(0.04, 0.60, 0.96, 0.70), '#5a3020', bv=0.01, sh=0.35)              # couches in a row
    S(cv, rect(0.04, 0.58, 0.96, 0.62), '#b03028', bv=0.01, gl=0.3, sh=0.2)
    figure(cv, 0.18, 0.62, 0.30, d=1, pose='sit', coat='#c8b890', legs='#c8b890', skin=SKINS[1], hat='hair')
    figure(cv, 0.50, 0.62, 0.34, d=-1, pose='sit', coat='#6a2a8a', robe='#6a2a8a', skin=SKINS[1], hat='hair', hatc='#c89a5a')   # the young king in purple
    D(cv, ell(0.43, 0.48, 0.03, 0.012), GOLD)
    figure(cv, 0.40, 0.94, 0.34, d=1, pose='bow', coat='#c8a878', legs='#8a6a4a', skin=SKINS[1])          # a guest prostrating himself
    P = figure(cv, 0.76, 0.96, 0.46, d=-1, pose='offer', coat='#8a8070', robe='#8a8070', skin=SKINS[1], hat='hair', hatc='#4a4a4a')   # the man who will not bow
    hx, hy = P['a1'][1]
    S(cv, union(ell(hx - 0.01, hy - 0.03, 0.03, 0.02) * band(-9, hy - 0.025), rect(hx - 0.004, hy - 0.025, hx + 0.004, hy)), GOLD, bv=0.008, gl=0.8, sh=0.2)
    S(cv, ell(0.80, 0.64, 0.025, 0.04), '#4a4a4a', bv=0.006, sh=0)                # his beard


@event('river', 'classical', tod='day', horizon=0.56)
def hz_ea_weavers_temple(cv):
    cv.over(vgrad('#8ac0d8', '#3a7aa0', 0.56, 0.70), band(0.56, 0.70))           # the river behind
    sand = '#d89a5a'
    S(cv, rect(0.18, 0.62, 0.82, 0.80), vgrad(lighten(sand, 0.1), darken(sand, 0.15), 0.62, 0.80), bv=0.01, sh=0.3)   # plinth
    for k in range(3):
        S(cv, rect(0.22 - 0.03 * k, 0.80 + 0.04 * k, 0.78 + 0.03 * k, 0.84 + 0.04 * k), lighten(sand, 0.05 * k), bv=0.006, sh=0.25)
    S(cv, rect(0.30, 0.26, 0.70, 0.64), vgrad(lighten(sand, 0.1), darken(sand, 0.15), 0.26, 0.64), bv=0.012, sh=0.35)    # the cella
    S(cv, rect(0.26, 0.20, 0.74, 0.27), lighten(sand, 0.08), bv=0.008, sh=0.25)            # flat roof slab
    D(cv, rect(0.42, 0.36, 0.58, 0.64), '#2a1a10', depth=-1)                                # the doorway with carved jambs
    for x in (0.38, 0.62):
        D(cv, rect(x - 0.035, 0.32, x + 0.035, 0.64), darken(sand, 0.08))
        cv.over(darken(sand, 0.4), lines([((x - 0.02, y), (x + 0.02, y + 0.02)) for y in np.arange(0.34, 0.62, 0.04)], mw(0.006, 0.003)) * 0.6)
        figure(cv, x, 0.62, 0.14, d=1 if x < 0.5 else -1, pose='stand', coat=darken(sand, 0.1), robe=darken(sand, 0.1), skin=darken(sand, 0.1), hat='bun', hatc=darken(sand, 0.2))   # river goddesses
    cv.over(darken(sand, 0.35), lines([((0.44 + 0.024 * k, 0.33), (0.45 + 0.024 * k, 0.35)) for k in range(6)], mw(0.006, 0.003)) * 0.6)   # lotus scroll lintel
    for (y, col, x0, x1) in ((0.86, '#e8a020', 0.06, 0.52), (0.92, '#c02838', 0.30, 0.80)):     # silk unrolled on the steps
        S(cv, poly([(x0, y), (x1, y - 0.02), (x1, y + 0.03), (x0, y + 0.05)]), vgrad(lighten(col, 0.2), darken(col, 0.1), y - 0.02, y + 0.05), bv=0.006, gl=0.6, sh=0.25)
    figure(cv, 0.08, 0.96, 0.30, d=1, pose='offer', coat='#f0ece0', robe='#f0ece0', skin=SKINS[3], hat='hair')
    figure(cv, 0.86, 0.98, 0.30, d=-1, pose='offer', coat='#e89a30', robe='#e89a30', skin=SKINS[3], hat='bun')
    figure(cv, 0.88, 0.80, 0.22, d=-1, pose='work', coat='#f0ece0', legs='#f0ece0', skin=SKINS[4], hat='turban')     # the mason at the inscription
    S(cv, rect(0.72, 0.68, 0.79, 0.78), '#e0b070', bv=0.006, sh=0.2)
    S(cv, union(rect(0.02, 0.62, 0.14, 0.64), rect(0.03, 0.64, 0.05, 0.78), rect(0.11, 0.64, 0.13, 0.78)), '#6a4a2a', bv=0.004, sh=0.25)  # a loom in the shade
    cv.over('#c02838', lines([((0.04 + 0.01 * k, 0.645), (0.04 + 0.01 * k, 0.72)) for k in range(8)], mw(0.004, 0.002)) * 0.9)


@event('mountain', 'medieval', tod='day', horizon=0.44, ground='#6aa040')
def hz_ea_covenant_of_sempach(cv):
    tufts(cv, cv.rng, XL, XR, 0.48, 1.0, 80, 0.04, '#4a8a2a', w=mw(0.006, 0.003))
    for x in np.arange(0.60, 0.98, 0.026):                                         # long pikes stacked upright like a forest
        S(cv, line([(x, 0.70), (x + 0.004, 0.10)], mw(0.008, 0.005)), '#8a6a44', bv=0.002, sh=0.15, ol=0.35)
        S(cv, poly([(x - 0.006, 0.11), (x + 0.002, 0.07), (x + 0.010, 0.11)]), '#c8ccd2', bv=0.002, gl=0.6, sh=0, ol=0.3)
    # the ring of pikemen and halberdiers in padded jackets, right hands raised to swear
    coats = ['#c82a2a', '#e8e4dc', '#7a7a80', '#c82a2a', '#e8e4dc', '#8a6a4a']
    for i, (x, b, s) in enumerate(((0.06, 0.66, 0.26), (0.18, 0.64, 0.24), (0.30, 0.63, 0.23), (0.44, 0.63, 0.23), (0.56, 0.64, 0.24),
                                   (0.68, 0.66, 0.26))):
        figure(cv, x, b, s, d=1 if x < 0.36 else -1, pose='raise', coat=coats[i], legs=coats[(i + 3) % 6], hat='kettle' if i % 2 else 'hair',
               hatc='#a8acb4')
    for i, (x, s) in enumerate(((0.10, 0.40), (0.88, 0.40))):
        figure(cv, x, 0.99, s, d=1 if x < 0.5 else -1, pose='raise', coat=('#c82a2a', '#e8e4dc')[i], legs=('#e8e4dc', '#c82a2a')[i],
               hat='kettle', hatc='#a8acb4', armc=None)
        spear(cv, x - 0.06 if x < 0.5 else x + 0.06, 0.62, 0.64, kind='halberd')
    P = figure(cv, 0.40, 0.97, 0.40, d=1, pose='offer', coat='#4a4a5a', robe='#4a4a5a', skin=SKINS[1], hat='cap', hatc='#2a2a34')   # the clerk reading
    hx, hy = P['a1'][1]
    S(cv, rect(hx - 0.02, hy - 0.08, hx + 0.06, hy + 0.02), '#f4ecd0', bv=0.004, sh=0.25)
    S(cv, ell(hx + 0.02, hy + 0.035, 0.018), '#b01e1e', bv=0.004, gl=0.5, sh=0.1)
    thin(cv, line([(hx + 0.02, hy + 0.02), (hx + 0.02, hy + 0.035)], mw(0.004, 0.002)), '#b01e1e')
    figure(cv, 0.62, 0.97, 0.40, d=-1, pose='stand', coat='#1e1e22', robe='#1e1e22', skin=SKINS[0], hat='tonsure', hatc='#5a4030')   # the priest


@event('tundra', 'medieval', tod='day', horizon=0.50, ground='#6a8a4a')
def hz_ea_under_the_cloak(cv):
    cv.over(vgrad('#c8d8e4', '#e8eef2', 0.0, 0.5), band(-1, 0.5))
    S(cv, poly([(XL, 0.08), (0.30, 0.14), (0.46, 0.30), (0.42, 0.66), (XL, 0.70)]), vgrad('#5a5a62', '#26282e', 0.1, 0.7), bv=0.02, gl=0.15, sh=0.35)   # basalt cliff
    cv.over('#1a1c20', lines([((0.06, 0.14), (0.10, 0.66)), ((0.18, 0.16), (0.22, 0.66)), ((0.30, 0.20), (0.32, 0.64))], mw(0.008, 0.004)) * 0.7)
    cv.over(vgrad('#9ab8c8', '#6a8aa0', 0.48, 0.56), poly([(0.5, 0.50), (XR, 0.48), (XR, 0.56), (0.6, 0.56)]))     # the lake
    for (x, col) in ((0.62, '#d8c8a0'), (0.78, '#c8b890')):                         # booths (tents)
        S(cv, poly([(x - 0.06, 0.62), (x, 0.52), (x + 0.06, 0.62)]), col, bv=0.008, sh=0.25)
    horse(cv, 0.92, 0.64, 0.10, d=-1, col='#6a4a32', legs='stand', head='low')
    crowd(cv, 0.06, 0.52, 0.70, 0.08, ['#5a4a3a', '#3a4a5a', '#6a3a2a', '#4a5a3a', '#7a6a4a'], hats=('hair', 'hood', 'long'))
    for x in np.arange(0.08, 0.52, 0.06):
        thin(cv, line([(x, 0.80), (x + 0.01, 0.56)], mw(0.006, 0.003)), '#5a4a32')
        S(cv, poly([(x + 0.004, 0.55), (x + 0.012, 0.53), (x + 0.02, 0.56)]), '#b8bcc4', bv=0.002, sh=0, ol=0.3)
    figure(cv, 0.26, 0.98, 0.36, d=1, pose='stand', coat='#4a3a2a', legs='#3a3028', hat='hood', hatc='#6a5a4a', weapon_='spear')
    # the man lying apart under his fur cloak on the grass
    S(cv, union(ell(0.70, 0.90, 0.02, 0.012), ell(0.96, 0.905, 0.02, 0.012)), '#2a2018', bv=0.004, sh=0.2)
    S(cv, blob([(0.60, 0.88), (0.66, 0.83), (0.80, 0.82), (0.95, 0.86), (0.94, 0.90), (0.64, 0.91)]), '#5a4030', bv=0.03, gl=0.2, sh=0.4)
    tex(cv, blob([(0.60, 0.88), (0.66, 0.83), (0.80, 0.82), (0.95, 0.86), (0.94, 0.90), (0.64, 0.91)]), 0.45, 90)
    S(cv, ell(0.585, 0.855, 0.024, 0.024), SKINS[1], bv=0.01, sh=0.2)
    S(cv, ell(0.575, 0.84, 0.026, 0.016), '#c8b08a', bv=0.006, sh=0)


@event('town', 'renaissance', tod='day', ground='#8a8478', horizon=0.48)
def hz_ea_sultans_gift(cv):
    cv.over(vgrad('#9aa0a8', '#c8ccd0', 0.0, 0.48), band(-1, 0.48))                  # grey sky
    for (x0, x1) in ((XL, 0.40), (0.56, XR)):                                        # brick sheds of the arsenal
        house(cv, (x0 + x1) / 2, 0.52, x1 - x0, 0.20, wall=BRICK, roof='gable', roofc='#4a4a52', rh=0.08, windows='arched', courses='brick', door=False)
    for (x, y) in ((0.28, 0.70), (0.64, 0.70)):                                      # timber cradles
        S(cv, rect(x - 0.05, y, x + 0.05, y + 0.08), '#7a5a3a', bv=0.006, sh=0.35)
    bronze = '#5a7a5a'
    breech = union(rect(0.10, 0.56, 0.42, 0.72), ell(0.10, 0.64, 0.03, 0.08))       # the bombard in two sections
    chase = union(rect(0.46, 0.54, 0.86, 0.74), ell(0.86, 0.64, 0.035, 0.10))
    for m in (breech, chase):
        S(cv, m, vgrad('#8aa882', '#2a4a34', 0.54, 0.74), bv=0.04, gl=0.5, sh=0.4)
    cv.over('#c8b070', union(*[arc(0.66 + 0.06 * k, 0.64, 0.025, 0.06, 0, 360, mw(0.006, 0.003)) for k in range(3)]) * chase * 0.6)   # scrollwork
    S(cv, ell(0.86, 0.64, 0.025, 0.075), '#1a1a1a', bv=0.006, sh=0, depth=-1)
    S(cv, ell(0.93, 0.84, 0.06), rgrad(0.91, 0.82, 0.08, '#c8c4b8', '#6a665e'), bv=0.03, gl=0.3, sh=0.4)     # the stone ball
    figure(cv, 0.14, 0.96, 0.34, d=1, pose='hold', coat='#1e1e24', legs='#2a2a30', hat='top')                # men in frock coats
    figure(cv, 0.44, 0.96, 0.34, d=-1, pose='point', coat='#26262c', legs='#2a2a30', hat='bowler')
    P = figure(cv, 0.66, 0.97, 0.32, d=1, pose='work', coat='#2a3a6a', legs='#2a3040', hat='kepi', hatc='#2a3a6a')   # a gunner with the tape
    thin(cv, line([P['a1'][1], (0.84, 0.70)], mw(0.006, 0.003)), '#f0e0a0')


@event('night', 'renaissance', horizon=0.40)
def hz_ea_the_necklace(cv):
    cv.fill(vgrad('#0c1430', '#1e2a4a', 0.0, 0.5))
    starsky(cv, band(-1, 0.38), 40)
    S(cv, ell(0.80, 0.14, 0.05), '#f4f0e0', bv=0.01, gl=0.3, sh=0)
    cv.glow(ell(0.80, 0.14, 0.05), '#c8d8ff', 0.06, 0.5)
    for (x0, x1, y, h) in ((XL, 0.34, 0.40, 0.16), (0.66, XR, 0.40, 0.16), (XL, XR, 0.56, 0.06)):     # clipped hedges
        S(cv, rrect(x0, y - h, x1, y + 0.02, 0.02), vgrad('#2a4a34', '#102018', y - h, y), bv=0.02, gl=0.1, sh=0.3)
    cv.over(vgrad('#3a4a3a', '#141c14', 0.58, 1.0), band(0.58, 1.02))
    S(cv, union(rect(0.46, 0.16, 0.54, 0.40), ell(0.5, 0.16, 0.04, 0.02)), '#3a4a40', bv=0.01, sh=0.2)    # a dark topiary
    figure(cv, 0.62, 0.74, 0.34, d=-1, pose='offer', coat='#f4f2ec', robe='#f4f2ec', skin=SKINS[0], hat='veil', hatc='#f8f6f0')   # the veiled woman, a rose
    S(cv, ell(0.52, 0.56, 0.012), '#d02840', bv=0.004, gl=0.4, sh=0.1)
    figure(cv, 0.40, 0.76, 0.32, d=1, pose='kneel', coat='#b01e24', robe='#b01e24', skin=SKINS[0], hat='skull', hatc='#b01e24')   # the cardinal
    lantern(cv, 0.20, 0.60, 0.06)
    D(cv, rect(0.18, 0.56, 0.205, 0.64), '#1a1a1a')                                  # half shaded
    lightpool(cv, 0.22, 0.62, 0.3, '#ffcc66', 0.3)
    table(cv, 0.06, 0.94, 0.86, 0.12, top='#3a2a1e')                                 # the open case with the necklace
    S(cv, rect(0.30, 0.80, 0.70, 0.86), '#2a1a2a', bv=0.008, sh=0.35)
    S(cv, poly([(0.30, 0.80), (0.70, 0.80), (0.68, 0.70), (0.32, 0.70)]), '#4a1a3a', bv=0.008, sh=0.2)
    D(cv, rect(0.32, 0.81, 0.68, 0.855), '#5a2a50')
    for k, (ry, n) in enumerate(((0.020, 13), (0.030, 15), (0.040, 17))):
        for t in np.linspace(0.05, 0.95, n):
            x, y = 0.50 + 0.15 * math.cos(math.pi * t), 0.815 + ry * math.sin(math.pi * t) * 0.9
            S(cv, ell(x, y, 0.007), '#ffffff', bv=0.003, gl=1.0, sh=0, ol=0.2)
    for (x, y) in ((0.42, 0.84), (0.50, 0.86), (0.58, 0.84)):
        glint(cv, x, y, 0.02)


@event('steppe', 'industrial', tod='dusk', ground='#c89a4a', horizon=0.62)
def hz_ea_kitchen_on_wheels(cv):
    for x in np.arange(XL, XR, 0.035):                                           # longhorns on the horizon
        if (x * 37) % 1 < 0.6:
            cv.over('#3a2418', ell(x, 0.615, 0.012, 0.006))
    tufts(cv, cv.rng, XL, XR, 0.66, 1.0, 60, 0.05, '#8a6a2a', w=mw(0.006, 0.003))
    S(cv, union(ell(0.30, 0.46, 0.22, 0.12) * band(-9, 0.50), rect(0.08, 0.46, 0.52, 0.62)), vgrad('#f8f2e4', '#c8bca4', 0.34, 0.62), bv=0.03, gl=0.2, sh=0.35)   # canvas
    cv.over('#b8ac94', lines([((0.12 + 0.08 * k, 0.40), (0.12 + 0.08 * k, 0.62)) for k in range(6)], mw(0.006, 0.003)) * 0.5)
    S(cv, rect(0.06, 0.62, 0.56, 0.68), '#7a5030', bv=0.006, sh=0.3)
    S(cv, rect(0.52, 0.48, 0.66, 0.70), '#8a6038', bv=0.008, sh=0.35)              # the chuck box, lid let down as a table
    S(cv, poly([(0.66, 0.60), (0.80, 0.62), (0.80, 0.64), (0.66, 0.62)]), '#9a7044', bv=0.004, sh=0.3)
    for (x, col) in ((0.69, '#a8acb2'), (0.73, '#c83a2a'), (0.77, '#a8acb2')):
        S(cv, rect(x - 0.012, 0.58, x + 0.012, 0.615), col, bv=0.004, gl=0.5, sh=0.2)
    for x in (0.14, 0.46):
        wheel(cv, x, 0.70, 0.07, col='#5a3a20', spokes=10)
    K.flame(cv, 0.50, 0.86, 0.12)                                                 # campfire, coffee pot
    cv.glow(ell(0.5, 0.88, 0.1, 0.03), '#ff9a3a', 0.06, 0.8)
    S(cv, union(rect(0.53, 0.78, 0.58, 0.84), poly([(0.58, 0.80), (0.61, 0.79), (0.58, 0.81)])), '#3a3a40', bv=0.006, gl=0.5, sh=0.3)
    figure(cv, 0.34, 0.96, 0.34, d=1, pose='work', coat='#f0ece0', legs='#3a3a48', hat='hair')         # the cook
    for (x, d_) in ((0.70, -1), (0.86, -1)):
        P = figure(cv, x, 0.98, 0.36, d=d_, pose='stand', coat='#7a4a2a' if x < 0.8 else '#4a5a6a', legs='#3a4a6a', hat='hair')
        hx, hy = P['h']
        S(cv, union(ell(hx, hy - 0.03, 0.06, 0.012), ell(hx, hy - 0.04, 0.03, 0.025) * band(-9, hy - 0.03)), '#c8a870', bv=0.006, sh=0.1)   # wide hats


@event('interior', 'industrial')
def hz_ea_diamond_by_post(cv):
    hall(cv, '#c8b090', vgrad('#8a6a4a', '#4a3424', 0.70, 1.0), back=(0.0, 0.0, 1.0, 0.70), vp=(0.5, 0.4))
    S(cv, rect(0.0, 0.08, 0.40, 0.56), '#6a4424', bv=0.01, sh=0.4)                # pigeonholes
    for r in range(5):
        for c in range(5):
            D(cv, rect(0.02 + c * 0.077, 0.10 + r * 0.09, 0.08 + c * 0.077, 0.18 + r * 0.09), '#2a1a0e', depth=-1)
            if (r + 2 * c) % 3:
                D(cv, rect(0.025 + c * 0.077, 0.14 + r * 0.09, 0.075 + c * 0.077, 0.18 + r * 0.09), '#f2e8d0')

    def view(c):                                                                 # through the window: the dock
        c.over(vgrad('#a8b8c8', '#d8dce0', 0.08, 0.36), rect(0.46, 0.08, 0.96, 0.36))
        c.over(vgrad('#5a6a7a', '#3a4a5a', 0.36, 0.52), rect(0.46, 0.36, 0.96, 0.52))
        ship(c, 0.80, 0.40, 0.30, kind='steamer', d=-1, hull='#2a2a30', funnel='#c87a2a')
        S(c, rect(0.60, 0.44, 0.66, 0.48), '#4a4a50', bv=0.004, sh=0.2)
        for x in (0.55, 0.70):
            figure(c, x, 0.52, 0.12, d=1, pose='walk', coat='#1a2440', legs='#1a2440', hat='bowler', hatc='#1a2440')
    window_view(cv, rect(0.46, 0.08, 0.96, 0.52), view, frame='#5a3a22', bars=[((0.71, 0.08), (0.71, 0.52)), ((0.46, 0.30), (0.96, 0.30))])
    S(cv, rect(-0.02, 0.62, 1.02, 0.70), '#7a5030', bv=0.01, gl=0.3, sh=0.4)      # the counter
    S(cv, rect(-0.02, 0.70, 1.02, 1.02), '#6a4428', bv=0.01, sh=0.3)
    scales(cv, 0.84, 0.54, 0.16, col=BRASS)
    figure(cv, 0.24, 0.98, 0.50, d=1, pose='work', coat='#e8e4dc', legs='#2a2a30', hat='hair')       # the clerk in his waistcoat
    D(cv, rect(0.21, 0.62, 0.27, 0.70), '#3a3a42')
    S(cv, rect(0.40, 0.57, 0.58, 0.63), '#b8885a', bv=0.008, gl=0.2, sh=0.35)          # the brown-paper parcel
    cv.over('#e8dcc0', lines([((0.49, 0.57), (0.49, 0.63)), ((0.40, 0.60), (0.58, 0.60))], mw(0.006, 0.003)))
    S(cv, ell(0.49, 0.60, 0.016), '#b01e1e', bv=0.006, gl=0.5, sh=0.1)
    S(cv, union(rect(0.33, 0.50, 0.35, 0.56), rect(0.31, 0.555, 0.37, 0.575)), '#4a3a2a', bv=0.004, sh=0.2)   # the stamp


@event('snow', 'atomic', tod='day', horizon=0.44)
def hz_ea_two_votes_one_crown(cv):
    cv.over(vgrad('#a8b4c0', '#d0d8e0', 0.0, 0.44), band(-1, 0.44))
    ridge(cv, [(XL, 0.30), (0.1, 0.20), (0.3, 0.30), (0.6, 0.16), (0.9, 0.28), (XR, 0.24)], '#8a96a4', '#5a6674')
    cv.over('#eef2f6', poly([(0.55, 0.20), (0.6, 0.16), (0.66, 0.21)]))
    cv.over(vgrad('#6a7a88', '#3a4a58', 0.40, 0.62), band(0.40, 0.62))           # the grey fjord
    ship(cv, 0.66, 0.50, 0.50, kind='liner', d=-1, hull='#5a6068', trim='#3a3e44', upper='#8a9098', funnel='#4a4e56')   # the warship
    S(cv, rect(XL, 0.60, XR, 0.66), '#7a7068', bv=0.006, sh=0.3)                    # the quay edge
    crowd(cv, -0.02, 1.02, 0.66, 0.08, ['#2a2a34', '#4a3a2a', '#3a4a5a', '#5a2a2a'], hats=('bowler', 'bonnet', 'top', 'hair'))
    for x in np.arange(0.02, 1.0, 0.11):                                          # red bunting along the quay (no emblems)
        S(cv, poly([(x, 0.56), (x + 0.11, 0.56), (x + 0.055, 0.60)]), '#c8202a', bv=0.003, gl=0.3, sh=0.1, ol=0.3)
    thin(cv, line([(XL, 0.56), (XR, 0.56)], mw(0.004, 0.002)), '#3a3a3a')
    figure(cv, 0.42, 0.98, 0.48, d=1, pose='walk', coat='#1a2238', robe='#1a2238', skin=SKINS[0], hat='cap', hatc='#1a2238')   # the prince in his greatcoat
    figure(cv, 0.56, 0.99, 0.24, d=1, pose='walk', coat='#7a5a3a', legs='#2a2a30', skin=SKINS[0], hat='beret', hatc='#e8dcc0')   # the small boy in a fur cap
    figure(cv, 0.26, 0.98, 0.44, d=1, pose='walk', coat='#3a2a3a', robe='#4a3a4a', skin=SKINS[0], hat='bonnet', hatc='#e8e0d0')
    rng = cv.rng
    for _ in range(80):
        x, y = rng.random(), rng.random()
        cv.over('#ffffff', ell(x, y, 0.004 + 0.004 * rng.random()) * 0.8)


@event('interior', 'atomic')
def hz_ea_poison_squad(cv):
    hall(cv, '#b8a888', vgrad('#7a6a52', '#3a3024', 0.60, 1.0), back=(0.20, 0.10, 0.80, 0.60), vp=(0.5, 0.36))
    cv.over('#e8dcb8', band(-1, 2) * 0.12)
    S(cv, rect(0.70, 0.14, 0.78, 0.60), '#5a4030', bv=0.006, sh=0.2)              # the door, the doctor in it
    figure(cv, 0.74, 0.60, 0.40, d=-1, pose='stand', coat='#2a2a30', legs='#2a2a30', hat='hair', hatc='#4a4a4a')
    thin(cv, curve([(0.72, 0.30), (0.74, 0.36), (0.76, 0.30)], mw(0.006, 0.003)), '#1a1a1a')
    # the long table seen down its length, the young men on both sides
    tab = poly([(0.40, 0.56), (0.60, 0.56), (0.80, 0.96), (0.20, 0.96)])
    S(cv, tab, vgrad('#f8f6f0', '#d8d4c8', 0.56, 0.96), bv=0.01, gl=0.2, sh=0.35)
    for i, t in enumerate(np.linspace(0.1, 0.9, 5)):
        y = 0.56 + 0.40 * t
        w = 0.10 + 0.20 * t
        for k in (-1, 1):
            x = 0.5 + k * (w + 0.02)
            busts(cv, [x + k * 0.02], y + 0.01, 0.05 + 0.07 * t, ['#e8e4d8', '#2a2a30', '#4a3a2a'], hats=('hair',))
            S(cv, ell(0.5 + k * w * 0.7, y, 0.015 + 0.02 * t, 0.006 + 0.008 * t), '#f4f2ec', bv=0.004, gl=0.4, sh=0.2)
            D(cv, ell(0.5 + k * w * 0.7, y, 0.01 + 0.014 * t, 0.004 + 0.005 * t), '#c89a5a')
    S(cv, rect(0.04, 0.58, 0.22, 0.62), '#6a4a2a', bv=0.006, sh=0.3)              # the side table: scale, test tubes
    scales(cv, 0.10, 0.50, 0.12, col=BRASS)
    for x in (0.16, 0.18, 0.20):
        S(cv, rrect(x - 0.006, 0.50, x + 0.006, 0.58, 0.006), '#d8ecf4', bv=0.003, gl=0.8, sh=0.1)
    figure(cv, 0.08, 0.99, 0.46, d=1, pose='offer', coat='#2a2a2a', legs='#2a2a2a', hat='hair', hatc='#f0f0ec')   # the chemist, white beard
    S(cv, ell(0.10, 0.62, 0.03, 0.045), '#f4f4f0', bv=0.01, sh=0)


@event('interior', 'information')
def hz_ea_foal_like_her_mother(cv):
    hall(cv, '#e8e4dc', vgrad('#d8b860', '#a88838', 0.70, 1.0), back=(0.0, 0.0, 1.0, 0.70), vp=(0.5, 0.45))
    for x in (0.04, 0.48):                                                       # clean modern stable boarding
        S(cv, rect(x, 0.36, x + 0.42, 0.70), '#c8a878', bv=0.006, sh=0.2)
        cv.over('#9a7a52', lines([((x, y), (x + 0.42, y)) for y in np.arange(0.40, 0.70, 0.05)], mw(0.004, 0.002)) * 0.6)

    def lab(c):
        c.over(vgrad('#f4f8fc', '#c8d8e4', 0.06, 0.30), rect(0.58, 0.06, 0.96, 0.30))
        S(c, rect(0.60, 0.24, 0.94, 0.30), '#e0e4e8', bv=0.004, sh=0.2)
        S(c, union(rect(0.74, 0.12, 0.76, 0.24), rect(0.70, 0.22, 0.80, 0.24), poly([(0.75, 0.10), (0.80, 0.14), (0.78, 0.16), (0.74, 0.13)])), '#3a3e46', bv=0.004, gl=0.5, sh=0.2)
    window_view(cv, rect(0.58, 0.06, 0.96, 0.30), lab, frame='#9aa0a8')
    cv.add('#ffe0b0', blur(poly([(0.0, 0.0), (0.3, 0.0), (0.6, 0.9), (0.2, 0.9)]), 0.05) * 0.25)   # dawn light
    rng = cv.rng
    cv.over('#e8cc70', lines([((0.0 + rng.random(), 0.74 + 0.24 * rng.random()), (0.04 + rng.random(), 0.74 + 0.24 * rng.random())) for _ in range(60)], mw(0.004, 0.002)) * 0.6)
    horse(cv, 0.34, 0.86, 0.44, d=1, col='#a85a24', mane='#f0dca0', legs='stand', head='low', bridle=None)   # the chestnut mare, flaxen mane
    horse(cv, 0.62, 0.92, 0.22, d=-1, col='#b86a30', mane='#f0d8a0', legs='stand', head='high', bridle=None, legk=1.3)  # the foal
    P = figure(cv, 0.86, 0.98, 0.42, d=-1, pose='kneel', coat='#3a6a3a', legs='#2a3a4a', hat='hair', hatc='#6a4a2a')   # the vet with a clipboard
    hx, hy = P['a1'][1]
    S(cv, rect(hx - 0.04, hy - 0.06, hx + 0.01, hy + 0.01), '#f4f2ec', bv=0.004, sh=0.2)


@event('interior', 'information')
def hz_ea_first_scan(cv):
    hall(cv, '#e8dcc0', vgrad('#c8b890', '#8a7a5a', 0.56, 1.0), back=(0.20, 0.08, 0.80, 0.56), vp=(0.5, 0.32))
    for x0 in (0.22, 0.46, 0.70):                                                # aisles of shelves
        S(cv, rect(x0, 0.24, x0 + 0.08, 0.56), '#c86a2a', bv=0.006, sh=0.2)
        for y in np.arange(0.27, 0.55, 0.06):
            cv.over(['#e8a030', '#5a8a3a', '#c83a2a', '#3a6aa8'][int(y * 50) % 4], rect(x0 + 0.005, y, x0 + 0.075, y + 0.03) * 0.9)
    for (x, col) in ((0.30, '#6a4a2a'), (0.62, '#8a5a2a')):                     # shoppers queueing with trolleys
        figure(cv, x, 0.70, 0.24, d=-1, pose='hold', coat=col, legs='#4a3a2a', hat='long' if x < 0.5 else 'hair')
        S(cv, union(rect(x - 0.13, 0.58, x - 0.04, 0.64), line([(x - 0.13, 0.64), (x - 0.12, 0.70)], mw(0.006, 0.003))), '#c8ccd2', bv=0.003, gl=0.6, sh=0.2, ol=0.4)
    S(cv, poly([(-0.02, 0.70), (0.80, 0.70), (0.96, 1.02), (-0.02, 1.02)]), vgrad('#b07a3a', '#6a4422', 0.7, 1.0), bv=0.01, gl=0.3, sh=0.4)   # the check-out counter
    m = poly([(0.30, 0.74), (0.52, 0.74), (0.55, 0.80), (0.28, 0.80)])                 # the scanner window, glowing red
    S(cv, m, '#2a0806', bv=0.004, gl=0.9, sh=0, ol=0.4, depth=-1)
    cv.add('#ff3a2a', union(line([(0.30, 0.765), (0.53, 0.765)], mw(0.008, 0.003)), line([(0.36, 0.745), (0.48, 0.795)], mw(0.006, 0.003)), line([(0.48, 0.745), (0.36, 0.795)], mw(0.006, 0.003))))
    cv.glow(m, '#ff3a2a', 0.04, 0.6)
    S(cv, rect(0.40, 0.735, 0.47, 0.765), '#f0c020', bv=0.004, gl=0.5, sh=0.2)        # the pack of gum
    S(cv, rect(0.62, 0.56, 0.84, 0.72), '#d8ccb0', bv=0.012, gl=0.3, sh=0.4)          # the chunky till, green display
    D(cv, rect(0.65, 0.58, 0.81, 0.62), '#0a1a0a', depth=-1)
    cv.add('#40ff60', rects([(0.66 + 0.022 * k, 0.595, 0.68 + 0.022 * k, 0.608) for k in range(6)]) * 0.9)
    figure(cv, 0.76, 0.99, 0.44, d=-1, pose='offer', coat='#c86a2a', legs='#6a4a2a', hat='long', hatc='#4a2a14')   # the cashier in a patterned smock
    cv.over('#f0d070', ells([(0.76 + 0.02 * k, 0.78 + 0.03 * (k % 2), 0.006, 0.006) for k in range(-2, 3)]) * 0.9)


@event('interior', 'nanotech')
def hz_ea_shift_on_the_moon(cv):
    hall(cv, '#c8ccd0', vgrad('#8a8e94', '#4a4e54', 0.66, 1.0), back=(0.0, 0.0, 1.0, 0.66), vp=(0.5, 0.4))
    cv.add('#f0f4f8', band(0.0, 0.05) * 0.5)

    def lunar(c, x0, x1, robot=True):
        c.over(vgrad('#05060a', '#141824', 0.10, 0.28), rect(x0, 0.10, x1, 0.28))
        c.over(vgrad('#b8b8b4', '#6a6a68', 0.26, 0.48), rect(x0, 0.26, x1, 0.48))
        S(c, ell((x0 + x1) / 2, 0.38, (x1 - x0) * 0.32, 0.05), '#5a5a58', bv=0.01, depth=-1, sh=0, ol=0.3)
        if robot:
            S(c, rect(x0 + 0.08, 0.36, x0 + 0.16, 0.40), '#e0a030', bv=0.004, gl=0.5, sh=0.2)
            thin(c, line([(x0 + 0.16, 0.37), (x0 + 0.20, 0.33), (x0 + 0.23, 0.37)], mw(0.008, 0.004)), '#3a3a40')
            S(c, ell(x0 + 0.23, 0.38, 0.02, 0.012), '#3a3a40', bv=0.003, sh=0.1)
            for k in (0.09, 0.15):
                wheel(c, x0 + k, 0.41, 0.012, col='#2a2a2a', spokes=0)
        else:
            K.planet(c, x1 - 0.05, 0.15, 0.03, 'earth')
    screen(cv, 0.06, 0.10, 0.46, 0.48, lambda c: lunar(c, 0.06, 0.46, True))
    screen(cv, 0.54, 0.10, 0.94, 0.48, lambda c: lunar(c, 0.54, 0.94, False))
    clock(cv, 0.50, 0.56, 0.04)
    cv.over('#e0a030', arc(0.50, 0.56, 0.05, 0.05, -90, -30, mw(0.008, 0.004)))      # the delay, a small arc
    S(cv, rect(0.0, 0.74, 1.0, 0.80), '#d8dcde', bv=0.008, gl=0.3, sh=0.4)          # the desk
    S(cv, rect(0.0, 0.80, 1.0, 1.02), '#9aa0a8', bv=0.006, sh=0.2)
    figure(cv, 0.40, 1.02, 0.50, d=1, pose='sit', coat='#e8eef4', legs='#3a4a5a', hat='hair', hatc='#3a2a1a')   # a worker in shirt sleeves
    S(cv, rrect(0.58, 0.70, 0.72, 0.74, 0.01), '#2a2e36', bv=0.004, gl=0.5, sh=0.3)


@event('interior', 'transhuman')
def hz_ea_war_game_in_orbit(cv):
    cv.fill(rgrad(0.5, 0.6, 0.8, '#1a2a4a', '#04080e'))
    cv.over('#0e1a30', band(-1, 0.3))
    cx, cy = 0.5, 0.60                                                            # the round table, a globe of light
    S(cv, ell(cx, cy + 0.12, 0.42, 0.10), '#1a2030', bv=0.01, gl=0.4, sh=0.4)
    cv.glow(ell(cx, cy + 0.10, 0.36, 0.06), '#3ab0ff', 0.04, 0.5)
    S(cv, ell(cx, cy - 0.06, 0.16), rgrad(cx - 0.05, cy - 0.12, 0.22, '#7ad8ff', '#0a3a7a'), bv=0.03, gl=0.6, sh=0, ol=0.3)
    cv.glow(ell(cx, cy - 0.06, 0.16), '#4ac8ff', 0.05, 0.5)
    for (rx, ry, a) in ((0.26, 0.06, 0), (0.22, 0.10, 25), (0.30, 0.05, -15)):
        cv.add('#7ae8ff', rot(ring(cx, cy - 0.06, rx, ry, mw(0.006, 0.003)), a, cx, cy - 0.06) * 0.7)
    for (x, y) in ((0.30, 0.52), (0.70, 0.58), (0.62, 0.44), (0.36, 0.66), (0.74, 0.50)):
        glowdot(cv, x, y, 0.008, '#c8f8ff', 0.8)
    bx, by = 0.70, 0.40                                                           # one marker bursting into red debris
    rng = cv.rng
    for _ in range(26):
        a, r = rng.random() * 2 * math.pi, 0.01 + 0.07 * rng.random() ** 0.7
        cv.add('#ff3a2a', ell(bx + r * math.cos(a), by + r * math.sin(a) * 0.7, 0.004, soft=0.8))
    cv.glow(ell(bx, by, 0.015), '#ff6a4a', 0.03, 0.9)
    for (x, d_) in ((0.08, 1), (0.22, 1), (0.80, -1), (0.94, -1)):              # officers in plain uniforms
        figure(cv, x, 1.0, 0.46, d=d_, pose='stand', coat='#2a3448', legs='#1e2636', hat='hair', hatc='#1a1a1a')
    P = figure(cv, 0.50, 1.04, 0.40, d=1, pose='hold', coat='#5a6274', legs='#2a3040', hat='hair', hatc='#6a6a6a', weapon_='tablet')
    lightpool(cv, 0.5, 0.6, 0.5, '#3a8aff', 0.25)


@event('hall', 'transhuman')
def hz_ea_speakers_for_the_unborn(cv):
    cv.fill(vgrad('#f4f2ea', '#e0d8c4', 0.0, 1.0))
    S(cv, ell(0.5, 0.08, 0.7, 0.10) * band(-9, 0.10), '#fffcf0', bv=0.02, gl=0.3, sh=0.2)        # skylight ring
    cv.add('#ffffff', ell(0.5, 0.04, 0.3, 0.05) * 0.6)
    S(cv, poly([(XL, 0.26), (XR, 0.26), (XR, 0.34), (XL, 0.34)]), '#c8a878', bv=0.006, sh=0.3)  # the gallery
    crowd(cv, 0.04, 0.96, 0.30, 0.06, ['#e86a4a', '#4a8ad8', '#f0c040', '#6ac06a'], hats=('hair', 'bun'))     # children watching
    S(cv, rect(XL, 0.34, XR, 0.38), '#d8b888', bv=0.006, sh=0.3)
    def valley(c):
        c.fill(vgrad('#8ac0e8', '#e0f0f8', 0.40, 0.56))
        ridge(c, [(XL, 0.52), (0.3, 0.46), (0.5, 0.50), (0.7, 0.45), (XR, 0.50)], '#7aa86a', '#4a7a4a')
        c.over('#5a9ad8', poly([(0.40, 0.66), (0.48, 0.52), (0.52, 0.52), (0.62, 0.66)]))
        S(c, rect(0.42, 0.50, 0.58, 0.54), '#e8e8e4', bv=0.004, sh=0.2)
    window_view(cv, rect(0.22, 0.42, 0.78, 0.64), valley, frame='#c8a878', bars=[((0.41, 0.42), (0.41, 0.64)), ((0.59, 0.42), (0.59, 0.64))])
    S(cv, ell(0.5, 0.74, 0.20, 0.07), '#d8b880', bv=0.012, gl=0.3, sh=0.35)                       # the table, a model river dam
    cv.over('#5a9ad8', ell(0.44, 0.72, 0.09, 0.03))
    S(cv, poly([(0.50, 0.68), (0.54, 0.68), (0.56, 0.76), (0.48, 0.76)]), '#e8e8e4', bv=0.006, gl=0.3, sh=0.3)
    cv.over('#7a9a5a', ell(0.60, 0.75, 0.06, 0.02))
    for (x0, x1, d_, sash) in ((0.02, 0.30, 1, None), (0.70, 0.98, -1, '#f4e8c0')):               # two facing benches
        S(cv, rect(x0, 0.84, x1, 0.88), '#c8a070', bv=0.006, sh=0.3)
        for i, x in enumerate(np.linspace(x0 + 0.05, x1 - 0.05, 3)):
            coat = ['#6a8ab0', '#b0605a', '#7aa86a'][i]
            P = figure(cv, x, 0.94 + 0.02 * (i % 2), 0.32, d=d_, pose='sit', coat=coat, legs='#4a4a54', hat=['hair', 'bun', 'long'][i])
            if sash:
                n_, p_ = P['n'], P['p']
                S(cv, line([(n_[0] - 0.03, n_[1] + 0.02), (p_[0] + 0.03, p_[1] - 0.02)], mw(0.02, 0.012)), sash, bv=0.004, gl=0.4, sh=0.1)
                hx, hy = (n_[0] + p_[0]) / 2, (n_[1] + p_[1]) / 2
                hourglass(cv, hx, hy, 0.035, frame=GOLD, sand='#c8a040')


@event('lab', 'transhuman')
def hz_ea_a_hundred_for_centuries(cv):
    hall(cv, '#eef2f6', vgrad('#c8d0d8', '#8a96a4', 0.70, 1.0), back=(0.0, 0.0, 1.0, 0.70), vp=(0.5, 0.4))

    def sky_(c):
        c.fill(vgrad('#04060e', '#0e1430', 0.06, 0.40))
        starsky(c, rect(0.04, 0.06, 0.30, 0.40), 30)
        glowdot(c, 0.18, 0.18, 0.012, '#fff4d0', 1.0)
    window_view(cv, rect(0.04, 0.06, 0.30, 0.40), sky_, frame='#9aa4b0')
    S(cv, rect(0.62, 0.04, 0.96, 0.64), vgrad('#e8f4fc', '#b8d0e0', 0.04, 0.64), bv=0.01, gl=0.6, sh=0.4)   # the frosted cryogenic cabinet
    for r in range(6):
        for c in range(5):
            D(cv, rrect(0.65 + c * 0.062, 0.08 + r * 0.088, 0.70 + c * 0.062, 0.15 + r * 0.088, 0.01), '#d8ecf8', depth=-0.5)
            D(cv, rect(0.668 + c * 0.062, 0.10 + r * 0.088, 0.682 + c * 0.062, 0.14 + r * 0.088), '#7ac0e8')
    cv.add('#ffffff', noise(cv.rng, 40, 2)[...] * rect(0.62, 0.04, 0.96, 0.64) * 0.25)
    S(cv, poly([(0.02, 0.72), (0.98, 0.72), (1.02, 0.86), (-0.02, 0.86)]), '#e8e4dc', bv=0.01, gl=0.2, sh=0.35)   # the long table
    skins = list(SKINS)
    for r in range(3):                                                             # portrait cards in a grid
        for c in range(10):
            x, y = 0.08 + c * 0.085 - 0.01 * r, 0.735 + r * 0.04
            S(cv, rect(x, y, x + 0.06, y + 0.032), '#fbfaf6', bv=0.003, sh=0.15, ol=0.3)
            cv.over(skins[(r * 3 + c * 7) % 5], ell(x + 0.03, y + 0.016, 0.01, 0.012))
    for (x, d_, col, hat) in ((0.12, 1, '#7a6a8a', 'bun'), (0.36, 1, '#5a6a7a', 'hair'), (0.64, -1, '#8a5a4a', 'long'), (0.88, -1, '#4a5a4a', 'hair')):
        figure(cv, x, 1.04, 0.40, d=d_, pose='sit', coat=col, legs='#3a3a44', hat=hat, hatc='#c8c4bc', skin=SKINS[(int(x * 10)) % 5])


@event('space', 'stellar')
def hz_ea_spark_of_antimatter(cv):
    S(cv, blobm(0.12, 0.82, 0.34, 0.28, cv.rng, 0.2, 11), rgrad(0.0, 0.7, 0.4, '#5a544e', '#1a1816'), bv=0.04, gl=0.1, sh=0)   # the dark asteroid
    specks(cv, ell(0.12, 0.82, 0.3, 0.24), 40, 0.01, '#2a2826', 0.8)
    cv.add('#fff0d0', blur(sub(ell(0.12, 0.82, 0.34, 0.28), shift(ell(0.12, 0.82, 0.34, 0.28), 0.02, 0.02)), 0.004) * 0.6)
    S(cv, rect(0.20, 0.52, 0.86, 0.535), '#8a8e96', bv=0.003, gl=0.5, sh=0.2)      # the test stand's truss
    cv.over('#5a5e66', lines([((x, 0.52), (x + 0.03, 0.535)) for x in np.arange(0.2, 0.86, 0.03)], mw(0.004, 0.002)))
    # the slender ship: long spine, crew section forward, a dish-shaped pusher plate at the tail
    S(cv, rect(0.36, 0.425, 0.90, 0.44), '#c8ccd4', bv=0.004, gl=0.7, sh=0.2)
    module_cyl(cv, 0.84, 0.432, 0.10, 0.028, 0, col='#e8eaee', windows=True)
    S(cv, union(ell(0.36, 0.432, 0.03, 0.12), rect(0.36, 0.312, 0.38, 0.552)), vgrad('#e8ecf2', '#7a8090', 0.31, 0.55), bv=0.01, gl=0.9, sh=0.3)
    dd = np.sqrt((XN - 0.30) ** 2 + ((YN - 0.432) * 0.8) ** 2)
    cv.add('#b48aff', np.clip(1 - dd / 0.22, 0, 1) ** 2 * 0.9)
    cv.add('#ffffff', np.clip(1 - dd / 0.05, 0, 1) ** 1.5)
    cv.glow(ell(0.30, 0.432, 0.05, 0.08), '#c8a8ff', 0.12, 1.0)
    cv.glow(ell(0.30, 0.432, 0.03, 0.05), '#ffffff', 0.05, 1.0)                     # the small brilliant flash behind the dish
    cv.glow(ell(0.31, 0.432, 0.012), '#ffffff', 0.04, 1.0)
    cv.add('#e8d8ff', ell(0.31, 0.432, 0.012, 0.016))
    cv.add('#b08aff', blur(poly([(0.31, 0.43), (0.18, 0.30), (0.18, 0.56)]), 0.04) * 0.35)
    S(cv, union(rect(0.60, 0.68, 0.98, 0.82), ell(0.60, 0.75, 0.03, 0.07)), vgrad('#d8dce2', '#6a707a', 0.68, 0.82), bv=0.02, gl=0.5, sh=0.3)   # the station
    station_window(cv, 0.66, 0.71, 0.92, 0.77, people=3)
    solar_wing(cv, 0.82, 0.92, 0.30, 0.08, 0)


@event('interior', 'stellar')
def hz_ea_interest_at_light_speed(cv):
    hall(cv, '#3a2a20', vgrad('#4a3424', '#1e140e', 0.70, 1.0), back=(0.0, 0.0, 1.0, 0.70), vp=(0.5, 0.42))

    def night(c):
        c.fill(vgrad('#04081a', '#14205a', 0.04, 0.62))
        starsky(c, rect(0.34, 0.04, 0.66, 0.62), 40)
        c.add('#40ff80', line([(0.50, 0.62), (0.53, 0.04)], mw(0.006, 0.003)))
        c.glow(line([(0.50, 0.62), (0.53, 0.04)], 0.004), '#40ff80', 0.01, 0.6)
    window_view(cv, union(rect(0.34, 0.12, 0.66, 0.62), ell(0.50, 0.12, 0.16, 0.08)), night, frame='#5a4030')
    clock(cv, 0.16, 0.26, 0.08, face='#f0e0b8', rim=BRASS, h1=-80, h2=40)       # two clocks showing different times
    clock(cv, 0.84, 0.26, 0.08, face='#f0e0b8', rim=BRASS, h1=150, h2=-120)
    for x in (0.10, 0.90):
        lantern(cv, x, 0.50, 0.05)
    lightpool(cv, 0.5, 0.8, 0.6, '#ffb860', 0.3)
    for (x, col, hat) in ((0.18, '#7a3a2a', 'hair'), (0.50, '#3a4a6a', 'skull'), (0.82, '#5a6a3a', 'bun')):
        busts(cv, [x], 0.70, 0.14, [col], hats=(hat,))
    S(cv, poly([(-0.02, 0.72), (1.02, 0.72), (1.02, 0.78), (-0.02, 0.78)]), '#6a4428', bv=0.008, gl=0.3, sh=0.35)    # the long desk
    for x in (0.18, 0.50, 0.82):                                                 # glowing ledgers
        S(cv, poly([(x - 0.08, 0.72), (x + 0.08, 0.72), (x + 0.09, 0.745), (x - 0.09, 0.745)]), '#ffe6a8', bv=0.004, gl=0.4, sh=0.2)
        cv.glow(rect(x - 0.08, 0.70, x + 0.08, 0.745), '#ffc860', 0.02, 0.5)
        cv.over('#b07a3a', lines([((x - 0.06, 0.725 + 0.006 * k), (x + 0.06, 0.725 + 0.006 * k)) for k in range(3)], mw(0.003, 0.0015)) * 0.6)
    S(cv, rect(-0.02, 0.78, 1.02, 1.02), '#4a3020', bv=0.008, sh=0.3)


if __name__ == '__main__':
    run('icons_r11_ea', ICONS, 'r11_ea', procs=4)
