"""Round 14 "Cavalcade" - thread NF "the Long Flight" (aviation and space medicine): 4 technology icons, 10 building
icons, 2 World Wonders and the capstone (icon + splash from one scene each), of content/r14/staging/NF/_work/art_NF.tsv.
Painter r14-art-t1, 2026-12-06. No red cross anywhere (medical things are shown by bed, bag, dial, stethoscope).

    python icons_r14_nf.py [ids] --procs 4                                                         -> out/r14_nf/icon
    $env:PAINT_MODE='splash'; python icons_r14_nf.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r14_nf/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import lightpool, bez3                                     # noqa: F401
from icons_r11_wm import figure, crowd, tex, specks, blobm, smoke                # noqa: F401
from icons_r11_ph import glowline                                                # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05


# ===================================================================================== helpers
def dial(cv, cx, cy, r, face='#f4f0e4', rim=BRASS, needle=-40, ticks=10, col='#1a1a1e', sh=0.35):
    """A round gauge: bevelled rim, pale face, tick marks, one needle (deg, 0 = up, positive = clockwise)."""
    S(cv, ell(cx, cy, r, r), rim, bv=r * 0.25, gl=0.7, sh=sh, ol=0.6)
    D(cv, ell(cx, cy, r * 0.80, r * 0.80), face, gl=0.5)
    segs = []
    for i in range(ticks + 1):
        a = math.radians(-135 + 270 * i / ticks)
        segs.append(((cx + r * 0.68 * math.sin(a), cy - r * 0.68 * math.cos(a)), (cx + r * 0.56 * math.sin(a), cy - r * 0.56 * math.cos(a))))
    cv.over(col, lines(segs, mw(0.006, 0.002)) * 0.8)
    a = math.radians(needle)
    cv.over('#c8281e', line([(cx, cy), (cx + r * 0.62 * math.sin(a), cy - r * 0.62 * math.cos(a))], max(r * 0.08, mw(0.008, 0.003))))
    D(cv, ell(cx, cy, r * 0.10, r * 0.10), col)


def biplane(cv, cx, base, s, d=1, col='#c8b88a', trim='#6a5a3a'):
    """A First World War trainer biplane on the grass, tail down: fuselage, two wings with struts, tail, wheels."""
    struts = [((cx + d * s * 0.02, base - s * 0.30), (cx + d * s * 0.02, base - s * 0.52)), ((cx + d * s * 0.20, base - s * 0.32), (cx + d * s * 0.20, base - s * 0.52))]
    thin(cv, lines(struts + [((cx + d * s * 0.20, base - s * 0.06), (cx + d * s * 0.14, base - s * 0.28)), ((cx + d * s * 0.20, base - s * 0.06), (cx + d * s * 0.30, base - s * 0.30))],
                   mw(0.008, 0.003)), trim, sh=0.1)
    fus = [(cx + d * s * 0.42, base - s * 0.38), (cx + d * s * 0.44, base - s * 0.26), (cx - d * s * 0.36, base - s * 0.16), (cx - d * s * 0.46, base - s * 0.18),
           (cx - d * s * 0.40, base - s * 0.25), (cx + d * s * 0.05, base - s * 0.38)]
    S(cv, poly(fus), vgrad(lighten(col, 0.1), darken(col, 0.2), base - s * 0.38, base - s * 0.16), bv=0.006, gl=0.35, sh=0.3)
    S(cv, poly([(cx - d * s * 0.36, base - s * 0.22), (cx - d * s * 0.42, base - s * 0.40), (cx - d * s * 0.47, base - s * 0.40), (cx - d * s * 0.46, base - s * 0.19)]), col, bv=0.004, gl=0.3, sh=0.2)
    for (y, x0, x1) in ((0.54, -0.06, 0.30), (0.31, -0.02, 0.28)):
        a, b = sorted((cx + d * s * x0, cx + d * s * x1))
        S(cv, rrect(a, base - s * y - s * 0.022, b, base - s * y + s * 0.022, s * 0.02), lighten(col, 0.08), bv=0.004, gl=0.4, sh=0.25)
    D(cv, ell(cx + d * s * 0.10, base - s * 0.37, s * 0.04, s * 0.02), '#3a2a1a')
    thin(cv, line([(cx + d * s * 0.46, base - s * 0.46), (cx + d * s * 0.46, base - s * 0.18)], mw(0.008, 0.003)), '#5a3a1e', sh=0)
    for x in (cx + d * s * 0.16, cx + d * s * 0.26):
        S(cv, ell(x, base - s * 0.06, s * 0.06, s * 0.06), '#2a2a2a', bv=0.006, gl=0.3, sh=0.3)


def wings(cv, cx, cy, s, col='#d8dce2'):
    """A pair of spread silver wings (aviator's badge style), centre (cx, cy), span about 2 s."""
    for k in (-1, 1):
        fs = []
        for i in range(4):
            L = s * (0.95 - i * 0.18)
            y = cy - s * 0.10 + i * s * 0.08
            fs.append(rot(ell(cx + k * (L / 2 + s * 0.08), y, L / 2, s * 0.055), k * (8 - i * 4), cx, cy))
        S(cv, union(*fs), vgrad(lighten(col, 0.2), darken(col, 0.25), cy - s * 0.2, cy + s * 0.25), bv=s * 0.03, gl=0.8, sh=0.3, ol=0.55)


def bunk(cv, x0, x1, y, h, col='#8a8e96', blanket='#5a6a8a'):
    S(cv, rect(x0, y, x1, y + h), col, bv=0.004, gl=0.4, sh=0.35)
    D(cv, rect(x0 + 0.01, y - h * 0.6, x1 - 0.01, y + 0.002), blanket, gl=0.3)
    D(cv, rrect(x0 + 0.012, y - h * 0.9, x0 + (x1 - x0) * 0.25, y - h * 0.3, 0.008), '#f2f0e8')


def capsule_v(cv, cx, base, w, h, col='#d8dce2'):
    """A sealed silver test capsule standing upright: rounded ends, a round hatch, bolt ring."""
    m = rrect(cx - w / 2, base - h, cx + w / 2, base, w / 2)
    S(cv, m, hgrad(lighten(col, 0.25), darken(col, 0.35), cx - w / 2, cx + w / 2), bv=w * 0.2, gl=0.8, sh=0.45)
    D(cv, ell(cx, base - h * 0.45, w * 0.24, w * 0.24), darken(col, 0.15), gl=0.6)
    D(cv, ell(cx, base - h * 0.45, w * 0.13, w * 0.13), '#2a3a4a', gl=0.9)
    cv.over(darken(col, 0.3), lines([((cx - w / 2, base - h * f), (cx + w / 2, base - h * f)) for f in (0.2, 0.75)], mw(0.006, 0.002)) * m * 0.6)


def module_h(cv, x0, x1, cy, r, col='#c8ccd2', hatch=True):
    """A long sealed silver module lying on its side: cylinder with domed ends and a small round hatch."""
    m = union(rect(x0 + r * 0.4, cy - r, x1 - r * 0.4, cy + r), ell(x0 + r * 0.4, cy, r * 0.4, r), ell(x1 - r * 0.4, cy, r * 0.4, r))
    S(cv, m, vgrad(lighten(col, 0.3), darken(col, 0.35), cy - r, cy + r), bv=r * 0.25, gl=0.7, sh=0.45)
    cv.over(darken(col, 0.3), lines([((x, cy - r), (x, cy + r)) for x in np.arange(x0 + r, x1 - r * 0.5, r * 1.4)], mw(0.006, 0.002)) * m * 0.5)
    if hatch:
        hx = (x0 + x1) / 2
        D(cv, ell(hx, cy + r * 0.1, r * 0.32, r * 0.32), darken(col, 0.12), gl=0.6)
        D(cv, ell(hx, cy + r * 0.1, r * 0.18, r * 0.18), '#203040', gl=0.9)


def tardigrade(cv, cx, cy, s, col='#e8b060'):
    """A water bear: a plump segmented body on eight stubby clawed legs, a round snout."""
    legs = [rrect(cx + k * s * 0.17 - s * 0.05, cy + s * 0.10, cx + k * s * 0.17 + s * 0.05, cy + s * 0.32, s * 0.04) for k in (-1.5, -0.5, 0.5, 1.5)]
    S(cv, union(*legs), darken(col, 0.15), bv=s * 0.03, gl=0.3, sh=0.3)
    cv.over('#3a2a1a', lines([((cx + k * s * 0.17 - s * 0.03, cy + s * 0.32), (cx + k * s * 0.17 + s * 0.03, cy + s * 0.35)) for k in (-1.5, -0.5, 0.5, 1.5)], mw(0.006, 0.002)))
    body = union(ell(cx, cy, s * 0.42, s * 0.20), ell(cx + s * 0.40, cy - s * 0.02, s * 0.12, s * 0.12))
    S(cv, body, rgrad(cx - s * 0.1, cy - s * 0.12, s * 0.6, lighten(col, 0.3), darken(col, 0.25)), bv=s * 0.08, gl=0.6, sh=0.35)
    cv.over(darken(col, 0.3), lines([((cx + k * s * 0.14, cy - s * 0.18), (cx + k * s * 0.15, cy + s * 0.16)) for k in (-2, -1, 0, 1)], mw(0.006, 0.002)) * body * 0.5)
    D(cv, ell(cx + s * 0.48, cy - s * 0.02, s * 0.03, s * 0.03), '#3a2a1a')


# ===================================================================================== technologies
@tech('atomic')
def hz_tech_aviation_medicine(cv):
    """A pilot's oxygen mask with its corrugated hose, a small pressure gauge beside it."""
    hose = bez3((0.40, 0.64), (0.40, 0.86), (0.70, 0.94), (0.86, 0.74), 30)
    S(cv, line(hose, 0.07), '#2a2c28', bv=0.02, gl=0.4, sh=0.4)
    cv.over('#4a4c48', lines([(hose[i], hose[i + 1]) for i in range(0, len(hose) - 1, 2)], 0.07) * 0.0)
    for i in range(1, len(hose) - 1, 2):
        D(cv, ell(hose[i][0], hose[i][1], 0.028, 0.028), '#3a3c38', bv=0.004, gl=0.5)
    m = union(ell(0.38, 0.42, 0.20, 0.24), poly([(0.26, 0.56), (0.50, 0.56), (0.44, 0.68), (0.32, 0.68)]))
    S(cv, m, vgrad('#7a8a4a', '#3a4a22', 0.18, 0.68), bv=0.04, gl=0.4, sh=0.45)
    D(cv, ell(0.38, 0.44, 0.13, 0.16), '#1e221a', depth=-1)
    S(cv, rrect(0.32, 0.60, 0.44, 0.70, 0.02), '#2a2c28', bv=0.01, gl=0.5, sh=0.2)
    thin(cv, lines([((0.18, 0.36), (0.08, 0.26)), ((0.58, 0.36), (0.70, 0.24))], mw(0.02, 0.008)), '#5a4a30', sh=0.2)
    dial(cv, 0.72, 0.34, 0.15, needle=30)


@tech('atomic')
def hz_tech_space_medicine(cv):
    """A white space helmet with a stethoscope draped over it; a heart-rate dial beside."""
    cx, cy, r = 0.44, 0.48, 0.28
    S(cv, union(ell(cx, cy, r, r), rect(cx - r * 0.9, cy + r * 0.4, cx + r * 0.9, cy + r * 1.05)), rgrad(cx - r * 0.4, cy - r * 0.4, r * 1.8, '#ffffff', '#9aa0aa'), bv=0.04, gl=0.7, sh=0.45)
    S(cv, rect(cx - r * 1.0, cy + r * 0.95, cx + r * 1.0, cy + r * 1.18), '#b8bcc4', bv=0.01, gl=0.6, sh=0.3)
    S(cv, ell(cx + 0.03, cy + 0.01, r * 0.66, r * 0.56), rgrad(cx - 0.05, cy - 0.08, r * 0.9, '#3a5a9a', '#0a1430'), bv=0.03, gl=0.9, sh=0.2)
    cv.add('#ffffff', ell(cx - 0.06, cy - 0.06, 0.06, 0.03) * 0.5)
    tube = bez3((0.30, 0.20), (0.62, 0.08), (0.78, 0.30), (0.66, 0.52), 24) + bez3((0.66, 0.52), (0.58, 0.70), (0.76, 0.82), (0.84, 0.78), 16)[1:]
    S(cv, line(tube, mw(0.022, 0.008)), '#1a1a20', bv=0.006, gl=0.6, sh=0.35)
    S(cv, ell(0.84, 0.78, 0.05, 0.05), '#d8dce2', bv=0.012, gl=0.9, sh=0.35)
    thin(cv, lines([((0.30, 0.20), (0.24, 0.26)), ((0.30, 0.20), (0.36, 0.26))], mw(0.016, 0.006)), '#c8ccd2', sh=0.2)
    dial(cv, 0.80, 0.32, 0.11, face='#0e1a2a', rim='#c8ccd4', needle=50, col='#7af0a0')


@tech('transhuman', field='field')
def hz_tech_synthetic_torpor(cv):
    """A dormouse curled asleep in a round nest of dry grass, frost crystals around it: torpor, cool and still."""
    cv.add('#9ad0ff', blur(ell(0.50, 0.52, 0.42, 0.36), 0.06) * 0.18)
    # the nest: a shallow bowl of woven grass with a clear dark rim
    nest = ell(0.50, 0.70, 0.40, 0.17)
    S(cv, nest, vgrad('#c8c0a0', '#7a7258', 0.53, 0.87), bv=0.03, gl=0.3, sh=0.45, ol=0.9)
    cv.over('#5a5440', lines([((0.12 + 0.05 * k, 0.62 + 0.03 * (k % 3)), (0.20 + 0.05 * k, 0.80 - 0.03 * (k % 2))) for k in range(14)], mw(0.008, 0.003)) * nest * 0.6)
    D(cv, ell(0.50, 0.64, 0.33, 0.07), '#4a4434', depth=-1)
    # the curled animal: a round grey-blue ball, the furry tail wrapped over it, the head tucked in
    fur = '#9aaac4'
    S(cv, ell(0.50, 0.52, 0.25, 0.20), rgrad(0.44, 0.44, 0.30, '#dce6f4', '#5a6a88'), bv=0.05, gl=0.5, sh=0.4, ol=0.95)
    tail = bez3((0.28, 0.62), (0.22, 0.34), (0.50, 0.26), (0.70, 0.40), 24)
    S(cv, taper(tail, 0.06, 0.09), vgrad('#e8eef8', '#7a8aa8', 0.26, 0.62), bv=0.03, gl=0.5, sh=0.35, ol=0.9)
    S(cv, ell(0.62, 0.58, 0.11, 0.09), rgrad(0.60, 0.55, 0.12, '#e8eef8', '#7a8aa8'), bv=0.03, gl=0.5, sh=0.3, ol=0.9)
    S(cv, ell(0.58, 0.49, 0.035, 0.045), '#c8d4e8', bv=0.012, gl=0.4, sh=0.2, ol=0.8)
    cv.over('#1e2638', arc(0.64, 0.57, 0.03, 0.016, 20, 160, mw(0.012, 0.005)))
    S(cv, ell(0.72, 0.61, 0.018, 0.014), '#e8a8b8', bv=0.006, gl=0.4, sh=0.2)
    S(cv, ell(0.56, 0.66, 0.04, 0.02), '#e8c8d0', bv=0.006, gl=0.3, sh=0.2)
    # frost: a few six-armed crystals
    for (x, y, r) in ((0.18, 0.20, 0.05), (0.82, 0.24, 0.06), (0.86, 0.50, 0.035)):
        cv.over('#e8f6ff', lines([((x - r * math.cos(math.radians(a)), y - r * math.sin(math.radians(a))), (x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a)))) for a in (0, 60, 120)], mw(0.008, 0.003)) * 0.9)

@tech('stellar')
def hz_tech_engineered_radioresistance(cv):
    """A water bear inside a glowing shield-shaped ring, a DNA helix behind it."""
    helix(cv, 0.50, 0.50, 0.84, c1='#3ac8c0', c2='#1a7a8a', ang=-30)
    cv.mul(ell(0.5, 0.5, 0.36, 0.36) * 0.35, 1.0)
    sh_ = poly([(0.20, 0.20), (0.80, 0.20), (0.80, 0.52), (0.50, 0.86), (0.20, 0.52)])
    ring_ = sub(sh_, poly([(0.26, 0.26), (0.74, 0.26), (0.74, 0.50), (0.50, 0.78), (0.26, 0.50)]))
    cv.glow(ring_, '#ffc860', 0.04, 0.9)
    S(cv, ring_, vgrad('#ffe08a', '#c88a2a', 0.2, 0.86), bv=0.012, gl=0.7, sh=0.3)
    tardigrade(cv, 0.47, 0.46, 0.40)


# ===================================================================================== Atomic buildings
@building('atomic', 'lab')
def hz_altitude_chamber(cv):
    """A thick round steel decompression chamber with a porthole and a heavy hatch, a pressure dial on its side."""
    cv.over(vgrad('#c8ccc8', '#9aa098', 0.0, 0.78), band(-1, 0.78))
    S(cv, rect(0.12, 0.76, 0.88, 0.86), '#5a5e66', bv=0.008, gl=0.3, sh=0.4)
    m = union(rect(0.20, 0.22, 0.80, 0.78), ell(0.20, 0.50, 0.10, 0.28), ell(0.80, 0.50, 0.10, 0.28))
    S(cv, m, vgrad('#b8c0c8', '#4a5058', 0.22, 0.78), bv=0.05, gl=0.6, sh=0.45)
    cv.over('#3a3e46', lines([((x, 0.23), (x, 0.77)) for x in (0.30, 0.70)], mw(0.008, 0.003)) * m * 0.6)
    D(cv, ells([(x, y, 0.008, 0.008) for x in (0.29, 0.31, 0.69, 0.71) for y in np.arange(0.27, 0.76, 0.05)]), '#d8dce2')
    S(cv, ell(0.80, 0.50, 0.10, 0.20), vgrad('#a8b0b8', '#3a4048', 0.30, 0.70), bv=0.02, gl=0.5, sh=0.3)
    thin(cv, line([(0.80, 0.40), (0.80, 0.60)], mw(0.02, 0.008)), '#c8a040', sh=0.2)
    S(cv, ell(0.48, 0.42, 0.09, 0.09), '#8a9098', bv=0.02, gl=0.6, sh=0.3)
    D(cv, ell(0.48, 0.42, 0.06, 0.06), '#1a2a3a', gl=0.9)
    cv.add('#ffffff', ell(0.46, 0.40, 0.02, 0.012) * 0.6)
    dial(cv, 0.40, 0.64, 0.07, needle=-60)
    thin(cv, line([(0.47, 0.64), (0.60, 0.64), (0.60, 0.86)], mw(0.012, 0.004)), '#c8a040', sh=0.1)


@building('atomic', 'interior')
def hz_flight_surgeons_office(cv):
    """A doctor's black bag on the desk, a small pair of silver pilot's wings pinned on its flap."""
    S(cv, rect(XL, 0.74, XR, 0.82), '#7a5030', bv=0.008, gl=0.3, sh=0.4)
    S(cv, rect(0.62, 0.16, 0.86, 0.46), '#f2ecd8', bv=0.006, gl=0.2, sh=0.3)
    cv.over('#8a8a9a', lines([((0.66, y), (0.82, y)) for y in np.arange(0.22, 0.44, 0.04)], mw(0.006, 0.002)) * 0.6)
    bag = union(rrect(0.14, 0.40, 0.86, 0.80, 0.06), ell(0.50, 0.42, 0.36, 0.08))
    S(cv, bag, vgrad('#3a3a3e', '#0e0e10', 0.34, 0.80), bv=0.05, gl=0.55, sh=0.5)
    thin(cv, arc(0.50, 0.38, 0.14, 0.12, 180, 360, mw(0.03, 0.012)), '#1a1a1e', sh=0.2, gloss=0.5)
    S(cv, poly([(0.16, 0.44), (0.84, 0.44), (0.80, 0.58), (0.20, 0.58)]), vgrad('#2a2a2e', '#141416', 0.44, 0.58), bv=0.02, gl=0.5, sh=0.4)
    S(cv, rrect(0.44, 0.52, 0.56, 0.60, 0.015), '#c8a040', bv=0.01, gl=0.8, sh=0.3)
    wings(cv, 0.50, 0.68, 0.14, '#e4e8ee')
    S(cv, ell(0.50, 0.68, 0.035, 0.04), '#e4e8ee', bv=0.01, gl=0.9, sh=0.2)


@building('atomic', 'hall')
def hz_human_centrifuge(cv):
    """A long steel arm spinning about its hub, a closed capsule at its end, blurred with speed."""
    cv.over(vgrad('#3a4048', '#22262c', 0.0, 0.76), band(-1, 0.76))
    cv.over(vgrad('#6a6e74', '#3a3e44', 0.76, 1.0), band(0.76, 1.02))
    hx, hy = 0.24, 0.54
    cv.add('#c8d8e8', ring(hx + 0.02, hy, 0.66, 0.12, mw(0.03, 0.012)) * 0.18)
    cv.add('#c8d8e8', ring(hx + 0.02, hy, 0.60, 0.10, mw(0.014, 0.006)) * 0.15)
    for k, a in enumerate((0.15, 0.25, 0.4)):
        cv.over('#e8ecf0', blur(rect(0.70 - (k + 1) * 0.05, 0.43, 0.86 - (k + 1) * 0.05, 0.61), 0.01) * a * 0.6)
    S(cv, rect(hx - 0.06, hy, hx + 0.06, 0.86), vgrad('#8a9098', '#4a5058', hy, 0.86), bv=0.02, gl=0.5, sh=0.4)
    S(cv, rect(hx, hy - 0.025, 0.74, hy + 0.025), hgrad('#c8ccd4', '#8a9098', hx, 0.74), bv=0.01, gl=0.6, sh=0.4)
    S(cv, ell(hx, hy, 0.07, 0.04), '#9aa0a8', bv=0.012, gl=0.6, sh=0.3)
    S(cv, rrect(0.70, 0.42, 0.88, 0.64, 0.04), vgrad('#ffffff', '#b8bcc4', 0.42, 0.64), bv=0.03, gl=0.7, sh=0.45)
    D(cv, rect(0.70, 0.56, 0.88, 0.59), '#c8281e')
    D(cv, ell(0.79, 0.49, 0.035, 0.03), '#1a2a3a', gl=0.9)
    cv.over('#ffffff', lines([((0.34, y), (0.62, y)) for y in (0.47, 0.52, 0.57)], mw(0.006, 0.002)) * 0.25)


@building('atomic', 'desert', tod='noon', horizon=0.50, clouds=0.0)
def hz_ejection_test_track(cv):
    """A rocket sled carrying one open seat races down straight rails across the desert, a long flame behind."""
    vx, vy = 0.96, 0.50
    for (x0, x1) in ((0.30, 0.34), (0.66, 0.70)):
        S(cv, poly([(x0 - 0.4, 1.02), (x1 - 0.4, 1.02), (vx, vy + 0.004), (vx, vy)]), '#6a6e74', bv=0.004, gl=0.5, sh=0.2)
    cv.over('#4a3a2a', lines([((x, 1.0 - (x - 0.0) * 0.0), (x + 0.2, 1.0)) for x in []], 0.01))
    for t in np.linspace(0.05, 0.9, 10):
        y = 1.0 - (1.0 - vy) * t
        cv.over('#5a4a3a', line([(-0.1 + (vx + 0.1) * t, y), (0.30 + (vx - 0.30) * t, y)], mw(0.006, 0.002)) * 0.5)
    cy = 0.70
    flame_ = poly([(0.30, cy - 0.06), (0.30, cy + 0.06), (-0.1, cy + 0.20), (-0.1, cy - 0.04)])
    cv.glow(flame_, '#ffb040', 0.06, 1.0)
    cv.over('#ff9a30', blur(flame_, 0.02) * 0.8)
    cv.over('#fff0b0', blur(poly([(0.30, cy - 0.035), (0.30, cy + 0.035), (0.02, cy + 0.08), (0.02, cy)]), 0.02))
    K.puff(cv, 0.02, cy - 0.04, 0.12, 4, drift=(-0.05, -0.02))
    S(cv, poly([(0.26, cy + 0.08), (0.84, cy + 0.06), (0.92, cy - 0.02), (0.26, cy - 0.08)]), vgrad('#f0f4f8', '#8a9098', cy - 0.08, cy + 0.08), bv=0.014, gl=0.7, sh=0.4)
    D(cv, rect(0.28, cy - 0.06, 0.40, cy + 0.06), '#c8a040')
    S(cv, poly([(0.50, cy - 0.06), (0.56, cy - 0.40), (0.66, cy - 0.40), (0.64, cy - 0.06)]), '#3a3e46', bv=0.012, gl=0.4, sh=0.35)
    S(cv, poly([(0.56, cy - 0.10), (0.80, cy - 0.10), (0.80, cy - 0.04), (0.56, cy - 0.04)]), '#3a3e46', bv=0.01, gl=0.4, sh=0.3)
    D(cv, rect(0.57, cy - 0.36, 0.63, cy - 0.12), '#c8642a')
    S(cv, rect(0.28, cy + 0.06, 0.88, cy + 0.10), '#4a4e54', bv=0.004, gl=0.3, sh=0.3)

@wonder('atomic', 'interior', people='none')
def hz_johnsville_centrifuge(cv):
    """The Johnsville human centrifuge (Naval Air Development Center, Pennsylvania, 1950): a 50-foot arm swinging a
    ball-shaped gondola inside a round, windowless building. Icon: from above, the roof cut away. Splash: inside the
    hall, the arm sweeping the gondola, engineers at the control window, a man in a pressure suit by a hatch."""
    if ICON:
        cv.fill(vgrad('#7a9a5a', '#5a7a3e', 0.0, 1.0))
        tex(cv, band(-1, 1.02), 0.12, 30)
        S(cv, rect(0.40, 0.80, 0.60, 0.96), '#a8a49a', bv=0.006, gl=0.3, sh=0.3)
        S(cv, ell(0.50, 0.50, 0.42, 0.42), '#c8c4ba', bv=0.03, gl=0.3, sh=0.45)
        D(cv, ell(0.50, 0.50, 0.36, 0.36), vgrad('#5a5e64', '#3a3e44', 0.14, 0.86), depth=-1)
        for a, al in ((-70, 0.12), (-55, 0.2), (-40, 0.3)):
            r_ = math.radians(a)
            cv.over('#f2f4f6', ell(0.50 + 0.28 * math.cos(r_), 0.50 + 0.28 * math.sin(r_), 0.06, 0.06) * al)
        S(cv, line([(0.50, 0.50), (0.50 + 0.28 * math.cos(math.radians(-25)), 0.50 + 0.28 * math.sin(math.radians(-25)))], 0.04), '#a8b0b8', bv=0.01, gl=0.6, sh=0.4)
        S(cv, ell(0.50, 0.50, 0.07, 0.07), '#8a9098', bv=0.02, gl=0.6, sh=0.3)
        gx, gy = 0.50 + 0.30 * math.cos(math.radians(-25)), 0.50 + 0.30 * math.sin(math.radians(-25))
        S(cv, ell(gx, gy, 0.075, 0.075), rgrad(gx - 0.03, gy - 0.03, 0.10, '#ffffff', '#a8acb4'), bv=0.03, gl=0.8, sh=0.45)
        D(cv, ell(gx + 0.01, gy + 0.01, 0.025, 0.025), '#2a3a4a')
        return
    cv.fill(vgrad('#8a8a86', '#5a5a58', 0.0, 0.62))
    cv.over('#3a3a3c', band(-1, 0.06))
    for x in np.arange(XMIN, XMAX, 0.12):
        cv.over('#6a6a68', rect(x, 0.06, x + 0.006, 0.62) * 0.6)
    cv.over(vgrad('#6a6866', '#2e2e30', 0.62, 1.0), band(0.62, 1.02))
    D(cv, ell(0.50, 0.80, 1.0, 0.14), '#4a4a4c', depth=-1)
    # the control window with engineers in white shirts, amber lamps
    S(cv, rect(-0.22, 0.18, 0.12, 0.36), '#3a3a3e', bv=0.01, gl=0.3, sh=0.35)
    cv.over(vgrad('#e8d8a8', '#a89060', 0.19, 0.35), rect(-0.21, 0.19, 0.11, 0.35))
    crowd(cv, -0.18, 0.08, 0.36, 0.09, ['#f2f2ee', '#e8e8e4', '#f6f6f2'], hats=('hair',))
    for x in np.arange(-0.19, 0.10, 0.05):
        glowdot(cv, x, 0.345, 0.006, '#ffb040', 0.9)
    # the arm, blurred, and the ball gondola
    hx, hy = 0.42, 0.70
    S(cv, rect(hx - 0.07, hy - 0.05, hx + 0.07, 0.86), vgrad('#9aa0a8', '#4a5058', hy, 0.86), bv=0.02, gl=0.5, sh=0.4)
    gx, gy = 1.00, 0.60
    for k, al in enumerate((0.10, 0.16, 0.24)):
        cv.over('#f2f4f6', blur(ell(gx - 0.30 + k * 0.08, gy + 0.02, 0.12, 0.12), 0.02) * al)
        cv.over('#c8ccd2', blur(line([(hx, hy), (gx - 0.30 + k * 0.08, gy + 0.02)], 0.04), 0.01) * al)
    S(cv, poly([(hx, hy - 0.03), (gx - 0.08, gy - 0.03), (gx - 0.08, gy + 0.03), (hx, hy + 0.03)]), hgrad('#c8ccd4', '#8a9098', hx, gx), bv=0.012, gl=0.6, sh=0.45)
    S(cv, ell(hx, hy, 0.09, 0.05), '#8a9098', bv=0.02, gl=0.6, sh=0.3)
    S(cv, ell(gx, gy, 0.13, 0.13), rgrad(gx - 0.05, gy - 0.05, 0.18, '#ffffff', '#9aa0a8'), bv=0.04, gl=0.8, sh=0.5)
    D(cv, ell(gx - 0.04, gy + 0.01, 0.04, 0.045), '#2a3a4a', gl=0.8)
    # a man in a silver pressure suit waiting by the entry hatch
    S(cv, rect(-0.12, 0.42, 0.0, 0.70), '#4a4a4e', bv=0.008, gl=0.3, sh=0.35)
    D(cv, rect(-0.10, 0.44, -0.02, 0.68), '#2a2a2e', depth=-1)
    figure(cv, 0.10, 0.92, 0.36, d=-1, pose='stand', coat='#c8ccd4', legs='#b8bcc4', skin=SKINS[0], hat='hair')
    figure(cv, 0.24, 0.92, 0.34, d=-1, pose='point', coat='#f2f2ee', legs='#3a3a40', skin=SKINS[1], hat='hair')


@building('atomic', 'interior')
def hz_flight_medicine_clinic(cv):
    """An examination couch under a lamp; a small model rocket and a pair of wings on the wall behind."""
    cv.over(vgrad('#d8e8d8', '#a8c0a8', 0.0, 0.74), band(-1, 0.745))
    wings(cv, 0.30, 0.22, 0.12, '#c8ccd4')
    S(cv, rect(0.70, 0.12, 0.84, 0.16), '#8a6a4a', bv=0.004, gl=0.3, sh=0.3)
    S(cv, union(rrect(0.745, 0.12, 0.795, 0.34, 0.02), poly([(0.745, 0.14), (0.77, 0.06), (0.795, 0.14)])), vgrad('#ffffff', '#c8ccd4', 0.06, 0.34), bv=0.012, gl=0.7, sh=0.35)
    S(cv, union(poly([(0.745, 0.28), (0.72, 0.36), (0.745, 0.34)]), poly([(0.795, 0.28), (0.82, 0.36), (0.795, 0.34)])), '#c8281e', bv=0.004, gl=0.5, sh=0.2)
    thin(cv, line([(0.50, 0.0), (0.50, 0.18)], mw(0.01, 0.004)), '#5a5e66')
    S(cv, poly([(0.40, 0.26), (0.60, 0.26), (0.56, 0.18), (0.44, 0.18)]), '#e8ecf0', bv=0.01, gl=0.6, sh=0.3)
    cv.add('#fff8e0', blur(poly([(0.42, 0.26), (0.58, 0.26), (0.86, 0.70), (0.14, 0.70)]), 0.04) * 0.30)
    S(cv, rect(0.12, 0.56, 0.86, 0.66), '#e8f0ea', bv=0.02, gl=0.4, sh=0.4)
    S(cv, poly([(0.12, 0.56), (0.30, 0.56), (0.26, 0.46), (0.12, 0.48)]), '#e8f0ea', bv=0.02, gl=0.4, sh=0.35)
    S(cv, rect(0.12, 0.66, 0.86, 0.72), '#9aa8a0', bv=0.006, gl=0.3, sh=0.3)
    thin(cv, lines([((0.20, 0.72), (0.20, 0.88)), ((0.78, 0.72), (0.78, 0.88))], mw(0.02, 0.008)), '#c8ccd2', sh=0.3)
    D(cv, rect(0.30, 0.55, 0.86, 0.565), '#f8f8f4')


@building('atomic', 'lab')
def hz_bed_rest_facility(cv):
    """A hospital bed tilted head-down six degrees, a volunteer lying in it, a monitor beside."""
    cv.over(vgrad('#d8e4f0', '#a8bcd0', 0.0, 0.76), band(-1, 0.765))
    a = -8
    R = (lambda m: rot(m, a, 0.48, 0.60))
    thin(cv, lines([((0.18, 0.62), (0.18, 0.86)), ((0.76, 0.56), (0.76, 0.86))], mw(0.02, 0.008)), '#9aa0a8', sh=0.3)
    S(cv, R(rect(0.10, 0.58, 0.86, 0.66)), '#c8ccd4', bv=0.01, gl=0.5, sh=0.4)
    S(cv, R(rect(0.12, 0.52, 0.84, 0.60)), '#f4f6f8', bv=0.02, gl=0.4, sh=0.3)
    S(cv, R(rrect(0.66, 0.46, 0.80, 0.56, 0.02)), '#ffffff', bv=0.02, gl=0.4, sh=0.2)
    S(cv, R(ell(0.72, 0.44, 0.055, 0.055)), SKINS[1], bv=0.02, gl=0.3, sh=0.2)
    S(cv, R(rrect(0.16, 0.44, 0.66, 0.55, 0.05)), vgrad('#8ac0a0', '#4a8a6a', 0.44, 0.55), bv=0.03, gl=0.4, sh=0.3)
    S(cv, R(rect(0.08, 0.40, 0.11, 0.66)), '#c8ccd4', bv=0.006, gl=0.5, sh=0.3)
    S(cv, R(rect(0.84, 0.36, 0.87, 0.66)), '#c8ccd4', bv=0.006, gl=0.5, sh=0.3)
    S(cv, rect(0.80, 0.14, 0.96, 0.32), '#2a2e36', bv=0.01, gl=0.4, sh=0.35)
    D(cv, rect(0.815, 0.16, 0.945, 0.30), '#0e1a14')
    cv.over('#5af08a', line([(0.82, 0.24), (0.85, 0.24), (0.86, 0.19), (0.875, 0.28), (0.89, 0.24), (0.94, 0.24)], mw(0.008, 0.003)))
    thin(cv, line([(0.88, 0.32), (0.88, 0.86)], mw(0.012, 0.004)), '#8a8e96', sh=0.2)


@building('atomic', 'interior')
def hz_isolation_study_module(cv):
    """A cramped sealed cabin: six narrow bunks, a small table, a wall calendar crossed off day after day."""
    cv.fill(vgrad('#8a7a5a', '#4a3e2e', 0.0, 1.0))
    lightpool(cv, 0.5, 0.30, 0.6, '#ffd890', 0.5)
    for (x0, x1) in ((0.06, 0.30), (0.70, 0.94)):
        S(cv, rect(x0, 0.12, x1, 0.90), '#6a6e74', bv=0.008, gl=0.3, sh=0.35)
        for y in (0.32, 0.56, 0.80):
            bunk(cv, x0 + 0.01, x1 - 0.01, y, 0.03)
    S(cv, rect(0.36, 0.14, 0.64, 0.42), '#f4ecd4', bv=0.006, gl=0.2, sh=0.3)
    cv.over('#8a7a6a', lines([((0.36, y), (0.64, y)) for y in np.arange(0.18, 0.42, 0.04)] + [((x, 0.18), (x, 0.42)) for x in np.arange(0.36, 0.65, 0.04)], mw(0.004, 0.0015)) * 0.6)
    xs = [(x, y) for y in np.arange(0.20, 0.40, 0.04) for x in np.arange(0.38, 0.63, 0.04)][:23]
    cv.over('#b8281e', lines([((x, y), (x + 0.03, y + 0.03)) for x, y in xs] + [((x + 0.03, y), (x, y + 0.03)) for x, y in xs], mw(0.006, 0.002)))
    S(cv, rect(0.38, 0.60, 0.62, 0.64), '#8a5a32', bv=0.006, gl=0.4, sh=0.4)
    thin(cv, line([(0.50, 0.64), (0.50, 0.86)], mw(0.02, 0.008)), '#5a5e66', sh=0.3)
    S(cv, rrect(0.44, 0.55, 0.50, 0.60, 0.01), '#e8e4dc', bv=0.006, gl=0.5, sh=0.2)
    cv.over('#3a342a', band(0.88, 1.02) * 0.6)


@building('atomic', 'lab')
def hz_space_radiation_laboratory(cv):
    """A narrow beam of violet light out of a beam pipe strikes a small dish of cells inside a thick shielded cave."""
    cv.fill(vgrad('#1a1a22', '#0a0a10', 0.0, 1.0))
    S(cv, union(rect(0.04, 0.12, 0.16, 0.88), rect(0.84, 0.12, 0.96, 0.88), rect(0.04, 0.08, 0.96, 0.18)), vgrad('#7a7a78', '#4a4a48', 0.08, 0.88), bv=0.02, gl=0.2, sh=0.4)
    cv.over('#3a3a3a', lines([((0.04, y), (0.16, y)) for y in np.arange(0.24, 0.88, 0.08)] + [((0.84, y), (0.96, y)) for y in np.arange(0.24, 0.88, 0.08)], mw(0.006, 0.002)) * 0.6)
    S(cv, rect(0.16, 0.42, 0.40, 0.50), hgrad('#c8ccd4', '#7a8088', 0.16, 0.40), bv=0.012, gl=0.6, sh=0.4)
    S(cv, rect(0.38, 0.40, 0.44, 0.52), '#a8a040', bv=0.01, gl=0.6, sh=0.3)
    glowline(cv, [(0.44, 0.46), (0.64, 0.46)], mw(0.022, 0.008), '#a85aff', core='#f0d8ff', strength=1.0)
    S(cv, rect(0.58, 0.54, 0.80, 0.84), '#5a5e66', bv=0.01, gl=0.4, sh=0.4)
    S(cv, rect(0.62, 0.42, 0.70, 0.54), '#d8dce2', bv=0.006, gl=0.6, sh=0.3)
    S(cv, ell(0.66, 0.46, 0.06, 0.025), '#e8f0f4', bv=0.008, gl=0.8, sh=0.2)
    D(cv, ell(0.66, 0.455, 0.045, 0.016), '#f0a0b8', gl=0.5)
    cv.glow(ell(0.66, 0.455, 0.04, 0.015), '#c87aff', 0.03, 0.8)


@wonder('atomic', 'interior', people='none')
def hz_institute_of_biomedical_problems(cv):
    """The Institute of Biomedical Problems, Moscow (founded 1963), where the 520-day MARS-500 isolation ran in
    2010-2011. Icon: the long institute building, a sealed silver test capsule in its snowy courtyard. Splash: the
    chain of sealed modules in a hall, doctors watching the six-man crew on monitors."""
    if ICON:
        cv.fill(vgrad('#a8c0d8', '#d8e4ec', 0.0, 0.50))
        S(cv, rect(0.04, 0.16, 0.96, 0.52), vgrad('#e4ddd0', '#bab2a4', 0.16, 0.52), bv=0.008, gl=0.2, sh=0.35)
        for y in (0.22, 0.31, 0.40):
            D(cv, rect(0.06, y, 0.94, y + 0.045), '#5a6a7a', gl=0.7)
            cv.over('#e4ddd0', lines([((x, y), (x, y + 0.045)) for x in np.arange(0.10, 0.94, 0.06)], mw(0.006, 0.002)))
        S(cv, rect(0.42, 0.46, 0.58, 0.52), '#4a4440', bv=0.004, gl=0.2, sh=0.2)
        cv.over(vgrad('#f4f8fc', '#c8d8e4', 0.52, 1.0), band(0.52, 1.02))
        specks(cv, band(0.54, 1.0), 30, 0.006, '#a8b8c8', 0.6)
        capsule_v(cv, 0.50, 0.92, 0.26, 0.44)
        cv.mul(blur(ell(0.56, 0.93, 0.18, 0.02), 0.01), 0.5)
        return
    cv.fill(vgrad('#c8d0d8', '#9aa4ae', 0.0, 0.66))
    for x in np.arange(XMIN + 0.08, XMAX, 0.26):
        S(cv, rect(x - 0.06, 0.04, x + 0.06, 0.07), '#e8ecf0', bv=0.004, gl=0.4, sh=0.2)
        cv.add('#fffbe8', blur(poly([(x - 0.06, 0.07), (x + 0.06, 0.07), (x + 0.14, 0.50), (x - 0.14, 0.50)]), 0.04) * 0.18)
    cv.over(vgrad('#8a929a', '#4a525a', 0.66, 1.0), band(0.66, 1.02))
    module_h(cv, XMIN + 0.02, 0.10, 0.46, 0.13)
    S(cv, rect(0.08, 0.42, 0.18, 0.50), '#a8acb4', bv=0.006, gl=0.5, sh=0.3)
    module_h(cv, 0.16, 0.84, 0.44, 0.16)
    S(cv, rect(0.82, 0.42, 0.92, 0.50), '#a8acb4', bv=0.006, gl=0.5, sh=0.3)
    module_h(cv, 0.90, XMAX - 0.02, 0.46, 0.12)
    thin(cv, lines([((x, 0.58), (x, 0.70)) for x in np.arange(XMIN + 0.08, XMAX, 0.16)], mw(0.016, 0.006)), '#5a5e66', sh=0.3)
    # the watchers' desk: monitors showing the six crew, doctors in white coats
    S(cv, rect(XL, 0.80, XR, 0.86), '#e8e4dc', bv=0.006, gl=0.3, sh=0.4)
    for i, x in enumerate((-0.14, 0.18, 0.50, 0.82, 1.10)):
        S(cv, rect(x - 0.10, 0.66, x + 0.10, 0.80), '#2a2e34', bv=0.006, gl=0.4, sh=0.35)
        D(cv, rect(x - 0.09, 0.675, x + 0.09, 0.79), '#0e2018')
        for k in range(6):
            px = x - 0.075 + k * 0.03
            cv.over('#5af08a', union(ell(px, 0.71, 0.007, 0.007), rect(px - 0.008, 0.72, px + 0.008, 0.75)) * 0.9)
    for i, x in enumerate((0.02, 0.34, 0.66, 0.98)):
        figure(cv, x, 1.06, 0.34, d=1 if i % 2 else -1, pose='stand', coat='#f6f6f2', robe='#f6f6f2', skin=SKINS[i % 3], hat='hair')


# ===================================================================================== capstone
def iam_seal(cv, cx, cy, r):
    """A round academic seal: silver wings spread about a winged staff and a small rocket, no cross."""
    S(cv, ell(cx, cy, r, r), rgrad(cx - r * 0.3, cy - r * 0.3, r * 1.5, '#2a3a7a', '#0e1638'), bv=r * 0.1, gl=0.5, sh=0.4, ol=0.6)
    D(cv, ring(cx, cy, r * 0.88, r * 0.88, r * 0.05), '#d8b04a')
    wings(cv, cx, cy + r * 0.12, r * 0.55, '#dce0e8')
    S(cv, rect(cx - r * 0.05, cy - r * 0.55, cx + r * 0.05, cy + r * 0.62), '#e8c050', bv=r * 0.03, gl=0.7, sh=0.3)
    S(cv, union(poly([(cx, cy - r * 0.50), (cx - r * 0.30, cy - r * 0.62), (cx - r * 0.06, cy - r * 0.42)]),
                poly([(cx, cy - r * 0.50), (cx + r * 0.30, cy - r * 0.62), (cx + r * 0.06, cy - r * 0.42)])), '#e8c050', bv=r * 0.03, gl=0.6, sh=0.2)
    S(cv, union(rrect(cx - r * 0.06, cy - r * 0.86, cx + r * 0.06, cy - r * 0.62, r * 0.05), poly([(cx - r * 0.06, cy - r * 0.80), (cx, cy - r * 0.92), (cx + r * 0.06, cy - r * 0.80)])),
      '#f2f2f0', bv=r * 0.03, gl=0.7, sh=0.2)


@wonder('atomic', 'country', tod='day', horizon=0.60, national=True, people='none', clouds=0.6, ground='#7a9a4a')
def hz_capstone_long_flight(cv):
    """The Institute of Aerospace Medicine, after its root: the Air Service's Medical Research Laboratory at Hazelhurst
    Field, Mineola, Long Island (January 1918), a brick laboratory on a flat airfield where pilots were tested in a
    small iron decompression tank. Icon and splash: the brick front, its open door on the tank, the seal above."""
    cv.over(vgrad('#a8b0b8', '#d8dcdc', 0.0, 0.60), band(-1, 0.605))
    if not ICON:
        biplane(cv, -0.10, 0.84, 0.36, d=1)
        biplane(cv, 1.08, 0.80, 0.30, d=-1)
        for i, x in enumerate((0.92, 1.0)):
            figure(cv, x, 0.94, 0.26, d=-1, pose='stand', coat='#6a6a3a', legs='#5a5a32', skin=SKINS[i], hat='kepi' if i else 'hair', hatc='#5a5a32')
    x0, x1, top, base = 0.12, 0.88, 0.30, 0.82
    S(cv, poly([(x0 - 0.03, top), (0.50, top - 0.16), (x1 + 0.03, top)]), '#5a4a42', bv=0.008, gl=0.3, sh=0.35)
    S(cv, rect(x0, top, x1, base), vgrad('#b8583a', '#8a3a26', top, base), bv=0.01, gl=0.15, sh=0.4)
    wall = rect(x0, top, x1, base)
    cv.over('#d8c0a8', lines([((x0, y), (x1, y)) for y in np.arange(top + 0.02, base, 0.025)], mw(0.004, 0.0015)) * wall * 0.35)
    for x in (0.22, 0.78):
        D(cv, rect(x - 0.05, 0.46, x + 0.05, 0.62), '#2a3440', gl=0.6)
        D(cv, rect(x - 0.055, 0.62, x + 0.055, 0.64), '#d8c8b0')
    D(cv, rect(0.36, 0.48, 0.64, 0.82), '#2a2420', depth=-1)
    cv.add('#ffe0a0', rect(0.37, 0.49, 0.63, 0.82) * 0.15)
    S(cv, union(rect(0.40, 0.60, 0.60, 0.76), ell(0.40, 0.68, 0.03, 0.08), ell(0.60, 0.68, 0.03, 0.08)), vgrad('#6a6e74', '#2a2e34', 0.60, 0.76), bv=0.012, gl=0.5, sh=0.3)
    D(cv, ell(0.50, 0.67, 0.035, 0.035), '#c8a878', gl=0.8)
    D(cv, ell(0.50, 0.665, 0.018, 0.018), SKINS[1])
    iam_seal(cv, 0.50, 0.36, 0.10 if ICON else 0.08)
    if not ICON:
        for i, x in enumerate((0.33, 0.67)):
            figure(cv, x, 0.90, 0.30, d=1 if i else -1, pose='stand', coat='#6a6a3a', legs='#5a5a32', skin=SKINS[i + 1], hat='hair')


# ===================================================================================== space (cislunar)
@building('transhuman', 'habitat')
def hz_torpor_ward(cv):
    """A row of frosted glass sleeping berths glowing blue along a curved white corridor."""
    cv.fill(vgrad('#eef2f6', '#c8d0d8', 0.0, 1.0))
    cv.mul(blur(sub(rect(XL, -0.1, XR, 1.1), ell(0.5, 0.5, 0.62, 0.52)), 0.08), 0.35)
    for i, (x, w, h, y) in enumerate(((0.10, 0.12, 0.30, 0.40), (0.26, 0.16, 0.38, 0.38), (0.48, 0.20, 0.46, 0.34), (0.74, 0.22, 0.52, 0.30))):
        m = rrect(x, y, x + w, y + h, w * 0.3)
        cv.glow(m, '#7ac8ff', 0.03, 0.6)
        S(cv, m, vgrad('#e8f6ff', '#8ac0e8', y, y + h), bv=w * 0.2, gl=0.8, sh=0.35)
        D(cv, rrect(x + w * 0.25, y + h * 0.2, x + w * 0.75, y + h * 0.8, w * 0.2), '#5a98c8', gl=0.5)
        D(cv, ell(x + w * 0.5, y + h * 0.28, w * 0.13, w * 0.13), '#b8d8f0')
        cv.over('#ffffff', ells([(x + w * 0.2 + w * 0.6 * ((k * 37) % 10) / 10, y + h * 0.15 + h * 0.7 * ((k * 53) % 10) / 10, w * 0.04, w * 0.04) for k in range(6)]) * m * 0.6)
    S(cv, poly([(XL, 0.84), (XR, 0.84), (XR, 1.02), (XL, 1.02)]), '#b8c0c8', bv=0.006, gl=0.3, sh=0.2)
    cv.over('#5ab8ff', line([(0.0, 0.86), (1.0, 0.86)], mw(0.008, 0.003)) * 0.6)


@building('stellar', 'habitat')
def hz_radioresistance_clinic(cv):
    """A curved white clinic bay in a station: a patient on a couch beside a tall glowing genome readout, planets beyond
    a round window."""
    cv.fill(vgrad('#f2f4f6', '#c8ccd2', 0.0, 1.0))
    cv.mul(blur(sub(rect(XL, -0.1, XR, 1.1), ell(0.5, 0.5, 0.64, 0.54)), 0.08), 0.3)
    wx, wy, wr = 0.30, 0.30, 0.18
    S(cv, ell(wx, wy, wr + 0.03, wr + 0.03), '#d8dce2', bv=0.02, gl=0.5, sh=0.35)
    cv.over('#04060e', ell(wx, wy, wr, wr))
    K.stars(cv, 12, region=lambda x, y: (x - wx) ** 2 + (y - wy) ** 2 < wr ** 2)
    K.planet(cv, wx + 0.06, wy + 0.05, 0.08, 'jupiter')
    K.planet(cv, wx - 0.08, wy - 0.07, 0.03, 'mars')
    S(cv, rect(0.66, 0.10, 0.84, 0.74), '#1a2430', bv=0.01, gl=0.4, sh=0.35)
    cv.glow(rect(0.68, 0.12, 0.82, 0.72), '#3ae0c8', 0.02, 0.5)
    D(cv, rect(0.68, 0.12, 0.82, 0.72), '#0a1a1e')
    helix(cv, 0.75, 0.42, 0.56, c1='#5af0d8', c2='#2a9a9a', ang=-80)
    S(cv, rect(0.08, 0.66, 0.62, 0.72), '#e8ecf0', bv=0.02, gl=0.5, sh=0.4)
    S(cv, rect(0.12, 0.72, 0.58, 0.80), '#9aa4ae', bv=0.008, gl=0.3, sh=0.3)
    S(cv, rrect(0.14, 0.58, 0.48, 0.67, 0.04), vgrad('#5ac8c0', '#2a8a86', 0.58, 0.67), bv=0.02, gl=0.4, sh=0.3)
    S(cv, ell(0.52, 0.60, 0.045, 0.045), SKINS[2], bv=0.02, gl=0.3, sh=0.2)
    S(cv, rrect(0.50, 0.63, 0.60, 0.67, 0.02), '#ffffff', bv=0.01, gl=0.4, sh=0.2)


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_nf', procs=4)
