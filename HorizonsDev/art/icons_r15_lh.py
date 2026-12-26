"""Round 15 "The Long Voyages" - batch LH: 8 building buttons and 2 National Wonder buttons (the home side of the
programme), of content/r15/staging/LH/_work/art_LH.tsv. Painter r14-art-t5, 2026-12-06.

    python icons_r15_lh.py [ids] --procs 4                                                        -> out/r15_lh/icon
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import bez3                                                # noqa: F401
from icons_r15_lk import R, star_disc, star_point, body_disc, radio_dish, WARM  # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
GOLDFOIL, SCREEN = '#e8b840', '#7ae8b0'


def arrow(cv, pts, w, col, head=0.04, a=1.0):
    """A curved arrow along pts, head at the end."""
    cv.over(col, line(pts, w) * a)
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    ang = math.atan2(y1 - y0, x1 - x0)
    tip = (x1 + head * 0.6 * math.cos(ang), y1 + head * 0.6 * math.sin(ang))
    l_ = (x1 + head * 0.6 * math.cos(ang + 2.5), y1 + head * 0.6 * math.sin(ang + 2.5))
    r_ = (x1 + head * 0.6 * math.cos(ang - 2.5), y1 + head * 0.6 * math.sin(ang - 2.5))
    cv.over(col, poly([tip, l_, r_]) * a)


def small_scope(cv, cx, cy, L, ang, col='#e8ecf0'):
    """A small space telescope: a tube with a sunshade lip and one solar panel, pointed along ang (deg, CCW)."""
    a = math.radians(ang)
    tube = rot(rrect(cx - L / 2, cy - L * 0.16, cx + L / 2, cy + L * 0.16, L * 0.06), ang, cx, cy)
    S(cv, tube, col, bv=L * 0.1, gl=0.6, sh=0.3, ol=0.5)
    fx, fy = cx + (L / 2) * math.cos(a), cy - (L / 2) * math.sin(a)
    S(cv, rot(ell(fx, fy, L * 0.05, L * 0.18), ang, fx, fy), '#2a2e38', bv=0.004, sh=0.1)
    px, py = cx - L * 0.1 * math.cos(a) + L * 0.32 * math.sin(a), cy + L * 0.1 * math.sin(a) + L * 0.32 * math.cos(a)
    S(cv, rot(R(px - L * 0.22, py - L * 0.08, px + L * 0.22, py + L * 0.08), ang, px, py), '#2a4fb3', bv=0.006, gl=0.6, sh=0.2)


# ===================================================================================== buildings
@building('transhuman', 'lab')
def hz_lv_autonomy_testbed(cv):
    # a small gold-foiled probe on a test stand in a glass-walled clean room; a cable bundle to a bank of screens
    for x in (0.0, 0.33, 0.66, 1.0):
        cv.over('#c8d8e0', R(x - 0.008, 0.0, x + 0.008, 0.74) * 0.7)
    cv.add('#e8f6ff', R(0.0, 0.0, 1.0, 0.74) * 0.08)
    for i in range(3):
        x0 = 0.66 + (i % 2) * 0.15
        y0 = 0.20 + (i // 2) * 0.16
        S(cv, R(x0, y0, x0 + 0.13, y0 + 0.13), '#1e2428', bv=0.006, gl=0.4, sh=0.3)
        cv.over(vgrad('#3a6a5a', '#1a3a30', y0, y0 + 0.13), R(x0 + 0.01, y0 + 0.01, x0 + 0.12, y0 + 0.12))
        cv.over(SCREEN, line([(x0 + 0.02, y0 + 0.08), (x0 + 0.05, y0 + 0.05), (x0 + 0.08, y0 + 0.09), (x0 + 0.11, y0 + 0.04)], mw(0.008, 0.003)))
        cv.glow(R(x0, y0, x0 + 0.13, y0 + 0.13), SCREEN, 0.03, 0.25)
    S(cv, R(0.64, 0.52, 0.96, 0.78), '#5a626e', bv=0.008, gl=0.3, sh=0.3)
    # the test stand and the probe
    S(cv, poly([(0.22, 0.86), (0.50, 0.86), (0.42, 0.66), (0.30, 0.66)]), '#8a929e', bv=0.01, gl=0.4, sh=0.35)
    S(cv, R(0.18, 0.86, 0.54, 0.90), '#5a626e', bv=0.006, sh=0.3)
    S(cv, rrect(0.22, 0.40, 0.50, 0.66, 0.02), vgrad('#ffe08a', '#a8781a', 0.40, 0.66), bv=0.02, gl=0.8, sh=0.4)
    cv.over('#8a5a10', lines([((0.22, y), (0.50, y + 0.01)) for y in (0.46, 0.53, 0.60)], mw(0.006, 0.002)) * 0.5)
    S(cv, R(0.35, 0.33, 0.37, 0.40), '#8a929e', bv=0.003, sh=0.1)
    S(cv, ell(0.36, 0.30, 0.12, 0.045), '#eef2f6', bv=0.01, gl=0.6, sh=0.25)
    cv.over(rgrad(0.37, 0.30, 0.12, '#c8ccd4', '#8a929e'), ell(0.36, 0.30, 0.10, 0.032))
    S(cv, ell(0.36, 0.29, 0.012), '#ffd060', bv=0.003, gl=0.8, sh=0.1)
    for k in (-1, 1):
        S(cv, R(0.36 + k * 0.14, 0.48, 0.36 + k * 0.30, 0.56), '#2a4fb3', bv=0.006, gl=0.6, sh=0.2) if k > 0 else None
    limb(cv, [(0.50, 0.62), (0.58, 0.72), (0.66, 0.70)], mw(0.03, 0.012), '#2a2a30')
    for k, c in enumerate(('#d84a3a', '#3a8ad8', '#e8c040')):
        limb(cv, [(0.50, 0.60 + k * 0.012), (0.58, 0.70 + k * 0.012), (0.66, 0.68 + k * 0.012)], mw(0.006, 0.0025), c)


@building('transhuman', 'city', tod='day')
def hz_lv_custody_relay(cv):
    # a squat round vault door in a concrete wall, a small dish on the roof, a stack of sealed message canisters
    S(cv, R(0.06, 0.32, 0.94, 0.88), vgrad('#b8b4ac', '#7a766e', 0.32, 0.88), bv=0.014, gl=0.2, sh=0.4)
    cv.over('#6a665e', lines([((0.06, y), (0.94, y)) for y in (0.46, 0.60, 0.74)], mw(0.005, 0.002)) * 0.4)
    S(cv, R(0.04, 0.30, 0.96, 0.34), '#8a867e', bv=0.006, sh=0.3)
    radio_dish(cv, 0.74, 0.31, 0.26)
    S(cv, ell(0.40, 0.62, 0.22), '#5a5850', bv=0.02, gl=0.3, sh=0.35)
    S(cv, ell(0.40, 0.62, 0.18), rgrad(0.36, 0.58, 0.22, '#f0d890', '#9a7a3a'), bv=0.03, gl=0.8, sh=0.3, ol=0.5)
    cv.over('#7a5a24', ring(0.40, 0.62, 0.12, 0.12, mw(0.01, 0.004)) * 0.7)
    for t in range(6):
        a = math.radians(t * 60 + 15)
        limb(cv, [(0.40, 0.62), (0.40 + 0.09 * math.cos(a), 0.62 + 0.09 * math.sin(a))], mw(0.016, 0.006), '#c8a858')
    S(cv, ell(0.40, 0.62, 0.035), '#e8d090', bv=0.008, gl=0.8, sh=0.2)
    for i, (x, y) in enumerate(((0.72, 0.82), (0.84, 0.82), (0.78, 0.71))):
        S(cv, rrect(x - 0.05, y - 0.06, x + 0.05, y + 0.05, 0.02), vgrad('#3a5a9a', '#1a2a5a', y - 0.06, y + 0.05), bv=0.012, gl=0.6, sh=0.3)
        S(cv, R(x - 0.05, y - 0.012, x + 0.05, y + 0.004), '#c8a050', bv=0.003, gl=0.6, sh=0.1)


@building('transhuman', 'workshop')
def hz_lv_dust_range(cv):
    # a long horizontal steel accelerator tube on stands, ending at a thick target plate peppered with bright craters
    S(cv, rrect(0.02, 0.44, 0.66, 0.56, 0.03), vgrad('#e8ecf0', '#6a727e', 0.44, 0.56), bv=0.03, gl=0.7, sh=0.35)
    for x in np.arange(0.08, 0.64, 0.09):
        S(cv, R(x, 0.42, x + 0.03, 0.58), '#c87a3a', bv=0.008, gl=0.6, sh=0.2)
    for x in (0.12, 0.50):
        S(cv, poly([(x - 0.06, 0.86), (x + 0.06, 0.86), (x + 0.02, 0.56), (x - 0.02, 0.56)]), '#5a626e', bv=0.008, gl=0.3, sh=0.35)
    S(cv, R(0.66, 0.47, 0.72, 0.53), '#8a929e', bv=0.006, sh=0.2)
    plate = poly([(0.76, 0.22), (0.92, 0.18), (0.92, 0.84), (0.76, 0.80)])
    S(cv, plate, hgrad('#a8b0bc', '#5a626e', 0.76, 0.92), bv=0.02, gl=0.5, sh=0.45)
    S(cv, poly([(0.92, 0.18), (0.97, 0.20), (0.97, 0.86), (0.92, 0.84)]), '#3a4048', bv=0.006, sh=0.2)
    rng = cv.rng
    for _ in range(14):
        x, y = 0.78 + 0.12 * rng.random(), 0.30 + 0.44 * rng.random()
        D(cv, ell(x, y, 0.010 + 0.008 * rng.random()), '#4a525e', bv=0.004, depth=-1, ol=0.2)
        glowdot(cv, x, y, 0.004, '#fff4c0', 0.8)
    for k in range(5):
        a = math.radians(150 + k * 15)
        cv.add('#fff0a0', line([(0.76, 0.50), (0.76 + 0.10 * math.cos(a), 0.50 + 0.10 * math.sin(a))], mw(0.008, 0.003)) * 0.9)
    glowdot(cv, 0.76, 0.50, mw(0.016, 0.007), '#fff8d0', 1.0)


@building('transhuman', 'space', stars=60)
def hz_lv_heliopause_observatory(cv):
    # a drum-shaped observatory with long thin wire antennas and one dish, facing the faint glowing curved boundary
    edge = sub(ell(1.10, 0.50, 0.50, 0.70), ell(1.16, 0.50, 0.50, 0.70))
    cv.add('#b07ae8', blur(edge, 0.03) * 0.7)
    cv.add('#6a3ab0', blur(ell(1.10, 0.50, 0.50, 0.70), 0.08) * 0.3)
    cx, cy = 0.40, 0.54
    for (x1, y1) in ((-0.05, 0.20), (-0.05, 0.92), (0.40, 0.02), (0.40, 1.05)):
        cv.over('#d8dce4', line([(cx, cy), (x1, y1)], mw(0.006, 0.0025)))
    S(cv, R(cx - 0.14, cy - 0.10, cx + 0.14, cy + 0.10), hgrad('#eef2f6', '#7a828e', cx - 0.14, cx + 0.14), bv=0.02, gl=0.6, sh=0.35)
    for x in np.arange(cx - 0.12, cx + 0.14, 0.04):
        cv.over('#9aa2ae', R(x, cy - 0.10, x + 0.004, cy + 0.10) * 0.6)
    S(cv, ell(cx, cy - 0.10, 0.14, 0.035), '#f4f6f8', bv=0.008, gl=0.6, sh=0.1)
    S(cv, ell(cx, cy + 0.10, 0.14, 0.035) * band(cy + 0.10, 2), '#6a727e', bv=0.006, sh=0.1)
    S(cv, ell(cx + 0.25, cy, 0.05, 0.15), '#f2f4f6', bv=0.012, gl=0.6, sh=0.25)
    cv.over(hgrad('#8a929e', '#d8dce4', cx + 0.21, cx + 0.29), ell(cx + 0.255, cy, 0.035, 0.13))
    S(cv, ell(cx + 0.30, cy, 0.012), '#ffd060', bv=0.003, gl=0.8, sh=0.1)
    S(cv, R(cx + 0.14, cy - 0.008, cx + 0.22, cy + 0.008), '#8a929e', bv=0.003, sh=0.1)
    S(cv, R(cx - 0.05, cy - 0.04, cx + 0.05, cy + 0.04), GOLDFOIL, bv=0.008, gl=0.8, sh=0.1)


@building('transhuman', 'night', tod='night', horizon=0.76, ground='#2a3040')
def hz_lv_earthshine_observatory(cv):
    # a telescope dome at night aimed at a thin crescent Moon whose dark part glows faintly blue; a spectrum strip
    mx, my, mr = 0.66, 0.26, 0.15
    cv.over('#3a4a6a', ell(mx, my, mr))
    cv.add('#6a8ad8', ell(mx, my, mr) * 0.35)
    cres = sub(ell(mx, my, mr), ell(mx - 0.05, my - 0.01, mr * 0.95))
    cv.glow(cres, '#fff4d8', 0.02, 0.6)
    cv.over('#f6f2e4', cres)
    cols = ('#7a3ad8', '#3a6ae8', '#3ac8e8', '#5ad848', '#f0e040', '#f09a30', '#e83a2a')
    for i, c in enumerate(cols):
        cv.over(c, R(0.08 + i * 0.05, 0.12, 0.13 + i * 0.05, 0.20) * 0.9)
    cv.over('#0a0e1a', lines([((0.15, 0.12), (0.15, 0.20)), ((0.27, 0.12), (0.27, 0.20)), ((0.36, 0.12), (0.36, 0.20))], mw(0.008, 0.003)))
    S(cv, R(0.12, 0.66, 0.56, 0.90), vgrad('#d8dce4', '#8a929e', 0.66, 0.90), bv=0.014, gl=0.4, sh=0.4)
    dome = ell(0.34, 0.66, 0.22, 0.20) * band(-1, 0.66)
    S(cv, dome, rgrad(0.28, 0.52, 0.28, '#f4f6fa', '#9aa2b2'), bv=0.03, gl=0.7, sh=0.35)
    slit = rot(R(0.33, 0.44, 0.39, 0.66), -30, 0.36, 0.60) * dome
    cv.over('#0a0e1a', slit)
    S(cv, rot(R(0.36, 0.40, 0.42, 0.58), -30, 0.39, 0.54), '#5a626e', bv=0.006, gl=0.5, sh=0.2)
    cv.add('#c8d8ff', blur(poly([(0.40, 0.48), (0.44, 0.50), (mx - 0.02, my + 0.08), (mx - 0.06, my + 0.06)]), 0.02) * 0.10)


@building('transhuman', 'field')
def hz_lv_light_curve_works(cv):
    # a wavy brightness curve on a dark screen, unrolling into a small globe of oceans and continents (EPOXI's Earth)
    S(cv, R(0.04, 0.18, 0.70, 0.80), '#0c1424', bv=0.012, gl=0.3, sh=0.4)
    cv.over('#2a3a5a', lines([((0.04, y), (0.70, y)) for y in (0.34, 0.49, 0.64)] + [((x, 0.18), (x, 0.80)) for x in (0.20, 0.37, 0.54)],
                             mw(0.004, 0.0015)) * 0.6)
    pts = [(x, 0.50 - 0.12 * math.sin((x - 0.06) * 18) * (0.6 + 0.4 * math.sin(x * 7))) for x in np.linspace(0.08, 0.66, 40)]
    cv.glow(line(pts, mw(0.012, 0.005)), '#ffffff', 0.02, 0.5)
    cv.over('#ffffff', line(pts, mw(0.012, 0.005)))
    tail = bez3(pts[-1], (0.74, 0.48), (0.70, 0.66), (0.76, 0.66), 10)
    cv.over('#ffffff', line(tail, mw(0.012, 0.005)) * 0.8)
    K.planet(cv, 0.78, 0.66, 0.17, 'earth', light=(-0.6, -0.5))


@building('transhuman', 'space', stars=60)
def hz_lv_parallax_baseline(cv):
    # two small telescopes at the ends of a long dotted line, one beside the blue Earth and one far out, both aimed at
    # a single red star
    K.planet(cv, 0.14, 0.82, 0.10, 'earth', light=(0.6, -0.6))
    star_disc(cv, 0.62, 0.14, 0.04, '#ff6a3a', glow=3.0)
    a, b = (0.26, 0.76), (0.86, 0.60)
    cv.over('#ffffff', ells([(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, mw(0.008, 0.003), mw(0.008, 0.003)) for t in np.linspace(0, 1, 16)]) * 0.9)
    for (x, y) in (a, b):
        cv.over('#ff9a7a', line([(x, y), (0.62, 0.14)], mw(0.004, 0.0015)) * 0.45)
    small_scope(cv, a[0] + 0.02, a[1] - 0.06, 0.16, ang=70)
    small_scope(cv, b[0] - 0.02, b[1] - 0.06, 0.16, ang=105)


@building('transhuman', 'space', stars=50)
def hz_lv_terminator_lab(cv):
    # a half-lit planet, the glowing red dwarf at one side, swirling winds from the bright face to the dark face
    star_disc(cv, 0.08, 0.50, 0.10, '#ff6a3a', glow=2.5)
    body_disc(cv, 0.60, 0.50, 0.30, -1.0, 0.0, col='#b07a5a', lightc='#ffb080', night='#0a0a18')
    for (y, bow) in ((0.36, -0.08), (0.50, 0.0), (0.64, 0.08)):
        pts = bez3((0.40, y), (0.55, y + bow - 0.06), (0.70, y + bow + 0.06), (0.84, y + bow * 0.5), 14)
        arrow(cv, pts, mw(0.014, 0.006), '#ffffff', head=mw(0.07, 0.03), a=0.85)


# ===================================================================================== national wonders
@wonder('transhuman', 'night', national=True, people='none', tod='night', horizon=0.70, ground='#2a3040')
def hz_lv_long_watch_receiver(cv):
    # a field of many white dishes all tilted to the same point of the sky, one thin green laser beam rising among them
    cv.glow(line([(0.52, 0.66), (0.86, 0.0)], mw(0.008, 0.003)), '#5aff8a', 0.02, 0.7)
    cv.over('#c8ffd8', line([(0.52, 0.66), (0.86, 0.0)], mw(0.006, 0.0025)))
    for (x, b, s) in ((0.20, 0.72, 0.18), (0.40, 0.70, 0.17), (0.66, 0.71, 0.18), (0.86, 0.72, 0.17),
                      (0.10, 0.88, 0.26), (0.36, 0.90, 0.28), (0.66, 0.92, 0.28), (0.92, 0.90, 0.26)):
        radio_dish(cv, x, b, s, ang=-35)


@wonder('transhuman', 'parchment', national=True, people='none')
def hz_lv_wait_bureau(cv):
    # an hourglass standing on a chart of rising curves, a tiny starship drawn where the curves cross
    cv.over('#7a5a3a', lines([((0.06, y), (0.94, y)) for y in np.arange(0.20, 0.90, 0.10)] + [((x, 0.14), (x, 0.90)) for x in np.arange(0.10, 0.94, 0.12)],
                             mw(0.004, 0.0015)) * 0.25)
    c1 = [(x, 0.84 - 0.62 * (x - 0.06) ** 1.6) for x in np.linspace(0.06, 0.94, 30)]
    c2 = [(x, 0.30 + 0.50 * (x - 0.06) ** 2) for x in np.linspace(0.06, 0.94, 30)]
    cv.over('#2a3a6a', line(c1, mw(0.014, 0.005)))
    cv.over('#8a2a1a', line(c2, mw(0.014, 0.005)))
    # where the curves cross: the tiny ship
    sx, sy = 0.73, 0.55
    S(cv, poly([(sx - 0.07, sy + 0.01), (sx + 0.06, sy - 0.01), (sx + 0.08, sy), (sx + 0.06, sy + 0.01), (sx - 0.07, sy + 0.03)]), '#1a2a4a', bv=0.006, gl=0.4, sh=0.2)
    # the hourglass
    cx = 0.36
    S(cv, R(cx - 0.17, 0.80, cx + 0.17, 0.86), '#7a4a24', bv=0.01, gl=0.4, sh=0.4)
    S(cv, R(cx - 0.17, 0.12, cx + 0.17, 0.18), '#7a4a24', bv=0.01, gl=0.4, sh=0.3)
    for k in (-1, 1):
        S(cv, R(cx + k * 0.14 - 0.012, 0.18, cx + k * 0.14 + 0.012, 0.80), '#a87a3a', bv=0.006, gl=0.5, sh=0.25)
    glass = union(poly([(cx - 0.11, 0.19), (cx + 0.11, 0.19), (cx + 0.02, 0.48), (cx - 0.02, 0.48)]),
                  poly([(cx - 0.02, 0.50), (cx + 0.02, 0.50), (cx + 0.11, 0.79), (cx - 0.11, 0.79)]))
    cv.over('#e8f0f4', glass * 0.45)
    cv.over('#d8b060', poly([(cx - 0.06, 0.36), (cx + 0.06, 0.36), (cx + 0.015, 0.48), (cx - 0.015, 0.48)]))
    cv.over('#d8b060', poly([(cx - 0.11, 0.79), (cx + 0.11, 0.79), (cx + 0.05, 0.68), (cx - 0.05, 0.68)]))
    cv.over('#d8b060', line([(cx, 0.48), (cx, 0.70)], mw(0.006, 0.002)))
    cv.add('#ffffff', line([(cx - 0.08, 0.22), (cx - 0.03, 0.40)], mw(0.008, 0.003)) * 0.5)


if __name__ == '__main__':
    run(__name__, ICONS, 'r15_lh', procs=4)
