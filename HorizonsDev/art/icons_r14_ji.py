"""Round 14 "Cavalcade" - thread JI (the Instrument: scientific instrument makers): 5 technology icons, 10 building
icons, 2 World Wonders and the capstone (icon 64 + splash 720 x 480 from ONE scene each) of
content/r14/staging/JI/art_JI.tsv. Painter r14-art-t4, 2026-12-06.

    python icons_r14_ji.py [ids] --procs 4                                                         -> out/r14_ji/icon
    $env:PAINT_MODE='splash'; python icons_r14_ji.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r14_ji/splash

Real things: Regiomontanus's house and press in Nuremberg (1471-75; timber-framed upper storeys on a sandstone ground
floor, steep red gable; the comet of 1472), the Dollonds' optical shop in London (Georgian shop front, bow windows, a
hanging spyglass sign). Instruments drawn large and simple; no legible engraving.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import lightpool, bez3                                     # noqa: F401
from icons_r11_wm import figure, smoke                                           # noqa: F401


def armillary(cv, cx, cy, s, col=BRASS, stand=WOOD):
    """The kit's armillary sphere, safe at small sizes (copied from icons_r11_rz; the kit's fails below s ~0.3)."""
    r = s * 0.36
    S(cv, union(rect(cx - s * 0.025, cy + r * 0.9, cx + s * 0.025, cy + s * 0.42), ell(cx, cy + s * 0.46, s * 0.2, s * 0.045)), stand, bv=0.01)
    for a, (rx, ry) in ((0, (r, r)), (0, (r, r * 0.32)), (60, (r, r * 0.32)), (-60, (r, r * 0.32)), (90, (r, r * 0.12))):
        w = min(mw(0.022, 0.009), ry * 1.6)
        m = ring(cx, cy, rx, ry, w)
        S(cv, rot(m, a, cx, cy) if a else m, col, bv=min(0.008, w * 0.4), gl=0.7, sh=0.25)
    S(cv, ell(cx, cy, s * 0.05), '#3a7ac8', bv=0.02 * s / 0.4, gl=0.6, sh=0.2)
    S(cv, rot(rect(cx - mw(0.008, 0.003), cy - r * 1.15, cx + mw(0.008, 0.003), cy + r * 1.15), -23, cx, cy), darken(col, 0.3), bv=0.004)

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
WALNUT, MAHOG, IVORY, NAVY = '#6a4426', '#6a2a1a', '#efe6cc', '#1a2a5a'


# ===================================================================================== motifs
def astrolabe(cv, cx, cy, s, brass=BRASS, plate=NAVY, ang=28, ring_=True):
    """A planispheric astrolabe hanging from its ring: mater, dark plate with stars, pierced rete, alidade."""
    r = s * 0.40
    if ring_:
        S(cv, ring(cx, cy - r * 1.42, r * 0.14, r * 0.14, r * 0.07), brass, bv=r * 0.03, gl=0.6, sh=0.3)
        S(cv, poly([(cx - r * 0.30, cy - r * 0.90), (cx - r * 0.12, cy - r * 1.18), (cx + r * 0.12, cy - r * 1.18), (cx + r * 0.30, cy - r * 0.90)]),
          brass, bv=r * 0.05, gl=0.5, sh=0.3)
        S(cv, ell(cx, cy - r * 1.22, r * 0.08), darken(brass, 0.2), bv=r * 0.03, sh=0.1)
    S(cv, ell(cx, cy, r), rgrad(cx - r * 0.35, cy - r * 0.35, r * 1.7, lighten(brass, 0.25), darken(brass, 0.35)), bv=r * 0.08, gl=0.6, sh=0.4)
    D(cv, ell(cx, cy, r * 0.84), rgrad(cx - r * 0.2, cy - r * 0.2, r, lighten(plate, 0.15), darken(plate, 0.2)), depth=-1, gl=0.2)
    ticks = lines([((cx + math.cos(a) * r * 0.86, cy + math.sin(a) * r * 0.86), (cx + math.cos(a) * r * 0.95, cy + math.sin(a) * r * 0.95))
                   for a in np.linspace(0, 2 * math.pi, 36, endpoint=False)], mw(0.006, 0.0025))
    cv.over(darken(brass, 0.55), ticks * 0.7)
    for (u, v) in ((-0.42, -0.30), (0.30, -0.48), (0.52, 0.12), (-0.18, 0.50), (0.10, 0.22), (-0.55, 0.20)):
        glowdot(cv, cx + u * r, cy + v * r, r * 0.04, '#fff2c0', 0.7)
    # the rete: outer ring, the off-centre ecliptic ring, star pointers
    rete = union(ring(cx, cy, r * 0.76, r * 0.76, r * 0.06), ring(cx, cy - r * 0.20, r * 0.50, r * 0.50, r * 0.07),
                 *[poly([(cx + u * r * 0.25, cy + v * r * 0.25 - r * 0.04), (cx + u * r * 0.72, cy + v * r * 0.72), (cx + u * r * 0.25 + r * 0.06, cy + v * r * 0.25 + r * 0.04)])
                   for (u, v) in ((-0.8, -0.6), (0.9, -0.4), (0.5, 0.85), (-0.7, 0.7))])
    S(cv, rete, brass, bv=r * 0.03, gl=0.6, sh=0.25, ol=0.5)
    S(cv, rot(union(rect(cx - r * 0.92, cy - r * 0.045, cx + r * 0.92, cy + r * 0.045),
                    poly([(cx - r * 0.92, cy - r * 0.045), (cx - r * 1.0, cy), (cx - r * 0.92, cy + r * 0.045)])), ang, cx, cy),
      lighten(brass, 0.1), bv=r * 0.02, gl=0.7, sh=0.3)
    S(cv, ell(cx, cy, r * 0.07), darken(brass, 0.15), bv=r * 0.03, gl=0.7, sh=0.2)


def telescope(cv, x0, y0, x1, y1, r, col=BRASS, band_='#5a3a22'):
    """A draw-tube telescope from the eyepiece (x0, y0) to the objective (x1, y1), objective radius r."""
    L = math.hypot(x1 - x0, y1 - y0)
    ang = -math.degrees(math.atan2(y1 - y0, x1 - x0))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    segs = ((0.00, 0.30, 0.45), (0.28, 0.62, 0.68), (0.60, 1.00, 1.0))
    for a, b, k in segs:
        m = rect(cx - L / 2 + a * L, cy - r * k, cx - L / 2 + b * L, cy + r * k)
        S(cv, rot(m, ang, cx, cy), vgrad(lighten(col, 0.35), darken(col, 0.35), cy - r * k, cy + r * k), bv=r * 0.4, gl=0.7, sh=0.3)
    D(cv, rot(rect(cx + L * 0.30, cy - r * 1.05, cx + L * 0.36, cy + r * 1.05), ang, cx, cy), band_)
    S(cv, rot(rect(cx + L * 0.46, cy - r * 1.12, cx + L * 0.5, cy + r * 1.12), ang, cx, cy), darken(col, 0.1), bv=r * 0.2, gl=0.6, sh=0.2)


def spectacles(cv, cx, cy, s, col='#5a5e66', glass='#d8ecf4', ang=0):
    r = s * 0.22
    for k in (-1, 1):
        D(cv, rot(ell(cx + k * r * 1.18, cy, r, r * 0.92), ang, cx, cy), glass, gl=0.9)
        S(cv, rot(ring(cx + k * r * 1.18, cy, r, r * 0.92, mw(0.014, 0.006)), ang, cx, cy), col, bv=0.004, gl=0.6, sh=0.3)
    S(cv, rot(arc(cx, cy + r * 0.1, r * 0.22, r * 0.22, 190, 350, mw(0.012, 0.005)), ang, cx, cy), col, bv=0.003, gl=0.5, sh=0.2)
    S(cv, rot(lines([((cx - r * 2.18, cy - r * 0.3), (cx - r * 2.9, cy - r * 0.9)), ((cx + r * 2.18, cy - r * 0.3), (cx + r * 2.9, cy - r * 0.9))], mw(0.012, 0.005)), ang, cx, cy),
      col, bv=0.003, gl=0.5, sh=0.25)


def bench(cv, x0, x1, y, h=0.05, col=WALNUT, legs=True):
    if legs:
        for x in (x0 + 0.05, x1 - 0.05):
            S(cv, rect(x - 0.02, y + h, x + 0.02, 1.05), darken(col, 0.3), bv=0.006, sh=0.3)
    S(cv, rect(x0, y, x1, y + h), vgrad(lighten(col, 0.12), darken(col, 0.2), y, y + h), bv=0.01, gl=0.3, sh=0.4)


def window(cv, x0, y0, x1, y1, sky=('#2a3a7a', '#7a8ac0'), frame='#4a3222', arch=True, bars=True, stars=0):
    m = union(rect(x0, y0 + (x1 - x0) / 2, x1, y1), ell((x0 + x1) / 2, y0 + (x1 - x0) / 2, (x1 - x0) / 2)) if arch else rect(x0, y0, x1, y1)
    S(cv, m, frame, bv=0.01, sh=0.3)
    inner = erode_like(m, x0, y0, x1, y1, arch)
    cv.over(vgrad(sky[0], sky[1], y0, y1), inner)
    for i in range(stars):
        glowdot(cv, x0 + (x1 - x0) * (0.2 + 0.6 * ((i * 37) % 10) / 10), y0 + (y1 - y0) * (0.15 + 0.5 * ((i * 53) % 10) / 10), 0.006, '#fff6d0', 0.8)
    if bars:
        cv.over(frame, lines([(((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)), ((x0, (y0 + y1) / 2 + 0.02), (x1, (y0 + y1) / 2 + 0.02))], mw(0.012, 0.005)) * inner)
    return inner


def erode_like(m, x0, y0, x1, y1, arch):
    k = 0.016
    if arch:
        w = (x1 - x0) / 2 - k
        return union(rect(x0 + k, y0 + (x1 - x0) / 2, x1 - k, y1 - k), ell((x0 + x1) / 2, y0 + (x1 - x0) / 2, w))
    return rect(x0 + k, y0 + k, x1 - k, y1 - k)


def flask_c(cv, cx, base, s, glass='#dcecf4', liquid=None):
    """A conical (Erlenmeyer) flask standing on base, height s."""
    m = union(poly([(cx - s * 0.10, base - s), (cx + s * 0.10, base - s), (cx + s * 0.10, base - s * 0.62), (cx + s * 0.42, base - s * 0.04),
                    (cx + s * 0.38, base), (cx - s * 0.38, base), (cx - s * 0.42, base - s * 0.04), (cx - s * 0.10, base - s * 0.62)]))
    cv.shape(m, glass, bevel=s * 0.05, gloss=0.9, shadow=0.25, outline=0.5, ow=mw(0.01, 0.004), depth=0.4)
    if liquid:
        cv.over(liquid, m * band(base - s * 0.30, base - s * 0.04) * 0.9)
    cv.over('#ffffff', line([(cx - s * 0.05, base - s * 0.9), (cx - s * 0.05, base - s * 0.6), (cx - s * 0.25, base - s * 0.2)], mw(0.008, 0.003)) * 0.55)


def press(cv, cx, base, h, col='#6a4428', sheet=True):
    """A wooden hand press in front view: two cheeks, head, screw with bar, platen, bed with a sheet."""
    w = h * 0.62
    for k in (-1, 1):
        S(cv, rect(cx + k * w / 2 - h * 0.05, base - h, cx + k * w / 2 + h * 0.05, base), vgrad(lighten(col, 0.1), darken(col, 0.25), base - h, base), bv=0.008, sh=0.35)
    S(cv, rect(cx - w / 2 - h * 0.08, base - h * 1.04, cx + w / 2 + h * 0.08, base - h * 0.88), col, bv=0.008, gl=0.3, sh=0.3)
    S(cv, rect(cx - h * 0.03, base - h * 0.88, cx + h * 0.03, base - h * 0.60), '#7a7a80', bv=0.004, gl=0.7, sh=0.2)
    S(cv, rect(cx - w * 0.45, base - h * 0.70, cx + w * 0.75, base - h * 0.665), '#5a5a60', bv=0.003, gl=0.6, sh=0.2)
    S(cv, rect(cx - w * 0.36, base - h * 0.60, cx + w * 0.36, base - h * 0.50), lighten(col, 0.08), bv=0.006, sh=0.3)
    S(cv, rect(cx - w / 2 - h * 0.06, base - h * 0.40, cx + w / 2 + h * 0.06, base - h * 0.30), darken(col, 0.1), bv=0.006, sh=0.35)
    if sheet:
        S(cv, rect(cx - w * 0.30, base - h * 0.47, cx + w * 0.30, base - h * 0.40), '#f4ecd8', bv=0.003, sh=0.2, ol=0.4)


# ===================================================================================== technologies (5)
@tech('medieval')
def hz_tech_instrument_workshops(cv):
    astrolabe(cv, 0.47, 0.56, 0.80)


@tech('renaissance')
def hz_tech_dividing_engine(cv):
    S(cv, rect(0.10, 0.78, 0.90, 0.90), vgrad('#8a5a32', '#4a2c18', 0.78, 0.90), bv=0.012, gl=0.3, sh=0.4)          # walnut base
    S(cv, rect(0.45, 0.62, 0.55, 0.80), darken(BRASS, 0.2), bv=0.01, gl=0.5, sh=0.3)                                # pillar
    cx, cy, r = 0.47, 0.44, 0.33
    S(cv, star(cx, cy, r, 72, 0.955), rgrad(cx - 0.1, cy - 0.12, 0.5, lighten(BRASS, 0.25), darken(BRASS, 0.3)), bv=0.02, gl=0.6, sh=0.45)
    D(cv, ell(cx, cy, r * 0.86), darken(BRASS, 0.08), depth=-1, gl=0.4)
    cv.over('#3a2a10', lines([((cx + math.cos(a) * r * 0.70, cy + math.sin(a) * r * 0.70), (cx + math.cos(a) * r * (0.82 if i % 5 else 0.62), cy + math.sin(a) * r * (0.82 if i % 5 else 0.62)))
                             for i, a in enumerate(np.linspace(0, 2 * math.pi, 60, endpoint=False))], mw(0.005, 0.002)) * 0.6)
    for a in range(0, 360, 60):                                                                                     # spokes
        S(cv, rot(rect(cx - 0.02, cy - r * 0.62, cx + 0.02, cy), a, cx, cy), BRASS, bv=0.008, gl=0.5, sh=0.2)
    S(cv, ell(cx, cy, 0.07), lighten(BRASS, 0.1), bv=0.02, gl=0.7, sh=0.3)
    # the tangent screw: a long steel worm touching the rim at the bottom right
    sx0, sx1, sy = 0.40, 0.95, cy + r + 0.035
    S(cv, rect(sx0, sy - 0.035, sx1, sy + 0.035), vgrad('#e4e8ee', '#6a7078', sy - 0.035, sy + 0.035), bv=0.012, gl=0.8, sh=0.3)
    cv.over('#4a5058', lines([((x, sy - 0.035), (x + 0.02, sy + 0.035)) for x in np.arange(sx0 + 0.01, sx1 - 0.02, 0.022)], mw(0.008, 0.003)) * 0.8)
    S(cv, union(ell(sx1, sy, 0.03, 0.06), rect(sx1 - 0.01, sy - 0.01, sx1 + 0.06, sy + 0.01)), '#8a8e96', bv=0.008, gl=0.6, sh=0.3)


@tech('atomic')
def hz_tech_mass_spectrometry(cv):
    # the horseshoe magnet, poles down; the curved glass tube runs between them and its beams fan out
    mag = union(arc(0.50, 0.34, 0.24, 0.24, 180, 360, 0.12), rect(0.20, 0.34, 0.32, 0.56), rect(0.68, 0.34, 0.80, 0.56))
    S(cv, mag, vgrad('#ee4a3a', '#8a1a14', 0.08, 0.56), bv=0.03, gl=0.5, sh=0.45)
    S(cv, union(rect(0.20, 0.54, 0.32, 0.62), rect(0.68, 0.54, 0.80, 0.62)), '#d8dce4', bv=0.012, gl=0.7, sh=0.2)
    cx, cy = 0.50, 0.98
    tube = arc(cx, cy, 0.38, 0.38, 200, 340, 0.16)
    cv.over('#9ad0f0', tube * 0.30)
    for rr in (0.30, 0.46):
        S(cv, arc(cx, cy, rr, rr, 200, 340, mw(0.014, 0.006)), '#d8f0fc', bv=0.004, gl=0.9, sh=0.2, ol=0.45)
    for rr, a1, col in ((0.34, 330, '#c070ff'), (0.38, 335, '#60e0ff'), (0.42, 340, '#ffb040')):
        m = arc(cx, cy, rr, rr, 204, a1, mw(0.022, 0.008))
        cv.glow(m, col, 0.02, 1.0)
        cv.over(col, m)
        cv.over(lighten(col, 0.6), arc(cx, cy, rr, rr, 204, a1, mw(0.008, 0.003)))
    S(cv, rot(rect(0.06, 0.82, 0.20, 0.92), 20, 0.14, 0.86), '#6a7078', bv=0.012, gl=0.6, sh=0.3)               # ion source


@tech('atomic')
def hz_tech_chromatography(cv):
    S(cv, rect(0.74, 0.08, 0.78, 0.92), '#8a9098', bv=0.008, gl=0.6, sh=0.35)                                      # stand rod
    S(cv, rect(0.48, 0.30, 0.76, 0.35), '#6a7078', bv=0.006, gl=0.5, sh=0.3)                                       # clamp
    x0, x1, y0, y1 = 0.38, 0.52, 0.08, 0.60
    col = rrect(x0, y0, x1, y1, 0.02)
    S(cv, col, '#f4f4f0', bv=0.02, gl=0.3, sh=0.4)
    for (a, b, c) in ((0.20, 0.27, '#3aa84a'), (0.32, 0.37, '#e8862a'), (0.42, 0.50, '#f0d040')):
        D(cv, rect(x0 + 0.01, a, x1 - 0.01, b), vgrad(lighten(c, 0.2), c, a, b), bv=0.004, ol=0.0)
    D(cv, rect(x0 + 0.01, y0 + 0.01, x1 - 0.01, 0.13), '#cfe8f4', ol=0.0, gl=0.8)                                  # solvent on top
    cv.add('#ffffff', rect(x0 + 0.015, y0 + 0.02, x0 + 0.03, y1 - 0.03) * 0.45)
    S(cv, poly([(x0, y1 - 0.01), (x1, y1 - 0.01), (0.47, 0.67), (0.43, 0.67)]), '#d8ecf4', bv=0.008, gl=0.8, sh=0.3)
    S(cv, rect(0.435, 0.67, 0.465, 0.71), '#d8ecf4', bv=0.004, gl=0.8, sh=0.2)
    S(cv, rect(0.40, 0.635, 0.50, 0.655), '#3a3a40', bv=0.004, gl=0.5, sh=0.2)                                     # stopcock
    S(cv, union(ell(0.45, 0.735, 0.012, 0.016), poly([(0.442, 0.73), (0.45, 0.71), (0.458, 0.73)])), '#f0d040', bv=0.004, gl=0.8, sh=0.1)
    flask_c(cv, 0.45, 0.94, 0.20, liquid='#f0d850')


@tech('information')
def hz_tech_scanning_probe_microscopy(cv):
    cv.mul(band(-1, 2), 0.6)
    cv.add('#3a1a6a', band(-1, 2) * 0.5)
    for j, y in enumerate((0.66, 0.75, 0.86)):                                                          # rows of atoms, nearer = larger
        r = 0.045 + 0.012 * j
        for i in range(-6, 7):
            x = 0.5 + (i + 0.5 * (j % 2)) * r * 2.05
            if -0.1 < x < 1.1:
                S(cv, ell(x, y, r, r * 0.8), rgrad(x - r * 0.3, y - r * 0.4, r * 1.4, '#ffe6a0', '#6a2a9a'), bv=r * 0.5, gl=0.6, sh=0.25, ol=0.35)
    # the tip: a steel cantilever from the top right ending in a needle over one atom
    S(cv, poly([(0.95, 0.10), (0.98, 0.16), (0.56, 0.36), (0.52, 0.30)]), vgrad('#e4e8f0', '#7a8090', 0.1, 0.36), bv=0.012, gl=0.7, sh=0.35)
    S(cv, poly([(0.47, 0.28), (0.60, 0.33), (0.506, 0.60)]), hgrad('#fff2c0', '#a87a2a', 0.47, 0.60), bv=0.01, gl=0.8, sh=0.35)
    cv.glow(ell(0.505, 0.615, 0.012), '#c8a0ff', 0.04, 1.0)
    glowdot(cv, 0.505, 0.618, 0.008, '#f0e0ff')


# ===================================================================================== buildings (10)
@building('medieval', 'workshop')
def hz_astrolabists_workshop(cv):
    window(cv, 0.12, 0.08, 0.40, 0.50, stars=4)
    astrolabe(cv, 0.72, 0.32, 0.46, ring_=True)                                                       # the pierced star map, hung
    bench(cv, 0.0, 1.0, 0.66, 0.06)
    cx, cy = 0.44, 0.64                                                                                 # the half-engraved disc lying flat
    S(cv, ell(cx, cy, 0.30, 0.09), rgrad(cx - 0.1, cy - 0.04, 0.35, lighten(BRASS, 0.3), darken(BRASS, 0.3)), bv=0.012, gl=0.8, sh=0.4)
    cv.over('#5a4010', arc(cx, cy, 0.25, 0.075, 180, 330, mw(0.006, 0.0025)) * 0.7)
    cv.over('#5a4010', lines([((cx + math.cos(a) * 0.25, cy + math.sin(a) * 0.075), (cx + math.cos(a) * 0.28, cy + math.sin(a) * 0.084)) for a in np.linspace(math.pi, 1.8 * math.pi, 12)], mw(0.006, 0.0025)) * 0.7)
    S(cv, rot(rect(0.60, 0.585, 0.84, 0.605), -8, 0.72, 0.6), '#8a5a2a', bv=0.006, gl=0.4, sh=0.3)         # the graver
    S(cv, rot(poly([(0.84, 0.585), (0.92, 0.595), (0.84, 0.605)]), -8, 0.72, 0.6), '#c8ccd4', bv=0.004, gl=0.8, sh=0.2)
    S(cv, ell(0.60, 0.596, 0.03, 0.022), '#8a5a2a', bv=0.006, gl=0.4, sh=0.2)


@building('medieval', 'meadow', tod='noon')
def hz_sundial_maker(cv):
    S(cv, rect(-0.05, 0.74, 1.05, 1.05), vgrad('#c8bca8', '#8a8070', 0.74, 1.0), bv=0.012, gl=0.2, sh=0.3)    # stone sill
    D(cv, rect(-0.05, 0.74, 1.05, 0.77), '#d8ccb8')
    # the diptych: lower leaf flat (a parallelogram), upper leaf upright, hinged at the back
    low = poly([(0.14, 0.86), (0.78, 0.86), (0.90, 0.66), (0.30, 0.66)])
    S(cv, low, vgrad(IVORY, '#c8b898', 0.66, 0.86), bv=0.012, gl=0.5, sh=0.45)
    up = poly([(0.30, 0.66), (0.90, 0.66), (0.86, 0.18), (0.34, 0.18)])
    S(cv, up, hgrad(lighten(IVORY, 0.05), '#d0c0a0', 0.3, 0.9), bv=0.014, gl=0.5, sh=0.4)
    D(cv, union(rect(0.36, 0.64, 0.44, 0.68), rect(0.76, 0.64, 0.84, 0.68)), BRASS, gl=0.7)              # hinges
    for pts in ([(0.30, 0.66), (0.34, 0.18), (0.86, 0.18), (0.90, 0.66)], [(0.14, 0.86), (0.78, 0.86), (0.90, 0.66)]):
        S(cv, line(pts, mw(0.016, 0.006)), BRASS, bv=0.004, gl=0.8, sh=0.2, ol=0.4)
    cv.over('#5a4a2a', lines([((0.60, 0.30), (0.60 + 0.24 * math.cos(a), 0.30 + 0.24 * math.sin(a))) for a in np.linspace(0.35, math.pi - 0.35, 7)], mw(0.009, 0.0035)) * 0.7)
    S(cv, arc(0.60, 0.30, 0.25, 0.25, 15, 165, mw(0.012, 0.005)), '#3a5a9a', bv=0.003, gl=0.5, sh=0, ol=0.3)
    S(cv, ell(0.52, 0.78, 0.075, 0.035), '#e8dcc0', bv=0.006, sh=0, ol=0.5)                              # compass well
    S(cv, rot(rect(0.46, 0.775, 0.58, 0.785), -8, 0.52, 0.78), '#2a3a6a', bv=0.002, sh=0, ol=0.2)
    cv.mul(poly([(0.38, 0.82), (0.41, 0.82), (0.76, 0.70), (0.72, 0.70)]), 0.45)                       # the string's shadow
    cv.over('#2a1e14', line([(0.60, 0.30), (0.38, 0.82)], mw(0.010, 0.004)))                            # the string gnomon


@building('medieval', 'harbour', tod='day')
def hz_compass_makers_shop(cv):
    S(cv, rect(-0.05, 0.62, 1.05, 1.05), vgrad('#8a5a34', '#4a2e1a', 0.62, 1.0), bv=0.012, gl=0.3, sh=0.4)   # counter
    cx, cy = 0.44, 0.70
    S(cv, ell(cx, cy + 0.03, 0.36, 0.20), vgrad('#a8743a', '#5a3818', cy - 0.2, cy + 0.2), bv=0.02, gl=0.4, sh=0.5)   # the bowl
    D(cv, ell(cx, cy, 0.30, 0.15), '#f2e6c8', depth=-1, gl=0.3)
    pts = []
    for i in range(16):
        a = math.pi * 2 * i / 16
        rr = 0.27 if i % 4 == 0 else (0.17 if i % 2 == 0 else 0.10)
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.5))
    D(cv, poly(pts), '#c83a2a', gl=0.4, ol=0.5)
    D(cv, poly([(cx, cy - 0.07), (cx + 0.035, cy), (cx, cy + 0.07), (cx - 0.035, cy)]), '#1a2a4a', gl=0.4, ol=0.5)
    S(cv, rot(poly([(cx - 0.22, cy), (cx, cy - 0.018), (cx + 0.22, cy), (cx, cy + 0.018)]), 20, cx, cy), '#22242a', bv=0.004, gl=0.7, sh=0.35)
    S(cv, ell(cx, cy, 0.022, 0.016), BRASS, bv=0.004, gl=0.8, sh=0.2)
    S(cv, poly([(0.76, 0.86), (0.79, 0.74), (0.88, 0.70), (0.95, 0.78), (0.93, 0.88)]), '#5a5a62', bv=0.02, gl=0.3, sh=0.45)   # lodestone
    for (x, y) in ((0.80, 0.70), (0.85, 0.68), (0.90, 0.69)):
        cv.over('#9a9aa4', line([(x, y), (x + 0.01, y - 0.03)], mw(0.006, 0.0025)))


@building('renaissance', 'interior')
def hz_opticians_shop(cv):
    telescope(cv, 0.12, 0.46, 0.92, 0.20, 0.05)
    S(cv, rect(-0.05, 0.62, 1.05, 1.05), vgrad('#7a4a2a', '#3a2214', 0.62, 1.0), bv=0.01, gl=0.3, sh=0.4)       # table
    for k in (-1, 1):                                                                                    # the open book
        S(cv, poly([(0.5, 0.70), (0.5 + k * 0.40, 0.66), (0.5 + k * 0.42, 0.90), (0.5, 0.94)]), vgrad('#f6eed8', '#d8c8a0', 0.66, 0.94), bv=0.01, gl=0.3, sh=0.4)
        cv.over('#8a7a5a', lines([((0.5 + k * 0.07, 0.71 + i * 0.035 + 0.003 * i), (0.5 + k * 0.34, 0.68 + i * 0.035 + 0.005 * i)) for i in range(6)], mw(0.006, 0.0025)) * 0.45)
    spectacles(cv, 0.50, 0.78, 0.56, ang=4)


@building('renaissance', 'workshop', tod='night')
def hz_dividing_room(cv):
    cv.mul(band(-1, 2), 0.45)
    lx, ly = 0.80, 0.30
    lightpool(cv, 0.6, 0.62, 0.55, '#ffc860', 0.35)
    bench(cv, -0.05, 1.05, 0.70, 0.08, col='#2a1e16')
    # the quadrant frame lying on the bench: two radii and the limb with fine lines
    cx, cy, R = 0.14, 0.86, 0.68
    S(cv, union(arc(cx, cy, R, R * 0.55, 270, 360, 0.045), line([(cx, cy), (cx + R, cy)], 0.025), line([(cx, cy), (cx, cy - R * 0.55)], 0.025),
                line([(cx, cy), (cx + R * 0.70, cy - R * 0.39)], 0.02)) * band(0.0, 0.92),
      vgrad(lighten(BRASS, 0.3), darken(BRASS, 0.25), 0.4, 0.9), bv=0.01, gl=0.8, sh=0.45)
    cv.over('#4a3008', lines([((cx + math.cos(a) * R * 0.97, cy + math.sin(a) * R * 0.53), (cx + math.cos(a) * R * 1.02, cy + math.sin(a) * R * 0.565)) for a in np.linspace(-math.pi / 2, -0.15, 22)], mw(0.005, 0.002)) * 0.8)
    # the steel scriber in a hand rest, cutting the last line
    S(cv, rot(rect(0.66, 0.50, 0.70, 0.66), -20, 0.68, 0.66), '#c8ccd4', bv=0.006, gl=0.8, sh=0.35)
    S(cv, rot(rect(0.655, 0.40, 0.705, 0.50), -20, 0.68, 0.66), '#5a3a22', bv=0.008, gl=0.4, sh=0.3)
    # the oil lamp
    S(cv, union(ell(lx, ly + 0.30, 0.07, 0.03), rect(lx - 0.02, ly + 0.08, lx + 0.02, ly + 0.30), ell(lx, ly + 0.08, 0.06, 0.035)), BRASS, bv=0.01, gl=0.6, sh=0.3)
    cv.glow(ell(lx, ly + 0.02, 0.03, 0.05), '#ffb040', 0.10, 1.0)
    S(cv, union(ell(lx, ly + 0.03, 0.018, 0.03), poly([(lx - 0.012, ly + 0.02), (lx, ly - 0.04), (lx + 0.012, ly + 0.02)])), '#fff0a0', bv=0.004, gl=0.9, sh=0, ol=0.2)


@building('renaissance', 'interior', ground='#5a6a5a')
def hz_balance_maker(cv):
    cv.over('#4a6a5a', band(-1, 0.76) * 0.55)                                                             # green-panelled wall
    S(cv, rect(0.08, 0.80, 0.92, 0.92), vgrad('#8a3a22', '#4a1a10', 0.8, 0.92), bv=0.012, gl=0.4, sh=0.45)   # mahogany base
    x0, x1, y0, y1 = 0.12, 0.88, 0.14, 0.80
    cv.over('#e8f6fc', rect(x0, y0, x1, y1) * 0.22)
    S(cv, sub(rect(x0, y0, x1, y1), rect(x0 + 0.035, y0 + 0.035, x1 - 0.035, y1)), MAHOG, bv=0.01, gl=0.4, sh=0.4)
    # inside: pillar, beam with pointer, two pans on stirrups
    S(cv, rect(0.48, 0.34, 0.52, 0.78), BRASS, bv=0.008, gl=0.7, sh=0.25)
    S(cv, rect(0.20, 0.31, 0.80, 0.345), lighten(BRASS, 0.1), bv=0.006, gl=0.8, sh=0.3)
    S(cv, poly([(0.47, 0.31), (0.50, 0.27), (0.53, 0.31)]), BRASS, bv=0.004, gl=0.8, sh=0.2)
    S(cv, rect(0.495, 0.345, 0.505, 0.60), '#3a3a40', bv=0.002, sh=0.1, ol=0.3)
    for x in (0.24, 0.76):
        cv.over('#6a5a3a', lines([((x, 0.345), (x - 0.07, 0.66)), ((x, 0.345), (x + 0.07, 0.66))], mw(0.007, 0.003)))
        S(cv, ell(x, 0.67, 0.10, 0.025), rgrad(x - 0.03, 0.66, 0.12, lighten(BRASS, 0.3), darken(BRASS, 0.2)), bv=0.008, gl=0.8, sh=0.35)
    cv.add('#ffffff', poly([(x0 + 0.06, y0 + 0.04), (x0 + 0.12, y0 + 0.04), (x0 + 0.04, y1 - 0.1), (x0 + 0.035, y1 - 0.2)]) * 0.25)


@building('renaissance', 'workshop')
def hz_precision_instrument_works(cv):
    window(cv, 0.58, 0.06, 0.92, 0.40, sky=('#8ab0d0', '#d0e0ec'), arch=False)
    # the tripod theodolite (right)
    tx, tb = 0.74, 0.96
    S(cv, union(line([(tx, 0.56), (tx - 0.16, tb)], 0.03), line([(tx, 0.56), (tx + 0.16, tb)], 0.03), line([(tx, 0.56), (tx + 0.02, tb + 0.02)], 0.03)),
      '#8a5a2a', bv=0.008, gl=0.4, sh=0.35)
    S(cv, ell(tx, 0.555, 0.09, 0.03), BRASS, bv=0.01, gl=0.7, sh=0.3)
    S(cv, union(rect(tx - 0.07, 0.44, tx - 0.04, 0.55), rect(tx + 0.04, 0.44, tx + 0.07, 0.55)), BRASS, bv=0.006, gl=0.6, sh=0.25)
    S(cv, ell(tx, 0.46, 0.06), BRASS, bv=0.012, gl=0.7, sh=0.3)
    telescope(cv, tx - 0.14, 0.48, tx + 0.15, 0.42, 0.028, col='#2a2a2e')
    # the sextant (left, large): frame, arc, index arm, mirrors, eyepiece
    cx, cy, R = 0.30, 0.30, 0.50
    fr = union(line([(cx, cy), (cx - R * 0.42, cy + R * 0.92)], 0.035), line([(cx, cy), (cx + R * 0.42, cy + R * 0.92)], 0.035),
               arc(cx, cy, R, R, 65, 115, 0.05))
    S(cv, fr, '#1e1e22', bv=0.01, gl=0.6, sh=0.45)
    S(cv, arc(cx, cy, R * 0.96, R * 0.96, 66, 114, 0.022), lighten(BRASS, 0.1), bv=0.004, gl=0.8, sh=0)
    S(cv, line([(cx, cy), (cx + R * 0.12, cy + R * 0.98)], 0.022), BRASS, bv=0.006, gl=0.8, sh=0.35)
    S(cv, rect(cx - 0.035, cy - 0.04, cx + 0.035, cy + 0.03), '#9ad0e8', bv=0.006, gl=0.9, sh=0.3)
    S(cv, rect(cx - 0.18, cy + 0.16, cx - 0.12, cy + 0.24), '#9ad0e8', bv=0.006, gl=0.9, sh=0.3)
    telescope(cv, cx + 0.18, cy + 0.22, cx - 0.10, cy + 0.17, 0.022, col=BRASS)


@building('atomic', 'lab')
def hz_mass_spectrometry_laboratory(cv):
    bench(cv, -0.05, 1.05, 0.70, 0.06, col='#5a6068')
    S(cv, rect(0.10, 0.10, 0.48, 0.70), vgrad('#a8b0b8', '#6a727a', 0.1, 0.7), bv=0.014, gl=0.4, sh=0.45)     # the cabinet
    for i in range(3):
        D(cv, rect(0.15, 0.16 + i * 0.07, 0.43, 0.20 + i * 0.07), '#3a4048', depth=-1)
    for x, c in ((0.18, '#4aff7a'), (0.26, '#ffcc40'), (0.34, '#ff5a4a')):
        glowdot(cv, x, 0.40, 0.013, c, 0.8)
    S(cv, ell(0.29, 0.53, 0.06), '#e8e8e0', bv=0.008, gl=0.6, sh=0.2)                                        # dial
    S(cv, union(ell(0.20, 0.86, 0.10, 0.07), rect(0.10, 0.79, 0.30, 0.86)), '#3a4a3a', bv=0.02, gl=0.5, sh=0.4)   # vacuum pump below
    S(cv, rect(0.30, 0.80, 0.38, 0.86), '#5a6a5a', bv=0.006, sh=0.3)
    # the strip-chart recorder and its long paper of spiky peaks
    S(cv, rect(0.56, 0.46, 0.92, 0.70), '#4a7a5a', bv=0.012, gl=0.4, sh=0.4)
    paper = union(rect(0.60, 0.50, 0.88, 0.62), poly([(0.62, 0.62), (0.86, 0.62), (0.96, 0.98), (0.56, 0.98)]))
    S(cv, paper, '#f8f8f2', bv=0.006, gl=0.3, sh=0.3, ol=0.4)
    xs = np.linspace(0.62, 0.86, 30)
    hs = [0.0, 0.0, 0.06, 0.0, 0.0, 0.0, 0.10, 0.02, 0.0, 0.0, 0.18, 0.0, 0.0, 0.03, 0.0, 0.0, 0.08, 0.0, 0.0, 0.0, 0.14, 0.01, 0.0, 0.0, 0.05, 0.0, 0.0, 0.0, 0.02, 0.0]
    cv.over('#1a1a2a', line([(x, 0.80 + (x - 0.62) * 0.3 - h * 0.9) for x, h in zip(xs, hs)], mw(0.008, 0.003)))
    S(cv, rect(0.60, 0.48, 0.88, 0.50), '#2a2a2e', bv=0.003, sh=0.1, ol=0.3)


@building('atomic', 'lab')
def hz_chromatography_laboratory(cv):
    cv.over('#cfe0d4', band(-1, 0.76) * 0.5)
    bench(cv, -0.05, 1.05, 0.78, 0.06, col='#3a4a44')
    for i, x in enumerate((0.20, 0.50, 0.80)):
        x0, x1, y0, y1 = x - 0.12, x + 0.12, 0.30, 0.78
        S(cv, rect(x - 0.13, y0 - 0.03, x + 0.13, y0), '#e8eef0', bv=0.006, gl=0.8, sh=0.35)                  # lid
        cv.over('#dff2fa', rect(x0, y0, x1, y1) * 0.35)
        cv.over('#9ac8e0', rect(x0, 0.70, x1, y1) * 0.6)                                                      # solvent
        S(cv, rect(x - 0.07, y0 + 0.02, x + 0.07, 0.74), vgrad('#fbf6e8', '#e8dcc0', y0, 0.74), bv=0.004, gl=0.2, sh=0.15, ol=0.4)
        for j, (c, h) in enumerate((('#8a3ac8', 0.36 + 0.03 * i), ('#3aa84a', 0.50 - 0.04 * i), ('#e8862a', 0.60))):
            S(cv, ell(x - 0.035 + 0.035 * j, h, 0.022, 0.03), c, bv=0.006, gl=0.4, sh=0, ol=0.35)
        S(cv, sub(rect(x0, y0, x1, y1), rect(x0 + 0.012, y0, x1 - 0.012, y1 - 0.012)), '#cfe6f0', bv=0.004, gl=0.9, sh=0.3, ol=0.45)


@building('information', 'lab')
def hz_probe_microscopy_suite(cv):
    cv.mul(band(-1, 2), 0.55)
    cv.add('#20103a', band(-1, 2) * 0.4)
    # monitor (right) with rows of glowing atoms
    S(cv, rect(0.56, 0.12, 0.96, 0.46), '#1e1e24', bv=0.01, gl=0.5, sh=0.4)
    D(cv, rect(0.58, 0.14, 0.94, 0.44), '#180a30', depth=-1)
    for j in range(4):
        for i in range(5):
            x, y = 0.62 + i * 0.075 + (0.037 if j % 2 else 0), 0.18 + j * 0.07
            if x < 0.93:
                cv.over(rgrad(x - 0.01, y - 0.01, 0.04, '#fff0b0', '#8a3ac8'), ell(x, y, 0.028))
    S(cv, rect(0.74, 0.46, 0.78, 0.56), '#2a2a30', bv=0.004, sh=0.3)
    # the heavy isolation table and the steel head
    S(cv, rect(0.04, 0.56, 0.96, 0.66), vgrad('#9aa0a8', '#5a6068', 0.56, 0.66), bv=0.014, gl=0.4, sh=0.45)
    for x in (0.12, 0.88):
        S(cv, rect(x - 0.05, 0.66, x + 0.05, 1.02), '#4a5058', bv=0.01, gl=0.3, sh=0.4)
    S(cv, rect(0.18, 0.50, 0.50, 0.56), '#3a3e46', bv=0.006, gl=0.4, sh=0.3)
    S(cv, union(rect(0.24, 0.20, 0.44, 0.46), ell(0.34, 0.20, 0.10, 0.04)), hgrad('#e8ecf2', '#7a828c', 0.24, 0.44), bv=0.02, gl=0.8, sh=0.45)
    for x in (0.22, 0.46):
        S(cv, line([(0.34, 0.44), (x, 0.52)], 0.016), '#c8ccd4', bv=0.004, gl=0.7, sh=0.3)
    D(cv, rect(0.24, 0.30, 0.44, 0.33), '#6a3aa8')
    cv.glow(ell(0.34, 0.49, 0.02), '#c8a0ff', 0.03, 0.8)


# ===================================================================================== World Wonders (2) + capstone
def _regio_splash(cv):
    # the scholar at the upper window raising an astrolabe; the assistant at the press with a printed sheet
    figure(cv, 0.42, 0.50, 0.14, d=1, pose='raise', coat='#2a2230', robe='#2a2230', hat='coif', hatc='#1a1a22')
    astrolabe(cv, 0.47, 0.335, 0.07, ring_=False)
    figure(cv, 0.68, 0.94, 0.20, d=-1, pose='offer', coat='#7a5a3a', legs='#3a3030', hat='hair')
    S(cv, rect(0.565, 0.79, 0.625, 0.83), '#f4ecd8', bv=0.003, sh=0.2, ol=0.4)
    for x in (-0.14, 1.16):                                                     # neighbours' gables
        house(cv, x, 0.90, 0.24, 0.40, wall=PLASTER, roof='gable', roofc='#a8442e', rh=0.22, courses='timber', windows='rows', lit=True)


@wonder('medieval', 'town', tod='dusk', horizon=0.80, people='crowd', clouds=0.2, splash=_regio_splash,
        sun=(0.9, 0.74, 0.04, '#ffc890'))
def hz_regiomontanuss_workshop(cv):
    # the comet of 1472 over the roofs
    cx, cy, k = (0.80, 0.18, 1.0) if ICON else (0.92, 0.16, 1.6)
    cv.add('#fff4d8', blur(poly([(cx, cy - 0.012 * k), (cx + 0.30 * k, cy - 0.10 * k), (cx + 0.32 * k, cy - 0.05 * k), (cx, cy + 0.012 * k)]), 0.02) * 0.5)
    glowdot(cv, cx, cy, 0.014 * k, '#fffbe8', 1.0)
    # the house: sandstone ground floor with an open workshop, timber-framed upper storey, steep red gable
    x0, x1, base = 0.20, 0.80, 0.92
    S(cv, rect(x0, 0.66, x1, base), vgrad('#d8b48a', '#9a7454', 0.66, base), bv=0.01, gl=0.2, sh=0.4)
    courses_ = lines([((x0, y), (x1, y)) for y in np.arange(0.70, base, 0.045)], mw(0.006, 0.0025))
    cv.over('#7a5a3a', courses_ * rect(x0, 0.66, x1, base) * 0.4)
    opening = union(rect(0.28, 0.72, 0.72, base), ell(0.50, 0.72, 0.22, 0.06) * band(0.0, 0.72))
    D(cv, opening, '#2a1a10', depth=-1)
    cv.add('#ffb060', blur(ell(0.5, 0.84, 0.2, 0.08), 0.03) * 0.4)
    press(cv, 0.50, base, 0.20)
    S(cv, rect(x0 - 0.02, 0.36, x1 + 0.02, 0.66), vgrad('#f2e4c4', '#d2bc94', 0.36, 0.66), bv=0.01, gl=0.2, sh=0.4)   # jettied upper storey
    tim = lines([((x0 - 0.02, 0.37), (x1 + 0.02, 0.37)), ((x0 - 0.02, 0.65), (x1 + 0.02, 0.65)), ((x0 - 0.02, 0.51), (x1 + 0.02, 0.51))] +
                [((x, 0.36), (x, 0.66)) for x in np.linspace(x0 - 0.01, x1 + 0.01, 6)] +
                [((x, 0.51), (x + 0.06, 0.65)) for x in (0.20, 0.68)] + [((x + 0.06, 0.51), (x, 0.65)) for x in (0.26, 0.74)], mw(0.018, 0.007))
    cv.over('#4a2e18', tim * rect(x0 - 0.02, 0.36, x1 + 0.02, 0.66))
    for x in (0.33, 0.50, 0.67):                                                                       # leaded windows
        D(cv, rect(x - 0.045, 0.40, x + 0.045, 0.48), '#ffd890' if x == 0.50 else '#3a3a4a', depth=-1)
        cv.over('#6a5a3a', lines([((x, 0.40), (x, 0.48))], mw(0.006, 0.002)))
    cv.glow(rect(0.455, 0.40, 0.545, 0.48), '#ffc060', 0.02, 0.6)
    S(cv, rect(0.42, 0.48, 0.58, 0.50), '#8a6a4a', bv=0.004, sh=0.3)                                    # sill + armillary
    armillary(cv, 0.40 if ICON else 0.62, 0.455, 0.10)
    S(cv, poly([(x0 - 0.05, 0.365), (0.50, 0.02), (x1 + 0.05, 0.365)]), vgrad('#c8543a', '#7a2a1a', 0.02, 0.37), bv=0.014, gl=0.25, sh=0.4)
    cv.over('#5a1e12', lines([((0.5 - t * 0.35, 0.02 + t * 0.345), (0.5 + t * 0.35, 0.02 + t * 0.345)) for t in np.linspace(0.15, 0.95, 7)], mw(0.006, 0.0025)) *
            poly([(x0 - 0.05, 0.365), (0.50, 0.02), (x1 + 0.05, 0.365)]) * 0.5)
    D(cv, union(rect(0.44, 0.20, 0.56, 0.28), ell(0.5, 0.20, 0.06, 0.03)), '#3a2a2a', depth=-1)          # gable hoist door
    S(cv, rect(0.48, 0.12, 0.52, 0.16), '#4a2e18', bv=0.004, sh=0.2)


def _dollond_splash(cv):
    """Splash: inside the shop by candlelight - telescopes on the counter, the optician in profile holding a lens to
    the light, a naval officer in a blue coat waiting; the bow window on the dusk street at the left."""
    cv.fill(vgrad('#34543c', '#1a2a20', 0.0, 0.72))                                                      # green panelling
    cv.over('#14201a', lines([((x, 0.04), (x, 0.70)) for x in np.arange(XMIN, XMAX, 0.16)], 0.004) * 0.5)
    cv.over(vgrad('#6a4428', '#2e1c10', 0.72, 1.0), band(0.72, 1.02))
    cv.over('#2a1a0e', lines([((XMIN, y), (XMAX, y)) for y in np.arange(0.76, 1.0, 0.05)], 0.003) * 0.5)
    # the bow window on the street
    S(cv, rect(-0.24, 0.10, 0.16, 0.64), '#2e5a3e', bv=0.01, sh=0.35)
    cv.over(vgrad('#3a2a6e', '#f08a5a', 0.12, 0.62), rect(-0.22, 0.12, 0.14, 0.62))
    for x in (-0.18, -0.04, 0.08):
        S(cv, rect(x - 0.03, 0.40, x + 0.04, 0.62), '#7a3a26', bv=0.004, sh=0.2, ol=0.3)                 # houses across the street
        D(cv, rect(x - 0.01, 0.46, x + 0.02, 0.52), '#ffd890', ol=0.2)
    cv.over('#2e5a3e', lines([((x, 0.12), (x, 0.62)) for x in (-0.13, -0.04, 0.05)] + [((-0.22, y), (0.14, y)) for y in (0.28, 0.45)], 0.008))
    telescope(cv, -0.18, 0.56, 0.08, 0.44, 0.016)                                                        # a glass on show
    # shelves on the back wall: cases, small glasses, a globe
    for y in (0.20, 0.38):
        S(cv, rect(0.30, y, 1.22, y + 0.02), '#5a3420', bv=0.004, gl=0.3, sh=0.4)
    for i, x in enumerate(np.arange(0.34, 1.20, 0.09)):
        if i % 3 == 0:
            telescope(cv, x - 0.03, 0.375, x + 0.05, 0.355, 0.009)
        else:
            S(cv, rrect(x - 0.03, 0.335, x + 0.03, 0.38, 0.008), ('#6a2a1a', '#2a3a5a')[i % 2], bv=0.004, gl=0.4, sh=0.3)
        S(cv, rrect(x - 0.025, 0.16, x + 0.025, 0.20, 0.008), ('#2a3a5a', '#6a2a1a', '#3a5a3a')[i % 3], bv=0.004, gl=0.4, sh=0.3)
    S(cv, ell(1.12, 0.12, 0.04), rgrad(1.10, 0.10, 0.06, '#d8c890', '#7a6a3a'), bv=0.01, gl=0.5, sh=0.3)
    # the optician behind the counter, in profile, a lens held up to the candle
    P = figure(cv, 0.66, 0.98, 0.58, d=-1, pose='point', coat='#2a2420', legs='#2a2420', hat='wig', hatc='#e8e4dc')
    hx, hy = P['a1'][1]
    S(cv, ring(hx - 0.012, hy - 0.01, 0.022, 0.022, 0.005), BRASS, bv=0.002, gl=0.8, sh=0.1)
    cv.add('#fff6d0', ell(hx - 0.012, hy - 0.01, 0.018) * 0.6)
    # the counter, with telescopes, a glass on a stand and spectacles
    S(cv, rect(0.20, 0.66, 1.26, 0.71), vgrad('#8a3a22', '#5a2414', 0.66, 0.71), bv=0.008, gl=0.5, sh=0.4)
    S(cv, rect(0.22, 0.71, 1.24, 0.96), vgrad('#6a2a1a', '#3a160c', 0.71, 0.96), bv=0.01, gl=0.3, sh=0.4)
    cv.over('#2a0e06', lines([((x, 0.74), (x, 0.93)) for x in np.arange(0.30, 1.22, 0.16)], 0.004) * 0.6)
    telescope(cv, 0.26, 0.655, 0.50, 0.625, 0.016)
    telescope(cv, 0.80, 0.655, 1.06, 0.64, 0.018, col='#c8ccd4')
    S(cv, union(line([(0.98, 0.66), (1.02, 0.56)], 0.008), line([(1.06, 0.66), (1.02, 0.56)], 0.008)), '#3a2a1a', bv=0.002, sh=0.2)
    telescope(cv, 0.94, 0.58, 1.14, 0.50, 0.022)
    spectacles(cv, 0.62, 0.655, 0.12)
    # the candles
    for x in (0.36, 1.18):
        S(cv, rect(x - 0.008, 0.60, x + 0.008, 0.66), '#f4ecd8', bv=0.003, sh=0.2)
        cv.glow(ell(x, 0.58, 0.012, 0.02), '#ffb040', 0.08, 1.0)
        glowdot(cv, x, 0.585, 0.008, '#fff0b0')
    cv.add('#ffb060', blur(ell(0.40, 0.62, 0.40, 0.20), 0.08) * 0.22)
    # the naval officer waiting in front of the counter
    figure(cv, 0.06, 1.02, 0.64, d=1, pose='stand', coat='#1e2a5a', legs='#e8e0c8', hat='tricorn')


@wonder('renaissance', 'town', tod='dusk', horizon=0.92, people='none', clouds=0.2, splash=_dollond_splash)
def hz_dollond_optical_shop(cv):
    if not ICON:            # the splash is the shop's interior (_dollond_splash)
        return
    x0, x1, base = 0.04, 0.96, 0.94
    S(cv, rect(x0, 0.0, x1, 0.56), vgrad('#a8583a', '#7a3a26', 0.0, 0.56), bv=0.01, gl=0.15, sh=0.4)          # brick upper storeys
    cv.over('#5a2a1a', lines([((x0, y), (x1, y)) for y in np.arange(0.02, 0.56, 0.028)], mw(0.005, 0.002)) * rect(x0, 0.0, x1, 0.56) * 0.35)
    for x in (0.22, 0.50, 0.78):
        S(cv, rect(x - 0.07, 0.06, x + 0.07, 0.30), '#f4efe4', bv=0.006, gl=0.3, sh=0.3)                       # sash windows
        D(cv, rect(x - 0.055, 0.075, x + 0.055, 0.285), '#ffd890' if x == 0.5 else '#2a2e3a', depth=-1)
        cv.over('#f4efe4', lines([((x, 0.075), (x, 0.285)), ((x - 0.055, 0.18), (x + 0.055, 0.18))], mw(0.008, 0.003)))
    # the shop front: dark green fascia and pilasters, two bow windows, a door with fanlight
    S(cv, rect(x0, 0.54, x1, 0.62), vgrad('#2e5a3e', '#1a3a26', 0.54, 0.62), bv=0.01, gl=0.4, sh=0.35)
    S(cv, rect(x0, 0.62, x1, base), vgrad('#2a4a34', '#18301f', 0.62, base), bv=0.01, gl=0.3, sh=0.4)
    for bx in (0.29, 0.71):
        bow = union(rect(bx - 0.16, 0.64, bx + 0.16, 0.86), ell(bx, 0.86, 0.16, 0.035), ell(bx, 0.64, 0.17, 0.035))
        S(cv, bow, '#2e5a3e', bv=0.01, gl=0.4, sh=0.4)
        D(cv, rect(bx - 0.14, 0.65, bx + 0.14, 0.85), vgrad('#ffe6a0', '#d89a40', 0.65, 0.85), gl=0.5)
        cv.glow(rect(bx - 0.14, 0.65, bx + 0.14, 0.85), '#ffc860', 0.03, 0.5)
        if ICON or bx > 0.5:
            telescope(cv, bx - 0.12, 0.82, bx + 0.10, 0.70, 0.022)
            telescope(cv, bx - 0.10, 0.76, bx + 0.12, 0.79, 0.016, col='#c8ccd4')
        else:
            telescope(cv, bx + 0.0, 0.83, bx + 0.13, 0.80, 0.014)
        cv.over('#1a3a26', lines([((bx + u, 0.65), (bx + u, 0.85)) for u in (-0.07, 0.0, 0.07)] + [((bx - 0.14, 0.75), (bx + 0.14, 0.75))], mw(0.008, 0.003)))
    D(cv, union(rect(0.455, 0.70, 0.545, base), ell(0.5, 0.70, 0.045, 0.035)), '#122a1a', depth=-1)
    # the gilded spyglass sign on its bracket over the door
    thin(cv, line([(0.92, 0.36), (0.40, 0.36)], mw(0.016, 0.006)), IRON, sh=0.3)                          # iron bracket + stay
    thin(cv, line([(0.92, 0.46), (0.74, 0.36)], mw(0.012, 0.005)), IRON, sh=0.3)
    thin(cv, lines([((0.46, 0.36), (0.46, 0.43)), ((0.74, 0.36), (0.74, 0.41))], mw(0.008, 0.003)), IRON)
    telescope(cv, 0.36, 0.45, 0.86, 0.40, 0.045, col='#f0c850')
    if ICON:
        cv.add('#ffe0a0', blur(rect(0.2, 0.62, 0.8, 0.88), 0.03) * 0.12)


def _quarter_splash(cv):
    for i, x in enumerate((0.40, 0.58)):                                    # apprentices carrying a long brass tube
        person(cv, x, 0.97, 0.20, d=1, pose='carry', coat=('#5a4a3a', '#3a4a6a')[i], legs='#3a3030', head='cap')
    telescope(cv, 0.34, 0.80, 0.66, 0.80, 0.022)


def _street(cv, vx, vy, lit=False):
    """Two rows of tall brick houses in perspective, meeting at (vx, vy); returns nothing."""
    L = XL if not ICON else -0.02
    R_ = XR if not ICON else 1.02
    # left row
    S(cv, poly([(L, -0.05), (vx - 0.10, vy - 0.20), (vx - 0.10, vy + 0.12), (L, 1.05)]), hgrad('#a8523a', '#6a3226', L, vx), bv=0.01, gl=0.15, sh=0.3)
    S(cv, poly([(R_, -0.05), (vx + 0.10, vy - 0.20), (vx + 0.10, vy + 0.12), (R_, 1.05)]), hgrad('#5a2a20', '#9a4a34', vx, R_), bv=0.01, gl=0.15, sh=0.3)
    cv.over('#c8bca8', poly([(L, 1.05), (vx - 0.10, vy + 0.12), (vx + 0.10, vy + 0.12), (R_, 1.05)]))      # the paved street
    cv.over('#8a8070', lines([((vx + (t - 0.5) * 0.2, vy + 0.12), (vx + (t - 0.5) * 2.4, 1.05)) for t in np.linspace(0, 1, 7)], mw(0.006, 0.0025)) * 0.5)
    for side, near in ((-1, L), (1, R_)):
        nt, nb, ft, fb = (near, -0.05), (near, 1.05), (vx + side * 0.10, vy - 0.20), (vx + side * 0.10, vy + 0.12)

        def P(u, v):
            tx, ty = nt[0] + (ft[0] - nt[0]) * u, nt[1] + (ft[1] - nt[1]) * u
            bx, by = nb[0] + (fb[0] - nb[0]) * u, nb[1] + (fb[1] - nb[1]) * u
            return (tx + (bx - tx) * v, ty + (by - ty) * v)
        us = (0.10, 0.40, 0.60, 0.74, 0.84) if ICON else (0.04, 0.22, 0.40, 0.56, 0.68, 0.78, 0.86)
        for k, u in enumerate(us):
            du = 0.09 * (1 - u) + 0.02
            for v in (0.16, 0.36, 0.58):
                q = poly([P(u, v), P(u + du, v), P(u + du, v + 0.12), P(u, v + 0.12)])
                D(cv, q, '#ffd890' if (lit and v > 0.5 and k % 2 == 0) else '#2a2830', depth=-1)


@wonder('renaissance', 'town', tod='day', horizon=0.62, people='none', clouds=0.4, national=True, splash=_quarter_splash)
def hz_capstone_instrument(cv):
    _street(cv, 0.5, 0.52, lit=True)
    # trade signs hanging from both rows: a telescope, a compass, a dial
    thin(cv, line([(0.0, 0.36), (0.36, 0.36)], mw(0.016, 0.006)), IRON, sh=0.3)
    thin(cv, line([(0.0, 0.30), (0.12, 0.36)], mw(0.010, 0.004)), IRON, sh=0.3)
    thin(cv, line([(0.10, 0.36), (0.10, 0.41)], mw(0.008, 0.003)), IRON)
    thin(cv, line([(0.30, 0.36), (0.30, 0.41)], mw(0.008, 0.003)), IRON)
    telescope(cv, 0.04, 0.45, 0.40, 0.42, 0.045, col='#f0c850')
    sign(cv, 0.78, 0.26, 0.11, _compass_face, d=1)
    sign(cv, 0.68, 0.56, 0.06, _dial_face, d=1)
    if not ICON:
        sign(cv, 1.12, 0.32, 0.09, _globe_face, d=1)
        sign(cv, -0.14, 0.40, 0.08, _quadrant_face, d=-1)


def _compass_face(cv, cx, cy, s, **kw):
    r = s * 0.4
    pts = []
    for i in range(16):
        a = math.pi * 2 * i / 16 - math.pi / 2
        rr = r if i % 4 == 0 else (r * 0.55 if i % 2 == 0 else r * 0.32)
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    D(cv, poly(pts), '#c83a2a', gl=0.4, ol=0.5)
    D(cv, ell(cx, cy, r * 0.14), '#1a2a4a', gl=0.4)


def _dial_face(cv, cx, cy, s, **kw):
    r = s * 0.4
    cv.over('#3a2a10', lines([((cx, cy), (cx + math.cos(a) * r, cy + math.sin(a) * r)) for a in np.linspace(math.pi * 1.05, math.pi * 1.95, 7)], mw(0.006, 0.0025)) * 0.7)
    D(cv, poly([(cx, cy), (cx + r * 0.1, cy - r * 0.8), (cx + r * 0.2, cy)]), '#3a3a40')


def _globe_face(cv, cx, cy, s, **kw):
    r = s * 0.36
    D(cv, ell(cx, cy, r), rgrad(cx - r * 0.3, cy - r * 0.3, r * 1.5, '#9ad0f0', '#2a6a9a'), gl=0.6)
    D(cv, blob_land(cx, cy, r), '#6aa04a', ol=0.3)
    cv.over('#c8a040', ring(cx, cy, r * 1.1, r * 1.1, mw(0.008, 0.003)))


def blob_land(cx, cy, r):
    return union(ell(cx - r * 0.3, cy - r * 0.2, r * 0.35, r * 0.25), ell(cx + r * 0.25, cy + r * 0.3, r * 0.3, r * 0.2)) * ell(cx, cy, r * 0.95)


def _quadrant_face(cv, cx, cy, s, **kw):
    r = s * 0.42
    D(cv, pie(cx - r * 0.4, cy + r * 0.4, r * 1.2, 270, 360), BRASS, gl=0.6)


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_ji', procs=4)
