"""Round 11 "Grandeur" - technology icons of thread RN (the Net), painter r11-art-t2.

    python icons_r11_tech_rn.py [ids] [--procs 4]      -> art/out/r11_tech_rn/
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
T = 'RN'


def sparkle(cv, x, y, r, col='#ffffff'):
    cv.add(col, union(line([(x - r, y), (x + r, y)], mw(0.006, 0.0025)), line([(x, y - r), (x, y + r)], mw(0.006, 0.0025))) * 0.9)


def split_cod(cv, cx, top, L, col='#efe6cc', ang=0):
    """a split, salted cod (klippfisk) hanging by the tail: a flat triangle of pale flesh"""
    pts = [(-0.06, 0.0), (0.06, 0.0), (0.04, 0.10), (0.20, 0.55), (0.16, 0.85), (0.0, 1.0), (-0.16, 0.85), (-0.20, 0.55), (-0.04, 0.10)]
    P = [(cx + (x * math.cos(math.radians(ang)) + y * math.sin(math.radians(ang))) * L,
          top + (-x * math.sin(math.radians(ang)) + y * math.cos(math.radians(ang))) * L) for x, y in pts]
    m = poly(P)
    S(cv, m, vgrad(col, darken(col, 0.18), top, top + L), bv=0.02, gl=0.3, sh=0.4)
    cv.over('#c8b890', line([((P[0][0] + P[1][0]) / 2, top + 0.05 * L), (cx + math.sin(math.radians(ang)) * 0.9 * L, top + 0.9 * L)], mw(0.008, 0.003)) * m * 0.7)
    cv.over('#a8a8b8', union(sub(m, poly([(cx + (x * 0.8) * L, top + (y * 0.92 + 0.04) * L) for x, y in pts]))) * 0.5)
    for i in range(6):
        x, y = cx + (cv.rng.random() - 0.5) * 0.2 * L, top + (0.3 + 0.6 * cv.rng.random()) * L
        cv.add('#ffffff', ell(x, y, 0.006) * m)


# ------------------------------------------------------------------------------------------------ ancient
@tech('ancient', thread=T)
def hz_tech_fish_salting(cv):
    # split fish laid on a heap of white salt to cure
    S(cv, ell(0.5, 0.80, 0.40, 0.26) * band(-9, 0.86), vgrad('#ffffff', '#c8ccd4', 0.54, 0.86), bv=0.04, gl=0.6, sh=0.45)
    rng = cv.rng
    for _ in range(40):
        x, y = 0.5 + (rng.random() - 0.5) * 0.7, 0.60 + rng.random() * 0.24
        if ((x - 0.5) / 0.40) ** 2 + ((y - 0.80) / 0.26) ** 2 < 0.9:
            cv.over('#a8b0bc', regpoly(x, y, 0.01, 4, rng.random()) * 0.6)
    for (x, y, a, c) in ((0.40, 0.52, 18, '#9aaab8'), (0.60, 0.44, -14, '#b8c4cc')):
        m = rot(union(ell(x, y, 0.22, 0.07), poly([(x - 0.18, y), (x - 0.30, y - 0.07), (x - 0.28, y), (x - 0.30, y + 0.07)])), a, x, y)
        S(cv, m, vgrad(c, '#e8eef2', y - 0.07, y + 0.07), bv=0.02, gl=0.8, sh=0.45)
        D(cv, rot(ell(x + 0.15, y - 0.01, 0.012), a, x, y), '#141414')
        cv.over('#e89a7a', rot(ell(x - 0.02, y, 0.14, 0.02), a, x, y) * 0.6)
        for t in (0.3, 0.7):
            sparkle(cv, x - 0.1 + 0.2 * t, y - 0.06 + 0.1 * t, 0.012)
    S(cv, union(ell(0.18, 0.30, 0.08, 0.035), line([(0.24, 0.30), (0.34, 0.20)], mw(0.02, 0.008))), '#9a6a3a', bv=0.01, gl=0.4, sh=0.35)


# ------------------------------------------------------------------------------------------------ medieval
@tech('medieval', thread=T)
def hz_tech_herring_fishery(cv):
    # an open herring barrel: the fish packed in rings between layers of salt
    cx, top, bot, rx = 0.48, 0.32, 0.86, 0.30
    body = union(poly([(cx - rx, top), (cx + rx, top)] + [(cx + rx + 0.04 * math.sin(math.pi * t), top + (bot - top) * t) for t in np.linspace(0, 1, 12)] +
                      [(cx - rx - 0.04 * math.sin(math.pi * t), top + (bot - top) * t) for t in np.linspace(1, 0, 12)]), ell(cx, bot, rx, 0.06))
    S(cv, body, hgrad('#c8904a', '#6a3a18', cx - rx, cx + rx), bv=0.03, gl=0.35, sh=0.45)
    cv.over('#4a2a10', lines([((cx + k * rx * 0.75 + 0.02 * k, top + 0.03), (cx + k * rx * 0.82 + 0.03 * k, bot)) for k in (-1, -0.5, 0, 0.5, 1)], mw(0.006, 0.0025)) * body * 0.6)
    for y in (0.44, 0.74):                                                # iron hoops
        S(cv, arc(cx, y, rx + 0.04, 0.07, 0, 180, mw(0.026, 0.01)), '#3a3a42', bv=0.006, gl=0.6, sh=0.2)
    S(cv, ell(cx, top, rx, 0.11), '#6a3a18', bv=0.012, gl=0.3, sh=0)
    S(cv, ell(cx, top + 0.005, rx - 0.025, 0.09), '#e8ecf0', bv=0.006, gl=0.3, sh=0, ol=0.4)
    for r, n in ((0.20, 12), (0.10, 7)):                                  # the herring, heads to the rim
        for i in range(n):
            a = 2 * math.pi * i / n
            x, y = cx + r * math.cos(a), top + 0.005 + r * 0.33 * math.sin(a)
            m = rot(ell(x, y, 0.045, 0.016), -math.degrees(math.atan2(math.sin(a) * 0.33, math.cos(a))), x, y)
            S(cv, m, vgrad('#7a9ab0', '#e8f0f4', y - 0.016, y + 0.016), bv=0.006, gl=0.9, sh=0.2, ol=0.5)
    S(cv, ell(cx, top + 0.005, 0.03, 0.012), '#c8d4dc', bv=0.004, gl=0.8, sh=0.1)
    S(cv, rot(ell(0.22, 0.20, 0.13, 0.04), 30, 0.22, 0.20), '#9a6230', bv=0.01, gl=0.3, sh=0.4)          # the lid set aside


@tech('medieval', thread=T)
def hz_tech_salt_cod_trade(cv):
    # split salt cod hung on a drying rack of poles
    for x in (0.16, 0.80):
        S(cv, rect(x - 0.02, 0.14, x + 0.02, 0.88), '#8a8070', bv=0.008, gl=0.3, sh=0.4)
    S(cv, rect(0.08, 0.16, 0.88, 0.20), '#9a9080', bv=0.008, gl=0.4, sh=0.4)
    for x, L, a in ((0.32, 0.56, 4), (0.62, 0.60, -3)):
        thin(cv, line([(x, 0.19), (x, 0.24)], mw(0.008, 0.003)), '#5a4a32', sh=0.1)
        split_cod(cv, x, 0.22, L, ang=a)


# ------------------------------------------------------------------------------------------------ industrial
@tech('industrial', thread=T)
def hz_tech_fish_hatcheries(cv):
    # a hatching trough of running water: rows of orange eggs, a few new fry
    box = poly([(0.10, 0.40), (0.84, 0.30), (0.94, 0.56), (0.12, 0.78)])
    S(cv, box, '#c8a070', bv=0.02, gl=0.3, sh=0.45)
    water = poly([(0.15, 0.43), (0.82, 0.34), (0.90, 0.55), (0.17, 0.73)])
    S(cv, water, vgrad('#bfeaf8', '#3a8ab0', 0.34, 0.73), bv=0.01, gl=0.8, sh=0, depth=-1, ol=0.5)
    S(cv, poly([(0.12, 0.78), (0.94, 0.56), (0.94, 0.62), (0.12, 0.86)]), '#8a6038', bv=0.01, gl=0.3, sh=0.35)
    for r in range(4):
        for i in range(10):
            t = (i + 0.5) / 10
            u = (r + 0.6) / 5
            x = 0.17 + (0.82 - 0.17) * t + 0.04 * u
            y = 0.44 + (0.34 - 0.44) * t + 0.29 * u - 0.02 * t * u
            if (i + r) % 4 == 0 and r == 3:
                continue
            S(cv, ell(x, y, 0.014), rgrad(x - 0.004, y - 0.005, 0.02, '#ffd0a0', '#e0602a'), bv=0.006, gl=0.9, sh=0, ol=0.4)
    for (x, y) in ((0.56, 0.62), (0.70, 0.55), (0.38, 0.66)):
        fish(cv, x, y, 0.08, col='#7a8a70', belly='#d8d0b0', d=1, kind='trout')
    S(cv, union(rect(0.02, 0.36, 0.14, 0.40), rect(0.10, 0.36, 0.14, 0.46)), '#5a6a78', bv=0.006, gl=0.6, sh=0.3)     # the inflow pipe
    cv.over('#e8f8ff', poly([(0.11, 0.46), (0.13, 0.46), (0.16, 0.54), (0.12, 0.54)]) * 0.7)


@tech('industrial', thread=T)
def hz_tech_fisheries_science(cv):
    # a fish scale under the lens: its winter rings tell the herring's age; the ruled notebook beside
    S(cv, rot(rect(0.50, 0.56, 0.90, 0.88), -10, 0.7, 0.72), '#f4f0e2', bv=0.008, gl=0.2, sh=0.4)
    cv.over('#7a9ac0', rot(lines([((0.53, y), (0.87, y)) for y in np.arange(0.62, 0.86, 0.04)], mw(0.005, 0.002)), -10, 0.7, 0.72) * 0.7)
    cx, cy, r = 0.42, 0.42, 0.28
    S(cv, line([(cx + r * 0.7, cy + r * 0.7), (cx + r * 1.4, cy + r * 1.5)], mw(0.05, 0.02)), '#3a2a1a', bv=0.012, gl=0.4, sh=0.4)
    S(cv, ell(cx, cy, r + 0.03), BRASS, bv=0.015, gl=0.8, sh=0.45)
    S(cv, ell(cx, cy, r), '#d8eef6', bv=0.02, gl=0.5, sh=0, ol=0.4)
    scale = union(ell(cx, cy + 0.02, 0.19, 0.17) * band(cy - 0.12, 9), rect(cx - 0.19, cy - 0.10, cx + 0.19, cy + 0.02))
    S(cv, scale * ell(cx, cy, r - 0.01), vgrad('#f4f8fc', '#a8b8c8', cy - 0.15, cy + 0.2), bv=0.015, gl=0.9, sh=0, ol=0.45)
    for k, rr in enumerate((0.05, 0.09, 0.13, 0.165)):                     # the annual rings
        cv.over('#5a6a80', arc(cx, cy + 0.10, rr * 1.15, rr, 180, 360, mw(0.009, 0.0035)) * 0.8)
    cv.over('#8a9ab0', lines([((cx + d, cy - 0.09), (cx + d * 1.3, cy + 0.15)) for d in (-0.12, -0.06, 0, 0.06, 0.12)], mw(0.004, 0.0015)) * scale * 0.5)
    cv.add('#ffffff', arc(cx - 0.02, cy - 0.02, r * 0.8, r * 0.8, 200, 250, mw(0.016, 0.006)) * 0.6)


# ------------------------------------------------------------------------------------------------ atomic
@tech('atomic', thread=T)
def hz_tech_fisheries_management(cv):
    # a net with a wide mesh: the big fish stay, the young ones slip out through it
    cv.over(vgrad('#3a8ac0', '#0a3a6a', 0.4, 1.0), band(0.44, 1.02) * 0.6)
    bag = poly([(0.14, 0.14), (0.86, 0.14), (0.78, 0.48), (0.56, 0.70), (0.44, 0.70), (0.22, 0.48)])
    for (x, y, d) in ((0.40, 0.32, 1), (0.60, 0.42, -1), (0.46, 0.54, 1)):
        fish(cv, x, y, 0.28, col='#6a8aa0', belly='#e8eef0', d=d, kind='cod')
    rope = '#c8a46a'
    segs = []
    for x0 in np.arange(-0.6, 1.6, 0.11):                                # a diamond mesh
        segs.append([(x0, 0.10), (x0 + 0.7, 0.80)])
        segs.append([(x0, 0.10), (x0 - 0.7, 0.80)])
    cv.over(rope, lines(segs, mw(0.012, 0.005)) * bag)
    S(cv, line([(0.14, 0.14), (0.22, 0.48), (0.44, 0.70), (0.56, 0.70), (0.78, 0.48), (0.86, 0.14)], mw(0.016, 0.006)), rope, bv=0.004, gl=0.4, sh=0.3)
    S(cv, rect(0.10, 0.11, 0.90, 0.15), '#7a5030', bv=0.008, gl=0.4, sh=0.4)
    for x in (0.18, 0.38, 0.62, 0.82):
        S(cv, ell(x, 0.13, 0.035, 0.03), '#e8a040', bv=0.01, gl=0.6, sh=0.3)
    for (x, y, d) in ((0.26, 0.74, -1), (0.62, 0.82, 1), (0.42, 0.88, -1)):
        fish(cv, x, y, 0.12, col='#b8c8d4', d=d, kind='herring')


# ------------------------------------------------------------------------------------------------ transhuman
@tech('transhuman', thread=T)
def hz_tech_habitat_aquaculture(cv):
    # a curved glass fish tank in a habitat: silver fish among algae, the Earth turning beyond
    K.planet(cv, 0.78, 0.26, 0.20, 'earth')
    tank = union(rect(0.18, 0.20, 0.66, 0.80), ell(0.42, 0.20, 0.24, 0.05), ell(0.42, 0.80, 0.24, 0.05))
    cv.over(vgrad('#3ab0b8', '#0a4a5a', 0.15, 0.85), tank * 0.85)
    for x, h in ((0.24, 0.36), (0.32, 0.24), (0.52, 0.30), (0.60, 0.40)):
        S(cv, taper([(x, 0.80), (x + 0.03, 0.80 - h * 0.5), (x - 0.01, 0.80 - h)], 0.03, 0.01), '#4ac048', bv=0.006, gl=0.4, sh=0.1, ol=0.4)
    for i, (x, y) in enumerate(((0.32, 0.36), (0.50, 0.30), (0.42, 0.48), (0.30, 0.58), (0.54, 0.62))):
        fish(cv, x, y, 0.12, col='#a8b8c8', belly='#f4f8fa', d=1 if i % 2 else -1, kind='herring')
    cv.add('#ffffff', lines([((0.22, 0.24), (0.24, 0.76))], mw(0.016, 0.006)) * 0.35)
    S(cv, sub(union(ring(0.42, 0.20, 0.24, 0.05, mw(0.02, 0.008)), ring(0.42, 0.80, 0.24, 0.05, mw(0.02, 0.008))), Z()), '#c8ccd2', bv=0.006, gl=0.7, sh=0.3)
    S(cv, union(rect(0.17, 0.80, 0.67, 0.88), ell(0.42, 0.88, 0.25, 0.03)), '#8a929c', bv=0.012, gl=0.5, sh=0.4)
    S(cv, union(rect(0.17, 0.14, 0.67, 0.20)), '#8a929c', bv=0.01, gl=0.5, sh=0.4)


if __name__ == '__main__':
    run('icons_r11_tech_rn', ICONS, 'r11_tech_rn', procs=4)
