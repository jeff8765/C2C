"""Round 11 "Grandeur" - technology icons of thread LM (the Mirror), painter r11-art-t2.

    python icons_r11_tech_lm.py [ids] [--procs 4]      -> art/out/r11_tech_lm/
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
T = 'LM'


def club(cv, p0, p1, w, col='#e8c890'):
    """an Indian club (a long wooden bottle) from the handle knob p0 to the heavy end p1; w = its greatest half-width"""
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    ang = math.degrees(math.atan2(-(p1[1] - p0[1]), p1[0] - p0[0]))
    prof = [(0.0, 0.30), (0.06, 0.30), (0.08, 0.18), (0.30, 0.20), (0.55, 0.55), (0.78, 0.98), (0.92, 0.85), (1.0, 0.40)]
    pts = [(t * L, w * r) for t, r in prof] + [(t * L, -w * r) for t, r in reversed(prof)]
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    P = [(p0[0] + x * ca + y * sa, p0[1] - x * sa + y * ca) for x, y in pts]
    S(cv, poly(P), vgrad(lighten(col, 0.25), darken(col, 0.3), min(p0[1], p1[1]) - w, max(p0[1], p1[1]) + w), bv=0.02, gl=0.85, sh=0.45)
    for t in (0.40, 0.46):
        x, y = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
        D(cv, rot(rect(x - w * 0.45, y - 0.008, x + w * 0.45, y + 0.008), ang + 90, x, y), '#2a4a8a')


# ------------------------------------------------------------------------------------------------ classical
@tech('classical', thread=T)
def hz_tech_gymnasia(cv):
    # the athlete's kit: a bronze strigil and a round oil flask hung from a leather thong
    S(cv, ring(0.50, 0.14, 0.05, 0.05, mw(0.02, 0.008)), '#c8903a', bv=0.006, gl=0.8, sh=0.3)
    thin(cv, union(line([(0.48, 0.18), (0.34, 0.34)], mw(0.014, 0.006)), line([(0.52, 0.18), (0.64, 0.46)], mw(0.014, 0.006))), '#7a4a24', sh=0.3)
    # the strigil: a straight handle and a long curved scraping blade
    S(cv, rect(0.28, 0.32, 0.36, 0.52), '#a8742a', bv=0.012, gl=0.7, sh=0.4)
    blade = line(bez((0.32, 0.52), (0.30, 0.90), (0.56, 0.84), 20), mw(0.06, 0.024))
    S(cv, blade, vgrad('#f0c870', '#9a6020', 0.52, 0.90), bv=0.02, gl=0.9, sh=0.45)
    D(cv, line(bez((0.33, 0.56), (0.32, 0.84), (0.54, 0.82), 20), mw(0.014, 0.006)), '#7a4a18', depth=-1)
    # the aryballos
    ax, ay = 0.66, 0.62
    S(cv, union(ell(ax, ay, 0.14), rect(ax - 0.035, ay - 0.20, ax + 0.035, ay - 0.10), ell(ax, ay - 0.20, 0.07, 0.025)), rgrad(ax - 0.04, ay - 0.05, 0.2, '#e8945a', '#8a3a14'), bv=0.035, gl=0.6, sh=0.45)
    cv.over('#2a1a10', union(band(ay - 0.02, ay + 0.01), band(ay + 0.06, ay + 0.075)) * ell(ax, ay, 0.14) * 0.85)
    cv.over('#4a6a2a', union(*[ell(ax - 0.10 + 0.05 * i, ay + 0.03, 0.012, 0.02) for i in range(5)]) * ell(ax, ay, 0.14))


# ------------------------------------------------------------------------------------------------ medieval
@tech('medieval', thread=T)
def hz_tech_barbering(cv):
    # the barber-surgeon's trade: an open razor crossed with a lancet before the striped pole
    px = 0.50
    pole = rect(px - 0.07, 0.16, px + 0.07, 0.86)
    S(cv, pole, '#f4f0e8', bv=0.02, gl=0.6, sh=0.45)
    cv.over('#c8282a', lines([((px - 0.2, y), (px + 0.2, y - 0.16)) for y in np.arange(0.10, 1.10, 0.10)], mw(0.035, 0.014)) * pole)
    for y in (0.16, 0.86):
        S(cv, rect(px - 0.09, y - 0.025, px + 0.09, y + 0.025), '#5a3a22', bv=0.008, gl=0.5, sh=0.35)
    S(cv, ell(px, 0.11, 0.05), BRASS, bv=0.015, gl=0.9, sh=0.3)
    # the razor: blade upper left, handle lower right
    S(cv, line([(0.30, 0.66), (0.70, 0.38)], mw(0.05, 0.02)), '#3a2416', bv=0.015, gl=0.6, sh=0.45)
    blade = rot(union(rect(0.12, 0.60, 0.36, 0.68), ell(0.12, 0.64, 0.03, 0.04)), 35, 0.30, 0.66)
    S(cv, blade, vgrad('#ffffff', '#8a929c', 0.5, 0.8), bv=0.01, gl=0.9, sh=0.4)
    # the lancet
    S(cv, line([(0.30, 0.40), (0.62, 0.66)], mw(0.03, 0.012)), '#e8dcc0', bv=0.01, gl=0.6, sh=0.4)
    S(cv, poly([(0.62, 0.66), (0.76, 0.74), (0.68, 0.64)]), '#e0e6ec', bv=0.006, gl=0.9, sh=0.35)


@tech('medieval', thread=T)
def hz_tech_dentistry(cv):
    # the dental pelican - a lever with a claw that rolled a tooth out - beside a drawn molar
    S(cv, rrect(0.10, 0.54, 0.62, 0.90, 0.04), vgrad('#a8202a', '#5a0a12', 0.54, 0.90), bv=0.02, gl=0.2, sh=0.45)
    # the pelican
    S(cv, line([(0.18, 0.40), (0.72, 0.24)], mw(0.05, 0.02)), vgrad('#f4f6f8', '#7a828c', 0.2, 0.44), bv=0.012, gl=0.9, sh=0.45)
    S(cv, rot(rect(0.08, 0.36, 0.30, 0.46), 16, 0.19, 0.41), '#5a3a22', bv=0.012, gl=0.5, sh=0.4)
    claw = line(bez((0.72, 0.24), (0.84, 0.18), (0.84, 0.32), 12) + bez((0.84, 0.32), (0.84, 0.40), (0.76, 0.40), 8), mw(0.035, 0.014))
    S(cv, claw, '#c8ccd4', bv=0.01, gl=0.9, sh=0.4)
    S(cv, ell(0.56, 0.29, 0.03), '#9aa2ac', bv=0.008, gl=0.8, sh=0.2)
    S(cv, line([(0.56, 0.29), (0.70, 0.42)], mw(0.026, 0.01)), '#c8ccd4', bv=0.008, gl=0.9, sh=0.35)
    # the molar
    tx, ty = 0.36, 0.66
    tooth = union(rrect(tx - 0.11, ty - 0.08, tx + 0.11, ty + 0.06, 0.05),
                  taper([(tx - 0.07, ty + 0.04), (tx - 0.09, ty + 0.18)], 0.06, 0.025), taper([(tx + 0.07, ty + 0.04), (tx + 0.09, ty + 0.18)], 0.06, 0.025))
    S(cv, tooth, rgrad(tx - 0.04, ty - 0.05, 0.2, '#ffffff', '#d8ccb0'), bv=0.03, gl=0.7, sh=0.45)
    D(cv, union(arc(tx - 0.04, ty - 0.08, 0.04, 0.025, 0, 180, mw(0.008, 0.003)), arc(tx + 0.04, ty - 0.08, 0.04, 0.025, 0, 180, mw(0.008, 0.003))), '#c8b890')


# ------------------------------------------------------------------------------------------------ industrial
@tech('industrial', thread=T)
def hz_tech_physical_culture(cv):
    # the gymnasium movement: a pair of Indian clubs crossed over the parallel bars
    for y, x0, x1 in ((0.60, 0.06, 0.94), (0.70, 0.12, 0.88)):
        for x in (x0 + 0.08, x1 - 0.08):
            S(cv, rect(x - 0.018, y, x + 0.018, 0.88), '#c8ccd4', bv=0.006, gl=0.7, sh=0.4)
        S(cv, rrect(x0, y - 0.025, x1, y + 0.025, 0.025), vgrad('#f0d8a8', '#a8784a', y - 0.025, y + 0.025), bv=0.01, gl=0.8, sh=0.4)
    club(cv, (0.26, 0.72), (0.64, 0.14), 0.085)
    club(cv, (0.72, 0.72), (0.34, 0.14), 0.085)


# ------------------------------------------------------------------------------------------------ atomic
@tech('atomic', thread=T)
def hz_tech_plastic_surgery(cv):
    # rebuilding a face: a profile marked with the surgeon's dotted guide lines, fine curved forceps above it
    sk = SKINS[1]
    face = poly([(0.20, 0.14), (0.40, 0.12), (0.50, 0.20), (0.52, 0.30), (0.60, 0.42), (0.54, 0.46), (0.55, 0.52), (0.52, 0.56), (0.54, 0.60),
                 (0.50, 0.66), (0.46, 0.72), (0.38, 0.74), (0.34, 0.86), (0.14, 0.86), (0.16, 0.60), (0.12, 0.40)])
    S(cv, face, rgrad(0.36, 0.34, 0.45, lighten(sk, 0.15), darken(sk, 0.2)), bv=0.03, gl=0.3, sh=0.45)
    D(cv, ell(0.40, 0.34, 0.02, 0.01), '#3a2a20')
    cv.over('#2a5a8a', union(*[ell(0.44 + 0.04 * t, 0.26 + 0.17 * t, 0.006) for t in np.linspace(0, 1, 7)] +
                            [ell(0.30 + 0.06 * i, 0.50 + 0.006 * i, 0.006) for i in range(4)]) * 0.9)
    # the forceps
    for k in (-1, 1):
        S(cv, line(bez((0.92, 0.20 + 0.04 * k), (0.74, 0.30 + 0.02 * k), (0.62, 0.40), 14), mw(0.022, 0.009)), '#d8dce2', bv=0.006, gl=0.9, sh=0.4)
    S(cv, ell(0.84, 0.24, 0.016), '#8a929c', bv=0.004, gl=0.8, sh=0.2)
    # the gloved fingertips holding them
    S(cv, union(rrect(0.80, 0.08, 0.96, 0.18, 0.05), rrect(0.84, 0.26, 0.98, 0.34, 0.04)), '#7ac0a0', bv=0.02, gl=0.5, sh=0.4)


# ------------------------------------------------------------------------------------------------ nanotech
@tech('nanotech', thread=T)
def hz_tech_microgravity_fitness(cv):
    # exercise in orbit: an astronaut running on a treadmill, held down by elastic straps
    S(cv, rrect(0.56, 0.10, 0.92, 0.40, 0.08), '#05081a', bv=0.01, gl=0.4, sh=0.3, ol=0.6)
    K.stars(cv, 10, region=lambda x, y: 0.6 < x < 0.9 and 0.12 < y < 0.38)
    cv.over(rgrad(0.80, 0.52, 0.3, '#5aa0e0', '#0a2a5a'), ell(0.80, 0.56, 0.22) * rrect(0.57, 0.11, 0.91, 0.39, 0.07))
    S(cv, poly([(0.08, 0.80), (0.70, 0.80), (0.74, 0.86), (0.04, 0.86)]), '#2a2e36', bv=0.012, gl=0.6, sh=0.45)     # the treadmill
    cv.over('#5a606a', lines([((x, 0.81), (x + 0.02, 0.85)) for x in np.arange(0.10, 0.70, 0.05)], mw(0.006, 0.0025)) * 0.8)
    S(cv, rect(0.62, 0.50, 0.66, 0.80), '#8a929c', bv=0.006, gl=0.6, sh=0.3)
    S(cv, rect(0.56, 0.48, 0.70, 0.52), '#8a929c', bv=0.006, gl=0.6, sh=0.3)
    person(cv, 0.36, 0.80, 0.60, d=1, pose='walk', coat='#eef0f2', legs='#3a4a6a', head='hair', skin=SKINS[2])
    S(cv, rect(0.31, 0.54, 0.43, 0.58), '#3a3a42', bv=0.004, gl=0.5, sh=0.2)              # the harness belt
    for k in (-1, 1):                                                                     # elastic cords, as springs
        x0, y0, x1, y1 = 0.37 + k * 0.05, 0.57, 0.37 + k * 0.22, 0.80
        pts = [(x0 + (x1 - x0) * t + (0.015 if i % 2 else -0.015), y0 + (y1 - y0) * t) for i, t in enumerate(np.linspace(0, 1, 11))]
        cv.over('#e8a030', line(pts, mw(0.01, 0.004)))


if __name__ == '__main__':
    run('icons_r11_tech_lm', ICONS, 'r11_tech_lm', procs=4)
