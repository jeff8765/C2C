"""Round 11 "Grandeur" - technology icons of thread RY (the Street), painter r11-art-t2.

    python icons_r11_tech_ry.py [ids] [--procs 4]      -> art/out/r11_tech_ry/
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
T = 'RY'


# ------------------------------------------------------------------------------------------------ medieval
@tech('medieval', thread=T)
def hz_tech_planned_towns(cv):
    # art fix pass (the tiled grid read as a waffle): the founder's plan of a new town in brown ink on a sheet - the
    # wall with its four gates, the straight streets, the market square with its arcades - and the dividers that set it out
    sheet = poly([(0.08, 0.14), (0.86, 0.10), (0.90, 0.84), (0.12, 0.88)])
    S(cv, sheet, vgrad('#f8f0d8', '#e0d0a8', 0.1, 0.88), bv=0.01, gl=0.2, sh=0.45)
    ink = '#5a3a1e'
    x0, y0, x1, y1 = 0.18, 0.22, 0.80, 0.78
    cv.over(ink, sub(rrect(x0, y0, x1, y1, 0.04), rrect(x0 + 0.02, y0 + 0.02, x1 - 0.02, y1 - 0.02, 0.03)) * 0.9)   # the wall
    for (gx, gy) in (((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1), (x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2)):
        cv.over('#f4ead0', rect(gx - 0.03, gy - 0.03, gx + 0.03, gy + 0.03))
        cv.over(ink, sub(rect(gx - 0.035, gy - 0.035, gx + 0.035, gy + 0.035), rect(gx - 0.022, gy - 0.022, gx + 0.022, gy + 0.022)) * 0.9)
    xs, ys = np.linspace(x0 + 0.02, x1 - 0.02, 5), np.linspace(y0 + 0.02, y1 - 0.02, 5)
    for i in range(4):
        for j in range(4):
            bx0, bx1, by0, by1 = xs[i] + 0.022, xs[i + 1] - 0.022, ys[j] + 0.022, ys[j + 1] - 0.022
            blk = rect(bx0, by0, bx1, by1)
            if (i, j) in ((1, 1), (2, 1), (1, 2), (2, 2)):
                continue
            cv.over('#c8946a', blk * 0.55)                                           # the house plots, washed
            cv.over(ink, sub(blk, rect(bx0 + 0.006, by0 + 0.006, bx1 - 0.006, by1 - 0.006)) * 0.8)
            cv.over(ink, lines([((bx0 + (bx1 - bx0) * t, by0), (bx0 + (bx1 - bx0) * t, by0 + 0.03)) for t in (0.33, 0.66)], mw(0.004, 0.0015)) * 0.6)
    sq = rect(xs[1] + 0.022, ys[1] + 0.022, xs[3] - 0.022, ys[3] - 0.022)              # the market square with arcades
    cv.over(ink, sub(sq, rect(xs[1] + 0.04, ys[1] + 0.04, xs[3] - 0.04, ys[3] - 0.04)) * 0.5)
    cv.over(ink, rect((x0 + x1) / 2 - 0.03, (y0 + y1) / 2 - 0.02, (x0 + x1) / 2 + 0.03, (y0 + y1) / 2 + 0.02) * 0.85)   # the market hall
    # the brass dividers lying across
    S(cv, line([(0.60, 0.30), (0.42, 0.86)], mw(0.022, 0.009)), hgrad('#f4d070', '#a8781e', 0.4, 0.6), bv=0.006, gl=0.9, sh=0.4)
    S(cv, line([(0.60, 0.30), (0.74, 0.86)], mw(0.022, 0.009)), hgrad('#f4d070', '#a8781e', 0.6, 0.8), bv=0.006, gl=0.9, sh=0.4)
    S(cv, ell(0.60, 0.30, 0.03), '#c8962a', bv=0.006, gl=0.9, sh=0.3)


# ------------------------------------------------------------------------------------------------ industrial
@tech('industrial', thread=T)
def hz_tech_boulevard_planning(cv):
    # a broad boulevard running straight to a domed monument, trees and stone fronts on both sides
    vx, vy = 0.5, 0.42
    for k in (-1, 1):                                                     # stone fronts with slate roofs
        S(cv, poly([(vx + k * 0.06, vy - 0.02), (0.5 + k * 0.46, 0.20), (0.5 + k * 0.46, 0.72), (vx + k * 0.06, vy + 0.03)]),
          hgrad('#f2e8d0', '#c8b890', 0.04, 0.96) if k < 0 else hgrad('#c8b890', '#f2e8d0', 0.04, 0.96), bv=0.01, gl=0.3, sh=0.35)
        S(cv, poly([(vx + k * 0.06, vy - 0.02), (0.5 + k * 0.46, 0.20), (0.5 + k * 0.46, 0.13), (vx + k * 0.06, vy - 0.04)]), '#5a6a82', bv=0.006, gl=0.4, sh=0)
        cv.over('#6a5a48', lines([((0.5 + k * (0.06 + 0.40 * t), vy - 0.02 + (0.20 - vy + 0.02) * t + 0.03 + 0.48 * t * 0.5),
                                   (0.5 + k * (0.06 + 0.40 * t), vy + 0.03 + (0.72 - vy - 0.03) * t - 0.06)) for t in np.linspace(0.15, 0.95, 8)],
                                 mw(0.008, 0.003)) * 0.55)
    S(cv, poly([(vx - 0.03, vy + 0.03), (vx + 0.03, vy + 0.03), (0.92, 0.92), (0.08, 0.92)]), vgrad('#b8b0a0', '#8a8478', vy, 0.92), bv=0.006, gl=0.2, sh=0.2)
    cv.over('#e8e0cc', poly([(vx - 0.006, vy + 0.05), (vx + 0.006, vy + 0.05), (0.52, 0.92), (0.48, 0.92)]) * 0.7)
    for k in (-1, 1):                                                     # the double rows of plane trees
        for t in np.linspace(0.05, 1.0, 7):
            x, y = 0.5 + k * (0.05 + 0.33 * t), vy + 0.04 + 0.42 * t
            r = 0.02 + 0.07 * t
            thin(cv, line([(x, y), (x, y - r * 0.6)], mw(0.008, 0.003) + r * 0.08), '#5a4a32', sh=0.2)
            S(cv, ell(x, y - r * 1.2, r * 0.9, r * 0.75), vgrad('#7ac050', '#2a6a28', y - r * 2, y - r * 0.4), bv=0.008 + r * 0.1, gl=0.3, sh=0.3)
    # the monument at the end
    S(cv, rect(0.43, 0.27, 0.57, 0.44), '#f4ecd8', bv=0.008, gl=0.3, sh=0.3)
    S(cv, ell(0.5, 0.27, 0.07, 0.07) * band(-9, 0.27), vgrad('#c8d8e8', '#6a7a98', 0.2, 0.27), bv=0.02, gl=0.7, sh=0.3)
    S(cv, union(rect(0.495, 0.14, 0.505, 0.20), ell(0.5, 0.14, 0.012)), GOLD, bv=0.004, gl=0.8, sh=0.2)
    cv.over('#8a7a5a', lines([((x, 0.30), (x, 0.43)) for x in np.arange(0.445, 0.56, 0.02)], mw(0.006, 0.0025)) * 0.7)


@tech('industrial', thread=T)
def hz_tech_garden_cities(cv):
    # the garden city's rings: a green at the heart, a ring of cottages, a belt of fields and woods round all
    cx, cy = 0.48, 0.48
    S(cv, ell(cx, cy, 0.40), '#d8b850', bv=0.02, gl=0.3, sh=0.45)
    for i in range(16):                                                   # the agricultural belt: alternating fields
        a0, a1 = i * 22.5, (i + 1) * 22.5
        col = ('#d8b850', '#8ab048', '#c8a040', '#6a9a3a')[i % 4]
        cv.over(col, sub(pie(cx, cy, 0.385, a0, a1), ell(cx, cy, 0.29)) * 0.95)
    for a in range(0, 360, 20):
        x, y = cx + 0.37 * math.cos(math.radians(a)), cy + 0.37 * math.sin(math.radians(a))
        S(cv, ell(x, y, 0.03), '#2a6a2a', bv=0.01, gl=0.3, sh=0.3)
    S(cv, ell(cx, cy, 0.28), '#c8c0a0', bv=0.01, gl=0.2, sh=0.2)
    for r, n in ((0.22, 14), (0.15, 10)):                                  # the cottages, red roofs
        for i in range(n):
            a = math.radians(i * 360 / n + (10 if r < 0.2 else 0))
            x, y = cx + r * math.cos(a), cy + r * math.sin(a)
            S(cv, rot(rect(x - 0.028, y - 0.02, x + 0.028, y + 0.02), -math.degrees(a) + 90, x, y), '#c0442e', bv=0.008, gl=0.4, sh=0.3)
    S(cv, ell(cx, cy, 0.09), '#5aa040', bv=0.015, gl=0.3, sh=0.25)
    S(cv, ell(cx, cy, 0.03), '#f2ecd8', bv=0.008, gl=0.5, sh=0.2)
    cv.over('#e8e0c8', lines([((cx + 0.09 * math.cos(math.radians(a)), cy + 0.09 * math.sin(math.radians(a))),
                               (cx + 0.29 * math.cos(math.radians(a)), cy + 0.29 * math.sin(math.radians(a)))) for a in range(0, 360, 60)], mw(0.01, 0.004)) * 0.9)


# ------------------------------------------------------------------------------------------------ atomic
@tech('atomic', thread=T)
def hz_tech_new_towns(cv):
    # a capital drawn on a red plateau: one straight axis crossed by a curved one like a drawn bow (seen from above)
    S(cv, poly([(0.12, 0.30), (0.30, 0.14), (0.62, 0.12), (0.86, 0.24), (0.90, 0.56), (0.78, 0.82), (0.44, 0.88), (0.16, 0.74), (0.08, 0.50)]),
      vgrad('#d08048', '#9a4a22', 0.1, 0.9), bv=0.03, gl=0.2, sh=0.45)
    cv.over('#4a8ac8', union(arc(0.52, 0.52, 0.40, 0.34, 300, 420, mw(0.05, 0.02)), arc(0.52, 0.52, 0.40, 0.34, 140, 200, mw(0.04, 0.016))) * 0.9)   # the lake
    bow = line(bez((0.18, 0.40), (0.48, 0.66), (0.82, 0.38), 30), mw(0.05, 0.02))
    axis = line([(0.50, 0.18), (0.48, 0.84)], mw(0.05, 0.02))
    S(cv, bow, '#f4f2ec', bv=0.01, gl=0.4, sh=0.3)
    S(cv, axis, '#f4f2ec', bv=0.01, gl=0.4, sh=0.3)
    for t in np.linspace(0.08, 0.92, 8):                                  # the residential blocks along the bow
        x = (1 - t) ** 2 * 0.18 + 2 * (1 - t) * t * 0.48 + t * t * 0.82
        y = (1 - t) ** 2 * 0.40 + 2 * (1 - t) * t * 0.66 + t * t * 0.38
        if abs(x - 0.49) > 0.05:
            S(cv, rect(x - 0.018, y - 0.07, x + 0.018, y - 0.04), '#e0dcd0', bv=0.004, sh=0.2)
            S(cv, rect(x - 0.018, y + 0.04, x + 0.018, y + 0.07), '#e0dcd0', bv=0.004, sh=0.2)
    S(cv, poly([(0.47, 0.20), (0.51, 0.20), (0.52, 0.26), (0.46, 0.26)]), '#ffffff', bv=0.006, gl=0.5, sh=0.3)


# ------------------------------------------------------------------------------------------------ information
@tech('information', thread=T)
def hz_tech_slum_upgrading(cv):
    # a hillside of self-built brick houses, a red cable-car cabin gliding over them
    hill = poly([(0.0, 0.40), (0.30, 0.46), (0.70, 0.66), (1.0, 0.76), (1.0, 1.0), (0.0, 1.0)])
    cv.over(vgrad('#6a9a48', '#3a6a2a', 0.4, 1.0), hill)
    rng = cv.rng
    for row in range(6):
        for i in range(9):
            x = 0.04 + i * 0.11 + (0.05 if row % 2 else 0) + rng.uniform(-0.01, 0.01)
            ytop = 0.40 + 0.06 * (x / 0.3) if x < 0.3 else 0.46 + (x - 0.3) * 0.5
            y = ytop + 0.04 + row * 0.09
            if y > 0.98 or (x > 0.72 and y > 0.72):
                continue
            col = ('#c8643a', '#d87a48', '#b85a34', '#e0a070', '#a8d0e0', '#f0d080')[(row * 3 + i) % 6]
            S(cv, rect(x - 0.045, y - 0.05, x + 0.045, y + 0.03), col, bv=0.006, gl=0.3, sh=0.3, ol=0.5)
            D(cv, rect(x - 0.02, y - 0.03, x + 0.0, y - 0.005), '#2a2a32')
    thin(cv, line([(-0.02, 0.10), (1.02, 0.42)], mw(0.008, 0.003)), '#2a2a2a', sh=0.2)
    S(cv, union(rect(0.10, 0.12, 0.14, 0.50), poly([(0.06, 0.12), (0.18, 0.12), (0.12, 0.08)])), '#8a929c', bv=0.006, gl=0.5, sh=0.35)
    gx, gy = 0.54, 0.24
    thin(cv, line([(gx, gy - 0.01), (gx, gy + 0.06)], mw(0.014, 0.006)), '#3a3a40', sh=0.2)
    S(cv, rrect(gx - 0.12, gy + 0.06, gx + 0.12, gy + 0.26, 0.04), vgrad('#e83a2a', '#9a1a12', gy + 0.06, gy + 0.26), bv=0.02, gl=0.7, sh=0.45)
    D(cv, union(rect(gx - 0.09, gy + 0.09, gx - 0.01, gy + 0.16), rect(gx + 0.01, gy + 0.09, gx + 0.09, gy + 0.16)), '#bfe0f0')
    S(cv, rect(gx - 0.05, gy - 0.02, gx + 0.05, gy + 0.01), '#4a4a52', bv=0.006, gl=0.5, sh=0.2)


# ------------------------------------------------------------------------------------------------ nanotech
@tech('nanotech', thread=T)
def hz_tech_arcology_theory(cv):
    # one hyperstructure for a whole city: a terraced mountain of concrete and glass rising from the desert
    cv.over(vgrad('#d8b070', '#a8803a', 0.80, 1.0), band(0.80, 1.02))
    tiers = [(0.08, 0.92, 0.80, 0.70), (0.14, 0.86, 0.70, 0.60), (0.20, 0.80, 0.60, 0.50), (0.27, 0.73, 0.50, 0.40), (0.34, 0.66, 0.40, 0.30), (0.41, 0.59, 0.30, 0.18)]
    for i, (x0, x1, yb, yt) in enumerate(tiers):
        S(cv, poly([(x0, yb), (x0 + 0.04, yt), (x1 - 0.04, yt), (x1, yb)]), hgrad('#d8d4cc', '#8a8680', x0, x1), bv=0.01, gl=0.3, sh=0.35)
        D(cv, rect(x0 + 0.04, yt, x1 - 0.04, yt + 0.015), '#6aa048')                   # the planted terrace edge
        wins = [ell(x, (yb + yt) / 2 + 0.01, 0.01, 0.014) for x in np.arange(x0 + 0.07, x1 - 0.05, 0.045)]
        if wins:
            cv.over('#ffd070', union(*wins))
            cv.glow(union(*wins), '#ffb040', 0.015, 0.4)
    S(cv, union(rect(0.48, 0.08, 0.52, 0.18), ell(0.5, 0.08, 0.035, 0.015)), '#c8ccd2', bv=0.006, gl=0.6, sh=0.3)


# ------------------------------------------------------------------------------------------------ transhuman
@tech('transhuman', thread=T)
def hz_tech_space_settlement_design(cv):
    # a wheel habitat at an angle: land and water inside the rim, spokes to the hub, the flat mirror above
    cx, cy, rx, ry = 0.50, 0.58, 0.38, 0.20
    S(cv, rot(rect(0.18, 0.10, 0.82, 0.18), 8, 0.5, 0.14), vgrad('#f4f8ff', '#8a9ab8', 0.1, 0.18), bv=0.008, gl=0.9, sh=0.3)
    thin(cv, line([(0.5, 0.18), (0.5, cy)], mw(0.014, 0.006)), '#c8ccd2', sh=0.2)
    for a in (0, 90, 180, 270):
        x, y = cx + rx * math.cos(math.radians(a + 45)), cy + ry * math.sin(math.radians(a + 45))
        S(cv, line([(cx, cy), (x, y)], mw(0.022, 0.009)), '#c8ccd2', bv=0.006, gl=0.6, sh=0.2)
    rim = ring(cx, cy, rx, ry, mw(0.075, 0.03))
    S(cv, rim, vgrad('#f2f4f8', '#7a8090', cy - ry, cy + ry), bv=0.03, gl=0.7, sh=0.45)
    inner = ring(cx, cy, rx - 0.012, ry - 0.008, mw(0.03, 0.012)) * band(cy - ry - 0.05, cy + 0.02)
    cv.over('#4a9a3a', inner)
    cv.over('#3a7ac8', inner * np.clip((XN - 0.3) / 0.4, 0, 1) * 0.9)
    cv.over('#2a3a5a', lines([((cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)) - 0.03),
                               (cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)) + 0.03)) for a in range(0, 360, 20)], mw(0.006, 0.0025)) * rim * 0.4)
    S(cv, ell(cx, cy, 0.06, 0.045), '#e8ecf2', bv=0.015, gl=0.8, sh=0.3)
    D(cv, ell(cx, cy, 0.025, 0.018), '#2a3a5a')


if __name__ == '__main__':
    run('icons_r11_tech_ry', ICONS, 'r11_tech_ry', procs=4)
