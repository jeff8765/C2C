"""Round 11 "Grandeur" - batch NB: seven role-line promotions of four ranks (painter r11-art-u1).

    python icons_r11_nb.py [ids] [--procs 4]     -> art/out/r11_nb/icon, big, sheets, lint

One emblem per LINE on its own field colour; the four ranks of a line are the same emblem + 1..4 gold pips nestled in
the lower-right corner along the rim (`promo(..., rank=n, marks='pips')`) - the convention of the pack's installed
role lines (round 8, batch NV), which the lint flags as look-alikes on purpose.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)


def knight_piece(cv, cx, cy, s, col='#f2ece0'):
    m = union(poly([(cx - s * 0.28, cy + s * 0.4), (cx - s * 0.2, cy + s * 0.05), (cx - s * 0.26, cy - s * 0.2), (cx - s * 0.06, cy - s * 0.44),
                    (cx + s * 0.06, cy - s * 0.42), (cx + s * 0.3, cy - s * 0.12), (cx + s * 0.26, cy - s * 0.02), (cx + s * 0.06, cy - s * 0.08),
                    (cx + s * 0.18, cy + s * 0.4)]), rect(cx - s * 0.34, cy + s * 0.38, cx + s * 0.28, cy + s * 0.48))
    S(cv, m, col, bv=0.02, gl=0.6, sh=0.5, ol=0.7)
    D(cv, ell(cx + s * 0.02, cy - s * 0.24, s * 0.03), '#2a2a2a')
    D(cv, line([(cx - s * 0.04, cy - s * 0.40), (cx - s * 0.20, cy - s * 0.12)], s * 0.05), darken(col, 0.25))


def e_stratagems(cv):
    # an open scroll lying across, a chess knight standing on it
    w, y = 0.58, 0.62
    S(cv, poly([(0.5 - w / 2, y - 0.06), (0.5 + w / 2, y - 0.06), (0.5 + w / 2 + 0.03, y + 0.08), (0.5 - w / 2 - 0.03, y + 0.08)]), '#f2e4c0', bv=0.012, gl=0.3, sh=0.45)
    cv.over('#7a4a2a', lines([((0.5 - w / 2 + 0.06 + 0.02 * k, y - 0.03 + 0.035 * k), (0.5 + w / 2 - 0.06 - 0.02 * (k % 2), y - 0.03 + 0.035 * k)) for k in range(4)], mw(0.008, 0.003)) * 0.5)
    for x in (0.5 - w / 2 - 0.02, 0.5 + w / 2 + 0.02):
        S(cv, union(rrect(x - 0.035, y - 0.08, x + 0.035, y + 0.10, 0.03)), '#d8c08a', bv=0.016, gl=0.5, sh=0.4)
        S(cv, ell(x, y - 0.08, 0.035, 0.015), '#8a5a2a', bv=0.004, sh=0)
    knight_piece(cv, 0.5, 0.40, 0.40)


def e_counter_battery(cv):
    # two crossed gun barrels inside a range-finding circle with cross hairs
    cx, cy = 0.5, 0.46
    for a in (35, -35):
        p0 = (cx - 0.24 * math.cos(math.radians(a)), cy + 0.24 * math.sin(math.radians(a)))
        p1 = (cx + 0.26 * math.cos(math.radians(a)), cy - 0.26 * math.sin(math.radians(a)))
        S(cv, taper([p0, p1], 0.085, 0.055), vgrad('#7a7e86', '#2a2c32', cy - 0.25, cy + 0.25), bv=0.02, gl=0.7, sh=0.45)
        S(cv, ell(p0[0], p0[1], 0.045), '#3a3c42', bv=0.01, gl=0.6, sh=0.3)
        D(cv, ell(p1[0], p1[1], 0.02), '#0a0a0c')
    S(cv, ring(cx, cy, 0.27, 0.27, 0.028), '#ff5a3a', bv=0.008, gl=0.6, sh=0.4)
    S(cv, union(rect(cx - 0.005 - 0.006, cy - 0.33, cx + 0.011, cy - 0.17), rect(cx - 0.011, cy + 0.17, cx + 0.011, cy + 0.33),
                rect(cx - 0.33, cy - 0.011, cx - 0.17, cy + 0.011), rect(cx + 0.17, cy - 0.011, cx + 0.33, cy + 0.011)), '#ff5a3a', bv=0.004, gl=0.5, sh=0.3)
    S(cv, ell(cx, cy, 0.03), '#ff5a3a', bv=0.006, gl=0.6, sh=0.2)


def horse_head(cv, cx, cy, s, col='#8a5430', mane='#3a2414', d=-1):
    """A horse's head and neck in profile (facing d), box of height s."""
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


def e_horse_care(cv):
    horse_head(cv, 0.52, 0.40, 0.48, d=1)
    S(cv, ell(0.5, 0.70, 0.11), '#f4f2ea', bv=0.014, gl=0.5, sh=0.45)
    S(cv, union(rect(0.475, 0.62, 0.525, 0.78), rect(0.42, 0.675, 0.58, 0.725)), '#2a9a3a', bv=0.008, gl=0.5, sh=0)


def e_replenishment(cv):
    # seen from above: two ships steaming side by side, bows up, joined by two sagging fuel hoses, their wakes behind
    for x, L, w, col in ((0.33, 0.58, 0.15, '#7a8492'), (0.67, 0.50, 0.12, '#5a6878')):
        y0, y1 = 0.46 - L / 2, 0.46 + L / 2
        cv.add('#ffffff', blur(union(line([(x - w * 0.4, y1), (x - w * 1.2, y1 + 0.16)], 0.02), line([(x + w * 0.4, y1), (x + w * 1.2, y1 + 0.16)], 0.02)), 0.01) * 0.5)
        hullm = poly([(x, y0)] + [(x + w / 2 * math.sin(t), y0 + (y1 - y0) * (1 - math.cos(t)) * 0.45) for t in np.linspace(0.15, math.pi / 2, 8)] +
                     [(x + w / 2, y1 - 0.03), (x + w * 0.4, y1), (x - w * 0.4, y1), (x - w / 2, y1 - 0.03)] +
                     [(x - w / 2 * math.sin(t), y0 + (y1 - y0) * (1 - math.cos(t)) * 0.45) for t in np.linspace(math.pi / 2, 0.15, 8)])
        S(cv, hullm, hgrad(lighten(col, 0.25), darken(col, 0.25), x - w / 2, x + w / 2), bv=0.02, gl=0.6, sh=0.5)
        S(cv, rrect(x - w * 0.28, 0.46 + L * 0.05, x + w * 0.28, 0.46 + L * 0.30, 0.012), '#eceae4', bv=0.01, gl=0.5, sh=0.3)
        S(cv, rect(x - w * 0.18, 0.46 + L * 0.12, x + w * 0.18, 0.46 + L * 0.18), '#2a3a52', bv=0.004, gl=0.5, sh=0)
        for yy in (0.46 - L * 0.12, 0.46 - L * 0.02):
            S(cv, ell(x, yy, w * 0.14), '#3a3a40', bv=0.006, gl=0.5, sh=0.2)
    for y in (0.40, 0.50):
        pts = bez((0.36, y), (0.50, y + 0.05), (0.665, y), 12)
        S(cv, line(pts, mw(0.022, 0.009)), '#f0a828', bv=0.006, gl=0.6, sh=0.3)


def e_night_operations(cv):
    S(cv, sub(ell(0.68, 0.24, 0.11), ell(0.73, 0.21, 0.10)), '#fff2b0', bv=0.01, gl=0.6, sh=0, ol=0.3)
    cv.glow(sub(ell(0.68, 0.24, 0.11), ell(0.73, 0.21, 0.10)), '#fff2b0', 0.05, 0.6)
    for x, y in ((0.30, 0.22), (0.40, 0.30), (0.24, 0.36), (0.80, 0.42)):
        glowdot(cv, x, y, 0.012, '#ffffff', 0.7)
    cv.over('#0c1020', ell(0.5, 0.80, 0.36, 0.06) * 0.8)
    dark = '#06080e'
    person(cv, 0.44, 0.82, 0.64, d=1, pose='shoulder', coat=dark, legs=dark, skin=dark, head='helmet', headc=dark, weapon_='rifle')


def e_electronic_warfare(cv):
    cx, cy = 0.5, 0.46
    S(cv, ell(cx, cy, 0.30), rgrad(cx, cy, 0.32, '#1a6a3a', '#041a0e'), bv=0.02, gl=0.6, sh=0.45)
    cv.over('#5aff8a', union(ring(cx, cy, 0.20, 0.20, mw(0.008, 0.003)), ring(cx, cy, 0.10, 0.10, mw(0.008, 0.003)),
                             line([(cx - 0.29, cy), (cx + 0.29, cy)], mw(0.006, 0.0025)), line([(cx, cy - 0.29), (cx, cy + 0.29)], mw(0.006, 0.0025))) * 0.45)
    cv.add('#5aff8a', pie(cx, cy, 0.29, 280, 330) * 0.35)
    S(cv, ring(cx, cy, 0.30, 0.30, 0.03), '#8a9098', bv=0.008, gl=0.7, sh=0.3)
    pl = union(ell(cx, cy, 0.022, 0.09), poly([(cx - 0.12, cy + 0.01), (cx, cy - 0.03), (cx + 0.12, cy + 0.01), (cx + 0.12, cy + 0.035), (cx, cy + 0.02), (cx - 0.12, cy + 0.035)]),
               poly([(cx - 0.05, cy + 0.08), (cx + 0.05, cy + 0.08), (cx + 0.05, cy + 0.10), (cx - 0.05, cy + 0.10)]))
    S(cv, pl, '#e8f8ec', bv=0.006, gl=0.6, sh=0.3)
    zz = [(0.12, 0.30), (0.26, 0.40), (0.30, 0.30), (0.46, 0.44), (0.52, 0.32), (0.70, 0.50), (0.74, 0.40), (0.90, 0.56)]
    cv.glow(line(zz, 0.03), '#ffe040', 0.03, 0.7)
    S(cv, line(zz, mw(0.032, 0.013)), '#ffe040', bv=0.006, gl=0.8, sh=0.4)


def e_protocol(cv):
    cx, cy = 0.5, 0.46
    S(cv, rot(rect(cx - 0.30, cy - 0.19, cx + 0.30, cy + 0.19), 8, cx, cy), '#f6efdc', bv=0.014, gl=0.3, sh=0.5)
    D(cv, rot(lines([((cx - 0.30, cy - 0.19), (cx, cy + 0.04), (cx + 0.30, cy - 0.19))], mw(0.010, 0.004)), 8, cx, cy), '#b8a880')
    S(cv, rot(union(rect(cx - 0.31, cy - 0.025, cx + 0.31, cy + 0.025), rect(cx - 0.025, cy - 0.20, cx + 0.025, cy + 0.20)), 8, cx, cy), vgrad('#f4d070', '#b8861e', cy - 0.2, cy + 0.2), bv=0.008, gl=0.7, sh=0.2)   # art fix pass: gold tape, not a red cross on white
    for k in (-1, 1):
        S(cv, poly([(cx, cy + 0.02), (cx + k * 0.10, cy + 0.26), (cx + k * 0.04, cy + 0.24), (cx + k * 0.02, cy + 0.30)]), '#c8961e', bv=0.006, gl=0.5, sh=0.3)
    S(cv, ell(cx, cy + 0.01, 0.075), '#b8181e', bv=0.02, gl=0.75, sh=0.35)
    D(cv, star(cx, cy + 0.01, 0.04, 6, 0.5), '#7a0a10')


LINES = (('stratagems', 'indigo', e_stratagems), ('counter_battery', '#5a4a3a', e_counter_battery),
         ('horse_care', 'green', e_horse_care), ('replenishment', 'blue', e_replenishment),
         ('night_operations', '#34447a', e_night_operations), ('electronic_warfare', 'teal', e_electronic_warfare),
         ('protocol', 'violet', e_protocol))

for _name, _col, _fn in LINES:
    for _n in (1, 2, 3, 4):
        def _body(cv, _f=_fn):
            _f(cv)
        _body.__name__ = 'hz_promo_%s%d' % (_name, _n)
        promo(_col, rank=_n, marks='pips')(_body)


if __name__ == '__main__':
    run('icons_r11_nb', ICONS, 'r11_nb', procs=4)
