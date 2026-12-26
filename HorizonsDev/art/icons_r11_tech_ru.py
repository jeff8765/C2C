"""Round 11 "Grandeur" - technology icons of thread RU (the Courier). Painter r11-art-t1, 2026-11-28.

    python icons_r11_tech_ru.py [ids] [--procs 4]      -> art/out/r11_tech_ru/
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
T = 'RU'


def perforated(x0, y0, x1, y1, r):
    m = rect(x0, y0, x1, y1)
    holes = []
    nx, ny = max(2, int((x1 - x0) / (r * 2.6))), max(2, int((y1 - y0) / (r * 2.6)))
    for i in range(nx + 1):
        x = x0 + (x1 - x0) * i / nx
        holes += [ell(x, y0, r), ell(x, y1, r)]
    for j in range(ny + 1):
        y = y0 + (y1 - y0) * j / ny
        holes += [ell(x0, y, r), ell(x1, y, r)]
    return sub(m, union(*holes))


# ------------------------------------------------------------------------------------------------ the Courier (6)
@tech('medieval', thread=T)
def hz_tech_merchant_couriers(cv):
    # the scarsella of the Italian merchant companies: a courier's pouch carrying sealed letters
    thin(cv, line(bez((0.22, 0.52), (0.46, -0.10), (0.72, 0.52), 24), mw(0.03, 0.012)), '#6a3a1a', sh=0.35, ol=0.5)
    S(cv, rot(rect(0.36, 0.22, 0.62, 0.48), -12, 0.49, 0.35), '#f4ead0', bv=0.008, gl=0.2, sh=0.35)
    cv.over('#8a6a4a', rot(lines([((0.38, 0.22), (0.49, 0.32), (0.60, 0.22))], mw(0.008, 0.003)), -12, 0.49, 0.35) * 0.8)
    S(cv, ell(0.52, 0.34, 0.04), '#b02a24', bv=0.012, gl=0.6, sh=0.2)
    bag = union(rect(0.20, 0.46, 0.76, 0.70), ell(0.48, 0.70, 0.28, 0.19))
    S(cv, bag, vgrad('#a8703c', '#5a3418', 0.46, 0.88), bv=0.03, gl=0.4, sh=0.45)
    flap = poly([(0.20, 0.46), (0.76, 0.46), (0.74, 0.64), (0.48, 0.72), (0.22, 0.64)])
    S(cv, flap, vgrad('#b87a44', '#7a4a22', 0.46, 0.72), bv=0.02, gl=0.4, sh=0.3)
    cv.over('#e8c890', lines([[(0.24, 0.50), (0.24, 0.62), (0.48, 0.69), (0.72, 0.62), (0.72, 0.50)]], mw(0.006, 0.0025)) * 0.5)
    S(cv, rot(rrect(0.42, 0.70, 0.54, 0.74, 0.02), 10, 0.48, 0.72), '#d8c8a0', bv=0.008, gl=0.6, sh=0.3)
    thin(cv, line([(0.48, 0.72), (0.48, 0.80)], mw(0.01, 0.004)), '#5a3418', sh=0.1)


@tech('medieval', thread=T)
def hz_tech_public_post(cv):
    # the post horn hanging at the post road's waymark: the public post for everyone who paid
    S(cv, ell(0.32, 0.88, 0.22, 0.05), '#6a9a48', bv=0.01, gl=0.2, sh=0.3)
    S(cv, rect(0.28, 0.10, 0.34, 0.88), vgrad('#8a5a30', '#4a2c14', 0.1, 0.88), bv=0.01, gl=0.3, sh=0.4)
    S(cv, poly([(0.10, 0.16), (0.56, 0.16), (0.64, 0.21), (0.56, 0.26), (0.10, 0.26)]), '#a8743e', bv=0.012, gl=0.3, sh=0.4)
    S(cv, poly([(0.50, 0.30), (0.10, 0.30), (0.02, 0.35), (0.10, 0.40), (0.50, 0.40)]), '#9a6a38', bv=0.012, gl=0.3, sh=0.4)
    D(cv, rect(0.36, 0.48, 0.44, 0.51), '#3a2a1a')
    posthorn(cv, 0.58, 0.62, 0.50)


@tech('industrial', thread=T)
def hz_tech_postal_reform(cv):
    # Rowland Hill's reform: one cheap prepaid rate, the adhesive stamp on the envelope
    S(cv, rot(rect(0.08, 0.30, 0.88, 0.84), -6, 0.48, 0.57), '#f4ecd8', bv=0.01, gl=0.2, sh=0.45)
    cv.over('#b8a888', rot(lines([((0.08, 0.30), (0.48, 0.60), (0.88, 0.30))], mw(0.008, 0.003)), -6, 0.48, 0.57) * 0.7)
    cv.over('#c83a2a', union(*[ring(0.30, 0.34, r, r, mw(0.01, 0.004)) for r in (0.07, 0.10)]) * 0.75)
    cv.over('#c83a2a', lines([[(0.12 + 0.02 * i, 0.30 + j * 0.03 + 0.01 * math.sin(i)) for i in range(8)] for j in range(3)], mw(0.008, 0.003)) * 0.6)
    st = rot(perforated(0.42, 0.16, 0.72, 0.52, 0.012), 8, 0.57, 0.34)
    S(cv, st, '#f8f4ea', bv=0.006, gl=0.2, sh=0.4)
    S(cv, rot(rect(0.45, 0.19, 0.69, 0.49), 8, 0.57, 0.34), vgrad('#2a2a2e', '#0e0e10', 0.19, 0.49), bv=0.006, gl=0.3, sh=0)
    head = union(ell(0.575, 0.31, 0.06, 0.075), poly([(0.52, 0.34), (0.63, 0.34), (0.66, 0.44), (0.50, 0.44)]),
                 poly([(0.625, 0.30), (0.648, 0.33), (0.628, 0.34)]))
    cv.over('#f0ece0', rot(head, 8, 0.57, 0.34))


@tech('atomic', thread=T)
def hz_tech_operations_research(cv):
    # operational research began at the radar stations: the plotted screen and the best course
    cx, cy, R = 0.47, 0.47, 0.36
    S(cv, ell(cx, cy, R), hgrad('#8a9098', '#2a2e34', cx - R, cx + R), bv=0.03, gl=0.7, sh=0.45)
    scr = ell(cx, cy, R * 0.82)
    S(cv, scr, rgrad(cx, cy, R * 0.85, '#1e6a3a', '#041a0e'), bv=0.012, gl=0.5, sh=0, ol=0.6, depth=-0.6)
    cv.over('#4ae07a', union(*[ring(cx, cy, R * f, R * f, mw(0.006, 0.0025)) for f in (0.27, 0.54)]) * 0.45)
    cv.over('#4ae07a', lines([((cx - R * 0.8, cy), (cx + R * 0.8, cy)), ((cx, cy - R * 0.8), (cx, cy + R * 0.8))], mw(0.005, 0.002)) * 0.35)
    sweep = pie(cx, cy, R * 0.8, -70, -25)
    cv.add('#3ad06a', sweep * scr * 0.35)
    cv.over('#b0ffc0', line([(cx, cy), (cx + R * 0.8 * math.cos(math.radians(-25)), cy + R * 0.8 * math.sin(math.radians(-25)))], mw(0.01, 0.004)))
    for x, y in ((0.30, 0.60), (0.36, 0.54), (0.44, 0.50), (0.52, 0.44), (0.58, 0.38), (0.34, 0.66)):
        glowdot(cv, x, y, 0.012, '#c8ffd0', 0.9)
    cv.over('#ffd040', line([(0.22, 0.70), (0.70, 0.30)], mw(0.014, 0.006)) * scr)
    S(cv, poly([(0.70, 0.30), (0.64, 0.31), (0.67, 0.36)]), '#ffd040', bv=0.004, gl=0.5, sh=0)


@tech('information', thread=T)
def hz_tech_supply_chains(cv):
    # the standard container that tied factory, ship, train and truck into one chain
    x0, y0, w, h, d = 0.08, 0.30, 0.62, 0.30, 0.16
    S(cv, rect(x0, y0, x0 + w, y0 + h), vgrad('#f08a3a', '#b0501a', y0, y0 + h), bv=0.01, gl=0.3, sh=0.45)
    cv.over('#8a3a10', lines([((x, y0 + 0.02), (x, y0 + h - 0.02)) for x in np.arange(x0 + 0.03, x0 + w, 0.035)], mw(0.008, 0.003)) * 0.7)
    S(cv, poly([(x0, y0), (x0 + d, y0 - d * 0.6), (x0 + w + d, y0 - d * 0.6), (x0 + w, y0)]), '#f4a058', bv=0.008, gl=0.3, sh=0)
    S(cv, poly([(x0 + w, y0), (x0 + w + d, y0 - d * 0.6), (x0 + w + d, y0 + h - d * 0.6), (x0 + w, y0 + h)]), '#c8601e', bv=0.008, gl=0.2, sh=0)
    cv.over('#8a3a10', lines([((x0 + w + d * 0.33, y0 - d * 0.2 + 0.02), (x0 + w + d * 0.33, y0 + h - d * 0.2 - 0.02)), ((x0 + w + d * 0.66, y0 - d * 0.4 + 0.02), (x0 + w + d * 0.66, y0 + h - d * 0.4 - 0.02))], mw(0.01, 0.004)) * 0.8)
    D(cv, rect(x0 + 0.06, y0 + 0.06, x0 + 0.22, y0 + 0.14), '#f8f8f4')
    cv.over('#1a1a1a', lines([((x0 + 0.075 + 0.012 * i, y0 + 0.075), (x0 + 0.075 + 0.012 * i, y0 + 0.125)) for i in range(11) if i % 3 != 2], mw(0.006, 0.0025)))
    S(cv, rect(0.16, 0.80, 0.56, 0.84), '#a8804a', bv=0.006, gl=0.3, sh=0.4)
    for x in (0.18, 0.34, 0.50):
        S(cv, rect(x - 0.02, 0.84, x + 0.04, 0.88), '#8a643a', bv=0.004, gl=0.3, sh=0.3)
    for i, (x, y, s_) in enumerate(((0.24, 0.80, 0.20), (0.44, 0.80, 0.18), (0.34, 0.70, 0.16))):
        parcel(cv, x, y - s_ * 0.25, s_, label=False)


@tech('nanotech', thread=T, field='space')
def hz_tech_orbital_refueling(cv):
    # propellant passed from a tanker to a depot in orbit, so that ships need not lift it all from the ground
    K.limb(cv, 'earth', y=0.78, r=0.9)
    cv.add('#6aa8ff', blur(band(0.70, 0.82), 0.03) * 0.25)
    spacecraft(cv, 0.28, 0.34, 0.42, kind='depot', ang=-8)
    spacecraft(cv, 0.68, 0.46, 0.48, kind='tanker', ang=16)
    S(cv, line(bez((0.40, 0.36), (0.52, 0.34), (0.56, 0.44), 14), mw(0.02, 0.008)), '#e8ecf0', bv=0.006, gl=0.8, sh=0.3)
    glowdot(cv, 0.86, 0.14, 0.02, '#fff6d0', 1.0)


if __name__ == '__main__':
    run('icons_r11_tech_ru', ICONS, 'r11_tech_ru', procs=4)
