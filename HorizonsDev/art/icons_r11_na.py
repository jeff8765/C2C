"""Round 11 "Grandeur" - batch NA: the 30 thread TRADITION promotions (painter r11-art-u1).

    python icons_r11_na.py [ids] [--procs 4]     -> art/out/r11_na/icon, big, sheets, lint

One FAMILY: every tradition is the round woven promotion field in its brief's ground colour, with
  * a GOLD rim on the disc (ordinary promotions have a rim of the field colour),
  * the thread's own seal (glyph + colour of r11kit.THREADS - the very seal on that thread's technology icons) as a
    crest on top of the disc, and
  * the gold tradition ribbon along the bottom edge (round 8's convention, `promo(..., ribbon=True)`),
and in the disc one bold emblem of the brief (which repeats the thread glyph's idea: a sword thread shows pike and
muskets, the powder thread a bombard ...).  Emblem box: centre (0.5, 0.50), about 0.20 .. 0.80; keep clear of the
crest (y < 0.19) and the ribbon (y > 0.80).
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)

CY, R = 0.46, 0.395          # the promotion disc (icons_r8_promo.field)


def disc():
    return ell(0.5, CY, R - 0.012)


def tradition(code, colour):
    """The family decorator: promo field (colour) + gold rim + the thread seal as crest + ribbon (by promo)."""
    def deco(body):
        def scene(cv):
            body(cv)
            S(cv, ring(0.5, CY, R, R, 0.022), vgrad('#fff0a8', '#a87818', CY - R, CY + R), bv=0.008, gl=0.8, sh=0, ol=0.5)
            cv.mul(blur(shift(ell(0.5, 0.105, 0.080), 0.006, 0.010), 0.008), 0.5)
            S(cv, ell(0.5, 0.105, 0.080), GOLD, bv=0.01, gl=0.8, sh=0, ol=0.6)
            thread_seal(cv, code, x=0.5, y=0.105, r=0.064)
        scene.__name__ = body.__name__
        return promo(colour, ribbon=True)(scene)
    return deco


# ---------------------------------------------------------------------------------------------------- helpers
def gun(cv, butt, muzzle, w=0.05, stock='#7a4a24', metal='#3a3a40'):
    """A long gun (musket / rifle) from butt to muzzle."""
    st = (butt[0] + (muzzle[0] - butt[0]) * 0.34, butt[1] + (muzzle[1] - butt[1]) * 0.34)
    S(cv, taper([butt, st], w * 1.3, w * 0.7), stock, bv=0.008, gl=0.35, sh=0.35)
    S(cv, taper([st, muzzle], w * 0.5, w * 0.38), metal, bv=0.005, gl=0.7, sh=0.35)


def drum(cv, cx, cy, s, shell='#a8281e', hoop='#f2e8d0'):
    S(cv, union(rect(cx - s * 0.5, cy - s * 0.3, cx + s * 0.5, cy + s * 0.3), ell(cx, cy + s * 0.3, s * 0.5, s * 0.12)), shell, bv=0.012, gl=0.5, sh=0.4)
    zig = [(cx - s * 0.5 + i * s * 0.125, cy - s * 0.22 if i % 2 == 0 else cy + s * 0.26) for i in range(9)]
    D(cv, line(zig, mw(0.012, 0.005)), hoop)
    S(cv, ell(cx, cy - s * 0.3, s * 0.5, s * 0.12), '#f4ecd8', bv=0.008, gl=0.4, sh=0)
    for y in (cy - s * 0.3, cy + s * 0.3):
        D(cv, arc(cx, y, s * 0.5, s * 0.12, 0, 180, mw(0.016, 0.006)), '#5a3a1a')


def tent(cv, cx, base, w, h, col='#e8e2d0'):
    S(cv, poly([(cx - w / 2, base), (cx, base - h), (cx + w / 2, base)]), vgrad(lighten(col, 0.08), darken(col, 0.18), base - h, base), bv=0.012, gl=0.3, sh=0.4)
    D(cv, poly([(cx - w * 0.1, base), (cx, base - h * 0.45), (cx + w * 0.1, base)]), '#3a3228', depth=-1)


def dog(cv, cx, base, s, d=1, col='#5a5048'):
    """A small sledge dog in side view (s = body length)."""
    for k, dk in ((0.30, 0.35), (-0.30, 0.35), (0.22, 0), (-0.38, 0)):
        thin(cv, line([(cx + d * k * s, base - s * 0.32), (cx + d * (k + 0.05) * s, base)], s * 0.09), darken(col, dk), sh=0.1)
    S(cv, union(ell(cx, base - s * 0.40, s * 0.42, s * 0.14), ell(cx + d * s * 0.44, base - s * 0.56, s * 0.15, s * 0.12),
                poly([(cx + d * s * 0.36, base - s * 0.64), (cx + d * s * 0.42, base - s * 0.80), (cx + d * s * 0.48, base - s * 0.64)]),
                ell(cx + d * s * 0.60, base - s * 0.52, s * 0.09, s * 0.06),
                line([(cx - d * s * 0.40, base - s * 0.44), (cx - d * s * 0.56, base - s * 0.62), (cx - d * s * 0.48, base - s * 0.70)], s * 0.08)),
      col, bv=0.008, gl=0.3, sh=0.3)
    D(cv, ell(cx + d * s * 0.47, base - s * 0.59, s * 0.025), '#101010')


def spruce(cv, cx, base, h, col='#2a5a3a', snow=SNOW):
    S(cv, rect(cx - h * 0.04, base - h * 0.15, cx + h * 0.04, base), '#4a3424', bv=0.004, sh=0.2)
    for i in range(3):
        y1 = base - h * (0.12 + 0.26 * i)
        w = h * (0.32 - 0.08 * i)
        S(cv, poly([(cx - w, y1), (cx, y1 - h * 0.42), (cx + w, y1)]), col, bv=0.008, gl=0.2, sh=0.3)
        D(cv, poly([(cx - w * 0.55, y1 - h * 0.18), (cx, y1 - h * 0.42), (cx + w * 0.55, y1 - h * 0.18), (cx, y1 - h * 0.26)]), snow)


def eagle(cv, cx, cy, s, col=GOLD):
    """A small heraldic spread eagle."""
    m = union(ell(cx, cy, s * 0.12, s * 0.26), ell(cx, cy - s * 0.30, s * 0.09),
              poly([(cx - s * 0.08, cy - s * 0.12), (cx - s * 0.48, cy - s * 0.36), (cx - s * 0.40, cy - s * 0.06), (cx - s * 0.46, cy + s * 0.04), (cx - s * 0.10, cy + s * 0.06)]),
              poly([(cx + s * 0.08, cy - s * 0.12), (cx + s * 0.48, cy - s * 0.36), (cx + s * 0.40, cy - s * 0.06), (cx + s * 0.46, cy + s * 0.04), (cx + s * 0.10, cy + s * 0.06)]),
              poly([(cx - s * 0.14, cy + s * 0.44), (cx, cy + s * 0.18), (cx + s * 0.14, cy + s * 0.44)]))
    S(cv, m, col, bv=0.006, gl=0.8, sh=0.3)


def bunting(cv, x0, x1, y, sag, cols, n=7):
    pts = [(x0 + (x1 - x0) * t, y + sag * 4 * t * (1 - t)) for t in np.linspace(0, 1, 24)]
    thin(cv, line(pts, mw(0.008, 0.003)), '#f4ecd8', sh=0.1)
    for i in range(n):
        t = (i + 0.5) / n
        x, yy = x0 + (x1 - x0) * t, y + sag * 4 * t * (1 - t)
        S(cv, poly([(x - 0.032, yy), (x + 0.032, yy), (x, yy + 0.07)]), cols[i % len(cols)], bv=0.006, gl=0.4, sh=0.25)


# ---------------------------------------------------------------------------------------------------- the thirty
@tradition('RW', '#5a6270')
def hz_promo_tradition_sword(cv):
    gun(cv, (0.24, 0.74), (0.74, 0.24), 0.05)
    gun(cv, (0.76, 0.74), (0.26, 0.24), 0.05)
    spear(cv, 0.5, 0.46, 0.64, ang=0, kind='pike', head='#e8ecf0', shaft='#8a6238')
    drum(cv, 0.5, 0.70, 0.24)


@tradition('RP', '#8a1e1a')
def hz_promo_tradition_powder(cv):
    S(cv, union(rect(0.18, 0.62, 0.80, 0.70), rect(0.22, 0.70, 0.30, 0.76), rect(0.66, 0.70, 0.74, 0.76)), '#7a5430', bv=0.01, gl=0.3, sh=0.45)
    c = cannon(cv, 0.44, 0.50, 0.40, d=1, kind='bombard', metal='#b8863a', ang=8)
    mx, my = c['muzzle']
    puffs(cv, [(mx + 0.07, my - 0.03, 0.07), (mx + 0.13, my - 0.08, 0.06), (mx + 0.06, my - 0.11, 0.05)], '#f2f0ea', a=0.95, soft=1.5)


@tradition('RH', '#c8a03a')
def hz_promo_tradition_saddle(cv):
    A = horse(cv, 0.53, 0.83, 0.42, d=1, col='#8a5430', legs='gallop', head='fwd', tail='flow')
    sx, sy = A['back']
    rs = 0.38
    P = person(cv, sx + 0.005, sy + rs * 0.40, rs, d=-1, coat='#2a4a8a', legs='#5a3a22', head='cap', headc='#c8281e', wang=70,
               pose=dict(h=(0.04, 0.92), n=(0.02, 0.80), p=(0.0, 0.44), l1=[(-0.10, 0.28), (-0.06, 0.04)],
                         a1=[(0.08, 0.70), (0.06, 0.80)], a2=[(0.16, 0.74), (0.32, 0.76)]))
    bx, by = P['a2'][1]
    hx, hy = P['a1'][1]
    bowpts = bez((bx + 0.04, by - 0.15), (bx - 0.06, by), (bx + 0.04, by + 0.15), 14)
    thin(cv, lines([((bx + 0.04, by - 0.15), (hx, hy)), ((bx + 0.04, by + 0.15), (hx, hy))], mw(0.007, 0.003)), '#f4ecd8', sh=0, ol=0.2)
    S(cv, taper(bowpts, 0.024, 0.024), '#3a200e', bv=0.004, gl=0.5, sh=0.3)
    thin(cv, line([(hx, hy), (bx - 0.08, by)], mw(0.010, 0.004)), '#f0e4c8', sh=0.1)


@tradition('RC', '#4a1e6a')
def hz_promo_tradition_crown(cv):
    spear(cv, 0.5, 0.44, 0.70, ang=38, kind='halberd', head='#d8dce2', shaft='#6a4a2a')
    spear(cv, 0.5, 0.44, 0.70, ang=-38, kind='halberd', head='#d8dce2', shaft='#6a4a2a')
    S(cv, rrect(0.24, 0.58, 0.76, 0.74, 0.07), vgrad('#d83a3a', '#7a1414', 0.58, 0.74), bv=0.04, gl=0.5, sh=0.45)
    for x in (0.24, 0.76):
        S(cv, union(ell(x, 0.74, 0.025), poly([(x - 0.02, 0.75), (x + 0.02, 0.75), (x, 0.80)])), GOLD, bv=0.006, gl=0.7, sh=0.2)
    crown(cv, 0.5, 0.47, 0.40)


@tradition('RF', '#a8502e')
def hz_promo_tradition_forum(cv):
    for i, x in enumerate(np.linspace(0.22, 0.78, 7)):
        y = 0.76 - 0.03 * (i % 2)
        S(cv, union(ell(x, y, 0.035), ell(x, y + 0.06, 0.055, 0.035)), ('#3a2a20', '#5a3a2a', '#2a2a30')[i % 3], bv=0.008, gl=0.3, sh=0.3)
    S(cv, poly([(0.28, 0.68), (0.34, 0.52), (0.66, 0.52), (0.72, 0.68)]), vgrad('#efe2c8', '#a89068', 0.52, 0.68), bv=0.012, gl=0.3, sh=0.45)
    D(cv, rect(0.34, 0.52, 0.66, 0.55), '#fff6e0')
    hand(cv, 0.5, 0.36, 0.36, skin=SKINS[1])


@tradition('RM', '#b07a2a')
def hz_promo_tradition_trek(cv):
    dm = disc()
    S(cv, union(ell(0.30, 0.66, 0.30, 0.08), ell(0.74, 0.64, 0.26, 0.07)) * dm * band(0, 0.70), '#8a9a4a', bv=0.02, gl=0.1, sh=0.1, ol=0.2)
    cv.over('#d8b878', poly([(0.20, 0.80), (0.46, 0.66), (0.56, 0.66), (0.62, 0.80)]) * dm)
    S(cv, poly([(0.26, 0.62), (0.76, 0.62), (0.74, 0.66), (0.28, 0.66)]), '#7a4a24', bv=0.008, gl=0.3, sh=0.4)
    bon = union(ell(0.51, 0.62, 0.25, 0.22) * band(0, 0.62), rect(0.26, 0.55, 0.76, 0.62))
    S(cv, bon, vgrad('#fffaf0', '#c8bea8', 0.40, 0.62), bv=0.03, gl=0.4, sh=0.4)
    cv.mul(lines([((x, 0.41 + 0.04 * abs(x - 0.51) * 8), (x, 0.62)) for x in (0.36, 0.46, 0.56, 0.66)], mw(0.008, 0.003)) * bon, 0.25)
    for x, r in ((0.33, 0.085), (0.67, 0.10)):
        wheel(cv, x, 0.70 - (r - 0.085), r, col='#5a3a1c', spokes=10)


@tradition('RG', '#6a4424')
def hz_promo_tradition_guild(cv):
    shield(cv, 0.5, 0.52, 0.42, col='#2a5a8a', rim=GOLD)
    sq = poly(tp([(-0.30, -0.36), (-0.22, -0.36), (-0.22, 0.24), (0.34, 0.24), (0.34, 0.32), (-0.30, 0.32)], 0.5, 0.50, 0.70, -40))
    S(cv, sq, '#d8dce2', bv=0.008, gl=0.8, sh=0.45)
    cv.over('#3a3a40', lines([(p, q) for p, q in [(tp([(-0.30, -0.28 + 0.1 * i)], 0.5, 0.5, 0.7, -40)[0], tp([(-0.26, -0.28 + 0.1 * i)], 0.5, 0.5, 0.7, -40)[0]) for i in range(6)]], mw(0.006, 0.0025)) * 0.7)
    S(cv, rot(rect(0.485, 0.32, 0.515, 0.80), 40, 0.5, 0.56), '#a8783a', bv=0.006, gl=0.3, sh=0.4)
    S(cv, rot(rrect(0.40, 0.24, 0.60, 0.36, 0.03), 40, 0.5, 0.56), '#8a5a2a', bv=0.02, gl=0.4, sh=0.45)


@tradition('RB', '#1a8a8a')
def hz_promo_tradition_bazaar(cv):
    wall = '#f0e2c4'
    for x, r in ((0.30, 0.08), (0.70, 0.08), (0.5, 0.12)):
        S(cv, ell(x, 0.40, r, r * 1.05) * band(0, 0.40), vgrad('#5ac8c0', '#1a6a6a', 0.40 - r, 0.40), bv=0.02, gl=0.6, sh=0.3)
        S(cv, ell(x, 0.40 - r * 1.05 - 0.012, 0.012), GOLD, bv=0.004, gl=0.8, sh=0)
    gate = sub(rect(0.22, 0.40, 0.78, 0.78), union(rect(0.38, 0.52, 0.62, 0.79), ell(0.5, 0.52, 0.12, 0.10)))
    S(cv, gate, vgrad(wall, '#b89a6a', 0.4, 0.78), bv=0.012, gl=0.25, sh=0.4)
    cv.over('#2a1a10', union(rect(0.38, 0.52, 0.62, 0.78), ell(0.5, 0.52, 0.12, 0.10)) * 0.85)
    D(cv, union(rect(0.22, 0.40, 0.78, 0.43), *[rect(x - 0.015, 0.48, x + 0.015, 0.60) for x in (0.28, 0.72)]), '#2a7a8a')
    for x, l in ((0.43, 0.12), (0.57, 0.12), (0.5, 0.18)):
        thin(cv, line([(x, 0.44), (x, 0.44 + l)], mw(0.006, 0.0025)), '#c8a040', sh=0)
        glowdot(cv, x, 0.46 + l, 0.022, '#ffc850', 1.0)


@tradition('RU', '#a8804a')
def hz_promo_tradition_courier(cv):
    horse(cv, 0.50, 0.62, 0.46, d=1, col='#2e2018', shade='#1a120c', legs='gallop', head='fwd', tail='flow', bridle=None)
    S(cv, rrect(0.30, 0.46, 0.70, 0.74, 0.045), vgrad('#c0803e', '#6a3e1c', 0.46, 0.74), bv=0.022, gl=0.4, sh=0.6)
    S(cv, poly([(0.30, 0.47), (0.70, 0.47), (0.68, 0.58), (0.50, 0.65), (0.32, 0.58)]), '#9a6030', bv=0.016, gl=0.45, sh=0.35)
    cv.over('#f0d8a8', line([(0.33, 0.50), (0.67, 0.50)], mw(0.006, 0.0025)) * 0.6)
    S(cv, ell(0.50, 0.64, 0.055), '#c81e1e', bv=0.016, gl=0.75, sh=0.3)
    D(cv, ring(0.50, 0.64, 0.03, 0.03, mw(0.008, 0.003)), '#7a0e0e')


@tradition('RJ', '#14286a')
def hz_promo_tradition_jewel(cv):
    S(cv, poly([(0.42, 0.13), (0.58, 0.13), (0.56, 0.30), (0.44, 0.30)]), '#141418', bv=0.006, gl=0.4, sh=0.3)
    D(cv, union(rect(0.455, 0.13, 0.47, 0.30), rect(0.53, 0.13, 0.545, 0.30)), '#3a3a44')
    cx, cy = 0.5, 0.52
    for a in (0, 90, 180, 270):
        outer = poly(tp([(0.0, -0.02), (-0.13, -0.29), (0.13, -0.29)], cx, cy, 1.0, a))
        inner = poly(tp([(0.0, -0.06), (-0.095, -0.265), (0.095, -0.265)], cx, cy, 1.0, a))
        S(cv, outer, GOLD, bv=0.01, gl=0.8, sh=0.45)
        S(cv, inner, vgrad('#5a9aff', '#10308a', cy - 0.3, cy + 0.3), bv=0.016, gl=0.9, sh=0, ol=0.3)
    for a in (45, 135, 225, 315):
        ex, ey = cx + 0.20 * math.cos(math.radians(a)), cy + 0.20 * math.sin(math.radians(a))
        eagle(cv, ex, ey, 0.14)
    S(cv, ell(cx, cy, 0.07), '#f4f0e8', bv=0.014, gl=0.8, sh=0.2)
    S(cv, ring(cx, cy, 0.07, 0.07, 0.014), GOLD, bv=0.004, gl=0.8, sh=0)


@tradition('RK', '#8a8458')
def hz_promo_tradition_kiln(cv):
    # a steel armour plate, its right part cut away to show the mosaic of white ceramic tiles inside
    plate = rot(rrect(0.18, 0.30, 0.82, 0.72, 0.05), 8, 0.5, 0.51)
    S(cv, plate, '#d8c070', bv=0.02, gl=0.3, sh=0.55)                     # the backing
    tiles = Z()
    for j in range(5):
        for i in range(6):
            x = 0.40 + i * 0.078 + (0.039 if j % 2 else 0)
            y = 0.32 + j * 0.088
            tiles = union(tiles, regpoly(x, y, 0.040, 6, rot=math.pi / 6))
    tiles = tiles * plate
    S(cv, tiles, vgrad('#ffffff', '#d8d8d0', 0.3, 0.72), bv=0.01, gl=0.85, sh=0.2, ol=0.5)
    cut = poly([(0.10, 0.20), (0.50, 0.20), (0.44, 0.36), (0.52, 0.46), (0.42, 0.58), (0.50, 0.70), (0.44, 0.82), (0.10, 0.82)])
    S(cv, plate * cut, vgrad('#e0e4ea', '#6a7078', 0.30, 0.72), bv=0.02, gl=0.85, sh=0.4)
    cv.add('#ffffff', line([(0.24, 0.36), (0.40, 0.38)], mw(0.012, 0.005)) * 0.4)
    for x, y in ((0.24, 0.34), (0.24, 0.66), (0.40, 0.36)):
        S(cv, ell(x, y + 0.02 * (x - 0.24) * 4, 0.014), '#5a6068', bv=0.004, gl=0.7, sh=0.1)


@tradition('RO', '#2a5a8a')
def hz_promo_tradition_harbor(cv):
    dm = disc()
    cv.over(vgrad('#3a7ab8', '#1a3a6a', 0.44, 0.8), rect(0.72, 0.44, 1, 1) * dm)
    dock = sub(rect(0.0, 0.44, 0.72, 1), poly([(0.16, 0.44), (0.66, 0.44), (0.62, 0.74), (0.20, 0.74)]))
    S(cv, dock * dm, vgrad('#c8c0ae', '#7a7262', 0.44, 0.9), bv=0.01, gl=0.2, sh=0.3)
    cv.over('#5a5446', lines([((0.18 - 0.012 * k, 0.48 + 0.07 * k), (0.645 + 0.012 * k, 0.48 + 0.07 * k)) for k in range(4)], mw(0.006, 0.0025)) * dock * dm * 0.6)
    S(cv, rect(0.66, 0.40, 0.74, 0.76), '#4a4e56', bv=0.008, gl=0.5, sh=0.3)
    for x in (0.30, 0.40, 0.50):
        S(cv, rect(x - 0.03, 0.68, x + 0.03, 0.74), '#6a4a2a', bv=0.004, sh=0.2)
    hull = poly([(0.18, 0.40), (0.62, 0.40), (0.56, 0.60), (0.44, 0.68), (0.26, 0.68), (0.22, 0.58)])
    S(cv, hull, vgrad('#2a2a30', '#8a2a1e', 0.4, 0.68), bv=0.016, gl=0.5, sh=0.4)
    D(cv, rect(0.18, 0.40, 0.62, 0.43) * hull, '#e8e4d8')
    S(cv, rect(0.30, 0.30, 0.48, 0.40), '#f2efe8', bv=0.006, gl=0.3, sh=0.3)
    S(cv, poly([(0.37, 0.30), (0.42, 0.30), (0.43, 0.20), (0.38, 0.20)]), '#c8342a', bv=0.006, gl=0.4, sh=0.3)


@tradition('RD', '#b8687a')
def hz_promo_tradition_cradle(cv):
    wood = '#9a6434'
    S(cv, arc(0.5, 0.56, 0.30, 0.20, 50, 130, 0.035), darken(wood, 0.15), bv=0.01, gl=0.4, sh=0.45)
    box = poly([(0.24, 0.48), (0.78, 0.48), (0.72, 0.70), (0.30, 0.70)])
    S(cv, box, vgrad(lighten(wood, 0.15), darken(wood, 0.25), 0.48, 0.70), bv=0.014, gl=0.35, sh=0.45)
    cv.over(darken(wood, 0.4), lines([((x, 0.52), (x + (0.5 - x) * 0.1, 0.68)) for x in np.arange(0.36, 0.72, 0.06)], mw(0.008, 0.003)) * box * 0.5)
    blanket = union(ell(0.54, 0.48, 0.22, 0.07), rect(0.34, 0.47, 0.76, 0.54))
    S(cv, blanket, '#fbf9f2', bv=0.016, gl=0.4, sh=0.3)
    cv.over('#c83a4a', lines([((x - 0.012, 0.50 - 0.012), (x + 0.012, 0.50 + 0.012)) for x in np.arange(0.40, 0.74, 0.05)] +
                             [((x - 0.012, 0.50 + 0.012), (x + 0.012, 0.50 - 0.012)) for x in np.arange(0.40, 0.74, 0.05)], mw(0.007, 0.003)) * blanket * 0.85)
    hood = sub(ell(0.32, 0.50, 0.14, 0.20), union(band(0.50, 2), rect(0.32, -1, 2, 2)))
    S(cv, union(hood, rect(0.18, 0.46, 0.32, 0.50)), vgrad(lighten(wood, 0.1), darken(wood, 0.2), 0.3, 0.5), bv=0.016, gl=0.4, sh=0.4)
    S(cv, ell(0.36, 0.47, 0.05, 0.045), SKINS[0], bv=0.012, gl=0.3, sh=0.2)
    glowdot(cv, 0.62, 0.27, 0.03, '#fff0a0', 0.8)
    S(cv, star(0.62, 0.27, 0.075, 5, 0.45), GOLD, bv=0.01, gl=0.8, sh=0.3)


@tradition('RA', '#9aa0a8')
def hz_promo_tradition_alms(cv):
    # art fix pass: a neutral sign of giving (no cross, no flag) - an open hand letting a coin fall into a bronze alms bowl
    dm = disc()
    cv.over(vgrad('#b8bec6', '#7a828c', 0.70, 0.86), band(0.72, 1) * dm)
    S(cv, ell(0.5, 0.735, 0.20, 0.03) * dm, '#6a7078', bv=0.004, sh=0, ol=0)
    bowl = union(ell(0.50, 0.56, 0.25, 0.18) * band(0.56, 9), rect(0.25, 0.535, 0.75, 0.565))
    S(cv, bowl, vgrad('#e0a858', '#5a3412', 0.54, 0.74), bv=0.03, gl=0.75, sh=0.45)
    S(cv, ell(0.50, 0.55, 0.245, 0.045), '#3a200c', bv=0.006, gl=0.2, sh=0, depth=-0.6)
    for x, y in ((0.40, 0.555), (0.50, 0.548), (0.59, 0.556)):
        S(cv, ell(x, y, 0.05, 0.019), vgrad('#fff0a0', '#b88a20', y - 0.02, y + 0.02), bv=0.004, gl=0.8, sh=0.1)
    cx, cy, a = 0.61, 0.31, 24                                               # the hand, palm down, fingers open
    sk = SKINS[1]
    sleeve = rot(rect(cx - 0.065, cy - 0.20, cx + 0.065, cy - 0.03), a, cx, cy)
    S(cv, sleeve * dm, vgrad('#4a6aa8', '#22345a', cy - 0.2, cy), bv=0.016, gl=0.4, sh=0.35)
    palm = rrect(cx - 0.075, cy - 0.05, cx + 0.075, cy + 0.07, 0.04)
    fingers = union(*[rrect(cx - 0.062 + i * 0.041 - 0.017, cy + 0.03, cx - 0.062 + i * 0.041 + 0.017, cy + 0.15 - abs(i - 1.5) * 0.02, 0.017) for i in range(4)])
    thumb = rot(rrect(cx - 0.11, cy - 0.01, cx - 0.04, cy + 0.03, 0.02), -40, cx - 0.06, cy + 0.01)
    S(cv, rot(union(palm, fingers, thumb), a, cx, cy), sk, bv=0.02, gl=0.35, sh=0.4)
    S(cv, rot(rect(cx - 0.075, cy - 0.07, cx + 0.075, cy - 0.035), a, cx, cy), '#f2ece0', bv=0.008, gl=0.3, sh=0.2)   # cuff
    cv.over('#fff4c0', lines([((0.50, 0.36), (0.50, 0.42)), ((0.47, 0.37), (0.47, 0.41))], mw(0.006, 0.0025)) * 0.5)
    S(cv, ell(0.475, 0.455, 0.040, 0.048), vgrad('#fff4b0', '#c8961e', 0.42, 0.50), bv=0.006, gl=0.9, sh=0.2)        # the falling coin


@tradition('RT', '#1e4a2a')
def hz_promo_tradition_tomb(cv):
    dm = disc()
    cv.over(vgrad('#4a8a3a', '#2a5a2a', 0.56, 0.86), band(0.58, 1) * dm)
    for x, y, s in ((0.24, 0.56, 0.08), (0.36, 0.56, 0.08), (0.64, 0.56, 0.08), (0.76, 0.56, 0.08)):
        S(cv, union(rect(x - s * 0.4, y - s * 0.8, x + s * 0.4, y), ell(x, y - s * 0.8, s * 0.4, s * 0.25)), '#d8d8d0', bv=0.006, gl=0.3, sh=0.3)
    S(cv, union(rect(0.38, 0.40, 0.62, 0.76), ell(0.5, 0.40, 0.12, 0.08)), vgrad('#ffffff', '#c8c8c0', 0.32, 0.76), bv=0.016, gl=0.4, sh=0.45)
    D(cv, union(rect(0.49, 0.42, 0.51, 0.54), rect(0.46, 0.45, 0.54, 0.47)), '#8a8a84', depth=-1)
    cv.over('#9a9a92', lines([((0.43, y), (0.57, y)) for y in (0.60, 0.64, 0.68)], mw(0.006, 0.0025)) * 0.7)


@tradition('RE', '#e0701a')
def hz_promo_tradition_feast(cv):
    S(cv, union(ell(0.5, 0.66, 0.26, 0.06), rect(0.24, 0.66, 0.76, 0.76), ell(0.5, 0.76, 0.26, 0.06)), vgrad('#b04a2a', '#6a2414', 0.66, 0.82), bv=0.012, gl=0.3, sh=0.45)
    S(cv, ell(0.5, 0.66, 0.26, 0.06), '#e8c07a', bv=0.01, gl=0.4, sh=0)
    for x in (0.28, 0.72):
        thin(cv, line([(x, 0.66), (x, 0.30)], mw(0.016, 0.006)), '#6a4a2a', sh=0.2)
    cols = ('#e83a3a', '#2a8ae8', '#f2d03a', '#3ab84a', '#f2f2f2')
    bunting(cv, 0.18, 0.82, 0.30, 0.10, cols, n=7)
    bunting(cv, 0.24, 0.76, 0.44, 0.06, cols[2:] + cols[:2], n=5)
    for x in (0.38, 0.62):
        glowdot(cv, x, 0.56, 0.02, '#ffe08a', 0.8)


@tradition('RL', '#d8c08a')
def hz_promo_tradition_tongue(cv):
    for ang, x, vert in ((26, 0.40, False), (-26, 0.60, True)):
        w, h = 0.24, 0.40
        m = rot(rect(x - w / 2, 0.30, x + w / 2, 0.70), ang, x, 0.5)
        S(cv, m, '#f4ead0', bv=0.012, gl=0.3, sh=0.45)
        for yy in (0.30, 0.70):
            S(cv, rot(rrect(x - w * 0.6, yy - 0.025, x + w * 0.6, yy + 0.025, 0.02), ang, x, 0.5), '#d8c49a', bv=0.01, gl=0.4, sh=0.3)
        if vert:
            segs = [((x - 0.07 + 0.045 * i, 0.36 + 0.06 * j), (x - 0.07 + 0.045 * i, 0.40 + 0.06 * j)) for i in range(4) for j in range(5)]
            segs += [((x - 0.085 + 0.045 * i, 0.38 + 0.06 * j), (x - 0.055 + 0.045 * i, 0.38 + 0.06 * j)) for i in range(4) for j in range(5)]
            cv.over('#1a1a1a', rot(lines(segs, mw(0.009, 0.0035)), ang, x, 0.5) * 0.8)
        else:
            cv.over('#7a2a1a', rot(lines([((x - 0.09, y), (x + 0.07 - 0.03 * (i % 2), y)) for i, y in enumerate(np.arange(0.36, 0.66, 0.045))], mw(0.009, 0.0035)), ang, x, 0.5) * 0.8)
    quill(cv, 0.52, 0.56, 0.42, ang=-20, ink=False)


@tradition('RY', '#8a8478')
def hz_promo_tradition_street(cv):
    S(cv, rect(0.22, 0.22, 0.78, 0.78), '#c8bca0', bv=0.01, gl=0.2, sh=0.45)
    blocks = []
    for i in range(4):
        for j in range(4):
            x0, y0 = 0.25 + i * 0.1325, 0.25 + j * 0.1325
            if i in (1, 2) and j in (1, 2):
                continue
            blocks.append(rect(x0, y0, x0 + 0.105, y0 + 0.105))
    S(cv, union(*blocks), vgrad('#b0583a', '#7a3a24', 0.22, 0.78), bv=0.008, gl=0.3, sh=0.2)
    S(cv, rect(0.395, 0.395, 0.605, 0.605), '#eee6d2', bv=0.008, gl=0.3, sh=0.1, ol=0.3)
    S(cv, rect(0.46, 0.44, 0.54, 0.50), '#d8d0bc', bv=0.006, gl=0.4, sh=0.2)
    for x, y in ((0.43, 0.56), (0.57, 0.56)):
        S(cv, ell(x, y, 0.02), '#4a8a3a', bv=0.004, sh=0.1)
    S(cv, sub(rect(0.20, 0.20, 0.80, 0.80), rect(0.235, 0.235, 0.765, 0.765)), '#8a8478', bv=0.006, gl=0.3, sh=0.3)


@tradition('RN', '#4a5a7a')
def hz_promo_tradition_net(cv):
    dm = disc()
    cv.over(vgrad('#3a6a9a', '#1a3a5a', 0.66, 0.86), band(0.68, 1) * dm)
    S(cv, poly([(0.14, 0.66), (0.72, 0.66), (0.66, 0.76), (0.20, 0.76)]) * dm, '#7a2a1e', bv=0.01, gl=0.3, sh=0.3)
    thin(cv, line([(0.34, 0.66), (0.34, 0.20)], mw(0.02, 0.008)), '#6a4a2a', sh=0.3)
    thin(cv, line([(0.34, 0.28), (0.70, 0.46)], mw(0.014, 0.006)), '#6a4a2a', sh=0.3)
    net = poly([(0.40, 0.30), (0.70, 0.46), (0.72, 0.58), (0.60, 0.68), (0.46, 0.62), (0.40, 0.46)])
    cv.over('#c8b890', net * 0.25)
    segs = [((0.38 + 0.05 * i, 0.26), (0.38 + 0.05 * i - 0.14, 0.72)) for i in range(9)] + [((0.30 + 0.05 * i, 0.26), (0.30 + 0.05 * i + 0.14, 0.72)) for i in range(9)]
    cv.over('#e8dcb8', lines(segs, mw(0.008, 0.003)) * net)
    for x, y in ((0.54, 0.58), (0.62, 0.55), (0.58, 0.63)):
        fish(cv, x, y, 0.10, col='#b8c8d0', d=1 if x < 0.6 else -1)
    S(cv, poly([(0.34, 0.20), (0.46, 0.225), (0.34, 0.25)]), '#d83a2a', bv=0.004, gl=0.3, sh=0.2)


@tradition('RZ', '#141e48')
def hz_promo_tradition_dome(cv):
    for x, y, r in ((0.26, 0.28, 0.022), (0.40, 0.22, 0.028), (0.74, 0.30, 0.022)):
        glowdot(cv, x, y, r, '#fff6d0', 1.0)
        S(cv, star(x, y, r * 2.2, 4, 0.3), '#ffffff', bv=0.002, gl=0.5, sh=0, ol=0.2)
    dm = disc()
    S(cv, poly([(0.46, 0.60), (0.64, 0.60), (0.86, 0.80), (0.70, 0.80)]) * dm, '#7a8088', bv=0.01, gl=0.5, sh=0.3)    # the wing toward us
    fus = union(rrect(0.16, 0.48, 1.0, 0.64, 0.08), ell(0.18, 0.56, 0.08, 0.08))
    S(cv, fus * dm, vgrad('#d8dce2', '#6a707a', 0.48, 0.64), bv=0.02, gl=0.7, sh=0.35)
    D(cv, union(poly([(0.13, 0.535), (0.22, 0.51), (0.24, 0.545), (0.14, 0.55)]), rect(0.26, 0.52, 0.29, 0.54), rect(0.31, 0.52, 0.34, 0.54)), '#1a2a40')
    S(cv, union(rrect(0.60, 0.66, 0.72, 0.72, 0.02)), '#5a6068', bv=0.008, gl=0.5, sh=0.3)
    S(cv, ell(0.58, 0.69, 0.012, 0.06), '#2a2a2a', bv=0.003, sh=0)
    dome = ell(0.56, 0.48, 0.11, 0.10) * band(0, 0.485)
    S(cv, dome, vgrad('#dff2ff', '#4a7aa8', 0.38, 0.48), bv=0.03, gl=0.95, sh=0.3, ol=0.4)
    cv.add('#ffffff', arc(0.54, 0.47, 0.06, 0.06, 200, 260, mw(0.014, 0.006)) * 0.85)


@tradition('RX', '#e8e8e4')
def hz_promo_tradition_helix(cv):
    vial = union(rrect(0.43, 0.30, 0.57, 0.78, 0.07))
    S(cv, vial, vgrad('#eef8ff', '#a8c8d8', 0.3, 0.78), bv=0.02, gl=0.95, sh=0.4, ol=0.45)
    cv.over('#5ab8e8', rrect(0.445, 0.58, 0.555, 0.765, 0.055) * 0.7)
    S(cv, rect(0.42, 0.24, 0.58, 0.31), '#8a6a4a', bv=0.008, gl=0.4, sh=0.3)
    ts = np.linspace(0, 3 * math.pi, 60)
    for ph, col in ((0, '#d8281e'), (math.pi, GOLD)):
        pts = [(0.5 + 0.17 * math.sin(t + ph), 0.26 + 0.52 * t / (3 * math.pi)) for t in ts]
        for i in range(len(pts) - 1):
            front = math.cos(ts[i] + ph) > 0
            if not front:
                cv.over(darken(col, 0.4), line(pts[i:i + 2], mw(0.03, 0.012)))
        for i in range(len(pts) - 1):
            if math.cos(ts[i] + ph) > 0:
                S(cv, line(pts[i:i + 2], mw(0.034, 0.014)), col, bv=0.006, gl=0.7, sh=0, ol=0.3)


@tradition('RR', '#2e3034')
def hz_promo_tradition_gear(cv):
    for (x, y, s, t, c) in ((0.38, 0.40, 0.34, 10, BRASS), (0.64, 0.50, 0.28, 8, '#c89a3a'), (0.42, 0.68, 0.22, 7, '#b8883a')):
        gear(cv, x, y, s, col=c, teeth=t, hole=0.3)
    S(cv, rot(rect(0.235, 0.385, 0.27, 0.42), 0, 0.25, 0.4), '#ffe060', bv=0.006, gl=0.9, sh=0)
    glowdot(cv, 0.25, 0.40, 0.012, '#fff6b0', 0.7)


@tradition('RV', '#8a6a44')
def hz_promo_tradition_screen(cv):
    dm = disc()
    cols = ('#8a9a4a', '#c8a85a', '#6a8a3a', '#b89a4a', '#9aaa5a', '#7a6a3a')
    for i in range(6):
        for j in range(3):
            x0 = 0.04 + i * 0.16 - j * 0.05
            m = poly([(x0, 0.64 + j * 0.06), (x0 + 0.16, 0.64 + j * 0.06), (x0 + 0.14, 0.70 + j * 0.06), (x0 - 0.02, 0.70 + j * 0.06)])
            cv.over(cols[(i + 2 * j) % 6], m * dm)
    cv.over('#5a4a2a', lines([((0.0, 0.64 + 0.06 * j), (1.0, 0.64 + 0.06 * j)) for j in range(4)], mw(0.006, 0.0025)) * dm * band(0.6, 1) * 0.5)
    S(cv, ell(0.5, 0.28, 0.15, 0.16), vgrad('#f2e2b8', '#a8783a', 0.12, 0.44), bv=0.04, gl=0.5, sh=0.35)
    cv.over('#7a5a2a', lines([((0.5, 0.12), (0.5, 0.44)), ((0.42, 0.14), (0.40, 0.42)), ((0.58, 0.14), (0.60, 0.42))], mw(0.006, 0.0025)) * ell(0.5, 0.28, 0.15, 0.16) * 0.6)
    thin(cv, lines([((0.39, 0.38), (0.45, 0.50)), ((0.61, 0.38), (0.55, 0.50))], mw(0.006, 0.0025)), '#4a3a2a', sh=0)
    S(cv, rrect(0.42, 0.48, 0.58, 0.60, 0.012), '#3a2a1e', bv=0.008, gl=0.4, sh=0.4)
    S(cv, ell(0.5, 0.56, 0.035), '#1a1a20', bv=0.006, gl=0.9, sh=0)
    D(cv, ell(0.5, 0.56, 0.02), '#6a8ab8')


@tradition('RQ', '#7ab0d0')
def hz_promo_tradition_quest(cv):
    dm = disc()
    cv.glow(ell(0.74, 0.56, 0.06), '#ffe0a0', 0.08, 0.8)
    S(cv, ell(0.74, 0.58, 0.07) * band(0, 0.58), '#ffd890', bv=0.01, gl=0.6, sh=0, ol=0.2)
    cv.over(vgrad('#ffffff', '#c8e0f0', 0.58, 0.86), band(0.58, 1) * dm)
    cv.over('#9ac0d8', lines([((0.1, 0.66), (0.5, 0.64)), ((0.4, 0.74), (0.9, 0.72))], mw(0.008, 0.003)) * dm * 0.6)
    for i, x in enumerate((0.60, 0.70)):
        dog(cv, x, 0.70 - 0.01 * i, 0.13, d=1, col='#5a5048' if i else '#3a3430')
    thin(cv, line([(0.46, 0.66), (0.56, 0.64)], mw(0.006, 0.0025)), '#2a2a2a', sh=0)
    S(cv, union(rect(0.22, 0.58, 0.48, 0.66), rrect(0.20, 0.66, 0.50, 0.69, 0.01)), '#8a5a2e', bv=0.008, gl=0.3, sh=0.4)
    S(cv, rrect(0.24, 0.50, 0.44, 0.60, 0.02), '#4a5a3a', bv=0.012, gl=0.3, sh=0.3)
    thin(cv, line([(0.26, 0.58), (0.26, 0.30)], mw(0.012, 0.005)), '#4a3a2a', sh=0.2)
    S(cv, poly([(0.26, 0.30), (0.38, 0.33), (0.26, 0.37)]), '#c8281e', bv=0.004, gl=0.3, sh=0.2)


@tradition('LB', '#4a2a6a')
def hz_promo_tradition_beacon(cv):
    cv.add('#fff2a0', blur(poly([(0.52, 0.42), (0.92, 0.26), (0.92, 0.56)]), 0.02) * disc() * 0.55)
    S(cv, poly([(0.30, 0.30), (0.5, 0.18), (0.70, 0.30)]), '#2a2a30', bv=0.01, gl=0.5, sh=0.3)
    S(cv, ell(0.5, 0.17, 0.025), GOLD, bv=0.004, gl=0.8, sh=0.1)
    glass = rect(0.34, 0.30, 0.66, 0.58)
    S(cv, glass, vgrad('#fff8d0', '#e8b040', 0.30, 0.58), bv=0.01, gl=0.9, sh=0.3, ol=0.4)
    cv.glow(ell(0.5, 0.44, 0.08), '#fff6c0', 0.05, 0.9)
    cv.over('#b07a1a', lines([((0.36, y), (0.64, y)) for y in np.arange(0.33, 0.57, 0.034)], mw(0.007, 0.003)) * glass * 0.55)
    for x in (0.34, 0.43, 0.57, 0.66):
        S(cv, rect(x - 0.008, 0.30, x + 0.008, 0.58), '#2a2a30', bv=0.003, sh=0)
    S(cv, rect(0.26, 0.58, 0.74, 0.62), '#3a3a40', bv=0.006, gl=0.5, sh=0.3)
    thin(cv, lines([((x, 0.62), (x, 0.68)) for x in np.arange(0.28, 0.74, 0.05)] + [((0.26, 0.66), (0.74, 0.66))], mw(0.007, 0.003)), '#2a2a30', sh=0)
    S(cv, poly([(0.34, 0.68), (0.66, 0.68), (0.70, 0.80), (0.30, 0.80)]), '#f2f0ea', bv=0.01, gl=0.3, sh=0.3)
    D(cv, rect(0.30, 0.72, 0.70, 0.75) * poly([(0.34, 0.68), (0.66, 0.68), (0.70, 0.80), (0.30, 0.80)]), '#c8342a')


@tradition('LF', '#8ab8d8')
def hz_promo_tradition_frost(cv):
    dm = disc()
    cv.over(vgrad('#ffffff', '#d8e8f2', 0.70, 0.86), band(0.72, 1) * dm)
    spruce(cv, 0.22, 0.76, 0.46)
    spruce(cv, 0.80, 0.74, 0.40)
    P = person(cv, 0.50, 0.74, 0.50, d=1, pose='walk', coat='#f4f6f8', legs='#e4e8ec', head='hood', headc='#f2f4f6')
    nx, ny = P['n']
    gun(cv, (nx - 0.10, ny + 0.16), (nx + 0.06, ny - 0.14), 0.03, stock='#6a4a2a')
    for ax in ('a1', 'a2'):
        hx, hy = P[ax][1]
        thin(cv, line([(hx, hy), (hx - 0.06, 0.76)], mw(0.008, 0.003)), '#3a3a40', sh=0)
    for fx, fy in (P['l1'][1], P['l2'][1]):
        thin(cv, line([(fx - 0.14, fy + 0.012), (fx + 0.16, fy + 0.006)], mw(0.014, 0.006)), '#6a4a2a', sh=0.2)


@tradition('LQ', '#0e4a4e')
def hz_promo_tradition_quantum(cv):
    # art fix pass (decisions 19 / 28: the tradition now goes to armour and aircraft, not ships): a lattice radar mast
    # with a curved dish sending three bright echo arcs out over a dark field
    dm = disc()
    cv.over(vgrad('#123a40', '#04161a', 0.64, 0.86), band(0.66, 1) * dm)                       # the dark field
    cv.over('#2a6a70', line([(0.10, 0.665), (0.90, 0.665)], mw(0.006, 0.0025)) * dm * 0.7)
    bx, top, base = 0.40, 0.44, 0.70                                                          # the lattice mast
    legs = [((bx - 0.09, base), (bx - 0.025, top)), ((bx + 0.09, base), (bx + 0.025, top))]
    pts = []
    for i in range(5):
        t0, t1 = i / 5.0, (i + 1) / 5.0
        xl0, xr0 = bx - 0.09 + 0.065 * t0, bx + 0.09 - 0.065 * t0
        xl1, xr1 = bx - 0.09 + 0.065 * t1, bx + 0.09 - 0.065 * t1
        y0, y1 = base - (base - top) * t0, base - (base - top) * t1
        pts += [((xl0, y0), (xr1, y1)), ((xr0, y0), (xl1, y1)), ((xl1, y1), (xr1, y1))]
    thin(cv, lines(pts, mw(0.007, 0.003)), '#a8b4bc', sh=0.15, ol=0.3)
    thin(cv, lines(legs, mw(0.013, 0.005)), '#d0d8de', sh=0.3, ol=0.4)
    S(cv, rect(bx - 0.04, top - 0.03, bx + 0.04, top + 0.005), '#5a646c', bv=0.006, gl=0.5, sh=0.3)     # the turntable
    dcx, dcy, r, a = bx + 0.01, top - 0.10, 0.15, -35                                          # the curved dish
    dish = rot(sub(ell(dcx, dcy, r, r * 0.55), shift(ell(dcx, dcy, r * 0.92, r * 0.42), 0.0, -r * 0.16)), a, dcx, dcy)
    S(cv, rot(ell(dcx, dcy, r, r * 0.55), a, dcx, dcy), rgrad(dcx - r * 0.3, dcy - r * 0.2, r * 1.6, '#ffffff', '#8a98a4'), bv=r * 0.2, gl=0.75, sh=0.35)
    D(cv, rot(ell(dcx + r * 0.04, dcy - r * 0.05, r * 0.82, r * 0.36), a, dcx, dcy), '#c4ced6')
    S(cv, dish, '#5a6670', bv=0.006, gl=0.3, sh=0)
    fa = math.radians(a)
    fx, fy = dcx + math.sin(-fa) * r * 0.62 + 0.02, dcy - math.cos(fa) * r * 0.62
    thin(cv, line([(dcx, dcy), (fx, fy)], mw(0.010, 0.004)), '#d8dee4', sh=0.1)
    glowdot(cv, fx, fy, 0.018, '#bff6ff', 0.9)
    for k, rr in enumerate((0.09, 0.15, 0.21)):                                                # three echo arcs
        m = arc(fx + 0.03, fy + 0.02, rr, rr, -62, 8, mw(0.024, 0.010)) * dm
        cv.glow(m, '#7fe8ff', 0.02, 0.8 - 0.15 * k)
        cv.over('#dffcff', m * (1.0 - 0.2 * k))


@tradition('LE', '#e8dcb8')
def hz_promo_tradition_ledger(cv):
    w, cx, cy = 0.62, 0.5, 0.52
    for k in (-1, 1):
        pg = poly([(cx, cy - 0.17), (cx + k * w / 2, cy - 0.20), (cx + k * w / 2, cy + 0.18), (cx, cy + 0.21)])
        S(cv, pg, '#fbf6e8', bv=0.01, gl=0.2, sh=0.4)
        cv.over('#4a7ab0', lines([((cx + k * 0.03, cy - 0.12 + i * 0.045), (cx + k * w * 0.46, cy - 0.145 + i * 0.045)) for i in range(7)], mw(0.006, 0.0025)) * pg * 0.6)
        cv.over('#c83a3a', lines([((cx + k * x, cy - 0.17), (cx + k * x, cy + 0.19)) for x in (0.12, 0.20)], mw(0.006, 0.0025)) * pg * 0.7)
    S(cv, rect(cx - w / 2 - 0.01, cy + 0.17, cx + w / 2 + 0.01, cy + 0.23), '#6a2a1e', bv=0.008, sh=0.3)
    D(cv, line([(cx, cy - 0.17), (cx, cy + 0.21)], mw(0.008, 0.003)), '#8a7a5a')
    am = THREADS['RO'][1](cx - 0.22, cy, 0.07)
    D(cv, am, '#1a3a6a', bv=0.003, gl=0.3)


@tradition('LM', '#5ab08a')
def hz_promo_tradition_mirror(cv):
    for i, (y, c) in enumerate(((0.74, '#ffffff'), (0.69, '#f4f4f0'), (0.64, '#ffffff'))):
        S(cv, rrect(0.56, y - 0.035, 0.82, y + 0.025, 0.02), c, bv=0.012, gl=0.3, sh=0.35)
        D(cv, rect(0.56, y - 0.01, 0.82, y + 0.002), '#5a9ad8')
    S(cv, rrect(0.60, 0.48, 0.80, 0.57, 0.035), '#f6c8d4', bv=0.02, gl=0.6, sh=0.35)
    S(cv, union(rrect(0.355, 0.54, 0.405, 0.80, 0.02), ell(0.38, 0.80, 0.04, 0.025)), '#7a4a22', bv=0.01, gl=0.5, sh=0.4)
    S(cv, ell(0.38, 0.37, 0.155, 0.19), GOLD, bv=0.014, gl=0.85, sh=0.45)
    S(cv, ell(0.38, 0.37, 0.125, 0.16), rgrad(0.34, 0.31, 0.24, '#ffffff', '#9aa8b4'), bv=0.02, gl=0.95, sh=0, ol=0.3)
    cv.add('#ffffff', line([(0.32, 0.30), (0.40, 0.24)], mw(0.016, 0.006)) * 0.8)
    cv.add('#ffffff', line([(0.33, 0.38), (0.45, 0.29)], mw(0.010, 0.004)) * 0.6)
    for a in range(0, 360, 45):
        S(cv, ell(0.38 + 0.155 * math.cos(math.radians(a)), 0.37 + 0.19 * math.sin(math.radians(a)), 0.016), lighten(GOLD, 0.2), bv=0.004, gl=0.8, sh=0)


@tradition('LA', '#1a5a4a')
def hz_promo_tradition_fathom(cv):
    dm = disc()
    cv.over(vgrad('#0e3a3a', '#041a1e', 0.66, 0.86), band(0.66, 1) * dm)
    wav = [(x, 0.66 + 0.02 * math.sin(x * 26)) for x in np.linspace(0.06, 0.94, 40)]
    S(cv, line(wav, mw(0.024, 0.01)) * dm, '#0a2a2e', bv=0.004, gl=0.4, sh=0, ol=0.3)
    for k in (-1, 1):
        f = rot(poly([(0.5 + k * 0.10, 0.56), (0.5 + k * 0.14, 0.56), (0.5 + k * 0.24, 0.80), (0.5 + k * 0.02, 0.80)]), k * 18, 0.5 + k * 0.12, 0.62)
        S(cv, f * dm, vgrad('#f2c030', '#c8781a', 0.5, 0.8), bv=0.012, gl=0.5, sh=0.4)
    S(cv, ring(0.5, 0.34, 0.27, 0.06, 0.02), '#2a2a30', bv=0.004, gl=0.4, sh=0.2)
    S(cv, rrect(0.30, 0.24, 0.70, 0.46, 0.08), '#1e1e24', bv=0.02, gl=0.6, sh=0.45)
    S(cv, rrect(0.34, 0.28, 0.66, 0.42, 0.06), vgrad('#cfeef8', '#3a8aa8', 0.28, 0.42), bv=0.02, gl=0.95, sh=0, ol=0.4)
    S(cv, poly([(0.46, 0.42), (0.54, 0.42), (0.52, 0.48), (0.48, 0.48)]), '#1e1e24', bv=0.006, gl=0.4, sh=0.2)


if __name__ == '__main__':
    run('icons_r11_na', ICONS, 'r11_na', procs=4)
