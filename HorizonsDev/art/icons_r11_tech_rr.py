"""Round 11 "Grandeur" - technology icons of thread RR (the Gear), painter r11-art-t2.

    python icons_r11_tech_rr.py [ids] [--procs 4]      -> art/out/r11_tech_rr/
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
T = 'RR'


def cog(cv, cx, cy, r, col, teeth=12, hole=0.3, gl=0.7):
    S(cv, K.gear(cx, cy, r, teeth, hole), col, bv=min(0.02, r * 0.15), gl=gl, sh=0.4)


def arm_seg(cv, p0, p1, w, col):
    S(cv, line([p0, p1], w), col, bv=w * 0.35, gl=0.6, sh=0.35)
    S(cv, ell(p0[0], p0[1], w * 0.7), darken(col, 0.3), bv=w * 0.25, gl=0.6, sh=0.2)


# ------------------------------------------------------------------------------------------------ classical
@tech('classical', thread=T)
def hz_tech_automata(cv):
    # Philo's singing bird: a bronze bird on a branch over a water vessel, driven by water through a toothed wheel
    bronze = '#c8903a'
    S(cv, rect(0.14, 0.80, 0.86, 0.88), '#5a5248', bv=0.01, gl=0.3, sh=0.45)
    cog(cv, 0.30, 0.72, 0.10, darken(bronze, 0.1), teeth=10)
    vessel = union(ell(0.58, 0.64, 0.22, 0.14) * band(0.60, 9), rect(0.36, 0.56, 0.80, 0.64), rect(0.52, 0.76, 0.64, 0.81))
    S(cv, vessel, hgrad(lighten(bronze, 0.3), darken(bronze, 0.35), 0.36, 0.80), bv=0.03, gl=0.8, sh=0.45)
    S(cv, ell(0.58, 0.56, 0.22, 0.04), '#2a6a9a', bv=0.006, gl=0.6, sh=0, ol=0.5)
    cv.add('#a8e0ff', line(bez((0.24, 0.40), (0.40, 0.30), (0.50, 0.54), 18), mw(0.012, 0.005)) * 0.9)     # the water jet
    S(cv, union(rect(0.20, 0.38, 0.27, 0.80), ell(0.235, 0.38, 0.035, 0.02)), darken(bronze, 0.15), bv=0.01, gl=0.6, sh=0.35)
    S(cv, taper([(0.58, 0.56), (0.56, 0.42), (0.62, 0.30), (0.74, 0.24)], 0.035, 0.016), '#6a4a2a', bv=0.008, gl=0.3, sh=0.35)   # the branch
    S(cv, taper([(0.62, 0.36), (0.50, 0.30)], 0.02, 0.008), '#6a4a2a', bv=0.006, sh=0.3)
    bx, by = 0.60, 0.22                                                          # the bird
    S(cv, union(ell(bx, by, 0.08, 0.05), poly([(bx - 0.06, by), (bx - 0.18, by + 0.06), (bx - 0.15, by - 0.01)]), ell(bx + 0.07, by - 0.04, 0.04)),
      hgrad(lighten(bronze, 0.4), darken(bronze, 0.2), bx - 0.15, bx + 0.1), bv=0.02, gl=0.9, sh=0.4)
    S(cv, poly([(bx + 0.10, by - 0.05), (bx + 0.16, by - 0.03), (bx + 0.10, by - 0.025)]), darken(bronze, 0.3), bv=0.004, sh=0.1)
    D(cv, ell(bx + 0.08, by - 0.05, 0.008), '#1a1410')
    D(cv, arc(bx - 0.01, by - 0.01, 0.05, 0.03, 180, 340, mw(0.01, 0.004)), darken(bronze, 0.3))
    cv.over('#5a3a1a', lines([((bx + 0.17, by - 0.06 - 0.03 * i), (bx + 0.22, by - 0.08 - 0.04 * i)) for i in range(2)], mw(0.008, 0.003)) * 0.6)


# ------------------------------------------------------------------------------------------------ medieval
@tech('medieval', thread=T)
def hz_tech_ingenious_devices(cv):
    # al-Jazari's twin-cylinder pump: a geared wheel turns a crank, a slotted rod drives two pistons
    cog(cv, 0.50, 0.32, 0.20, '#e0b040', teeth=16, hole=0.18)
    S(cv, ell(0.50, 0.32, 0.05), '#8a5a1a', bv=0.01, gl=0.6, sh=0.2)
    S(cv, line([(0.50, 0.32), (0.58, 0.46)], mw(0.03, 0.012)), '#8a6a2a', bv=0.008, gl=0.6, sh=0.3)
    S(cv, ell(0.58, 0.48, 0.022), '#f0d070', bv=0.008, gl=0.8, sh=0.2)
    rod = sub(rrect(0.14, 0.44, 0.86, 0.52, 0.03), rrect(0.44, 0.465, 0.66, 0.495, 0.012))
    S(cv, rod, '#c89a3a', bv=0.012, gl=0.7, sh=0.4)
    for x in (0.20, 0.80):
        S(cv, rect(x - 0.02, 0.50, x + 0.02, 0.62), '#a87a2a', bv=0.006, gl=0.6, sh=0.3)
        S(cv, union(rect(x - 0.08, 0.60, x + 0.08, 0.86), ell(x, 0.86, 0.08, 0.02)), hgrad('#5ad0c8', '#1a6a6a', x - 0.08, x + 0.08), bv=0.02, gl=0.7, sh=0.45)
        D(cv, union(rect(x - 0.085, 0.64, x + 0.085, 0.665), rect(x - 0.085, 0.80, x + 0.085, 0.825)), '#e0b040')
    S(cv, line([(0.28, 0.72), (0.40, 0.72), (0.40, 0.90)], mw(0.022, 0.009)), '#c89a3a', bv=0.006, gl=0.6, sh=0.3)
    S(cv, line([(0.72, 0.72), (0.60, 0.72), (0.60, 0.90)], mw(0.022, 0.009)), '#c89a3a', bv=0.006, gl=0.6, sh=0.3)


# ------------------------------------------------------------------------------------------------ renaissance
@tech('renaissance', thread=T)
def hz_tech_programmable_automata(cv):
    # the pinned cylinder: a brass drum studded with pins lifts a row of levers - a program you can change
    S(cv, poly([(0.08, 0.70), (0.92, 0.70), (0.86, 0.86), (0.14, 0.86)]), vgrad('#7a4a28', '#3a200e', 0.7, 0.86), bv=0.012, gl=0.4, sh=0.45)
    drum = union(rect(0.20, 0.42, 0.80, 0.68), ell(0.80, 0.55, 0.05, 0.13))
    S(cv, drum, vgrad('#fff0a8', '#9a7020', 0.42, 0.68), bv=0.03, gl=0.9, sh=0.4)
    S(cv, ell(0.20, 0.55, 0.05, 0.13), '#d8b050', bv=0.01, gl=0.7, sh=0.2)
    S(cv, ell(0.20, 0.55, 0.015), '#5a4020', bv=0.004, sh=0.1)
    rng = cv.rng
    for i in range(14):
        for j in range(5):
            if rng.random() < 0.45:
                x, y = 0.24 + i * 0.04, 0.45 + j * 0.05
                D(cv, ell(x, y, 0.008), '#5a4020')
                D(cv, ell(x - 0.002, y - 0.002, 0.005), '#fff6d0')
    for i in range(10):                                                       # the ivory levers resting on the pins
        x = 0.25 + i * 0.054
        S(cv, poly([(x - 0.014, 0.12), (x + 0.014, 0.12), (x + 0.012, 0.46 - (i % 3) * 0.015), (x - 0.008, 0.46 - (i % 3) * 0.015)]), '#f2ead6', bv=0.006, gl=0.6, sh=0.3)
    S(cv, rect(0.20, 0.12, 0.80, 0.18), '#5a3018', bv=0.01, gl=0.4, sh=0.4)
    S(cv, line([(0.86, 0.55), (0.94, 0.55), (0.94, 0.42)], mw(0.024, 0.01)), '#c8a040', bv=0.006, gl=0.7, sh=0.3)
    S(cv, ell(0.94, 0.40, 0.025), '#f2ead6', bv=0.008, gl=0.6, sh=0.2)


# ------------------------------------------------------------------------------------------------ industrial
@tech('industrial', thread=T)
def hz_tech_feedback_control(cv):
    # the centrifugal governor: as the engine speeds up, the flying balls rise and close the steam valve
    cx = 0.48
    S(cv, union(rect(cx - 0.20, 0.82, cx + 0.20, 0.88), poly([(cx - 0.10, 0.82), (cx + 0.10, 0.82), (cx + 0.06, 0.74), (cx - 0.06, 0.74)])), '#c8963a', bv=0.012, gl=0.7, sh=0.45)
    S(cv, rect(cx - 0.018, 0.12, cx + 0.018, 0.76), hgrad('#f0d080', '#8a6020', cx - 0.02, cx + 0.02), bv=0.008, gl=0.8, sh=0.35)
    S(cv, ell(cx, 0.12, 0.03), '#c8963a', bv=0.008, gl=0.8, sh=0.2)
    top, collar = (cx, 0.16), 0.52
    for k in (-1, 1):
        ball = (cx + k * 0.26, 0.44)
        mid = (cx + k * 0.13, 0.30)
        S(cv, line([top, ball], mw(0.026, 0.01)), '#3a3e46', bv=0.008, gl=0.6, sh=0.35)
        S(cv, line([mid, (cx + k * 0.025, collar)], mw(0.018, 0.007)), '#3a3e46', bv=0.006, gl=0.6, sh=0.3)
        S(cv, ell(*ball, 0.09), rgrad(ball[0] - 0.03, ball[1] - 0.03, 0.12, '#8a909a', '#141418'), bv=0.04, gl=0.8, sh=0.45)
    S(cv, rect(cx - 0.04, collar - 0.02, cx + 0.04, collar + 0.03), '#c8963a', bv=0.008, gl=0.7, sh=0.3)
    S(cv, line([(cx + 0.04, collar + 0.005), (cx + 0.24, collar + 0.10), (cx + 0.32, collar + 0.10)], mw(0.016, 0.006)), '#3a3e46', bv=0.005, gl=0.6, sh=0.3)
    puffs(cv, [(cx + 0.34, 0.66, 0.04), (cx + 0.38, 0.60, 0.05), (cx + 0.42, 0.52, 0.045)], col='#f0f2f4', a=0.8)


# ------------------------------------------------------------------------------------------------ atomic
@tech('atomic', thread=T)
def hz_tech_numerical_control(cv):
    # a milling head steered by punched tape: the cutter traces a curve in the steel block
    tape = '#f2e6c4'
    loop = bez((0.08, 0.20), (0.04, 0.60), (0.26, 0.44), 20)
    S(cv, line(loop, mw(0.06, 0.024)), tape, bv=0.006, gl=0.3, sh=0.35)
    S(cv, line([(0.08, 0.20), (0.30, 0.18)], mw(0.06, 0.024)), tape, bv=0.006, gl=0.3, sh=0.3)
    holes = [ell(x, y, 0.006) for (x, y) in loop[2:-2:2]] + [ell(x, 0.19 + 0.012 * (i % 2), 0.006) for i, x in enumerate(np.arange(0.11, 0.30, 0.03))]
    cv.over('#3a3020', union(*holes))
    S(cv, rect(0.26, 0.12, 0.40, 0.30), '#5a6470', bv=0.012, gl=0.5, sh=0.4)                      # the tape reader
    D(cv, rect(0.29, 0.16, 0.37, 0.20), '#ffb040')
    S(cv, rect(0.46, 0.08, 0.74, 0.40), vgrad('#a8b4c0', '#5a6470', 0.08, 0.40), bv=0.015, gl=0.5, sh=0.45)      # the head
    cv.over('#3a4450', line([(0.40, 0.21), (0.46, 0.21)], mw(0.014, 0.006)))
    S(cv, rect(0.55, 0.40, 0.65, 0.52), '#8a949e', bv=0.008, gl=0.7, sh=0.3)
    S(cv, union(rect(0.575, 0.52, 0.625, 0.62), poly([(0.575, 0.62), (0.625, 0.62), (0.60, 0.65)])), '#d8dce2', bv=0.006, gl=0.9, sh=0.3)
    cv.over('#3a4450', lines([((0.575, 0.54 + 0.03 * i), (0.625, 0.56 + 0.03 * i)) for i in range(3)], mw(0.006, 0.0025)) * 0.8)
    blk = poly([(0.20, 0.66), (0.80, 0.62), (0.90, 0.70), (0.30, 0.76)])
    S(cv, union(blk, poly([(0.30, 0.76), (0.90, 0.70), (0.90, 0.80), (0.30, 0.86)]), poly([(0.20, 0.66), (0.30, 0.76), (0.30, 0.86), (0.20, 0.76)])),
      '#9aa4ae', bv=0.012, gl=0.6, sh=0.45)
    S(cv, blk, vgrad('#e0e6ec', '#aab4be', 0.62, 0.76), bv=0.008, gl=0.7, sh=0)
    cut = bez((0.28, 0.70), (0.42, 0.62), (0.60, 0.66), 16)
    cv.over('#3a4048', line(cut, mw(0.016, 0.006)) * blk)
    cv.glow(ell(0.60, 0.65, 0.02), '#ffb040', 0.04, 1.0)
    cv.add('#ffd080', lines([((0.60, 0.65), (0.66, 0.60)), ((0.60, 0.65), (0.67, 0.66)), ((0.60, 0.65), (0.64, 0.57))], mw(0.006, 0.0025)) * 0.9)


# ------------------------------------------------------------------------------------------------ information
@tech('information', thread=T)
def hz_tech_microelectromechanical_systems(cv):
    # a silicon comb drive seen under the microscope: two interlocking combs and a folded spring
    cv.glow(rect(0.14, 0.14, 0.86, 0.86), '#7a4ac8', 0.10, 0.35)
    si, si2 = '#dce0e8', '#5e6270'
    S(cv, rect(0.12, 0.20, 0.30, 0.80), si2, bv=0.012, gl=0.5, sh=0.45)           # fixed comb (left)
    for y in np.arange(0.24, 0.78, 0.08):
        S(cv, rect(0.30, y + 0.004, 0.58, y + 0.026), si2, bv=0.004, gl=0.5, sh=0.25)
    S(cv, rect(0.64, 0.26, 0.76, 0.74), si, bv=0.012, gl=0.6, sh=0.45)            # moving shuttle (right)
    for y in np.arange(0.28, 0.74, 0.08):
        S(cv, rect(0.40, y + 0.004, 0.64, y + 0.026), si, bv=0.004, gl=0.6, sh=0.25)
    S(cv, line([(0.70, 0.26), (0.70, 0.16), (0.86, 0.16)], mw(0.016, 0.006)), si, bv=0.004, gl=0.6, sh=0.2)
    S(cv, line([(0.82, 0.16), (0.78, 0.20), (0.86, 0.24), (0.78, 0.28), (0.86, 0.32), (0.78, 0.36), (0.82, 0.40)], mw(0.014, 0.006)), si, bv=0.004, gl=0.6, sh=0.2)
    S(cv, line([(0.70, 0.74), (0.70, 0.84), (0.60, 0.84)], mw(0.016, 0.006)), si, bv=0.004, gl=0.6, sh=0.2)
    for (x, y) in ((0.21, 0.13), (0.21, 0.87), (0.88, 0.12)):
        S(cv, rect(x - 0.05, y - 0.035, x + 0.05, y + 0.035), '#e8c050', bv=0.008, gl=0.9, sh=0.3)
    S(cv, rect(0.53, 0.80, 0.63, 0.88), '#e8c050', bv=0.008, gl=0.9, sh=0.3)


# ------------------------------------------------------------------------------------------------ transhuman
@tech('transhuman', thread=T)
def hz_tech_self_repairing_machines(cv):
    # a robot arm seals a crack in the hull; behind the glowing tool the seam has already closed
    hull = ell(0.75, 1.25, 0.95, 0.75)
    S(cv, hull, vgrad('#f2f4f8', '#8a909c', 0.5, 1.0), bv=0.03, gl=0.6, sh=0.45)
    cv.over('#6a707c', lines([((x, 0.40), (x + 0.10, 1.0)) for x in np.arange(-0.1, 1.0, 0.16)], mw(0.006, 0.0025)) * hull * 0.6)
    crack = [(0.92, 0.70), (0.84, 0.66), (0.80, 0.70), (0.72, 0.64), (0.66, 0.68), (0.58, 0.62)]
    seam = [(0.58, 0.62), (0.50, 0.66), (0.42, 0.61), (0.34, 0.66), (0.24, 0.62)]
    cv.over('#141820', line(crack, mw(0.022, 0.009)) * hull)
    cv.glow(line(seam, mw(0.016, 0.006)) * hull, '#5af0ff', 0.03, 0.6)
    cv.over('#b8f4ff', line(seam, mw(0.012, 0.005)) * hull * 0.8)
    j0, j1, j2, tip = (0.10, 0.08), (0.30, 0.30), (0.50, 0.34), (0.58, 0.56)
    S(cv, rect(0.02, 0.02, 0.18, 0.12), '#5a6070', bv=0.01, gl=0.5, sh=0.4)
    arm_seg(cv, j0, j1, mw(0.07, 0.028), '#e8eaee')
    arm_seg(cv, j1, j2, mw(0.06, 0.024), '#e8eaee')
    arm_seg(cv, j2, tip, mw(0.045, 0.018), '#c8ccd4')
    D(cv, ell(0.40, 0.32, 0.012), '#e8a030')
    cv.glow(ell(tip[0], tip[1] + 0.03, 0.03), '#5af0ff', 0.07, 1.0)
    cv.add('#ffffff', ell(tip[0], tip[1] + 0.03, 0.018))
    cv.add('#a8f8ff', lines([((tip[0], tip[1] + 0.03), (tip[0] + dx, tip[1] + 0.03 + dy)) for dx, dy in ((0.06, -0.02), (0.05, 0.05), (-0.04, 0.05), (0.07, 0.02))], mw(0.006, 0.0025)) * 0.9)


if __name__ == '__main__':
    run('icons_r11_tech_rr', ICONS, 'r11_tech_rr', procs=4)
