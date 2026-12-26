"""Round 13 "Deep Time" - batch DT (the climate engine): three pictures. Painter r13-art, 2026-12-05.

    hz_terrain_shelf   button of TERRAIN_HZ_SHELF "Shelf Plain" (64 px): a low sandy plain, the sea on the horizon
    hz_mark_ice_age    button for the hidden climate marker buildings (64 px; one picture for all markers): an ice crystal
    hz_dt_question     story picture of EVENTTRIGGER_HZ_DT_QUESTION "The world's climate" (256 px): an ice margin above green land

    python icons_r13_dt.py --procs 3                                                        -> out/r13_dt/icon
    $env:PAINT_MODE='event'; python icons_r13_dt.py; Remove-Item Env:PAINT_MODE             -> out/r13_dt/event
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_world_b import tufts, blob, curve                                 # noqa: F401
from icons_r11_wm import blobm, tex, specks                                     # noqa: F401
from icons_r12_ke import water, rocks                                           # noqa: F401
from icons_r13_fd import ice_wall, birds                                        # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05


def button(frame):
    """A plain button (terrain or hidden marker): the body paints the whole picture; metal frame, no badge."""
    def deco(body):
        name = body.__name__

        def scene():
            cv = Canvas(seed_of(name))
            body(cv)
            return fin(cv, frame)
        scene.__name__ = name
        ICONS[name] = scene
        return scene
    return deco


@button('bronze')
def hz_terrain_shelf(cv):
    """Shelf Plain: the sea floor of the Ice Age, now dry - wet sand flats with tidal pools, a low sea on the horizon."""
    K.sky(cv, 'day', horizon=0.34, clouds=0.3)
    water(cv, band(0.31, 0.36), '#3a7ab8', '#2a6aa0', 0.31, 0.36, n=4, a=0.5)
    cv.over('#ffffff', curve([(XL, 0.36), (0.40, 0.357), (XR, 0.362)], 0.006) * 0.7)
    flat = band(0.36, 1.02)
    cv.over(vgrad('#c8b48a', '#8a7a5a', 0.36, 1.0), flat)                          # wet, dark sand
    rng = cv.rng
    for (x, y, rx) in ((0.24, 0.46, 0.20), (0.74, 0.50, 0.16), (0.40, 0.62, 0.24), (0.86, 0.70, 0.14), (0.20, 0.82, 0.22), (0.66, 0.88, 0.26)):   # tidal pools mirroring the sky
        m = blobm(x, y, rx, rx * 0.28, rng, 0.25, 9)
        S(cv, m, vgrad('#bcd8ec', '#6a9ac4', y - rx * 0.28, y + rx * 0.28), bv=0.004, gl=0.6, sh=0.15, ol=0.35)
        cv.add('#ffffff', line([(x - rx * 0.6, y - rx * 0.08), (x + rx * 0.3, y - rx * 0.1)], 0.006) * m * 0.6)
    cv.over('#e8d8b0', lines([((XL + 1.5 * rng.random(), y), (XL + 1.5 * rng.random() + 0.08, y + 0.005)) for y in np.linspace(0.40, 0.98, 18)], 0.004) * 0.35)   # ripple marks


@button('steel')
def hz_mark_ice_age(cv):
    """The climate markers: a six-armed ice crystal on a cold blue disc."""
    cv.fill(rgrad(0.5, 0.48, 0.75, '#2a5a8a', '#0a1a34', 1.0))
    cx, cy, R = 0.5, 0.5, 0.36
    arms = []
    for k in range(6):
        a = math.radians(90 + 60 * k)
        ca, sa = math.cos(a), -math.sin(a)
        tip = (cx + ca * R, cy + sa * R)
        arms.append(line([(cx, cy), tip], 0.055))
        for t, L in ((0.45, 0.13), (0.72, 0.09)):                             # side branches
            bx, by = cx + ca * R * t, cy + sa * R * t
            for s_ in (-1, 1):
                b = math.radians(90 + 60 * k + s_ * 50)
                arms.append(line([(bx, by), (bx + math.cos(b) * L, by - math.sin(b) * L)], 0.035))
    m = union(*arms, regpoly(cx, cy, 0.09, 6, rot=math.radians(30)))
    cv.glow(m, '#9ad8ff', 0.04, 0.5)
    S(cv, m, vgrad('#ffffff', '#a8d4f0', cy - R, cy + R), bv=0.018, gl=0.7, sh=0.4, ol=0.6)
    D(cv, regpoly(cx, cy, 0.05, 6, rot=math.radians(30)), '#cfeaff', gl=0.8)


@event('country', 'prehistoric', tod='day', horizon=0.30, ground='#6a9a48', clouds=0.3)
def hz_dt_question(cv):
    """The world's climate: a sheer ice cliff with crevasses above a green plain, the sky behind it."""
    cv.over(vgrad('#3a7ac8', '#b8dcf4', 0.0, 0.30), band(-1, 0.30))
    top_ = [(XL, 0.28), (0.06, 0.27), (0.14, 0.29), (0.26, 0.25), (0.40, 0.28), (0.52, 0.26), (0.64, 0.29), (0.78, 0.25), (0.90, 0.28), (XR, 0.27)]
    cliff = poly(top_ + [(XR, 0.58), (0.80, 0.60), (0.50, 0.575), (0.20, 0.605), (XL, 0.58)])
    S(cv, cliff, vgrad('#f4f9fc', '#6a9ccc', 0.25, 0.60), bv=0.014, gl=0.5, sh=0.4, ol=0.55)   # a sheer wall of ice
    rng = cv.rng
    for k, x in enumerate((-0.06, 0.10, 0.20, 0.33, 0.46, 0.58, 0.71, 0.84, 0.97)):           # V-shaped crevasses cut into the face
        w = 0.012 + 0.010 * (k % 3)
        L = 0.12 + 0.10 * rng.random()
        v = poly([(x - w, 0.26), (x + w, 0.26), (x + 0.003, 0.26 + L)])
        cv.over(vgrad('#1e4a7a', '#4a7aaa', 0.26, 0.26 + L), v * cliff * 0.9)
        cv.add('#ffffff', line([(x + w, 0.27), (x + 0.004, 0.26 + L)], 0.003) * cliff * 0.6)
    cv.over('#c8dcec', lines([((XL, y), (XR, y + 0.006)) for y in (0.36, 0.46)], 0.002) * cliff * 0.35)   # year layers
    cv.add('#ffffff', curve(top_, 0.008) * 0.85)
    green = poly([(XL, 0.56), (0.20, 0.585), (0.50, 0.555), (0.80, 0.58), (XR, 0.56), (XR, 1.02), (XL, 1.02)])
    cv.over(vgrad('#7aaa4a', '#3a7a2a', 0.55, 1.0), green)
    tex(cv, green, 0.25, 40)
    cv.over('#a89a7a', blur(curve([(XL, 0.575), (0.20, 0.60), (0.50, 0.57), (0.80, 0.595), (XR, 0.575)], 0.02), 0.008) * 0.8)   # raw moraine at the foot
    for (pts, w) in (([(0.24, 0.59), (0.20, 0.70), (0.30, 0.82), (0.26, 1.02)], 0.020), ([(0.70, 0.59), (0.74, 0.70), (0.66, 0.84), (0.76, 1.02)], 0.024)):
        cv.over(vgrad('#cfe6f4', '#4a8ac0', 0.58, 1.0), curve(pts, w))
    for (x, y, rx) in ((0.48, 0.76, 0.08), (0.10, 0.86, 0.06), (0.90, 0.80, 0.06)):
        water(cv, blobm(x, y, rx, rx * 0.35, rng, 0.2, 8), '#6aa8d8', '#3a78b0', y - 0.03, y + 0.03, n=2, a=0.4)
    for (x, b, h) in ((0.04, 0.74, 0.10), (0.56, 0.92, 0.12), (0.94, 0.96, 0.14), (0.40, 0.98, 0.10)):
        K.tree(cv, x, b, h, kind='pine', leaf='#2f5a2c')
    birds(cv, [(0.40, 0.66), (0.45, 0.64), (0.50, 0.67)], 0.012, col='#3a3a30')


if __name__ == '__main__':
    run(__name__, ICONS, 'r13_dt', procs=3)
