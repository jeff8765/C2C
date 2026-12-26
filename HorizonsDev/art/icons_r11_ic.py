"""Round 11 "Grandeur" - batch IC: the civic category DOCTRINE (11 civics), painter r11-art-e1.

Family look (see icons_r11_ia): crimson ground, an octagonal bastion frame with studs whose material climbs with the
rung. The rungs run from a war club to an orbital picket.

    python icons_r11_ic.py [ids] [--procs 4]      -> art/out/r11_ic/
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r11_ia import family_kinds, porthole, sil   # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
fam, civic_on = family_kinds(civic)


def arrow(cv, pts, w, col, head=2.4, glow=None):
    """A bold map arrow along pts, with a triangular head at the end."""
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    L = math.hypot(x1 - x0, y1 - y0) or 1
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    hl = w * head
    bx, by = x1 - ux * hl, y1 - uy * hl
    m = union(line(pts[:-1] + [(bx, by)], w), poly([(x1, y1), (bx - uy * hl * 0.6, by + ux * hl * 0.6), (bx + uy * hl * 0.6, by - ux * hl * 0.6)]))
    if glow:
        cv.glow(m, glow, 0.02, 0.5)
    S(cv, m, col, bv=0.008, gl=0.4, sh=0.4)
    return m


def horse_head(cv, cx, cy, s, col='#8a5430', mane='#3a2414', d=-1):
    """A horse's head and neck in profile (facing d), box of height s (copied from icons_r11_nb)."""
    def P(x, y):
        return (cx + d * x * s, cy + y * s)
    neck = poly([P(-0.30, 0.48), P(-0.24, 0.02), P(-0.08, -0.32), P(0.06, -0.42), P(0.16, -0.36), P(0.44, -0.04), P(0.46, 0.06),
                 P(0.38, 0.12), P(0.20, 0.02), P(0.10, 0.00), P(0.12, 0.48)])
    S(cv, neck, vgrad(lighten(col, 0.12), darken(col, 0.3), cy - s * 0.4, cy + s * 0.5), bv=0.03, gl=0.4, sh=0.45)
    S(cv, poly([P(0.02, -0.38), P(0.04, -0.52), P(0.10, -0.38)]), darken(col, 0.1), bv=0.006, gl=0.3, sh=0.2)
    S(cv, line([P(-0.06, -0.38), P(-0.20, -0.10), P(-0.30, 0.20), P(-0.32, 0.46)], s * 0.10), mane, bv=0.01, gl=0.3, sh=0.2)
    D(cv, ell(*P(0.12, -0.24), s * 0.035), '#140c08')
    D(cv, ell(*P(0.40, 0.02), s * 0.025), darken(col, 0.6))
    D(cv, line([P(0.06, -0.32), P(0.30, 0.04), P(0.42, 0.06)], s * 0.025), '#2a1a10')
    return P


def tank_sil(cv, cx, base, s, col='#22262c', d=1):
    S(cv, union(rrect(cx - s * 0.5, base - s * 0.22, cx + s * 0.5, base, s * 0.1), poly([(cx - s * 0.46, base - s * 0.22), (cx + s * 0.40, base - s * 0.22), (cx + s * 0.30, base - s * 0.36), (cx - s * 0.36, base - s * 0.36)])), col, bv=0.006, gl=0.3, sh=0.3)
    S(cv, union(ell(cx - d * s * 0.04, base - s * 0.40, s * 0.20, s * 0.10), rect(cx + d * s * 0.1 - (s * 0.62 if d < 0 else 0), base - s * 0.44, cx + d * s * 0.1 + (s * 0.62 if d > 0 else 0), base - s * 0.40)), col, bv=0.006, gl=0.3, sh=0.3)


def heli_sil(cv, cx, cy, s, col='#22262c', d=1):
    S(cv, union(ell(cx, cy, s * 0.24, s * 0.14), line([(cx - d * s * 0.2, cy - s * 0.02), (cx - d * s * 0.62, cy - s * 0.08)], s * 0.07),
                rect(cx - d * s * 0.66 - s * 0.03, cy - s * 0.2, cx - d * s * 0.66 + s * 0.03, cy - s * 0.04)), col, bv=0.006, gl=0.3, sh=0.3)
    S(cv, union(rect(cx - s * 0.62, cy - s * 0.24, cx + s * 0.62, cy - s * 0.21), rect(cx - s * 0.02, cy - s * 0.24, cx + s * 0.02, cy - s * 0.12),
                rect(cx - s * 0.22, cy + s * 0.17, cx + s * 0.22, cy + s * 0.19)), col, bv=0.003, gl=0.3, sh=0.2)


def satellite(cv, cx, cy, s, col='#e8d8a0', wing='#3a5ab0', ang=0):
    solar_wing(cv, cx, cy, s, s * 0.22, ang, col=wing)
    S(cv, rot(rect(cx - s * 0.12, cy - s * 0.12, cx + s * 0.12, cy + s * 0.12), ang, cx, cy), col, bv=0.008, gl=0.8, sh=0.3)


# ===================================================================================== DOCTRINE (11 rungs)
@fam('doctrine', 0)
def hz_civic_customary_war(cv):
    S(cv, ell(0.5, 0.82, 0.32, 0.06), '#8a6a3a', bv=0.01, gl=0.1, sh=0.3)
    grass(cv, 0.78, 0.86, '#6a7a3a', n=30, h=0.05, x0=0.2, x1=0.8)
    # the long coup stick, crooked at the top, feathers hanging
    cs = bez((0.76, 0.86), (0.52, 0.48), (0.34, 0.20), 16)
    S(cv, line(cs, mw(0.022, 0.009)), '#a87a48', bv=0.006, gl=0.4, sh=0.4)
    S(cv, arc(0.30, 0.22, 0.05, 0.05, 200, 400, mw(0.022, 0.009)), '#a87a48', bv=0.006, gl=0.4, sh=0.3)
    S(cv, line([(0.62, 0.66), (0.58, 0.60)], mw(0.04, 0.016)), '#6a3a1e', bv=0.008, gl=0.3, sh=0.2)        # leather wrap
    for i, (x, y) in enumerate(((0.36, 0.26), (0.45, 0.37), (0.53, 0.48))):
        f = poly([(x, y), (x + 0.03, y + 0.06), (x + 0.012, y + 0.18), (x - 0.012, y + 0.17), (x - 0.02, y + 0.06)])
        S(cv, f, vgrad('#f8f6f0', '#d8d4cc', y, y + 0.18), bv=0.008, gl=0.3, sh=0.35)
        D(cv, f * band(y + 0.13, 9), '#2a2420')
    # the heavy club with painted bands
    S(cv, taper([(0.22, 0.80), (0.50, 0.46)], 0.035, 0.06), '#7a4a26', bv=0.012, gl=0.4, sh=0.45)
    S(cv, ell(0.56, 0.39, 0.12, 0.105), rgrad(0.52, 0.35, 0.14, '#9a6436', '#4a2a12'), bv=0.03, gl=0.5, sh=0.45)
    for t in (0.35, 0.55, 0.75):
        x, y = 0.22 + 0.28 * t, 0.80 - 0.34 * t
        D(cv, rot(rect(x - 0.035, y - 0.012, x + 0.035, y + 0.012), 50, x, y), '#c8301e')
    D(cv, ring(0.55, 0.40, 0.06, 0.055, mw(0.016, 0.007)), '#c8301e')


@fam('doctrine', 1)
def hz_civic_heroic_warfare(cv):
    bz = '#c89a48'
    cv.add('#ff6a3a', blur(ell(0.5, 0.80, 0.4, 0.2), 0.06) * 0.3)
    S(cv, ell(0.42, 0.46, 0.29), rgrad(0.36, 0.38, 0.36, '#f0c878', '#8a5a1e'), bv=0.04, gl=0.6, sh=0.5)     # the round shield
    S(cv, ring(0.42, 0.46, 0.27, 0.27, 0.035), '#a8782e', bv=0.012, gl=0.7, sh=0)
    S(cv, ell(0.42, 0.46, 0.07), '#f4d488', bv=0.02, gl=0.7, sh=0.2)                                         # the sun disc
    D(cv, lines([((0.42 + 0.09 * math.cos(math.radians(a)), 0.46 + 0.09 * math.sin(math.radians(a))), (0.42 + 0.16 * math.cos(math.radians(a)), 0.46 + 0.16 * math.sin(math.radians(a)))) for a in range(0, 360, 30)], mw(0.016, 0.006)), '#f4d488')
    # the crested helmet in profile, facing left
    cx, cy = 0.64, 0.62
    crest = line(bez((cx - 0.13, cy - 0.14), (cx + 0.02, cy - 0.34), (cx + 0.26, cy - 0.06), 16), 0.075)
    S(cv, crest, vgrad('#e84a3a', '#8a1a14', cy - 0.3, cy), bv=0.02, gl=0.3, sh=0.45)
    cv.over('#5a0e0a', lines([(p, (p[0] + 0.02, p[1] + 0.035)) for p in bez((cx - 0.12, cy - 0.15), (cx + 0.02, cy - 0.33), (cx + 0.25, cy - 0.07), 14)], mw(0.006, 0.0025)) * crest * 0.5)
    hm = union(ell(cx, cy - 0.02, 0.15, 0.14) * band(-9, cy), poly([(cx - 0.15, cy - 0.02), (cx - 0.15, cy + 0.14), (cx - 0.09, cy + 0.20), (cx - 0.05, cy + 0.12),
                                                               (cx + 0.08, cy + 0.10), (cx + 0.18, cy + 0.20), (cx + 0.15, cy - 0.02)]))
    S(cv, hm, vgrad(lighten(bz, 0.25), darken(bz, 0.3), cy - 0.16, cy + 0.2), bv=0.03, gl=0.8, sh=0.5)
    D(cv, union(ell(cx - 0.09, cy + 0.03, 0.045, 0.022), rect(cx - 0.15, cy + 0.04, cx - 0.115, cy + 0.17)), '#1a0e08', depth=-1)
    D(cv, arc(cx + 0.02, cy - 0.02, 0.15, 0.14, 180, 330, mw(0.01, 0.004)), lighten(bz, 0.3))


@fam('doctrine', 2)
def hz_civic_combined_arms(cv):
    spear(cv, 0.5, 0.48, 0.86, ang=-42, kind='pike', head='#d8c070')
    bow = bez((0.20, 0.30), (0.50, 0.40), (0.78, 0.82), 20)
    bw = union(line(bow, mw(0.026, 0.011)), arc(0.17, 0.27, 0.04, 0.04, 0, 90, mw(0.022, 0.009)), arc(0.81, 0.85, 0.04, 0.04, 180, 270, mw(0.022, 0.009)))
    S(cv, bw, '#7a4a24', bv=0.008, gl=0.5, sh=0.4)
    cv.over('#e8e0c8', line([(0.18, 0.31), (0.79, 0.84)], mw(0.007, 0.003)))
    P = horse_head(cv, 0.52, 0.56, 0.44, col='#7a4826', d=-1)
    S(cv, poly([P(0.04, -0.34), P(0.14, -0.38), P(0.40, -0.06), P(0.36, 0.02), P(0.26, -0.04)]), vgrad('#f0c878', '#9a6a2a', 0.36, 0.6), bv=0.012, gl=0.8, sh=0.3)   # chamfron
    D(cv, ell(*P(0.18, -0.24), 0.018), '#7a4a1a')


@fam('doctrine', 3)
def hz_civic_chivalric_warfare(cv):
    S(cv, ell(0.5, 0.88, 0.36, 0.04), '#5a7a3a', bv=0.01, sh=0.2)
    A, P = mounted(cv, 0.44, 0.88, 0.70, mount='horse', d=1, mcol='#5a4030', coat='#f2efe6', legs='#9aa0a8', head='helmet', headc='#b8c0c8',
                   gait='gallop', armour='#c8ccd4', caparison='#b8241e')
    hx, hy = P['a1'][1]
    spear(cv, hx + 0.20, hy - 0.01, 0.62, ang=-88, kind='lance', head='#e8ecf0')
    tx, ty = hx + 0.49, hy - 0.02
    S(cv, poly([(tx - 0.10, ty - 0.02), (tx - 0.02, ty - 0.015), (tx - 0.10, ty + 0.06)]), '#f4f2ea', bv=0.006, gl=0.3, sh=0.3)   # pennon
    D(cv, poly([(tx - 0.10, ty + 0.02), (tx - 0.06, ty + 0.01), (tx - 0.10, ty + 0.06)]), '#c8241e')
    S(cv, union(ell(hx - 0.06, hy + 0.02, 0.05, 0.07)), '#f2efe6', bv=0.012, gl=0.3, sh=0.3)             # shield on the arm
    D(cv, rect(hx - 0.075, hy - 0.03, hx - 0.045, hy + 0.08), '#c8241e')


@fam('doctrine', 4)
def hz_civic_drill_and_volley(cv):
    S(cv, rect(0.12, 0.86, 0.88, 0.89), '#5a4a3a', bv=0.004, sh=0.2)
    for i, (x, s_, col) in enumerate(((0.26, 0.48, '#3a4a6a'), (0.40, 0.52, '#2e3e62'), (0.54, 0.58, '#24345a'))):
        pose = 'aim' if i == 2 else 'shoulder'
        person(cv, x, 0.88, s_, d=1, pose=pose, coat=col, legs='#2a2420', head='kettle', headc='#2a2420', weapon_='musket', belt='#e8dcc0')
    fx, fy = 0.54 + 0.58 * 0.24 * 0.75 + 0.58 * 0.36, 0.88 - 0.58 * 0.77
    puffs(cv, [(fx + 0.04, fy - 0.01, 0.05), (fx + 0.10, fy - 0.04, 0.06), (fx + 0.06, fy - 0.08, 0.05)], col='#ece8e0', a=0.85)
    cv.glow(ell(fx, fy, 0.03), '#ffb040', 0.04, 1.0)
    S(cv, star(fx + 0.005, fy, 0.055, 7, 0.4), '#ffd060', bv=0.006, gl=0.6, sh=0)


@fam('doctrine', 5)
def hz_civic_mission_command(cv):
    S(cv, rect(0.115, 0.74, 0.885, 0.885), vgrad('#7a4a28', '#4a2a14', 0.74, 0.88), bv=0.008, gl=0.3, sh=0.3)       # the table
    mp = rot(rect(0.17, 0.22, 0.81, 0.74), 5, 0.5, 0.48)
    S(cv, mp, vgrad('#f4ead2', '#d8c8a0', 0.2, 0.75), bv=0.008, gl=0.2, sh=0.5)
    cv.over('#9ab080', blur(ell(0.36, 0.40, 0.10, 0.07), 0.02) * mp * 0.6)
    cv.over('#8aa8c8', line(bez((0.18, 0.62), (0.40, 0.56), (0.80, 0.66), 14), 0.02) * mp * 0.8)                   # a river
    cv.over('#8a7a5a', lines([((0.5 + 0.12 * math.cos(math.radians(a)), 0.38 + 0.07 * math.sin(math.radians(a))), (0.5 + 0.14 * math.cos(math.radians(a)), 0.38 + 0.08 * math.sin(math.radians(a)))) for a in range(0, 360, 20)], mw(0.006, 0.0025)) * mp * 0.6)
    arrow(cv, bez((0.24, 0.56), (0.32, 0.36), (0.52, 0.32), 12), 0.035, '#2a5ab0')
    arrow(cv, bez((0.74, 0.30), (0.66, 0.40), (0.62, 0.50), 10), 0.03, '#c8302a')
    # the sealed folded order and the brass pointer
    od = rot(rect(0.54, 0.58, 0.80, 0.76), -12, 0.67, 0.67)
    S(cv, od, '#fbf8f0', bv=0.008, gl=0.3, sh=0.5)
    cv.over('#b8b0a0', rot(lines([((0.54, 0.58), (0.67, 0.68)), ((0.80, 0.58), (0.67, 0.68))], mw(0.008, 0.003)), -12, 0.67, 0.67) * 0.8)
    S(cv, ell(0.672, 0.68, 0.035), '#b8241e', bv=0.012, gl=0.6, sh=0.3)
    S(cv, line([(0.20, 0.80), (0.48, 0.44)], mw(0.016, 0.007)), '#5a3a22', bv=0.004, gl=0.4, sh=0.35)
    S(cv, line([(0.48, 0.44), (0.52, 0.39)], mw(0.02, 0.008)), BRASS, bv=0.004, gl=0.8, sh=0.3)


@fam('doctrine', 6)
def hz_civic_deep_operations(cv):
    mp = rect(0.15, 0.15, 0.85, 0.85)
    S(cv, mp, vgrad('#8ab86a', '#5a8a42', 0.15, 0.85), bv=0.008, gl=0.1, sh=0.4)
    cv.over('#b8d08a', blur(union(ell(0.32, 0.32, 0.10, 0.06), ell(0.70, 0.46, 0.08, 0.10), ell(0.40, 0.80, 0.12, 0.04)), 0.02) * mp * 0.6)
    front = [(0.15, 0.66), (0.24, 0.62), (0.32, 0.67), (0.42, 0.63), (0.52, 0.68), (0.62, 0.62), (0.72, 0.66), (0.85, 0.63)]
    S(cv, line(front, mw(0.02, 0.008)), '#1a1a1a', bv=0.004, gl=0.2, sh=0.2)
    cv.over('#1a1a1a', lines([((x, y), (x, y + 0.03)) for (x, y) in [(0.15 + 0.7 * t, 0.645) for t in np.linspace(0.04, 0.96, 14)]], mw(0.008, 0.003)))
    arrow(cv, bez((0.50, 0.86), (0.50, 0.60), (0.50, 0.30), 10), 0.05, '#d82a1e', head=2.0)
    arrow(cv, bez((0.42, 0.86), (0.38, 0.60), (0.20, 0.40), 12), 0.04, '#d82a1e', head=2.0)
    arrow(cv, bez((0.58, 0.86), (0.62, 0.60), (0.80, 0.40), 12), 0.04, '#d82a1e', head=2.0)
    tank_sil(cv, 0.50, 0.24, 0.16, col='#1e2228')


@fam('doctrine', 7)
def hz_civic_networked_forces(cv):
    scr = ell(0.5, 0.5, 0.37)
    cv.over(rgrad(0.5, 0.45, 0.4, '#1a2a4a', '#060c1a'), scr)
    cv.over('#2a4a6a', lines([((0.5, 0.13), (0.5, 0.87)), ((0.13, 0.5), (0.87, 0.5))], mw(0.006, 0.0025)) * scr * 0.5)
    cv.over('#2a4a6a', ring(0.5, 0.5, 0.22, 0.22, mw(0.006, 0.0025)) * 0.5)
    sil(cv, 0.26, 0.78, 0.20, '#8a96a8')
    tank_sil(cv, 0.54, 0.80, 0.22, col='#8a96a8')
    heli_sil(cv, 0.72, 0.52, 0.20, col='#8a96a8', d=-1)
    satellite(cv, 0.42, 0.24, 0.20, col='#c8ccd2', wing='#3a5ab0', ang=-10)
    nodes = [(0.26, 0.56), (0.54, 0.66), (0.72, 0.44), (0.42, 0.24), (0.34, 0.42), (0.60, 0.40)]
    lk = [(0, 4), (4, 3), (3, 5), (5, 2), (5, 1), (1, 4), (2, 1), (0, 1), (4, 5)]
    lm = lines([(nodes[a], nodes[b]) for a, b in lk], mw(0.01, 0.004))
    cv.glow(lm, '#40f0ff', 0.02, 0.7)
    cv.over('#9af8ff', lm * 0.9)
    for (x, y) in nodes:
        glowdot(cv, x, y, 0.018, '#7af0ff', 1.0)


@fam('doctrine', 8)
def hz_civic_space_control(cv):
    porthole(cv)
    ang = -14
    back = rot(arc(0.5, 0.5, 0.33, 0.12, 180, 360, mw(0.022, 0.009)), ang, 0.5, 0.5)
    S(cv, back, '#b8902e', bv=0.004, gl=0.6, sh=0)
    K.planet(cv, 0.5, 0.5, 0.18, 'earth')
    front = rot(union(arc(0.5, 0.5, 0.33, 0.12, 0, 180, mw(0.022, 0.009)), arc(0.5, 0.5, 0.33, 0.12, 120, 220, mw(0.05, 0.02))), ang, 0.5, 0.5)
    cv.glow(front, '#ffd060', 0.02, 0.6)
    S(cv, front, '#f0c040', bv=0.008, gl=0.8, sh=0.3)
    for a in (40, 300, 230):
        x = 0.5 + 0.33 * math.cos(math.radians(a))
        y = 0.5 + 0.12 * math.sin(math.radians(a))
        xr = 0.5 + (x - 0.5) * math.cos(math.radians(-ang)) - (y - 0.5) * math.sin(math.radians(-ang)) * 1
        yr = 0.5 + (x - 0.5) * math.sin(math.radians(-ang)) + (y - 0.5) * math.cos(math.radians(-ang))
        satellite(cv, xr, yr, 0.10, ang=ang)
    S(cv, poly([(0.70, 0.66), (0.80, 0.60), (0.78, 0.66), (0.84, 0.70), (0.76, 0.70)]), '#e8ecf0', bv=0.006, gl=0.6, sh=0.3)   # winged craft


@fam('doctrine', 9)
def hz_civic_deterrence_by_denial(cv):
    dsk = porthole(cv, n=20)
    cv.over(vgrad('#8a8a90', '#4a4a52', 0.70, 0.88), band(0.70, 1.0) * dsk)
    K.dome_hab(cv, 0.5, 0.74, 0.34)
    scr = arc(0.5, 0.74, 0.30, 0.30, 180, 360, mw(0.03, 0.012)) * dsk
    cv.glow(scr, '#4ac8ff', 0.04, 0.9)
    cv.over('#a8ecff', scr * 0.85)
    cv.add('#4ac8ff', (ell(0.5, 0.74, 0.30, 0.30) * band(-9, 0.74)) * dsk * 0.12)
    for (x, y, d_) in ((0.28, 0.30, 1), (0.72, 0.24, -1)):
        S(cv, poly([(x + d_ * 0.07, y), (x - d_ * 0.05, y - 0.04), (x - d_ * 0.03, y), (x - d_ * 0.05, y + 0.04)]), '#e8ecf0', bv=0.006, gl=0.7, sh=0.3)
        cv.glow(ell(x - d_ * 0.05, y, 0.012), '#8ad8ff', 0.02, 0.8)


@fam('doctrine', 10)
def hz_civic_light_lag_command(cv):
    porthole(cv, top='#1a1440', n=34)
    K.planet(cv, 0.52, 0.64, 0.11, 'mars')
    a, b = (0.24, 0.36), (0.78, 0.40)
    for t0 in np.arange(0.10, 0.86, 0.12):
        t1 = t0 + 0.06
        seg = line([(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0), (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)], mw(0.016, 0.007))
        cv.glow(seg, '#ffc040', 0.02, 0.8)
        cv.over('#ffe8a0', seg)
    for (x, y), d_ in ((a, 1), (b, -1)):
        S(cv, union(ell(x, y, 0.07, 0.025), poly([(x - d_ * 0.07, y - 0.04), (x - d_ * 0.02, y), (x - d_ * 0.07, y + 0.04)])), '#e4e8ee', bv=0.008, gl=0.7, sh=0.35)
        D(cv, ell(x + d_ * 0.03, y, 0.015, 0.012), '#2a3a5a')
        cv.glow(ell(x - d_ * 0.08, y, 0.012), '#8ad8ff', 0.02, 0.8)


if __name__ == '__main__':
    run('icons_r11_ic', ICONS, 'r11_ic', procs=4)
