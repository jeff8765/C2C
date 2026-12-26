"""Round 15 "The Long Voyages" - batch LW: 5 World Wonders (icon + splash from ONE scene each) and the team project
button, of content/r15/staging/LW/_work/art_LW.tsv. Painter r14-art-t5, 2026-12-06.

Each proposal is drawn as its published design shows it, from the author's fetched sources (LW notes): Project Lyra
(i4is 2017-: a probe with a heat shield, Jupiter flyby, after 1I/'Oumuamua - an elongated reddish body);
Project Hyperion (competition 2024-25, Chrysalis: modular shells and a large dome); IMAP (spin-stabilised flat
spacecraft, ten instruments, the IBEX ribbon); LIFE (five spacecraft: four collectors and a combiner, the X-array is a
rectangle); the Exo-Earth Imager (1999: 150 mirrors of 3 m spread over up to 150 km). One scene per wonder: the
splash is the icon's scene widened, with splash-only parts behind or beside it.

    python icons_r15_lw.py [ids] --procs 4                                                        -> out/r15_lw/icon
    $env:PAINT_MODE='splash'; python icons_r15_lw.py [wonder ids] --procs 3; Remove-Item Env:PAINT_MODE -> splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import bez3                                                # noqa: F401
from icons_r11_wm import figure                                                  # noqa: F401
from icons_r15_lk import R, star_disc, star_point, body_disc, WARM              # noqa: F401
from icons_r15_lt import probe_body                                              # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
GOLDFOIL = '#e8b840'
SP = dict(stars=70)


# ===================================================================================== Project Lyra
@wonder('transhuman', 'space', people='none', **SP)
def hz_lv_project_lyra(cv):
    # the probe behind its white heat shield, engine firing, racing after a dark elongated tumbling rock;
    # in the splash it swings past the banded giant (Jupiter flyby of the study)
    if not ICON:
        K.planet(cv, -0.05, 0.92, 0.62, 'jupiter', light=(0.7, -0.6))
    sc, ox, oy = (1.0, 0.0, 0.0) if ICON else (1.0, 0.16, 0.02)      # fix pass: probe and body larger in the splash

    def P(x, y):
        return (ox + x * sc, oy + y * sc)
    # the rock far ahead: elongated, reddish, with tumble arcs
    rx, ry = P(0.80, 0.22)
    rock = rot(ell(rx, ry, 0.09 * sc, 0.025 * sc), 28, rx, ry)
    S(cv, rock, rgrad(rx - 0.02 * sc, ry - 0.01 * sc, 0.10 * sc, '#b8704a', '#4a2418'), bv=0.012 * sc, gl=0.3, sh=0.2, ol=0.45)
    cv.over('#d8a080', union(arc(rx, ry, 0.13 * sc, 0.06 * sc, 200, 250, 0.006 * sc), arc(rx, ry, 0.13 * sc, 0.06 * sc, 20, 70, 0.006 * sc)) * 0.6)
    # the probe, aimed up-right, flame behind
    cx, cy = P(0.36, 0.62)
    ang = 32
    a = math.radians(ang)
    fx, fy = cx - 0.20 * sc * math.cos(a), cy + 0.20 * sc * math.sin(a)
    flame = rot(union(ell(fx, fy, 0.12 * sc, 0.035 * sc), ell(fx - 0.06 * sc, fy, 0.10 * sc, 0.02 * sc)), ang, fx, fy)
    cv.glow(flame, '#8ac8ff', 0.04 * sc, 0.9)
    cv.over('#e8f6ff', rot(ell(fx + 0.04 * sc, fy, 0.06 * sc, 0.018 * sc), ang, fx, fy))
    body = rot(rrect(cx - 0.12 * sc, cy - 0.07 * sc, cx + 0.10 * sc, cy + 0.07 * sc, 0.02 * sc), ang, cx, cy)
    S(cv, body, rgrad(cx - 0.03 * sc, cy - 0.03 * sc, 0.16 * sc, '#ffe48a', '#9a6a14'), bv=0.03 * sc, gl=0.8, sh=0.35, ol=0.5)
    sx, sy = cx + 0.14 * sc * math.cos(a), cy - 0.14 * sc * math.sin(a)
    shield = rot(sub(ell(sx, sy, 0.05 * sc, 0.17 * sc), ell(sx - 0.03 * sc, sy, 0.05 * sc, 0.16 * sc)), ang, sx, sy)
    S(cv, rot(ell(sx, sy, 0.035 * sc, 0.17 * sc), ang, sx, sy), rgrad(sx + 0.01, sy - 0.03, 0.2 * sc, '#ffffff', '#a8b0bc'), bv=0.03 * sc, gl=0.7, sh=0.3, ol=0.5)
    cv.add('#ffffff', shield * 0.2)


# ===================================================================================== Project Hyperion
@wonder('transhuman', 'space', people='none', **SP)
def hz_lv_project_hyperion(cv):
    # Chrysalis-like: a long ship of stacked ring modules with a large glass dome at its bow, gardens inside; the
    # splash comes close to the dome: terraced gardens, small houses and a school, people walking
    sc, ox, oy = (1.0, 0.0, 0.0) if ICON else (2.1, -0.28, -0.55)

    def P(x, y):
        return (ox + x * sc, oy + y * sc)
    ang = 0 if not ICON else 22
    cx, cy = P(0.50, 0.52)
    # fix pass, after the published winner (Chrysalis, fetched descriptions: a long rotating ship built like a nesting
    # doll - concentric layers round a core: food, communal spaces, housing, work, storage - and a large dome): a long
    # cylinder, stern to the right, its skin cut away over one section to show the nested layers
    _, ay = P(0, 0.52)
    x0, x1 = P(0.40, 0)[0], P(0.98 if ICON else 1.40, 0)[0]
    hh = 0.13 * sc
    body = rot(rrect(x0, ay - hh, x1, ay + hh, 0.03 * sc), ang, cx, cy)
    S(cv, body, vgrad('#eef2f6', '#5a626e', ay - hh, ay + hh) if not ICON else rgrad(cx, cy - 0.12, 0.40, '#eef2f6', '#6a727e'),
      bv=0.02 * sc, gl=0.6, sh=0.35, ol=0.5)
    seams = lines([((x, ay - hh), (x, ay + hh)) for x in np.arange(x0 + 0.06 * sc, x1, 0.06 * sc)], 0.004 * sc)
    cv.over('#7a828e', rot(seams, ang, cx, cy) * body * 0.7)
    c0, c1 = P(0.52, 0)[0], P(0.80, 0)[0]
    layers = ((0.130, '#8a929e', None), (0.112, '#4a525e', '#ffd890'), (0.092, '#d8c8a8', '#ffe0a0'), (0.070, '#e8e4d8', None),
              (0.048, '#4a9a3a', None), (0.022, '#2a2e38', None))
    for k, (r_, col, win) in enumerate(layers):
        m = rot(R(c0, ay - r_ * sc, c1, ay + r_ * sc), ang, cx, cy)
        S(cv, m, col, bv=0.003 * sc, gl=0.3, sh=0.25, ol=0.35)
        if win:
            r2 = layers[k + 1][0]
            for sgn in (-1, 1):
                yw = ay + sgn * (r_ + r2) / 2 * sc
                cv.over(win, rot(lines([((x, yw), (x + 0.008 * sc, yw)) for x in np.arange(c0 + 0.01 * sc, c1 - 0.01 * sc, 0.022 * sc)], 0.005 * sc), ang, cx, cy))
    S(cv, rot(ell((c0 + c1) / 2, ay, 0.04 * sc, 0.012 * sc), ang, cx, cy), '#d8dce4', bv=0.004 * sc, gl=0.6, sh=0.2)   # the shuttle in the core
    # the dome at the bow
    dx, dy = P(0.30, 0.52)
    dome = rot(ell(dx, dy, 0.16 * sc, 0.17 * sc), ang, cx, cy)
    cv.over('#0a1a14', dome)
    if ICON:
        cv.over(vgrad('#4a9a3a', '#1e4a1a', dy - 0.1, dy + 0.17), dome * rot(R(-1, dy - 0.02, 2, 2), ang, cx, cy))
        cv.glow(dome, '#9aff8a', 0.03, 0.3)
    else:
        # the cutaway: a curved ground, terraces, houses, a school with its yard, people
        ground_ = dome * band(dy + 0.02, 2)
        cv.over(vgrad('#6ab848', '#2a5a2a', dy, dy + 0.17 * sc), ground_)
        for k, (ry_, tc) in enumerate(((0.05, '#5aa040'), (0.09, '#78b850'))):     # terraces curving up the far side of the dome
            terr = sub(ell(dx, dy + 0.03 * sc, 0.15 * sc, (ry_ + 0.025) * sc), ell(dx, dy + 0.03 * sc, 0.15 * sc, ry_ * sc)) * band(-1, dy + 0.03 * sc)
            cv.over(tc, terr * dome)
            cv.over(darken(tc, 0.3), sub(terr, shift(terr, 0, -0.006)) * dome * 0.6)
        for (hx, hw, hh, roof) in ((0.10, 0.05, 0.05, '#c86a4a'), (0.18, 0.06, 0.05, '#b85a3a'), (0.30, 0.12, 0.08, '#4a6a9a'), (0.48, 0.05, 0.05, '#c86a4a'),
                                   (0.56, 0.05, 0.04, '#b85a3a')):
            base = dy + 0.03 * sc
            S(cv, R(hx, base - hh, hx + hw, base), '#f2ecdc', bv=0.006, gl=0.3, sh=0.3, ol=0.45)
            S(cv, poly([(hx - 0.008, base - hh), (hx + hw / 2, base - hh - 0.03), (hx + hw + 0.008, base - hh)]), roof, bv=0.005, sh=0.2)
            cv.over(WARM, R(hx + hw * 0.3, base - hh * 0.6, hx + hw * 0.5, base - hh * 0.3))
        for (px, s, coat, robe, hat) in ((0.12, 0.12, '#6a8ad8', None, 'hair'), (0.17, 0.16, '#8a6a4a', '#8a6a4a', 'bun'), (0.27, 0.10, '#d86a4a', None, 'hair'),
                                         (0.46, 0.15, '#5a6a5a', None, 'hair'), (0.53, 0.11, '#e8c040', None, 'hair')):
            figure(cv, px, dy + 0.10 * sc, s, d=1 if px < 0.3 else -1, pose='walk', coat=coat, robe=robe, legs='#3a3a44', skin=SKINS[int(px * 20) % 4], hat=hat,
                   hatc='#d8d8d0' if robe else None)
        for (tx, ts) in ((0.08, 0.10), (0.42, 0.12), (0.62, 0.09)):
            K.tree(cv, tx, dy + 0.04 * sc, ts, kind='round', leaf='#3a8a34')
        cv.add('#fff4d8', blur(dome * band(-1, dy - 0.05), 0.04) * 0.25)
    S(cv, sub(dome, rot(ell(dx, dy, 0.15 * sc, 0.16 * sc), ang, cx, cy)), '#c8d4e0', bv=0.01 * sc, gl=0.6, sh=0.3, ol=0.5)
    ribs = Z()
    for k in (-0.5, 0.0, 0.5):
        ribs = union(ribs, arc(dx, dy, abs(k) * 0.16 * sc + 0.002, 0.17 * sc, 180, 360, 0.004 * sc))
    cv.over('#c8d4e0', rot(ribs, ang, cx, cy) * dome * 0.5)
    cv.add('#ffffff', rot(ell(dx - 0.06 * sc, dy - 0.09 * sc, 0.05 * sc, 0.03 * sc), ang, cx, cy) * 0.25)


# ===================================================================================== IMAP
@wonder('transhuman', 'space', people='none', **SP)
def hz_lv_imap(cv):
    # a flat spinning drum bristling with sensor heads against the glowing violet ribbon; in the splash the bright
    # Sun on one side and the small blue Earth on the other (it works at L1, between them)
    if not ICON:
        star_disc(cv, -0.12, 0.40, 0.10, '#fff0b0', glow=3.5, core='#ffffff')
        K.planet(cv, 1.14, 0.62, 0.05, 'earth', light=(-0.8, -0.3))
    rib = sub(ell(0.52, 0.56, 0.62, 0.40), ell(0.52, 0.60, 0.60, 0.38))
    cv.add('#b07ae8', blur(rot(rib, -14, 0.52, 0.56), 0.025) * 0.8)
    cx, cy = 0.48, 0.52
    S(cv, R(cx - 0.26, cy - 0.04, cx + 0.26, cy + 0.08), hgrad('#eef2f6', '#6a727e', cx - 0.26, cx + 0.26), bv=0.02, gl=0.6, sh=0.4)
    S(cv, ell(cx, cy + 0.08, 0.26, 0.06) * band(cy + 0.08, 2), '#5a626e', bv=0.01, sh=0.2)
    S(cv, ell(cx, cy - 0.04, 0.26, 0.07), rgrad(cx - 0.06, cy - 0.06, 0.3, '#ffffff', '#a8b0bc'), bv=0.02, gl=0.7, sh=0.2)
    S(cv, ell(cx, cy - 0.04, 0.17, 0.045), '#2a4fb3', bv=0.01, gl=0.6, sh=0.1)          # the sun-facing solar deck
    for t in np.linspace(0, 360, 10, endpoint=False):
        a = math.radians(t)
        x, y = cx + 0.27 * math.cos(a), cy + 0.03 + 0.08 * math.sin(a)
        if math.sin(a) < -0.2:
            continue
        S(cv, R(x - 0.025, y - 0.03, x + 0.025, y + 0.03), GOLDFOIL if int(t) % 72 == 0 else '#d8dce4', bv=0.008, gl=0.6, sh=0.3)
        D(cv, ell(x + 0.025 * math.cos(a), y, 0.012), '#2a2e38', bv=0.003)
    cv.over('#ffffff', union(arc(cx, cy + 0.02, 0.34, 0.12, 20, 60, 0.005), arc(cx, cy + 0.02, 0.34, 0.12, 200, 240, 0.005)) * 0.5)


# ===================================================================================== LIFE
@wonder('transhuman', 'space', people='none', **SP)
def hz_lv_life_interferometer(cv):
    # five spacecraft in formation: four gold-foiled collectors at the corners of a wide rectangle (the X-array)
    # sending thin beams to the combiner at the centre; in the splash a bright star and a small pale point beside it
    if not ICON:
        star_point(cv, 1.08, 0.14, 0.012, '#fff4d8', 1.0)
        cv.over('#d8dce4', ell(1.12, 0.12, 0.004, soft=1.0))
    w, h = (0.30, 0.17) if ICON else (0.62, 0.26)
    cx, cy = (0.54, 0.58) if ICON else (0.50, 0.54)
    corners = [(cx - w, cy - h), (cx + w, cy - h), (cx + w, cy + h), (cx - w, cy + h)]
    for (x, y) in corners:
        cv.glow(line([(x, y), (cx, cy)], 0.006), '#ff6a4a', 0.02, 0.6)
        cv.over('#ffb0a0', line([(x, y), (cx, cy)], mw(0.006, 0.0025)))
    for (x, y) in corners:
        S(cv, ell(x, y, 0.07, 0.07), rgrad(x - 0.02, y - 0.02, 0.09, '#ffe48a', '#8a5a10'), bv=0.02, gl=0.8, sh=0.35, ol=0.5)
        S(cv, ell(x, y, 0.04), '#e8ecf0', bv=0.01, gl=0.8, sh=0.1)
    S(cv, R(cx - 0.06, cy - 0.05, cx + 0.06, cy + 0.05), '#d8dce4', bv=0.015, gl=0.6, sh=0.35)
    S(cv, R(cx - 0.035, cy - 0.03, cx + 0.035, cy + 0.03), GOLDFOIL, bv=0.008, gl=0.8, sh=0.1)
    glowdot(cv, cx, cy, mw(0.014, 0.006), '#ff8a6a', 0.9)


# ===================================================================================== Exo-Earth Imager
@wonder('transhuman', 'space', people='none', **SP)
def hz_lv_exo_earth_imager(cv):
    # a wide loose ring of small round mirrors around one bright point, a tiny planet image at the focus; the splash is
    # the same ring seen from a control habitat's window, the screen with the first blurred image in front
    cx, cy, rx, ry = (0.50, 0.46, 0.38, 0.24) if ICON else (0.50, 0.38, 0.62, 0.22)
    rng = cv.rng
    for t in np.linspace(0, 6.283, 28 if ICON else 46, endpoint=False):
        x = cx + rx * math.cos(t) * (0.95 + 0.1 * rng.random())
        y = cy + ry * math.sin(t) * (0.95 + 0.1 * rng.random())
        r_ = (0.028 if ICON else 0.014) * (0.8 + 0.4 * (math.sin(t) + 1) / 2)
        S(cv, ell(x, y, r_), rgrad(x - r_ * 0.3, y - r_ * 0.3, r_ * 1.4, '#ffffff', '#7a828e'), bv=r_ * 0.4, gl=0.9, sh=0.2, ol=0.4)
        if rng.random() < 0.3:
            glowdot(cv, x - r_ * 0.3, y - r_ * 0.3, r_ * 0.3, '#ffffff', 0.8)
    star_point(cv, cx, cy, 0.010, '#fff4d8', 0.9)
    if ICON:
        body_disc(cv, cx + 0.05, cy + 0.03, 0.024, -1, -0.5, col='#b8bcc0', lightc='#f4f4f4', night='#2a2c30', rim=False)   # brief of 10:02: pale grey
        return
    # window frame of the habitat and the screen
    cv.over('#1a1c22', union(band(-1, 0.04), band(0.70, 2), R(XL, -1, -0.20, 2), R(1.20, -1, XR, 2)))
    cv.add(WARM, band(0.70, 2) * 0.12)
    S(cv, R(0.60, 0.62, 1.10, 0.96), '#2a2e36', bv=0.012, gl=0.4, sh=0.4)
    # fix pass (brief of 10:02): the first image is an honest coarse disc - pale, a few lighter and darker smudges
    cv.over('#0c0e10', R(0.63, 0.65, 1.07, 0.93))
    sx, sy = 0.85, 0.79
    img = blur(ell(sx, sy, 0.10), 0.010)
    cv.over('#a8acb0', img)
    cv.over('#d8dade', blur(union(ell(sx - 0.03, sy - 0.03, 0.04, 0.03), ell(sx + 0.05, sy + 0.04, 0.03, 0.025)), 0.02) * img * 0.8)
    cv.over('#6a6e74', blur(union(ell(sx + 0.03, sy - 0.03, 0.03, 0.025), ell(sx - 0.04, sy + 0.04, 0.035, 0.02)), 0.02) * img * 0.7)
    cv.glow(R(0.63, 0.65, 1.07, 0.93), '#c8ccd0', 0.04, 0.3)
    S(cv, R(-0.10, 0.80, 0.50, 0.86), '#3a3a42', bv=0.008, gl=0.3, sh=0.3)
    cv.add('#ffcf80', blur(ell(0.2, 0.92, 0.4, 0.1), 0.05) * 0.3)


# ===================================================================================== the project
@building('transhuman', 'parchment', frame='gold')
def hz_proj_lv_atlas(cv):
    # a thick open atlas: on its pages a small red star circled by planet orbits, one orbit dotted (a candidate)
    S(cv, poly([(0.04, 0.86), (0.96, 0.86), (0.94, 0.22), (0.06, 0.22)]), '#1a2a5a', bv=0.02, gl=0.3, sh=0.5)
    for k in (-1, 1):
        for j in range(3):
            off = 0.012 * (3 - j)
            S(cv, poly([(0.5, 0.28 + off), (0.5 + k * 0.42, 0.25 + off), (0.5 + k * 0.42, 0.80 + off), (0.5, 0.83 + off)]),
              '#d8ccac' if j < 2 else '#f4ecd6', bv=0.003, gl=0.1, sh=0.15, ol=0.35)
    cx, cy = 0.71, 0.55
    star_disc(cv, cx, cy, 0.025, '#e04a2a', glow=1.6, a=0.5)
    for k, r_ in enumerate((0.06, 0.10, 0.14)):
        if k == 2:
            cv.over('#1a2a5a', ells([(cx + r_ * math.cos(t), cy + r_ * 0.8 * math.sin(t), 0.005, 0.005) for t in np.linspace(0, 6.283, 22, endpoint=False)]))
        else:
            cv.over('#1a2a5a', ring(cx, cy, r_, r_ * 0.8, mw(0.007, 0.003)))
            t = 0.8 + 2.0 * k
            S(cv, ell(cx + r_ * math.cos(t), cy + r_ * 0.8 * math.sin(t), 0.012), '#2a5ab8', bv=0.004, gl=0.4, sh=0.1)
    # the left page: a star chart of points
    rng = cv.rng
    for _ in range(18):
        x, y = 0.14 + 0.30 * rng.random(), 0.34 + 0.40 * rng.random()
        cv.over('#1a2a5a', ell(x, y, 0.004 + 0.006 * rng.random() ** 2))
    cv.over('#c83a2a', ring(0.30, 0.50, 0.03, 0.03, mw(0.007, 0.003)))
    cv.mul(blur(R(0.47, 0.26, 0.53, 0.86), 0.015), 0.35)


if __name__ == '__main__':
    run(__name__, ICONS, 'r15_lw', procs=4)
