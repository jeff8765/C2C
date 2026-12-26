"""Round 14 "Cavalcade" - batch ZK (infill F3, Industrial): 15 ordinary-building button icons of
content/r14/staging/ZK/_work/art_ZK.tsv. Painter r14-art-f2, 2026-12-05. No splashes.

    python icons_r14_zk.py [ids] --procs 4          -> out/r14_zk/icon, big, sheets, lint
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import bez3                                 # noqa: F401
from icons_r11_wm import figure                                   # noqa: F401
from icons_r11_la import diving_helmet                            # noqa: F401
from icons_r11_lf import vapour                                   # noqa: F401
from icons_r11_rh import cattle                                   # noqa: F401
from icons_r11_rv import reel                                     # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
ERA = 'industrial'


# ===================================================================================== helpers
def room(cv, wall, floor, fy=0.74, light=0.25):
    cv.fill(vgrad(lighten(wall, 0.08), darken(wall, 0.18), 0.0, fy))
    cv.img = np.clip(cv.img * (0.95 + 0.1 * noise(cv.rng, 7, 3)[..., None]), 0, 1)
    cv.over(vgrad(lighten(floor, 0.1), darken(floor, 0.35), fy, 1.0), band(fy, 1.02))
    cv.over(darken(floor, 0.4), band(fy - 0.008, fy + 0.004) * 0.7)
    cv.add('#fff8ec', blur(ell(0.38, 0.30, 0.5, 0.36), 0.1) * light)


def cylinder(cv, cx, base, w, h, col, top=None, gl=0.6, roof='flat'):
    """An upright cylinder (tank, can) seen slightly from above."""
    ry = w * 0.16
    S(cv, union(rect(cx - w / 2, base - h, cx + w / 2, base), ell(cx, base, w / 2, ry)), hgrad(lighten(col, 0.15), darken(col, 0.35), cx - w / 2, cx + w / 2), bv=0.012, gl=gl, sh=0.45)
    if roof == 'dome':
        S(cv, ell(cx, base - h, w / 2, w * 0.22) * band(-9, base - h + 0.002), hgrad(lighten(col, 0.2), darken(col, 0.25), cx - w / 2, cx + w / 2), bv=0.01, gl=gl, sh=0.1)
    else:
        S(cv, ell(cx, base - h, w / 2, ry), top or lighten(col, 0.08), bv=0.006, gl=0.5, sh=0)


def insulator(cv, cx, base, h, col='#f4f2ec', cap=COPPER):
    for k in range(5):
        y = base - h * (0.12 + 0.18 * k)
        S(cv, ell(cx, y, h * 0.22, h * 0.07), col, bv=0.006, gl=0.8, sh=0.25)
    S(cv, rect(cx - h * 0.07, base - h, cx + h * 0.07, base), col, bv=0.004, gl=0.6, sh=0.1)
    S(cv, union(rect(cx - h * 0.05, base - h * 1.1, cx + h * 0.05, base - h * 0.95), ell(cx, base - h * 1.1, h * 0.06)), cap, bv=0.004, gl=0.8, sh=0.2)


def track(cv, y, x0=-0.1, x1=1.1, col='#5a5048'):
    S(cv, rect(x0, y - 0.012, x1, y + 0.012), '#8a7a62', bv=0.004, sh=0.2)
    for x in np.arange(x0, x1, 0.05):
        D(cv, rect(x, y - 0.02, x + 0.025, y + 0.02), '#5a4030')
    for dy in (-0.008, 0.008):
        cv.over('#3a3a40', line([(x0, y + dy), (x1, y + dy)], mw(0.006, 0.002)))


# ===================================================================================== the 15 buildings
@building(ERA, 'field', col=('#0c1418', '#2a4a48'))
def hz_xray_tube_works(cv):
    cx, cy, r = 0.50, 0.50, 0.24
    for d in (-1, 1):                                                                     # the two glass arms
        S(cv, rect(min(cx + d * r * 0.8, cx + d * 0.42), cy - 0.045, max(cx + d * r * 0.8, cx + d * 0.42), cy + 0.045), '#bfe8e0', bv=0.012, gl=0.9, sh=0.3, ol=0.4)
        S(cv, union(rect(min(cx + d * 0.40, cx + d * 0.46), cy - 0.03, max(cx + d * 0.40, cx + d * 0.46), cy + 0.03), ell(cx + d * 0.46, cy, 0.03)), COPPER, bv=0.008, gl=0.8, sh=0.3)
    bulb = ell(cx, cy, r)
    cv.over('#a8ffc0', bulb * 0.18)
    cv.add('#6aff8a', blur(ell(cx + 0.08, cy, r * 0.75, r * 0.85), 0.05) * bulb * 0.45)   # green fluorescence on the far glass
    S(cv, ring(cx, cy, r, r, mw(0.012, 0.005)), '#dff8f0', bv=0.004, gl=0.9, sh=0.3, ol=0.4)
    cv.add('#ffffff', arc(cx - 0.03, cy - 0.03, r * 0.78, r * 0.78, 200, 255, mw(0.018, 0.007)) * 0.8)
    thin(cv, line([(cx - 0.42, cy), (cx - 0.08, cy)], mw(0.014, 0.005)), '#c8ccd2', sh=0)   # cathode stem + cup
    S(cv, arc(cx - 0.08, cy, 0.04, 0.05, 270, 450, mw(0.014, 0.006)), '#c8ccd2', bv=0.004, gl=0.8, sh=0)
    S(cv, poly([(cx + 0.42, cy - 0.02), (cx + 0.05, cy - 0.02), (cx + 0.10, cy + 0.04), (cx + 0.42, cy + 0.02)]), COPPER, bv=0.006, gl=0.8, sh=0.1)   # angled anode
    cv.add('#cfffd8', blur(ell(cx + 0.05, cy + 0.0, 0.03), 0.01) * 0.9)
    for d in (-1, 1):
        thin(cv, line([(cx + d * 0.46, cy + 0.03), (cx + d * 0.46, 0.92)], mw(0.008, 0.003)), '#c87a48', sh=0.1)


@building(ERA, 'industrial', tod='day', ground='#7a7268')
def hz_transformer_works(cv):
    x0, x1, top, base = 0.16, 0.84, 0.44, 0.86
    for d in (-1, 1):                                                                     # ribbed cooling fins
        for k in range(5):
            x = (x0 - 0.02 - k * 0.016) if d < 0 else (x1 + 0.02 + k * 0.016)
            S(cv, rect(x - 0.006, top + 0.06, x + 0.006, base - 0.04), '#7a828c', bv=0.003, gl=0.5, sh=0.2, ol=0.4)
    S(cv, rect(x0, top, x1, base), vgrad('#a8b0b8', '#5a626c', top, base), bv=0.014, gl=0.4, sh=0.5)
    cv.over('#4a525c', lines([((x, top + 0.04), (x, base - 0.03)) for x in np.arange(x0 + 0.05, x1, 0.06)], mw(0.008, 0.003)) * 0.6)
    S(cv, rect(x0 - 0.02, top - 0.03, x1 + 0.02, top + 0.01), '#8a929c', bv=0.006, gl=0.5, sh=0.3)
    for x in (0.30, 0.50, 0.70):
        insulator(cv, x, top - 0.02, 0.26)
    thin(cv, line([(0.30, top - 0.31), (0.50, top - 0.31), (0.70, top - 0.31)], mw(0.006, 0.002)), COPPER, sh=0)
    S(cv, rect(x0 - 0.04, base, x1 + 0.04, base + 0.04), '#9a948a', bv=0.006, sh=0.3)


@building(ERA, 'river', tod='day', ground='#6a9a48')
def hz_canal_pilot_station(cv):
    cv.over(vgrad('#5a9a80', '#2a6a5a', 0.70, 1.0), poly([(0.30, 0.70), (0.70, 0.70), (1.20, 1.02), (-0.20, 1.02)]))     # straight canal, green water
    for k in (-1, 1):
        S(cv, poly([(0.5 + k * 0.20, 0.70), (0.5 + k * 0.24, 0.70), (0.5 + k * 0.94, 1.02), (0.5 + k * 0.70, 1.02)]), '#b8b0a0', bv=0.006, gl=0.2, sh=0.2)
    ship(cv, 0.48, 0.76, 0.62, kind='sail', hull='#2a2a30', sail='#f2ead6', d=1)            # the tall ship
    S(cv, poly([(0.20, 0.88), (0.62, 0.86), (0.58, 0.94), (0.24, 0.94)]), '#f4f4f0', bv=0.01, gl=0.5, sh=0.35)   # the white pilot boat
    D(cv, rect(0.22, 0.895, 0.60, 0.905), '#c8302a')
    S(cv, rect(0.34, 0.80, 0.48, 0.875), '#f4f4f0', bv=0.006, gl=0.4, sh=0.3)
    D(cv, union(rect(0.36, 0.815, 0.40, 0.84), rect(0.42, 0.815, 0.46, 0.84)), '#2a3a4a')
    thin(cv, line([(0.52, 0.87), (0.52, 0.66)], mw(0.008, 0.003)), '#3a3a40', sh=0)          # pilot flag, white and red halves
    S(cv, rect(0.52, 0.66, 0.57, 0.72), '#f4f4f0', bv=0.003, sh=0.2, ol=0.4)
    S(cv, rect(0.57, 0.66, 0.62, 0.72), '#d0281e', bv=0.003, sh=0.2, ol=0.4)


@building(ERA, 'river', tod='day', ground='#7a9a58', horizon=0.50)
def hz_swing_bridge(cv):
    """Open for shipping: the truss span has swung on its round central pier to lie along the river, leaving both
    abutments with their road ends bare; a steamship passes through the open channel."""
    cv.over(vgrad('#7ab4e0', '#1e5a90', 0.50, 1.0), band(0.50, 1.02))
    cv.add('#ffffff', lines([((x, 0.62 + 0.30 * ((x * 13) % 1)), (x + 0.05, 0.62 + 0.30 * ((x * 13) % 1))) for x in np.arange(0.0, 1.0, 0.09)], mw(0.005, 0.002)) * 0.35)
    for d in (-1, 1):                                                                     # both banks, abutments, bare road ends
        e = 0.5 + d * 0.40
        S(cv, poly([(e, 0.50), (0.5 + d * 0.70, 0.50), (0.5 + d * 0.70, 1.02), (e + d * 0.14, 1.02)]), vgrad('#8ab858', '#5a8a38', 0.5, 1.0), bv=0.008, gl=0.1, sh=0.3)
        S(cv, poly([(e, 0.53), (e + d * 0.08, 0.53), (e + d * 0.08, 0.66), (e + d * 0.02, 0.66)]), '#b8b0a0', bv=0.006, gl=0.3, sh=0.4)
        S(cv, rect(min(e, e + d * 0.30), 0.51, max(e, e + d * 0.30), 0.54), '#6a6a6e', bv=0.004, gl=0.3, sh=0.3)
        S(cv, rect(e - 0.006, 0.47, e + 0.006, 0.54), '#d0281e', bv=0.002, sh=0.2)        # a red stop post at each end
    ship(cv, 0.34, 0.66, 0.30, kind='steamer', hull='#1e1e24', upper='#f2efe8', funnel='#c8a030', d=1)   # through the channel
    cx, cy = 0.56, 0.80                                                                   # the round central pier
    S(cv, union(rect(cx - 0.09, cy - 0.06, cx + 0.09, cy + 0.04), ell(cx, cy + 0.04, 0.09, 0.025)), vgrad('#c8c0b0', '#7a7266', cy - 0.06, cy + 0.06), bv=0.008, gl=0.3, sh=0.4)
    S(cv, ell(cx, cy - 0.06, 0.09, 0.025), '#d8d0c0', bv=0.004, gl=0.4, sh=0)
    cv.add('#ffffff', arc(cx, cy + 0.04, 0.16, 0.05, 200, 330, mw(0.008, 0.003)) * 0.6)   # its wake on the water
    P0, P1 = (0.20, 0.92), (0.86, 0.58)                                                   # the span, turned along the river
    h0, h1 = 0.16, 0.08
    def at(t, up=0.0):
        return (P0[0] + (P1[0] - P0[0]) * t, P0[1] + (P1[1] - P0[1]) * t - up * (h0 + (h1 - h0) * t))
    S(cv, poly([at(0), at(1), (P1[0], P1[1] + 0.02), (P0[0], P0[1] + 0.035)]), '#3a3e46', bv=0.006, gl=0.4, sh=0.45)   # deck
    segs = [(at(0), at(0.06, 1)), (at(1), at(0.94, 1)), (at(0.06, 1), at(0.94, 1))]
    ts = np.linspace(0.06, 0.94, 8)
    for i in range(len(ts) - 1):
        segs += [(at(ts[i], 1), at(ts[i])), (at(ts[i], 1), at(ts[i + 1])) if i % 2 == 0 else (at(ts[i]), at(ts[i + 1], 1))]
    segs.append((at(ts[-1], 1), at(ts[-1])))
    thin(cv, lines(segs, mw(0.014, 0.006)), '#4a4e56', sh=0.3)
    thin(cv, line([at(0.06, 1), at(0.94, 1)], mw(0.020, 0.008)), '#4a4e56', sh=0.3)
    S(cv, poly([at(0.42, 1.15), at(0.54, 1.15), at(0.54, 1.0), at(0.42, 1.0)]), '#5a5e66', bv=0.004, gl=0.4, sh=0.3)   # the operator's cabin over the pivot


@building(ERA, 'steppe', tod='day', ground='#c8a060')
def hz_tank_farm(cv):
    for x, w, h, base in ((0.22, 0.30, 0.22, 0.70), (0.72, 0.34, 0.24, 0.68), (0.46, 0.38, 0.28, 0.80)):
        cylinder(cv, x, base, w, h, '#f2f2ee', roof='dome')
        stair = [(x - w / 2 + 0.01, base - 0.01), (x + w * 0.1, base - h * 0.55), (x + w / 2 - 0.01, base - h)]
        thin(cv, line(stair, mw(0.01, 0.004)), '#7a7e86', sh=0.1)
        cv.over('#7a7e86', lines([((px - 0.01, py), (px + 0.01, py - 0.02)) for px, py in bez3(stair[0], stair[1], stair[1], stair[2], n=8)], mw(0.005, 0.002)))
    thin(cv, union(line([(0.30, 0.66), (0.60, 0.66)], mw(0.014, 0.006)), line([(0.12, 0.76), (0.28, 0.76), (0.28, 0.68)], mw(0.014, 0.006))), '#8a929c', sh=0.3)
    S(cv, poly([(-0.02, 0.86), (0.08, 0.82), (0.92, 0.82), (1.02, 0.86), (1.02, 0.94), (-0.02, 0.94)]), vgrad('#c89a58', '#8a6a3a', 0.82, 0.94), bv=0.012, gl=0.2, sh=0.35)   # earth wall


@building(ERA, 'underwater')
def hz_diver_training_school(cv):
    cv.over('#1a6a5a', band(-1, 2) * 0.45)                                                # sea green
    pts = []
    for k in range(4):                                                                    # coiled air hose
        for t in np.linspace(0, 2 * math.pi, 18):
            pts.append((0.76 + 0.12 * math.cos(t) - 0.02 * k, 0.80 + 0.05 * math.sin(t) - 0.03 * k))
    thin(cv, line(pts, mw(0.016, 0.006)), '#3a3a34', sh=0.25)
    thin(cv, line(bez3((0.62, 0.72), (0.56, 0.66), (0.62, 0.50), (0.66, 0.48), n=12), mw(0.016, 0.006)), '#3a3a34', sh=0.25)
    diving_helmet(cv, 0.42, 0.42, 0.62, brass='#d4a444')


@building(ERA, 'city', tod='day')
def hz_chilled_water_plant(cv):
    cv.over(vgrad('#8a7a62', '#5a4a3a', 0.80, 1.0), band(0.80, 1.02))                     # ground cut away
    for y in (0.88, 0.94):                                                                 # blue pipes underground
        S(cv, rect(0.40, y - 0.018, 1.04, y + 0.018), vgrad('#9ad8ff', '#2a7ac8', y - 0.018, y + 0.018), bv=0.008, gl=0.8, sh=0.3)
    for x in (0.46, 0.52):
        S(cv, rect(x - 0.018, 0.74, x + 0.018, 0.94), vgrad('#9ad8ff', '#2a7ac8', 0.74, 0.94), bv=0.008, gl=0.8, sh=0.2)
    b = house(cv, 0.46, 0.80, 0.80, 0.26, wall=CONCRETE, roof='flat', windows='band', winc='#4a5a6a', door=True, doorc='#3a4048')
    for x in (0.16, 0.34, 0.52, 0.70):                                                    # row of square fans on the roof
        S(cv, rect(x - 0.075, 0.42, x + 0.075, 0.54), '#c8ccd0', bv=0.008, gl=0.5, sh=0.4)
        D(cv, ell(x, 0.48, 0.055, 0.05), '#2a3440', depth=-1)
        cv.over('#9aa4ae', lines([((x - 0.045, 0.48), (x + 0.045, 0.48)), ((x, 0.435), (x, 0.525))], mw(0.008, 0.003)))
        cv.add('#e8f6ff', blur(ell(x, 0.36, 0.05, 0.04), 0.02) * 0.4)


@building(ERA, 'steppe', tod='day', ground='#b0905a')
def hz_railhead_stockyards(cv):
    track(cv, 0.70)
    S(cv, rect(0.04, 0.42, 0.56, 0.68), '#a82a20', bv=0.012, gl=0.3, sh=0.45)               # red cattle car
    cv.over('#6a1810', lines([((0.04, y), (0.56, y)) for y in np.arange(0.46, 0.66, 0.035)], mw(0.008, 0.003)) * 0.7)
    S(cv, rect(0.02, 0.39, 0.58, 0.43), '#5a1a14', bv=0.004, sh=0.2)
    D(cv, rect(0.22, 0.46, 0.38, 0.68), '#2a1008', depth=-1)
    for x in (0.12, 0.48):
        S(cv, ell(x, 0.70, 0.035), '#2a2a2e', bv=0.008, gl=0.4, sh=0.2)
    S(cv, poly([(0.22, 0.68), (0.38, 0.68), (0.46, 0.86), (0.30, 0.86)]), '#8a6a44', bv=0.006, gl=0.3, sh=0.35)   # ramp down
    cattle(cv, 0.40, 0.92, 0.22, d=1, col='#7a4a2a')
    for i in range(3):                                                                    # weathered wooden pens
        y = 0.62 + i * 0.05
        S(cv, rect(0.58, y, 0.98, y + 0.014), '#a8906a', bv=0.003, gl=0.2, sh=0.3)
    for x in np.arange(0.60, 0.99, 0.09):
        S(cv, rect(x - 0.01, 0.58, x + 0.01, 0.94), '#8a7050', bv=0.003, sh=0.3)
    cattle(cv, 0.80, 0.96, 0.20, d=-1, col='#3a2a20', patch='#e8e0d0')
    for i in range(3):
        y = 0.80 + i * 0.05
        S(cv, rect(0.58, y, 0.98, y + 0.014), '#a8906a', bv=0.003, gl=0.2, sh=0.3)


@building(ERA, 'field', col=('#080a14', '#1e2a4a'))
def hz_carbon_electrode_works(cv):
    ang = 28
    for k in range(-3, 4):                                                                 # a bundle of long black rods
        off = k * 0.042
        x0, y0 = 0.10 + off * 0.5, 0.80 + off
        x1, y1 = 0.80 + off * 0.5, 0.36 + off
        S(cv, line([(x0, y0), (x1, y1)], 0.038), '#26262a', bv=0.012, gl=0.8, sh=0.35, ol=0.6)
    for t in (0.25, 0.65):                                                                 # wire ties
        xa, ya = 0.10 + 0.70 * t, 0.80 - 0.44 * t
        S(cv, line([(xa - 0.06, ya - 0.13), (xa + 0.06, ya + 0.13)], mw(0.016, 0.006)), '#b8bcc4', bv=0.004, gl=0.9, sh=0.2)
    cv.add('#2a6aff', blur(ell(0.82, 0.32, 0.12), 0.05) * 0.9)
    S(cv, line([(0.74, 0.37), (0.84, 0.30)], 0.040), '#ffffff', bv=0.012, gl=1.0, sh=0, ol=0.2)
    cv.glow(ell(0.84, 0.30, 0.03), '#bfe6ff', 0.08, 1.0)
    K.rays(cv, 0.84, 0.30, '#9ad0ff', n=10, strength=0.25, length=0.25)


@building(ERA, 'interior')
def hz_film_archive(cv):
    room(cv, '#5a6068', '#3a3e44', fy=0.80, light=0.15)
    ys = (0.34, 0.60, 0.86)
    for x in (0.08, 0.92):
        S(cv, rect(x - 0.015, 0.08, x + 0.015, 0.94), '#9aa2ac', bv=0.004, gl=0.5, sh=0.3)
    for y in ys:                                                                          # the steel shelf
        S(cv, rect(0.04, y, 0.96, y + 0.025), '#a8b0ba', bv=0.004, gl=0.6, sh=0.35)
    for j, y in enumerate(ys[:2]):                                                         # stacks of flat round cans
        for i, x in enumerate((0.24, 0.50, 0.76)):
            if j == 1 and i == 1:
                continue
            n = 4 - (i + j) % 2
            for k in range(n):
                yy = y - k * 0.045
                S(cv, union(rect(x - 0.11, yy - 0.04, x + 0.11, yy), ell(x, yy, 0.11, 0.02)), hgrad('#c8ced6', '#5a626c', x - 0.11, x + 0.11), bv=0.006, gl=0.7, sh=0.3)
                S(cv, ell(x, yy - 0.04, 0.11, 0.02), '#d8dce2', bv=0.004, gl=0.6, sh=0)
    S(cv, union(rect(0.33, 0.52, 0.67, 0.60), ell(0.50, 0.60, 0.17, 0.035)), hgrad('#c8ced6', '#5a626c', 0.33, 0.67), bv=0.006, gl=0.7, sh=0.3)   # the open can
    S(cv, ell(0.50, 0.52, 0.17, 0.05), '#1a1a1e', bv=0.004, sh=0)
    S(cv, ell(0.50, 0.515, 0.15, 0.042), '#d8962a', bv=0.006, gl=0.8, sh=0, ol=0.4)        # a coil of amber film
    cv.over('#7a4a10', union(*[ring(0.50, 0.515, 0.15 * f, 0.042 * f, mw(0.005, 0.002)) for f in (0.3, 0.5, 0.7, 0.9)]) * 0.7)
    D(cv, ell(0.50, 0.515, 0.03, 0.009), '#2a2a2e')
    S(cv, rot(ell(0.50, 0.73, 0.13, 0.11), 0, 0.50, 0.73) * band(-9, 0.86), hgrad('#d8dce2', '#6a727c', 0.37, 0.63), bv=0.012, gl=0.8, sh=0.4)   # its lid, leaning below
    D(cv, ring(0.50, 0.73, 0.10, 0.085, mw(0.008, 0.003)) * band(-9, 0.86), '#8a929c', ol=0.2)


@building(ERA, 'lab')
def hz_seed_testing_station(cv):
    room(cv, '#dfe8e4', '#a8b0b4', fy=0.36, light=0.2)
    S(cv, rect(-0.1, 0.24, 1.1, 0.26), '#8a929c', bv=0.004, gl=0.4, sh=0.35)               # a shelf of sample jars
    for i, x in enumerate(np.arange(0.12, 0.92, 0.12)):
        S(cv, rrect(x - 0.035, 0.12, x + 0.035, 0.24, 0.012), '#dff0f4', bv=0.008, gl=0.9, sh=0.3, ol=0.4)
        D(cv, rect(x - 0.03, 0.17, x + 0.03, 0.235), ('#e8c870', '#c8a050', '#a87a3a', '#e0d090')[i % 4], ol=0.2)
        S(cv, rect(x - 0.03, 0.105, x + 0.03, 0.125), '#6a7a6a', bv=0.003, sh=0.1)
    S(cv, poly([(-0.05, 0.40), (1.05, 0.40), (1.05, 1.05), (-0.05, 1.05)]), vgrad('#3a4a42', '#1e2824', 0.40, 1.0), bv=0.01, gl=0.3, sh=0.4)   # dark bench top
    rng = cv.rng
    for r_, (y, s) in enumerate(((0.50, 0.085), (0.66, 0.10), (0.84, 0.12))):            # rows of white dishes, seedlings
        for c in range(4 - (r_ == 2)):
            x = 0.12 + c * (0.20 + 0.04 * r_) + 0.02 * r_
            S(cv, ell(x, y, s, s * 0.36), '#f8faf8', bv=0.006, gl=0.6, sh=0.4)
            D(cv, ell(x, y, s * 0.82, s * 0.28), '#e8ecd8')
            segs = []
            for _ in range(5 + 2 * r_):
                px, py = x + s * 0.6 * (rng.random() - 0.5) * 1.4, y + s * 0.12 * (rng.random() - 0.5)
                segs.append(((px, py), (px + s * 0.1 * (rng.random() - 0.5), py - s * (0.4 + 0.5 * rng.random()))))
            cv.over('#5ac83a', lines(segs, mw(0.008, 0.003)))
            for (a, b) in segs:
                cv.over('#8ae85a', ell(b[0], b[1], mw(0.009, 0.004), mw(0.006, 0.003)))
    S(cv, union(poly([(0.70, 0.96), (0.68, 0.70), (0.74, 0.62), (0.90, 0.62), (0.96, 0.70), (0.96, 0.96)])), '#a88a5a', bv=0.02, gl=0.15, sh=0.45)   # burlap sack
    cv.img = np.clip(cv.img * (1 - 0.08 * noise(rng, 60, 1)[..., None] * poly([(0.68, 0.96), (0.68, 0.62), (0.96, 0.62), (0.96, 0.96)])[..., None]), 0, 1)
    S(cv, ell(0.82, 0.63, 0.08, 0.025), '#e8c870', bv=0.006, gl=0.3, sh=0.1)
    cv.over('#c8a040', union(*[ell(0.76 + 0.025 * k, 0.625 + 0.004 * (k % 2), 0.008, 0.005) for k in range(6)]))


@building(ERA, 'lab')
def hz_cryogenic_laboratory(cv):
    room(cv, '#c8d8e8', '#7a8a9c', fy=0.80, light=0.2)
    cv.add('#7ab0ff', band(-1, 2) * 0.10)
    cx, base, w = 0.42, 0.90, 0.36                                                         # tall silver dewar flask
    S(cv, union(rrect(cx - w / 2, 0.36, cx + w / 2, base, 0.05), ell(cx, base, w / 2, 0.03)), hgrad('#f4f8fc', '#5a6676', cx - w / 2, cx + w / 2), bv=0.03, gl=0.9, sh=0.45)
    S(cv, union(rect(cx - 0.07, 0.20, cx + 0.07, 0.38), ell(cx, 0.36, w / 2, 0.04)), hgrad('#f4f8fc', '#7a8696', cx - 0.07, cx + 0.07), bv=0.012, gl=0.9, sh=0.3)
    S(cv, ell(cx, 0.20, 0.08, 0.02), '#2a3a4a', bv=0.004, sh=0)
    cv.over('#ffffff', (rect(cx - 0.075, 0.20, cx + 0.075, 0.36) + ell(cx, 0.36, w / 2 * 0.9, 0.035)) * 0.55)   # frost on the neck
    cv.over('#ffffff', union(*[ell(cx - 0.06 + 0.03 * k, 0.37 + 0.02 * (k % 2), 0.02, 0.012) for k in range(5)]) * 0.8)
    vapour(cv, cx + 0.02, 0.14, 0.07, n=4, drift=(0.04, 0.035), a=0.7)                   # vapour spilling over
    cv.over('#f4faff', blur(poly([(cx + 0.06, 0.20), (cx + 0.14, 0.24), (cx + w / 2 + 0.04, 0.60), (cx + w / 2 - 0.02, 0.60)]), 0.02) * 0.6)
    S(cv, rrect(0.76, 0.18, 0.82, 0.86, 0.03), '#f4f6f8', bv=0.008, gl=0.8, sh=0.4)          # thermometer
    S(cv, rect(0.785, 0.60, 0.795, 0.80), '#2a6ae8', bv=0.002, gl=0.6, sh=0, ol=0.2)
    S(cv, ell(0.79, 0.82, 0.03), '#2a6ae8', bv=0.006, gl=0.8, sh=0.1)
    cv.over('#5a6676', lines([((0.765, y), (0.78, y)) for y in np.arange(0.24, 0.78, 0.06)], mw(0.005, 0.002)) * 0.8)


@building(ERA, 'town', tod='day', ground='#a89a80')
def hz_childrens_aid_society(cv):
    S(cv, rect(-0.1, 0.30, 1.1, 0.66), '#5a3a28', bv=0.01, gl=0.3, sh=0.4)                # railway carriage behind
    for x in np.arange(0.04, 1.0, 0.18):
        D(cv, rrect(x, 0.36, x + 0.12, 0.48, 0.015), '#c8dcec', gl=0.5, depth=-1)
    S(cv, rect(-0.1, 0.27, 1.1, 0.31), '#3a2a20', bv=0.006, sh=0.3)
    D(cv, rect(-0.1, 0.52, 1.1, 0.54), '#e8d8b0')
    S(cv, rect(-0.1, 0.66, 1.1, 0.72), '#9a8a6a', bv=0.006, gl=0.2, sh=0.4)               # platform edge
    cv.over('#e8dcc0', band(0.72, 1.02) * 0.4)
    P = figure(cv, 0.40, 0.94, 0.62, d=1, pose='hold', coat='#6a8ab0', robe='#4a6a90', hat='bonnet', hatc='#e8dcc0')   # the woman, soft blue
    Q = figure(cv, 0.62, 0.94, 0.36, d=-1, pose='hold', coat='#7a5a3a', legs='#4a3a2a', hat='cap', hatc='#5a4a3a')     # the boy, cap
    thin(cv, line([P['a1'][1], Q['a1'][1]], mw(0.012, 0.005)), SKINS[1], sh=0)
    S(cv, union(ell(0.72, 0.80, 0.06, 0.05), rect(0.70, 0.74, 0.74, 0.76)), '#e8dcc0', bv=0.012, gl=0.3, sh=0.4)   # the cream bundle
    D(cv, line([(0.67, 0.78), (0.77, 0.82)], mw(0.006, 0.002)), '#a88a5a', ol=0)


def flat_house(cv, x, base, w, h, ds=0.03, col='#d8c098'):
    """A flat-roofed mud-brick house in three-quarter view: front, side and the flat top."""
    S(cv, poly([(x + w, base - h), (x + w + ds, base - h - ds * 0.5), (x + w + ds, base - ds * 0.5), (x + w, base)]), darken(col, 0.25), bv=0.004, gl=0.1, sh=0.3)
    S(cv, rect(x, base - h, x + w, base), col, bv=0.004, gl=0.2, sh=0.35)
    S(cv, poly([(x, base - h), (x + ds, base - h - ds * 0.5), (x + w + ds, base - h - ds * 0.5), (x + w, base - h)]), lighten(col, 0.15), bv=0.003, gl=0.2, sh=0.1)
    D(cv, rect(x + w * 0.38, base - h * 0.55, x + w * 0.62, base), '#5a4430', depth=-1)


@building(ERA, 'country', tod='day', ground='#7aa848', horizon=0.34)
def hz_canal_colony(cv):
    """A neat grid of irrigated fields running to the horizon, cut by one straight canal; a small village of
    flat-roofed houses at the near corner."""
    vx, vy = 0.40, 0.26
    greens = ('#6aa83a', '#8ab84a', '#5a9030', '#a8c060', '#c8b870', '#7aa040')
    rows = [0.34 + 0.68 * t ** 1.7 for t in np.linspace(0, 1, 9)]
    xb = np.linspace(-1.4, 2.2, 15)
    def X(b, y):
        return vx + (b - vx) * (y - vy) / (1.0 - vy)
    rng = cv.rng
    for j in range(len(rows) - 1):
        ya, yb = rows[j], rows[j + 1]
        for i in range(len(xb) - 1):
            q = [(X(xb[i], ya), ya), (X(xb[i + 1], ya), ya), (X(xb[i + 1], yb), yb), (X(xb[i], yb), yb)]
            S(cv, poly(q), greens[int(rng.integers(6))], bv=0.003, gl=0.12, sh=0.12)
            if (i + j) % 3 == 0 and j > 2:
                cv.over('#4a7a28', lines([((X(xb[i] + (xb[i + 1] - xb[i]) * f, ya), ya), (X(xb[i] + (xb[i + 1] - xb[i]) * f, yb), yb)) for f in (0.25, 0.5, 0.75)], mw(0.004, 0.0015)) * 0.5)
    cv.over('#8a6a40', lines([((0, y), (1, y)) for y in rows[1:]], mw(0.008, 0.003)) * 0.85)   # mud tracks between the fields
    cv.over('#8a6a40', lines([((X(b, 0.34), 0.34), (X(b, 1.02), 1.02)) for b in xb], mw(0.008, 0.003)) * 0.85)
    cb = 0.30                                                                              # the straight canal to the horizon
    S(cv, poly([(X(cb, 0.34) - 0.004, 0.34), (X(cb, 0.34) + 0.004, 0.34), (X(cb, 1.02) + 0.07, 1.02), (X(cb, 1.02) - 0.07, 1.02)]), vgrad('#7ac0e8', '#2a6aa8', 0.34, 1.0), bv=0.006, gl=0.8, sh=0.3)
    yd = rows[5]                                                                           # a distributary along one row
    S(cv, rect(X(cb, yd), yd - 0.008, 1.05, yd + 0.008), '#3a8ac8', bv=0.004, gl=0.6, sh=0.2)
    for k, (x, base, w, h) in enumerate(((0.66, 0.86, 0.09, 0.07), (0.77, 0.87, 0.10, 0.08), (0.89, 0.85, 0.09, 0.07),
                                         (0.70, 0.97, 0.11, 0.08), (0.84, 0.98, 0.12, 0.09))):   # the village at the near corner
        flat_house(cv, x, base, w, h, col=('#d8c098', '#e0c8a0', '#c8ac80')[k % 3])


@building(ERA, 'river', tod='day', ground='#7a9a58')
def hz_headworks(cv):
    cv.over(vgrad('#7ab8e0', '#2a6aa0', 0.60, 0.74), band(0.60, 0.74))                    # the broad river above the weir
    cv.over(vgrad('#5aa0d0', '#1e5a90', 0.80, 1.0), band(0.80, 1.02))
    S(cv, rect(-0.1, 0.56, 1.1, 0.66), vgrad('#e0c890', '#a88a58', 0.56, 0.66), bv=0.008, gl=0.3, sh=0.4)   # deck of the barrage
    S(cv, rect(-0.1, 0.66, 1.1, 0.82), vgrad('#d0b47a', '#8a6e44', 0.66, 0.82), bv=0.008, gl=0.2, sh=0.4)
    for k in range(9):                                                                     # stone arches with steel gates
        x = 0.04 + k * 0.12
        D(cv, union(rect(x, 0.72, x + 0.08, 0.82), ell(x + 0.04, 0.72, 0.04, 0.03)), '#1e3a5a', depth=-1)
        if k % 2 == 0:
            S(cv, rect(x + 0.005, 0.64, x + 0.075, 0.74), '#6a7480', bv=0.004, gl=0.6, sh=0.2, ol=0.4)
        cv.add('#ffffff', blur(rect(x + 0.01, 0.80, x + 0.07, 0.86), 0.01) * 0.7)
    cv.over('#e8f4ff', lines([((x, 0.84 + 0.04 * ((x * 7) % 1)), (x + 0.05, 0.84 + 0.04 * ((x * 7) % 1))) for x in np.arange(0.0, 1.0, 0.07)], mw(0.006, 0.002)) * 0.5)
    S(cv, poly([(0.78, 0.56), (0.92, 0.56), (1.10, 0.40), (1.00, 0.40)]), '#c8b080', bv=0.006, sh=0.3)    # the canal leading off
    cv.over(vgrad('#7ab8e0', '#3a7ab0', 0.40, 0.56), poly([(0.81, 0.555), (0.89, 0.555), (1.06, 0.40), (1.01, 0.40)]))
    for x in (0.10, 0.30):
        S(cv, rect(x, 0.50, x + 0.04, 0.56), '#c8b080', bv=0.004, sh=0.3)


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_zk', procs=4)
