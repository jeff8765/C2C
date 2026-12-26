"""Round 11 "Grandeur" - technology icons of thread RC (the Crown). Painter r11-art-t1, 2026-11-28.

    python icons_r11_tech_rc.py [ids] [--procs 4]      -> art/out/r11_tech_rc/
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
T = 'RC'


def lion_couchant(cv, cx, base, s, d=1, col='#d8a838'):
    """A small gilded lion seated upright, in profile (height s)."""
    P = lambda x, y: (cx + d * x * s, base - y * s)
    S(cv, union(ell(*P(-0.05, 0.30), s * 0.24, s * 0.26), rect(*P(-0.28, 0.08), *P(0.20, 0.0)) if d > 0 else rect(*P(0.20, 0.08), *P(-0.28, 0.0))), col, bv=0.02, gl=0.7, sh=0.4)
    S(cv, ell(*P(0.10, 0.62), s * 0.22, s * 0.22), darken(col, 0.15), bv=0.02, gl=0.6, sh=0.2)   # mane
    S(cv, ell(*P(0.16, 0.60), s * 0.12, s * 0.11), lighten(col, 0.1), bv=0.012, gl=0.7, sh=0)
    S(cv, line([P(0.10, 0.36), P(0.16, 0.06)], s * 0.10), col, bv=0.01, gl=0.6, sh=0.1)
    S(cv, line(bez(P(-0.26, 0.10), P(-0.46, 0.20), P(-0.40, 0.50), 10), mw(0.012, 0.005)), darken(col, 0.2), bv=0.004, gl=0.5, sh=0.1)


def tassel(cv, x, y, s, col=GOLD):
    S(cv, union(ell(x, y, s * 0.3), poly([(x - s * 0.25, y + s * 0.1), (x + s * 0.25, y + s * 0.1), (x + s * 0.35, y + s), (x - s * 0.35, y + s)])), col, bv=0.006, gl=0.7, sh=0.2)


# ------------------------------------------------------------------------------------------------ the Crown (7)
@tech('classical', thread=T)
def hz_tech_court_ceremonial(cv):
    # the throne raised on its steps under a canopy, guarded by gilded lions (the Magnaura's throne)
    for i, (y, w) in enumerate(((0.86, 0.34), (0.80, 0.29), (0.74, 0.24))):
        S(cv, rect(0.44 - w, y - 0.06, 0.44 + w, y), vgrad('#f4f0e6', '#b8b0a0', y - 0.06, y), bv=0.008, gl=0.3, sh=0.35)
    S(cv, union(rrect(0.29, 0.16, 0.59, 0.62, 0.06), ell(0.44, 0.18, 0.15, 0.07)), vgrad('#f4d070', '#a8741e', 0.12, 0.62), bv=0.025, gl=0.8, sh=0.45)
    S(cv, rrect(0.33, 0.24, 0.55, 0.54, 0.04), vgrad('#c83a3a', '#6a1418', 0.24, 0.54), bv=0.016, gl=0.3, sh=0, ol=0.5)
    S(cv, union(rect(0.25, 0.54, 0.63, 0.62), rect(0.27, 0.62, 0.31, 0.68), rect(0.57, 0.62, 0.61, 0.68)), vgrad('#f0c860', '#9a6a1a', 0.54, 0.68), bv=0.014, gl=0.8, sh=0.35)
    S(cv, ell(0.44, 0.10, 0.04), '#f8e090', bv=0.01, gl=0.9, sh=0.2)
    lion_couchant(cv, 0.17, 0.80, 0.22, d=1)
    lion_couchant(cv, 0.71, 0.80, 0.22, d=-1)


@tech('medieval', thread=T)
def hz_tech_coronation_rites(cv):
    # the crown on its cushion and the ampulla of holy oil for the anointing
    S(cv, union(rrect(0.16, 0.56, 0.84, 0.80, 0.10)), rgrad(0.40, 0.58, 0.5, '#d8404a', '#6a0e18'), bv=0.06, gl=0.4, sh=0.45)
    D(cv, ring(0.50, 0.68, 0.30, 0.09, mw(0.012, 0.005)), '#e8c060')
    for x, y in ((0.16, 0.60), (0.84, 0.60), (0.18, 0.78)):
        tassel(cv, x, y, 0.07)
    crown(cv, 0.52, 0.42, 0.50, gem='#c8183a')
    S(cv, union(ell(0.86, 0.36, 0.06, 0.07), rect(0.845, 0.20, 0.875, 0.30), ell(0.86, 0.20, 0.025, 0.012)), vgrad('#f8dc80', '#a8741e', 0.18, 0.44), bv=0.012, gl=0.9, sh=0.35)


@tech('medieval', thread=T)
def hz_tech_orders_of_knighthood(cv):
    # the insignia of an order: a buckled blue garter around the silver breast star
    S(cv, star(0.50, 0.48, 0.30, 8, 0.55), vgrad('#ffffff', '#9aa0aa', 0.18, 0.78), bv=0.02, gl=0.9, sh=0.4)
    cv.over('#7a808a', lines([((0.50, 0.48), (0.50 + 0.28 * math.cos(math.radians(a)), 0.48 + 0.28 * math.sin(math.radians(a)))) for a in range(0, 360, 45)], mw(0.006, 0.0025)) * 0.5)
    S(cv, ell(0.50, 0.48, 0.12), rgrad(0.47, 0.45, 0.14, '#3a6ad0', '#0e2468'), bv=0.02, gl=0.7, sh=0.2)
    S(cv, ring(0.50, 0.48, 0.12, 0.12, mw(0.02, 0.008)), GOLD, bv=0.006, gl=0.8, sh=0)
    S(cv, star(0.50, 0.48, 0.07, 5, 0.45), '#f4d070', bv=0.008, gl=0.8, sh=0.1)
    g = sub(ring(0.50, 0.48, 0.34, 0.34, 0.075), rect(0.20, 0.66, 0.36, 0.86))
    S(cv, g, vgrad('#3a5ac0', '#0e1e5a', 0.12, 0.84), bv=0.02, gl=0.5, sh=0.45)
    cv.over(GOLD, union(ring(0.50, 0.48, 0.375, 0.375, mw(0.008, 0.003)), ring(0.50, 0.48, 0.305, 0.305, mw(0.008, 0.003))) * g)
    S(cv, sub(rrect(0.16, 0.62, 0.32, 0.76, 0.02), rrect(0.19, 0.65, 0.29, 0.73, 0.01)), '#f0c850', bv=0.008, gl=0.9, sh=0.35)
    S(cv, poly([(0.22, 0.74), (0.30, 0.74), (0.24, 0.94), (0.16, 0.94)]), '#1e3a9a', bv=0.01, gl=0.5, sh=0.35)
    D(cv, rect(0.235, 0.66, 0.255, 0.74), '#c8a040')


@tech('renaissance', thread=T)
def hz_tech_court_society(cv):
    # the gilded pier glass of the palace, holding the candlelight of the chandelier
    frame = union(rect(0.26, 0.20, 0.70, 0.90), ell(0.48, 0.20, 0.22, 0.12))
    S(cv, frame, vgrad('#f8d878', '#9a6a18', 0.08, 0.90), bv=0.03, gl=0.85, sh=0.45)
    S(cv, union(*[ell(0.48 + dx, 0.07 + dy, r) for dx, dy, r in ((0, 0, 0.05), (-0.07, 0.03, 0.035), (0.07, 0.03, 0.035))]), '#f0c860', bv=0.012, gl=0.8, sh=0.3)
    glass = union(rect(0.31, 0.22, 0.65, 0.85), ell(0.48, 0.22, 0.17, 0.08))
    S(cv, glass, vgrad('#d8ecf4', '#6a8aa4', 0.12, 0.85), bv=0.01, gl=0.6, sh=0, ol=0.5, depth=-0.6)
    cx, cy = 0.48, 0.44
    thin(cv, line([(cx, 0.16), (cx, cy)], mw(0.008, 0.003)), '#c8a040', sh=0)
    S(cv, ell(cx, cy, 0.03, 0.04), '#f0c860', bv=0.006, gl=0.8, sh=0.1)
    for k in (-1, 1):
        arm = line(bez((cx, cy + 0.02), (cx + k * 0.10, cy + 0.10), (cx + k * 0.13, cy - 0.01), 10), mw(0.012, 0.005))
        S(cv, arm, '#e8b848', bv=0.004, gl=0.8, sh=0.1)
    for x, y in ((cx - 0.13, cy - 0.02), (cx + 0.13, cy - 0.02), (cx, cy - 0.05)):
        S(cv, rect(x - 0.008, y - 0.03, x + 0.008, y + 0.01), '#fff8e8', bv=0.004, gl=0.6, sh=0)
        glowdot(cv, x, y - 0.045, 0.012, '#ffe8a0', 1.0)
    for i in range(4):
        S(cv, poly([(cx - 0.06 + i * 0.04, cy + 0.06), (cx - 0.05 + i * 0.04, cy + 0.12), (cx - 0.07 + i * 0.04, cy + 0.12)]), '#e8f4ff', bv=0.004, gl=0.9, sh=0)
    cv.add('#ffffff', glass * poly([(0.31, 0.62), (0.44, 0.22), (0.52, 0.22), (0.37, 0.85), (0.31, 0.85)]) * 0.18)


@tech('industrial', thread=T)
def hz_tech_national_symbols(cv):
    # the arms of the nation-state: a quartered shield between laurel and oak, a star above, a blank motto ribbon
    for k, col in ((-1, '#5a9a3a'), (1, '#6a7a2a')):
        for i in range(6):
            t = i / 5
            x, y = 0.48 + k * (0.30 - 0.06 * t * t), 0.78 - 0.50 * t
            S(cv, rot(ell(x, y, 0.035, 0.065), k * (20 + 30 * t), x, y), col, bv=0.01, gl=0.5, sh=0.3)
    sx, sy, s = 0.48, 0.50, 0.58
    shield(cv, sx, sy, s, col='#2a4a9a', rim='#e8c050')
    q = union(rect(sx, sy - 0.25, sx + 0.25, sy), rect(sx - 0.25, sy, sx, sy + 0.30))
    pts = [(sx - s * 0.36, sy - s * 0.42), (sx + s * 0.36, sy - s * 0.42), (sx + s * 0.36, sy + s * 0.02)]
    pts += bez((sx + s * 0.36, sy + s * 0.02), (sx + s * 0.34, sy + s * 0.34), (sx, sy + s * 0.5), 10)[1:]
    pts += bez((sx, sy + s * 0.5), (sx - s * 0.34, sy + s * 0.34), (sx - s * 0.36, sy + s * 0.02), 10)[1:]
    inner = shrink(poly(pts), s * 0.075)
    cv.over('#ece6d4', q * inner * 0.95)
    cv.over('#c8a040', union(rect(sx - 0.006, sy - 0.24, sx + 0.006, sy + 0.28), rect(sx - 0.20, sy - 0.006, sx + 0.20, sy + 0.006)) * inner * 0.9)
    S(cv, star(sx, 0.12, 0.06, 5, 0.45), '#f4d070', bv=0.01, gl=0.8, sh=0.3)
    S(cv, poly([(0.18, 0.82), (0.78, 0.82), (0.74, 0.88), (0.78, 0.94), (0.18, 0.94), (0.22, 0.88)]), vgrad('#f4ecd8', '#c8b48a', 0.82, 0.94), bv=0.01, gl=0.4, sh=0.35)


@tech('atomic', thread=T)
def hz_tech_self_determination(cv):
    # a people decides for itself: the plebiscite ballot going into the box
    S(cv, poly([(0.18, 0.46), (0.64, 0.46), (0.64, 0.86), (0.18, 0.86)]), vgrad('#a87a4a', '#5a3a1e', 0.46, 0.86), bv=0.02, gl=0.4, sh=0.45)
    S(cv, poly([(0.18, 0.46), (0.30, 0.36), (0.76, 0.36), (0.64, 0.46)]), '#c8965a', bv=0.012, gl=0.4, sh=0)
    S(cv, poly([(0.64, 0.46), (0.76, 0.36), (0.76, 0.76), (0.64, 0.86)]), '#6a4424', bv=0.012, gl=0.3, sh=0)
    D(cv, poly([(0.36, 0.42), (0.40, 0.39), (0.60, 0.39), (0.56, 0.42)]), '#1a1008', depth=-1)
    D(cv, ell(0.41, 0.64, 0.07, 0.07), '#e8d8a8')
    S(cv, rot(rect(0.40, 0.10, 0.58, 0.41), -6, 0.49, 0.30), '#fbfaf4', bv=0.008, gl=0.3, sh=0.35)
    cv.over('#8a8a90', rot(lines([((0.43, 0.16 + 0.04 * i), (0.55, 0.16 + 0.04 * i)) for i in range(3)], mw(0.006, 0.0025)), -6, 0.49, 0.30) * 0.6)
    S(cv, rot(ell(0.47, 0.30, 0.025), -6, 0.49, 0.30), '#2a6a3a', bv=0.006, gl=0.5, sh=0)
    skin = SKINS[2]
    S(cv, union(rrect(0.52, 0.06, 0.66, 0.20, 0.05), rot(rrect(0.46, 0.14, 0.58, 0.19, 0.025), 20, 0.52, 0.16)), skin, bv=0.02, gl=0.3, sh=0.35)
    S(cv, poly([(0.60, 0.06), (0.74, 0.0), (0.84, 0.0), (0.66, 0.14)]), '#2a3a5a', bv=0.012, gl=0.3, sh=0.3)


@tech('transhuman', thread=T)
def hz_tech_digital_statehood(cv):
    # a state that lives in the network: its territory a glowing map, its seat a single pin
    cv.add('#1a5a8a', blur(ell(0.48, 0.60, 0.44, 0.30), 0.08) * 0.6)
    isl = poly([(0.48 + (x - 0.48) * 1.25, 0.60 + (y - 0.58) * 1.25) for x, y in ((0.18, 0.60), (0.26, 0.46), (0.40, 0.44), (0.50, 0.36), (0.66, 0.40), (0.80, 0.52), (0.74, 0.66), (0.56, 0.72), (0.36, 0.74), (0.22, 0.70))])
    cv.over('#0e3a5a', blur(shift(isl, 0, 0.10), 0.03) * 0.6)
    S(cv, isl, rgrad(0.46, 0.52, 0.45, '#1a8aaa', '#0a3a58'), bv=0.01, gl=0.3, sh=0.4, ol=0.6)
    g = lines([((x, 0.30), (x - 0.05, 0.80)) for x in np.arange(0.14, 0.90, 0.06)] + [((0.10, y), (0.90, y)) for y in np.arange(0.38, 0.80, 0.05)], mw(0.006, 0.0025))
    cv.add('#5af0ff', g * isl * 0.8)
    edge = sub(isl, shrink(isl))
    cv.glow(edge, '#5af0ff', 0.03, 0.9)
    cv.over('#c8fbff', edge)
    for x, y in ((0.30, 0.62), (0.44, 0.52), (0.62, 0.50), (0.56, 0.64), (0.70, 0.58)):
        glowdot(cv, x, y, 0.010, '#e0ffff', 0.8)
    px, py = 0.50, 0.34
    S(cv, union(ell(px, py - 0.12, 0.08), poly([(px - 0.07, py - 0.09), (px + 0.07, py - 0.09), (px, py + 0.02)])), rgrad(px - 0.03, py - 0.16, 0.12, '#ffffff', '#e0a020'), bv=0.02, gl=0.8, sh=0.45)
    D(cv, ell(px, py - 0.12, 0.03), '#3a2a10')
    cv.glow(ell(px, py + 0.02, 0.03, 0.012), '#fff0a0', 0.04, 0.8)


def shrink(m, n=0.008):
    from scipy import ndimage as _nd
    return _nd.grey_erosion(m, size=(max(1, int(n * U)),) * 2)


if __name__ == '__main__':
    run('icons_r11_tech_rc', ICONS, 'r11_tech_rc', procs=4)
