"""Round 11 "Grandeur" - technology icons of thread RW (the Sword). Painter r11-art-t1, 2026-11-28.

    python icons_r11_tech_rw.py [ids] [--procs 4]      -> art/out/r11_tech_rw/
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
T = 'RW'


# ------------------------------------------------------------------------------------------------ own motifs
def great_helm(cv, cx, cy, s, col='#b8c0c8', trim=BRASS):
    """A flat-topped medieval great helm, front view, eye slit and brass cross-straps (box height s)."""
    w, h = s * 0.30, s * 0.42
    top = cy - h
    m = union(rrect(cx - w, top + s * 0.06, cx + w, cy + h, s * 0.05), ell(cx, top + s * 0.07, w, s * 0.07))
    S(cv, m, hgrad(lighten(col, 0.35), darken(col, 0.4), cx - w, cx + w), bv=0.03, gl=0.85, sh=0.45)
    D(cv, rect(cx - w * 0.9, cy - h * 0.18, cx + w * 0.9, cy - h * 0.05), '#121418', depth=-1)
    D(cv, union(rect(cx - s * 0.022, top + s * 0.02, cx + s * 0.022, cy + h), rect(cx - w, cy - h * 0.30, cx + w, cy - h * 0.22)), trim, gl=0.7)
    cv.over('#121418', ells([(cx + w * (0.38 + 0.22 * (i % 2)), cy + h * (0.22 + 0.16 * (i // 2)), s * 0.014, s * 0.014) for i in range(6)]))


def morion(cv, x, y, r, col='#c8ccd2'):
    """A comb morion seen from the side-front: dome, crest and boat-shaped brim; (x, y) = brim centre."""
    m = union(ell(x, y, r, r * 0.85) * band(-9, y + r * 0.05), ell(x, y + r * 0.02, r * 1.65, r * 0.26),
              poly([(x - r * 0.55, y - r * 0.7), (x, y - r * 1.25), (x + r * 0.55, y - r * 0.7)]))
    S(cv, m, rgrad(x - r * 0.4, y - r * 0.6, r * 2.2, lighten(col, 0.35), darken(col, 0.35)), bv=r * 0.3, gl=0.85, sh=0.35)


def divider_legs(cv, hinge, p1, p2, col=BRASS, w=0.024):
    for p in (p1, p2):
        S(cv, taper([hinge, p], w, w * 0.25), col, bv=0.008, gl=0.8, sh=0.4)
        S(cv, taper([(hinge[0] + (p[0] - hinge[0]) * 0.86, hinge[1] + (p[1] - hinge[1]) * 0.86), p], w * 0.45, w * 0.12), '#8a9098', bv=0.004, gl=0.8, sh=0)
    S(cv, ell(hinge[0], hinge[1], w * 1.3), lighten(col, 0.1), bv=0.012, gl=0.9, sh=0.3)
    D(cv, ell(hinge[0], hinge[1], w * 0.45), darken(col, 0.4))


def tiny_ship(cx, cy, s):
    return union(poly([(cx - s * 0.5, cy), (cx + s * 0.5, cy), (cx + s * 0.38, cy + s * 0.18), (cx - s * 0.42, cy + s * 0.18)]),
                 rect(cx - s * 0.18, cy - s * 0.16, cx + s * 0.12, cy), rect(cx - s * 0.06, cy - s * 0.32, cx + s * 0.0, cy - s * 0.16))


def tiny_plane(cx, cy, s):
    return union(poly([(cx, cy - s * 0.5), (cx + s * 0.06, cy - s * 0.3), (cx + s * 0.06, cy + s * 0.4), (cx - s * 0.06, cy + s * 0.4), (cx - s * 0.06, cy - s * 0.3)]),
                 poly([(cx - s * 0.5, cy + s * 0.08), (cx, cy - s * 0.14), (cx + s * 0.5, cy + s * 0.08), (cx, cy + s * 0.02)]),
                 poly([(cx - s * 0.2, cy + s * 0.44), (cx, cy + s * 0.32), (cx + s * 0.2, cy + s * 0.44)]))


def tiny_tank(cx, cy, s):
    return union(rrect(cx - s * 0.48, cy + s * 0.02, cx + s * 0.48, cy + s * 0.26, s * 0.1), rect(cx - s * 0.36, cy - s * 0.06, cx + s * 0.36, cy + s * 0.04),
                 rrect(cx - s * 0.2, cy - s * 0.22, cx + s * 0.16, cy - s * 0.04, s * 0.05), rect(cx + s * 0.1, cy - s * 0.16, cx + s * 0.55, cy - s * 0.11))


# ------------------------------------------------------------------------------------------------ the Sword (7)
@tech('classical', thread=T)
def hz_tech_military_treatises(cv):
    # Sunzi's art of war came down on bound bamboo slips; a bronze jian lies across the roll
    slips(cv, 0.44, 0.54, 0.66)
    sword(cv, 0.56, 0.44, 0.70, ang=-38, blade='#d8b464', hilt='#8a6a2a', grip='#3a2a1a')


@tech('medieval', thread=T)
def hz_tech_free_companies(cv):
    # the condotta (a hired company's contract), its pay and the captain's helm
    S(cv, rot(rect(0.10, 0.64, 0.70, 0.86), 4, 0.40, 0.75), vgrad('#f2e6c4', '#d4c094', 0.64, 0.86), bv=0.01, sh=0.4)
    cv.over('#6a4a2a', rot(lines([((0.16, 0.70 + i * 0.035), (0.62 - 0.06 * (i % 2), 0.70 + i * 0.035)) for i in range(4)], mw(0.008, 0.003)), 4, 0.40, 0.75) * 0.5)
    thin(cv, line([(0.56, 0.84), (0.58, 0.93)], mw(0.014, 0.006)), '#a8281e')
    S(cv, ell(0.58, 0.93, 0.045, 0.04), '#b02a24', bv=0.012, gl=0.6, sh=0.3)
    great_helm(cv, 0.40, 0.40, 0.66)
    coins(cv, 0.74, 0.50, 0.22, n=3)


@tech('medieval', thread=T)
def hz_tech_pike_squares(cv):
    # the hedgehog: a block of five-metre pikes over rows of helmets
    for i, a in enumerate(np.linspace(14, -14, 9)):
        x0 = 0.18 + i * 0.075
        spear(cv, x0 - 0.30 * math.sin(math.radians(a)), 0.49, 0.76, ang=a, kind='pike', shaft='#9a7448', head='#e4e8ee')
    for row, (y, r, xs, coat) in enumerate(((0.62, 0.052, (0.26, 0.40, 0.54, 0.68), '#7a2a24'), (0.76, 0.062, (0.18, 0.34, 0.50, 0.66), '#2a3a6a'))):
        for x in xs:
            S(cv, rrect(x - r * 1.5, y + r * 0.5, x + r * 1.5, y + r * 3.2, r * 0.6), coat, bv=0.012, gl=0.2, sh=0.3)
            S(cv, ell(x, y + r * 0.55, r * 0.62, r * 0.7), SKINS[1], bv=0.01, gl=0.2, sh=0.1)
            morion(cv, x, y + r * 0.05, r, col='#8a929c')


@tech('renaissance', thread=T)
def hz_tech_military_drill(cv):
    # Maurice of Nassau's drill: the side drum that set the pace, the musket carried at attention
    S(cv, taper([(0.72, 0.90), (0.72, 0.60)], 0.07, 0.045), '#7a4a24', bv=0.01, gl=0.35, sh=0.4)
    S(cv, taper([(0.72, 0.61), (0.72, 0.07)], 0.03, 0.022), '#4a4a52', bv=0.006, gl=0.7, sh=0.35)
    for y in (0.22, 0.42):
        D(cv, rect(0.705, y, 0.735, y + 0.016), BRASS)
    cx, top, bot, rx = 0.42, 0.46, 0.80, 0.26
    S(cv, union(rect(cx - rx, top, cx + rx, bot), ell(cx, bot, rx, 0.07)), hgrad('#3a5aa8', '#1a2a5a', cx - rx, cx + rx), bv=0.02, gl=0.5, sh=0.45)
    zig = [(cx - rx + i * rx / 4, top + 0.05 if i % 2 == 0 else bot - 0.05) for i in range(9)]
    S(cv, line(zig, mw(0.016, 0.006)) * union(rect(cx - rx, top, cx + rx, bot)), '#f0e6c8', bv=0.004, gl=0.4, sh=0, ol=0.4)
    for y in (top, bot):
        S(cv, union(rect(cx - rx - 0.01, y - 0.02, cx + rx + 0.01, y + 0.025), ell(cx, y + 0.025, rx + 0.01, 0.07) * band(y, 9)), '#b02a24', bv=0.01, gl=0.5, sh=0.2)
    S(cv, ell(cx, top - 0.02, rx, 0.07), vgrad('#fbf6ea', '#d8d0bc', top - 0.09, top + 0.05), bv=0.012, gl=0.5, sh=0)
    for a, b in (((0.20, 0.22), (0.50, 0.42)), ((0.62, 0.20), (0.36, 0.42))):
        S(cv, taper([a, b], 0.03, 0.016), '#c8a46a', bv=0.006, gl=0.6, sh=0.4)
        S(cv, ell(b[0], b[1], 0.016), '#e8d4a8', bv=0.006, gl=0.6, sh=0.2)


@tech('industrial', thread=T)
def hz_tech_general_staff(cv):
    # the staff officer's tools: a folded campaign map with pins and a pair of brass dividers
    mp = poly([(0.10, 0.40), (0.80, 0.34), (0.86, 0.80), (0.14, 0.86)])
    S(cv, mp, vgrad('#f4ecd4', '#d8ccae', 0.34, 0.86), bv=0.01, gl=0.2, sh=0.45)
    for f in (0.36, 0.62):
        cv.mul(line([(0.10 + 0.70 * f, 0.40 - 0.06 * f), (0.14 + 0.72 * f, 0.86 - 0.06 * f)], mw(0.012, 0.005)) * mp, 0.25)
    cv.over('#4a8ad0', line(bez((0.12, 0.62), (0.40, 0.46), (0.84, 0.66), 20), mw(0.016, 0.006)) * mp * 0.9)
    cv.over('#7aa858', ell(0.30, 0.74, 0.10, 0.05) * mp * 0.7)
    cv.over('#8a7a5a', union(*[ring(0.62, 0.52, 0.05 + 0.03 * k, 0.03 + 0.02 * k, mw(0.006, 0.0025)) for k in range(3)]) * mp * 0.6)
    for x, y, c in ((0.24, 0.52, '#d02a24'), (0.36, 0.60, '#d02a24'), (0.58, 0.68, '#2a4ad0'), (0.70, 0.50, '#2a4ad0'), (0.46, 0.78, '#d02a24')):
        thin(cv, line([(x, y), (x + 0.015, y + 0.04)], mw(0.008, 0.003)), '#c8ccd2', sh=0.3)
        S(cv, ell(x, y, 0.024), c, bv=0.01, gl=0.8, sh=0.3)
    divider_legs(cv, (0.50, 0.14), (0.24, 0.70), (0.70, 0.66), w=0.03)


@tech('information', thread=T)
def hz_tech_network_centric_warfare(cv):
    # one network ties the sensors and shooters of ship, aircraft and armour to a common picture
    hub = (0.50, 0.50)
    nodes = ((0.22, 0.24, tiny_plane), (0.78, 0.26, tiny_ship), (0.22, 0.76, tiny_tank))
    link = lines([(hub, (x, y)) for x, y, _ in nodes] + [((nodes[0][0], nodes[0][1]), (nodes[1][0], nodes[1][1])), ((nodes[0][0], nodes[0][1]), (nodes[2][0], nodes[2][1]))], mw(0.014, 0.006))
    cv.glow(link, '#4ac8ff', 0.03, 0.9)
    cv.over('#bff0ff', link)
    for x, y, fn in nodes:
        S(cv, ell(x, y, 0.13), rgrad(x - 0.03, y - 0.04, 0.18, '#1e4a8a', '#081a3a'), bv=0.02, gl=0.5, sh=0.4)
        cv.over('#6ad8ff', ring(x, y, 0.13, 0.13, mw(0.016, 0.006)))
        cv.over('#f4fbff', fn(x, y, 0.15))
    S(cv, regpoly(hub[0], hub[1], 0.11, 6, 0.0), rgrad(0.47, 0.46, 0.14, '#ffffff', '#3ab0f0'), bv=0.02, gl=0.8, sh=0.4)
    cv.glow(ell(hub[0], hub[1], 0.08), '#8ae0ff', 0.08, 0.9)
    glowdot(cv, hub[0], hub[1], 0.03, '#ffffff', 1.0)


@tech('transhuman', thread=T)
def hz_tech_spacepower_doctrine(cv):
    # a guardian satellite on the orbits a spacefaring state must keep open
    K.limb(cv, 'earth', y=0.84, r=0.9)
    for a, c in ((14, '#8ab8ff'), (-22, '#c8d8ff')):
        o = rot(ring(0.50, 0.50, 0.40, 0.13, mw(0.012, 0.005)), a, 0.50, 0.50)
        cv.glow(o, c, 0.02, 0.5)
        cv.over(c, o * 0.8)
    glowdot(cv, 0.14, 0.60, 0.016, '#ffe8a0')
    glowdot(cv, 0.86, 0.33, 0.014, '#ffe8a0')
    cx, cy = 0.50, 0.44
    for k in (-1, 1):
        solar_wing(cv, cx + k * 0.22, cy, 0.24, 0.10, 0, col='#2a3f8a')
    S(cv, rrect(cx - 0.09, cy - 0.10, cx + 0.09, cy + 0.10, 0.02), rgrad(cx - 0.03, cy - 0.05, 0.16, '#5a5e6a', '#1a1c22'), bv=0.02, gl=0.8, sh=0.4)
    D(cv, rect(cx - 0.07, cy - 0.02, cx + 0.07, cy + 0.0), '#c8a040')
    S(cv, union(ell(cx, cy - 0.15, 0.06, 0.03), rect(cx - 0.008, cy - 0.15, cx + 0.008, cy - 0.10)), '#d8dce2', bv=0.008, gl=0.8, sh=0.2)


if __name__ == '__main__':
    run('icons_r11_tech_rw', ICONS, 'r11_tech_rw', procs=4)
