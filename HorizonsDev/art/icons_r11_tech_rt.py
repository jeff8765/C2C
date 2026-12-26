"""Round 11 "Grandeur" - technology icons of thread RT (the Tomb). Painter r11-art-t1, 2026-11-28.

    python icons_r11_tech_rt.py [ids] [--procs 4]      -> art/out/r11_tech_rt/
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
T = 'RT'


def oil_lamp(cv, cx, cy, s, col='#c8703a'):
    """A Roman clay oil lamp in side view, lit (box height s)."""
    S(cv, union(ell(cx, cy, s * 0.36, s * 0.16), poly([(cx + s * 0.2, cy - s * 0.1), (cx + s * 0.55, cy - s * 0.06), (cx + s * 0.58, cy + s * 0.04), (cx + s * 0.2, cy + s * 0.1)])),
      vgrad(lighten(col, 0.2), darken(col, 0.35), cy - s * 0.16, cy + s * 0.16), bv=0.02, gl=0.5, sh=0.45)
    S(cv, arc(cx - s * 0.36, cy - s * 0.02, s * 0.1, s * 0.1, 90, 270, mw(0.02, 0.008)), darken(col, 0.1), bv=0.006, gl=0.4, sh=0.3)
    D(cv, ell(cx, cy - s * 0.12, s * 0.12, s * 0.04), darken(col, 0.45), depth=-1)
    flame(cv, cx + s * 0.55, cy - s * 0.22, s * 0.32)


# ------------------------------------------------------------------------------------------------ the Tomb (6)
@tech('classical', thread=T)
def hz_tech_mausolea(cv):
    # the monument of Mausolus: podium, Ionic colonnade, stepped pyramid and the four-horse chariot on top
    m = '#f2ece0'
    S(cv, rect(0.18, 0.62, 0.78, 0.90), vgrad('#f4f0e6', '#b0a898', 0.62, 0.9), bv=0.012, gl=0.3, sh=0.45)
    cv.over('#c8c0b0', lines([((0.18, y), (0.78, y)) for y in (0.70, 0.78, 0.86)], mw(0.005, 0.002)) * 0.7)
    S(cv, rect(0.22, 0.58, 0.74, 0.62), m, bv=0.008, gl=0.3, sh=0.3)
    for x in np.linspace(0.25, 0.71, 7):
        S(cv, rect(x - 0.016, 0.42, x + 0.016, 0.58), vgrad('#ffffff', '#c8c0b0', 0.42, 0.58), bv=0.006, gl=0.4, sh=0.2)
    S(cv, rect(0.20, 0.38, 0.76, 0.42), m, bv=0.008, gl=0.3, sh=0.3)
    for i in range(6):
        w = 0.28 - i * 0.04
        y = 0.38 - i * 0.035
        S(cv, rect(0.48 - w, y - 0.035, 0.48 + w, y), vgrad('#f6f2ea', '#c0b8a8', y - 0.035, y), bv=0.005, gl=0.3, sh=0.2)
    S(cv, rect(0.40, 0.11, 0.56, 0.17), '#e8b840', bv=0.006, gl=0.8, sh=0.2)
    for i in range(4):
        x = 0.41 + i * 0.035
        S(cv, union(rect(x, 0.07, x + 0.02, 0.11), ell(x + 0.022, 0.06, 0.012, 0.016)), '#d8a830', bv=0.004, gl=0.8, sh=0.1)
    S(cv, union(ell(0.53, 0.07, 0.035, 0.03), rect(0.53, 0.02, 0.54, 0.07)), '#d8a830', bv=0.004, gl=0.8, sh=0.1)


@tech('classical', thread=T)
def hz_tech_catacomb_burial(cv):
    # galleries cut in the soft tufa, the dead laid in shelf graves, a lamp burning in a niche
    S(cv, rect(-0.02, -0.02, 1.02, 1.02), vgrad('#6a4a30', '#2a1c12', 0.0, 1.0), bv=0, gl=0, sh=0, ol=0)
    cv.img = np.clip(cv.img * (0.85 + 0.3 * noise(cv.rng, 7, 3)[..., None]), 0, 1)
    gal = union(rect(0.30, 0.30, 0.70, 0.96), ell(0.50, 0.30, 0.20, 0.14))
    cv.over(vgrad('#1a120c', '#0a0604', 0.16, 0.96), gal)
    for x0, x1 in ((0.04, 0.26), (0.74, 0.96)):
        for i, y in enumerate((0.16, 0.34, 0.52, 0.70)):
            D(cv, rect(x0, y, x1, y + 0.12), '#1e140c', depth=-1)
            if i % 2 == 0 or x0 > 0.5:
                S(cv, rect(x0 + 0.01, y + 0.01, x1 - 0.01, y + 0.11), vgrad('#d8c8a8', '#a89878', y, y + 0.12), bv=0.004, gl=0.2, sh=0, ol=0.3)
    cv.add('#ffb050', blur(ell(0.50, 0.66, 0.24, 0.20), 0.06) * 0.6)
    oil_lamp(cv, 0.46, 0.74, 0.34)


@tech('renaissance', thread=T)
def hz_tech_parish_registers(cv):
    # the parish register: every baptism, marriage and burial written into one book (England, from 1538)
    book(cv, 0.48, 0.56, 0.74, cover='#4a2a18', open_=True)
    cv.over('#a8281e', lines([((0.48 - 0.30, 0.38), (0.48 - 0.30, 0.74)), ((0.48 + 0.14, 0.36), (0.48 + 0.14, 0.72))], mw(0.006, 0.0025)) * 0.6)
    S(cv, union(rect(0.70, 0.74, 0.84, 0.84), ell(0.77, 0.74, 0.07, 0.02)), '#2a2a34', bv=0.01, gl=0.6, sh=0.4)
    quill(cv, 0.74, 0.56, 0.42, ang=-62, ink=False)


@tech('renaissance', thread=T)
def hz_tech_garden_cemeteries(cv):
    # the garden cemetery (Pere Lachaise, Mount Auburn): a draped urn under a weeping willow
    S(cv, ell(0.48, 0.88, 0.42, 0.06), '#6a9a48', bv=0.01, gl=0.2, sh=0.3)
    S(cv, taper([(0.20, 0.88), (0.22, 0.50), (0.32, 0.20)], 0.07, 0.04), '#5a3a22', bv=0.01, gl=0.3, sh=0.35)
    S(cv, union(ell(0.40, 0.18, 0.28, 0.12), ell(0.22, 0.24, 0.14, 0.10)), '#5a8a3a', bv=0.03, gl=0.2, sh=0.35)
    strands = [bez((x, 0.18), (x + 0.03, 0.34), (x + 0.01, 0.40 + 0.28 * (0.6 + 0.4 * math.sin(i * 1.3))), 10) for i, x in enumerate(np.arange(0.10, 0.70, 0.035))]
    S(cv, lines(strands, mw(0.014, 0.006)), '#7aaa4a', bv=0.006, gl=0.3, sh=0.25)
    m = '#f6f2ea'
    S(cv, rect(0.48, 0.66, 0.72, 0.88), vgrad(m, '#b8b0a0', 0.66, 0.88), bv=0.012, gl=0.3, sh=0.45)
    S(cv, rect(0.46, 0.64, 0.74, 0.68), m, bv=0.008, gl=0.3, sh=0.3)
    urn_ = union(ell(0.60, 0.52, 0.09, 0.08), rect(0.57, 0.58, 0.63, 0.62), rect(0.54, 0.61, 0.66, 0.64), rect(0.56, 0.40, 0.64, 0.45), ell(0.60, 0.40, 0.05, 0.02))
    S(cv, urn_, vgrad('#ffffff', '#b8b0a0', 0.38, 0.64), bv=0.02, gl=0.6, sh=0.4)
    for k in (-1, 1):
        S(cv, ring(0.60 + k * 0.095, 0.49, 0.03, 0.04, mw(0.016, 0.006)) * (rect(0.60 + k * 0.095, 0, 2, 2) if k > 0 else rect(-1, 0, 0.60 + k * 0.095, 2)), '#e8e2d6', bv=0.004, gl=0.5, sh=0.2)
    S(cv, ell(0.60, 0.37, 0.018), '#ffffff', bv=0.006, gl=0.6, sh=0.2)


@tech('nanotech', thread=T)
def hz_tech_ancient_dna(cv):
    # genomes read from old bone: a fossil skull and the helix recovered from it
    bone = '#a88458'
    S(cv, poly([(0.14, 0.68), (0.34, 0.72), (0.42, 0.70), (0.44, 0.56), (0.38, 0.56), (0.34, 0.66), (0.16, 0.64)]), darken(bone, 0.1), bv=0.016, gl=0.3, sh=0.4)   # mandible
    sk = union(ell(0.40, 0.42, 0.24, 0.18), poly([(0.16, 0.42), (0.12, 0.52), (0.13, 0.62), (0.30, 0.64), (0.40, 0.56), (0.36, 0.44)]))
    S(cv, sk, rgrad(0.36, 0.34, 0.36, lighten(bone, 0.3), darken(bone, 0.3)), bv=0.03, gl=0.3, sh=0.45)
    S(cv, line([(0.13, 0.42), (0.28, 0.40)], 0.035), lighten(bone, 0.1), bv=0.01, gl=0.3, sh=0.1)                      # brow ridge
    D(cv, ell(0.21, 0.48, 0.05, 0.045), '#24160c', depth=-1)                                                          # orbit
    D(cv, poly([(0.13, 0.52), (0.17, 0.52), (0.15, 0.58)]), '#24160c', depth=-1)                                     # nose
    D(cv, ell(0.40, 0.50, 0.03, 0.035), '#3a2414', depth=-1)                                                          # ear opening
    cv.over('#efe2c8', union(*[rect(0.15 + 0.03 * i, 0.62, 0.17 + 0.03 * i, 0.66) for i in range(5)]))                  # teeth
    cv.over(darken(bone, 0.35), lines([((0.30, 0.30), (0.44, 0.26), (0.56, 0.34))], mw(0.006, 0.0025)) * 0.5)
    cv.glow(ell(0.70, 0.46, 0.10, 0.30), '#4ac8ff', 0.06, 0.5)
    helix(cv, 0.70, 0.46, 0.72, c1='#5ad8ff', c2='#a8f0ff', ang=-6)
    for x, y in ((0.52, 0.30), (0.56, 0.62), (0.86, 0.22)):
        glowdot(cv, x, y, 0.01, '#bff0ff', 0.8)


@tech('nanotech', thread=T)
def hz_tech_digital_afterlife(cv):
    # memory kept as an archive of light: the glowing record of a life, a white flower laid before it
    cx, cy, s = 0.48, 0.40, 0.22
    top = poly([(cx, cy - s), (cx + s, cy - s * 0.5), (cx, cy), (cx - s, cy - s * 0.5)])
    left = poly([(cx - s, cy - s * 0.5), (cx, cy), (cx, cy + s), (cx - s, cy + s * 0.5)])
    right = poly([(cx, cy), (cx + s, cy - s * 0.5), (cx + s, cy + s * 0.5), (cx, cy + s)])
    cv.glow(union(top, left, right), '#9ab8ff', 0.10, 0.9)
    S(cv, left, '#8aa8f0', bv=0.006, gl=0.6, sh=0.3, ol=0.4)
    S(cv, right, '#5a78d0', bv=0.006, gl=0.6, sh=0.3, ol=0.4)
    S(cv, top, '#e8f0ff', bv=0.006, gl=0.8, sh=0, ol=0.4)
    cv.add('#ffffff', union(left, right) * lines([((cx - s, cy - s * 0.5 + i * 0.06), (cx, cy + i * 0.06)) for i in range(4)] + [((cx, cy + i * 0.06), (cx + s, cy - s * 0.5 + i * 0.06)) for i in range(4)], mw(0.006, 0.0025)) * 0.5)
    cv.add('#c8d8ff', blur(ell(cx, 0.80, 0.30, 0.05), 0.03) * 0.5)
    thin(cv, line(bez((0.26, 0.86), (0.40, 0.80), (0.56, 0.82), 10), mw(0.012, 0.005)), '#4a8a3a', sh=0.2)
    S(cv, rot(ell(0.38, 0.81, 0.04, 0.015), 20, 0.38, 0.81), '#5aa04a', bv=0.006, gl=0.4, sh=0.1)
    for a in range(0, 360, 60):
        x, y = 0.58 + 0.04 * math.cos(math.radians(a)), 0.80 + 0.03 * math.sin(math.radians(a))
        S(cv, rot(ell(x, y, 0.04, 0.018), -a, x, y), '#ffffff', bv=0.008, gl=0.5, sh=0.2)
    S(cv, ell(0.58, 0.80, 0.015), '#f0d060', bv=0.004, gl=0.6, sh=0)


if __name__ == '__main__':
    run('icons_r11_tech_rt', ICONS, 'r11_tech_rt', procs=4)
