"""Round 11 "Grandeur" - technology icons of thread RF (the Forum). Painter r11-art-t1, 2026-11-28.

    python icons_r11_tech_rf.py [ids] [--procs 4]      -> art/out/r11_tech_rf/
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
T = 'RF'


def rosette(cv, cx, cy, r, col, centre=None):
    """A pleated ribbon rosette (favour) with two tails."""
    for k in (-1, 1):
        S(cv, poly([(cx + k * r * 0.15, cy + r * 0.4), (cx + k * r * 0.55, cy + r * 1.9), (cx + k * r * 0.32, cy + r * 1.7), (cx + k * r * 0.12, cy + r * 1.95), (cx - k * r * 0.1, cy + r * 0.5)]),
          darken(col, 0.1), bv=0.01, gl=0.4, sh=0.35)
    S(cv, star(cx, cy, r, 18, 0.82), col, bv=0.02, gl=0.5, sh=0.45)
    cv.over(darken(col, 0.3), lines([((cx, cy), (cx + r * 0.95 * math.cos(math.radians(a)), cy + r * 0.95 * math.sin(math.radians(a)))) for a in range(0, 360, 20)], mw(0.006, 0.0025)) * star(cx, cy, r, 18, 0.82) * 0.45)
    S(cv, ell(cx, cy, r * 0.45), centre or lighten(col, 0.25), bv=0.016, gl=0.7, sh=0.2)


def pamphlet(cv, cx, cy, w, h, ang, block='#1a1a1a'):
    m = lambda mm: rot(mm, ang, cx, cy)
    S(cv, m(rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)), vgrad('#f8f2e0', '#dccfae', cy - h / 2, cy + h / 2), bv=0.008, gl=0.2, sh=0.4)
    D(cv, m(rect(cx - w * 0.38, cy - h * 0.40, cx + w * 0.38, cy - h * 0.08)), block)
    cv.over('#f0e8d0', m(union(ell(cx - w * 0.12, cy - h * 0.26, w * 0.10, h * 0.08), rect(cx + w * 0.02, cy - h * 0.34, cx + w * 0.30, cy - h * 0.30))) * 0.8)
    cv.over('#5a5248', m(lines([((cx - w * 0.38, cy + h * (0.02 + 0.08 * i)), (cx + w * (0.38 - 0.1 * (i % 2)), cy + h * (0.02 + 0.08 * i))) for i in range(5)], mw(0.006, 0.0025))) * 0.6)
    D(cv, m(line([(cx - w / 2 + 0.006, cy - h * 0.3), (cx - w / 2 + 0.006, cy + h * 0.3)], mw(0.008, 0.003))), '#8a2a1a')


def chair_top(cv, x, y, s, ang, col):
    """A chair seen from above: square seat and a back rail on the outer side."""
    m = lambda mm: rot(mm, ang, x, y)
    S(cv, m(rrect(x - s * 0.5, y - s * 0.5, x + s * 0.5, y + s * 0.5, s * 0.15)), col, bv=0.012, gl=0.4, sh=0.4)
    S(cv, m(rrect(x - s * 0.55, y - s * 0.72, x + s * 0.55, y - s * 0.50, s * 0.08)), darken(col, 0.25), bv=0.008, gl=0.4, sh=0.3)


# ------------------------------------------------------------------------------------------------ the Forum (8)
@tech('classical', thread=T)
def hz_tech_mixed_constitution(cv):
    # Polybius's balance of the one, the few and the many: three rings joined, borne by one column
    S(cv, union(rect(0.40, 0.66, 0.60, 0.86), rect(0.34, 0.86, 0.66, 0.92)), vgrad('#f4f0e6', '#a8a094', 0.62, 0.92), bv=0.012, gl=0.3, sh=0.4)
    cv.over('#b8b0a2', lines([((x, 0.68), (x, 0.85)) for x in (0.44, 0.48, 0.52, 0.56)], mw(0.006, 0.0025)) * 0.7)
    S(cv, union(rect(0.32, 0.60, 0.68, 0.66), ell(0.32, 0.63, 0.05), ell(0.68, 0.63, 0.05)), '#f0ece0', bv=0.012, gl=0.4, sh=0.35)
    for x in (0.32, 0.68):
        D(cv, ring(x, 0.63, 0.03, 0.03, mw(0.008, 0.003)), '#a8a094')
    rings = ((0.38, 0.32, '#e8b840'), (0.62, 0.32, '#7a3a9a'), (0.50, 0.48, '#f4f2ec'))
    for x, y, c in rings:
        S(cv, ring(x, y, 0.15, 0.15, 0.045), c, bv=0.016, gl=0.7, sh=0.4)
    x, y, c = rings[0]
    S(cv, ring(x, y, 0.15, 0.15, 0.045) * ell(0.45, 0.44, 0.06), c, bv=0.016, gl=0.7, sh=0)
    x, y, c = rings[1]
    S(cv, ring(x, y, 0.15, 0.15, 0.045) * ell(0.50, 0.20, 0.05), c, bv=0.016, gl=0.7, sh=0)


@tech('medieval', thread=T)
def hz_tech_thing_assemblies(cv):
    # the thing-stead: a ring of standing stones on the turf where the free men met under the sky
    S(cv, ell(0.48, 0.70, 0.44, 0.18), vgrad('#7aa858', '#3a6a2a', 0.52, 0.88), bv=0.03, gl=0.2, sh=0.35)
    pos = [(0.48 + 0.34 * math.cos(math.radians(a)), 0.68 + 0.12 * math.sin(math.radians(a))) for a in range(0, 360, 36)]
    for i, (x, y) in enumerate(sorted(pos, key=lambda p: p[1])):
        h = (0.10 + 0.10 * (y - 0.56) / 0.24) * (1.0 + 0.25 * ((i * 7) % 3 - 1))
        w = 0.04 + 0.02 * (y - 0.56) / 0.24
        j = 0.3 * ((i * 5) % 3 - 1)
        S(cv, poly([(x - w, y), (x - w * 0.9, y - h * 0.7), (x - w * (0.5 + j), y - h), (x + w * (0.2 - j), y - h * 1.08), (x + w * 0.85, y - h * 0.6), (x + w, y)]),
          vgrad('#9a968c', '#4a4842', y - h, y), bv=0.01, gl=0.2, sh=0.4)
    S(cv, poly([(0.43, 0.70), (0.44, 0.44), (0.47, 0.30), (0.51, 0.33), (0.54, 0.48), (0.54, 0.70)]), vgrad('#a8a49a', '#4a4842', 0.30, 0.70), bv=0.014, gl=0.25, sh=0.45)
    cv.over('#6a8a4a', lines([((0.44, 0.60), (0.48, 0.58)), ((0.46, 0.50), (0.50, 0.49))], mw(0.008, 0.003)) * 0.5)


@tech('renaissance', thread=T)
def hz_tech_pamphleteering(cv):
    # the cheap stitched pamphlet that carried every quarrel of the age
    pamphlet(cv, 0.40, 0.48, 0.40, 0.56, 14)
    pamphlet(cv, 0.50, 0.46, 0.40, 0.56, -2, block='#2a2018')
    pamphlet(cv, 0.58, 0.50, 0.40, 0.56, -16, block='#1a1a20')
    S(cv, rect(0.14, 0.80, 0.62, 0.88), vgrad('#c8ccd2', '#6a7078', 0.80, 0.88), bv=0.008, gl=0.8, sh=0.4)
    cv.over('#3a3a40', lines([((x, 0.815), (x, 0.865)) for x in np.arange(0.18, 0.56, 0.025)], mw(0.008, 0.003)) * 0.8)


@tech('renaissance', thread=T)
def hz_tech_political_parties(cv):
    # party favours: two rosettes in rival colours on a coat
    S(cv, poly([(-0.02, 0.10), (0.40, 0.98), (-0.02, 0.98)]), '#26262e', bv=0.02, gl=0.2, sh=0.3)
    S(cv, poly([(0.36, -0.02), (1.02, -0.02), (1.02, 0.98), (0.62, 0.98), (0.30, 0.40)]), vgrad('#3a3a46', '#1a1a20', 0.0, 1.0), bv=0.02, gl=0.2, sh=0.4)
    D(cv, line([(0.36, -0.02), (0.30, 0.40), (0.62, 0.98)], mw(0.012, 0.005)), '#4a4a58')
    rosette(cv, 0.40, 0.30, 0.15, '#2a5ad0')
    rosette(cv, 0.66, 0.46, 0.15, '#f08a1a')


@tech('renaissance', thread=T)
def hz_tech_mass_petitions(cv):
    # a monster petition: thousands of names on a roll that unwinds across the floor
    strip = poly([(0.12, 0.24), (0.46, 0.24), (0.70, 0.60), (0.72, 0.90), (0.34, 0.92), (0.30, 0.62)])
    S(cv, strip, vgrad('#fbf6e8', '#d8ccb0', 0.24, 0.92), bv=0.01, gl=0.2, sh=0.4)
    sig = []
    for col in range(3):
        for r in range(12):
            y = 0.30 + r * 0.05
            x0 = 0.18 + col * 0.10 + (y - 0.24) * 0.32
            sig.append([(x0 + 0.012 * i, y + 0.008 * math.sin(i * 1.7 + r + col)) for i in range(7)])
    cv.over('#5a3a1e', lines(sig, mw(0.006, 0.0025)) * strip * 0.8)
    S(cv, union(rect(0.10, 0.17, 0.48, 0.26), ell(0.10, 0.215, 0.025, 0.045), ell(0.48, 0.215, 0.025, 0.045)), vgrad('#f4ecd4', '#b8a888', 0.17, 0.26), bv=0.014, gl=0.4, sh=0.4)
    S(cv, ell(0.60, 0.84, 0.04, 0.03), '#b0201e', bv=0.012, gl=0.7, sh=0.3)
    quill(cv, 0.70, 0.40, 0.42, ang=-55, ink=False)


@tech('atomic', thread=T)
def hz_tech_opinion_polling(cv):
    # the sample survey: a clipboard of tallies drawn up as a bar chart
    S(cv, rrect(0.22, 0.14, 0.70, 0.88, 0.03), vgrad('#a8804e', '#6a4a24', 0.14, 0.88), bv=0.016, gl=0.4, sh=0.45)
    S(cv, rect(0.26, 0.22, 0.66, 0.84), '#fbfaf4', bv=0.006, gl=0.2, sh=0.2)
    S(cv, rrect(0.36, 0.10, 0.56, 0.20, 0.02), vgrad('#e0e4ea', '#7a8088', 0.10, 0.20), bv=0.01, gl=0.8, sh=0.3)
    D(cv, line([(0.30, 0.76), (0.62, 0.76)], mw(0.008, 0.003)), '#3a3a40')
    for i, (h, c) in enumerate(((0.30, '#2a6ad0'), (0.44, '#d84a3a'), (0.18, '#e8b83a'))):
        x = 0.33 + i * 0.10
        S(cv, rect(x, 0.76 - h, x + 0.07, 0.76), c, bv=0.008, gl=0.4, sh=0.2)
    S(cv, taper([(0.60, 0.84), (0.84, 0.46)], 0.04, 0.04), '#f2c230', bv=0.01, gl=0.5, sh=0.4)
    S(cv, poly([(0.585, 0.82), (0.615, 0.855), (0.57, 0.90)]), '#e8c8a0', bv=0.004, gl=0.3, sh=0.2)
    S(cv, taper([(0.83, 0.48), (0.86, 0.43)], 0.04, 0.04), '#e88a9a', bv=0.006, gl=0.4, sh=0.2)


@tech('information', thread=T)
def hz_tech_citizens_assemblies(cv):
    # citizens drawn by lot, seated in a circle round one table
    cx, cy = 0.48, 0.48
    cols = ('#d84a3a', '#2a8ad0', '#e8b83a', '#4aa84a', '#9a4ac8', '#f07a2a', '#3ac8b8', '#e86a9a')
    for i, a in enumerate(range(22, 382, 45)):
        x, y = cx + 0.32 * math.cos(math.radians(a)), cy + 0.32 * math.sin(math.radians(a))
        chair_top(cv, x, y, 0.12, -(a - 90) + 180, cols[i])
    S(cv, ell(cx, cy, 0.19), rgrad(cx - 0.05, cy - 0.06, 0.25, '#d8a468', '#8a5a2a'), bv=0.03, gl=0.5, sh=0.45)
    for x, y, a in ((0.42, 0.42, 12), (0.54, 0.40, -20), (0.52, 0.56, 30), (0.40, 0.54, -8)):
        S(cv, rot(rect(x - 0.035, y - 0.045, x + 0.035, y + 0.045), a, x, y), '#fbfaf4', bv=0.004, gl=0.2, sh=0.25)
    S(cv, ell(cx, cy, 0.04), rgrad(cx - 0.01, cy - 0.01, 0.05, '#e8f8ff', '#5a9ac8'), bv=0.012, gl=0.9, sh=0.3)


@tech('transhuman', thread=T)
def hz_tech_intergenerational_representation(cv):
    # a seat kept for those not yet born: the empty chair, a seedling on its cushion
    cv.add('#3a5aa8', blur(ell(0.48, 0.44, 0.30, 0.36), 0.08) * 0.6)
    S(cv, union(rrect(0.32, 0.08, 0.64, 0.56, 0.05), ell(0.48, 0.10, 0.16, 0.05)), vgrad('#e8ecf4', '#8890a0', 0.06, 0.56), bv=0.02, gl=0.8, sh=0.45)
    S(cv, rrect(0.36, 0.14, 0.60, 0.52, 0.04), vgrad('#3a5ac0', '#14245a', 0.14, 0.52), bv=0.02, gl=0.4, sh=0, ol=0.5)
    S(cv, poly([(0.28, 0.56), (0.68, 0.56), (0.72, 0.66), (0.24, 0.66)]), vgrad('#3a5ac0', '#1a2a6a', 0.56, 0.66), bv=0.016, gl=0.4, sh=0.4)
    S(cv, union(rect(0.26, 0.66, 0.30, 0.90), rect(0.66, 0.66, 0.70, 0.90), rect(0.33, 0.66, 0.36, 0.84), rect(0.60, 0.66, 0.63, 0.84)), '#c8ccd8', bv=0.008, gl=0.8, sh=0.35)
    thin(cv, line([(0.48, 0.60), (0.48, 0.44)], mw(0.014, 0.006)), '#4a8a3a', sh=0.1)
    for k, y, s_ in ((-1, 0.50, 0.07), (1, 0.46, 0.08), (-1, 0.42, 0.06)):
        S(cv, rot(ell(0.48 + k * s_ * 0.6, y, s_ * 0.6, s_ * 0.28), -k * 25, 0.48 + k * s_ * 0.6, y), '#7ad85a', bv=0.01, gl=0.6, sh=0.2)
    cv.glow(ell(0.48, 0.50, 0.08), '#c8ffb0', 0.08, 0.6)


if __name__ == '__main__':
    run('icons_r11_tech_rf', ICONS, 'r11_tech_rf', procs=4)
