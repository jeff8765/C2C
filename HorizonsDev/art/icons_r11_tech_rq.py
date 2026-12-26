"""Round 11 "Grandeur" - technology icons of thread RQ (the Quest), painter r11-art-t2.

    python icons_r11_tech_rq.py [ids] [--procs 4]      -> art/out/r11_tech_rq/
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
T = 'RQ'


def gauge(cv, cx, cy, r, ang=-30, face='#f4f0e2', rim=BRASS):
    """a round pressure gauge with its needle"""
    S(cv, ell(cx, cy, r), rim, bv=r * 0.25, gl=0.8, sh=0.4)
    S(cv, ell(cx, cy, r * 0.82), face, bv=r * 0.1, gl=0.3, sh=0, ol=0.4)
    cv.over('#3a3a3a', lines([((cx + r * 0.62 * math.cos(math.radians(a)), cy + r * 0.62 * math.sin(math.radians(a))),
                               (cx + r * 0.74 * math.cos(math.radians(a)), cy + r * 0.74 * math.sin(math.radians(a)))) for a in range(135, 406, 30)], mw(0.007, 0.003)))
    cv.over('#c83a2a', arc(cx, cy, r * 0.68, r * 0.68, 345, 405, mw(0.012, 0.005)) * 0.8)
    a = math.radians(ang)
    S(cv, taper([(cx, cy), (cx + r * 0.66 * math.cos(a), cy + r * 0.66 * math.sin(a))], r * 0.12, r * 0.03), '#1a1a1a', bv=0.003, gl=0.3, sh=0.2)
    S(cv, ell(cx, cy, r * 0.08), '#3a3a3a', bv=0.004, gl=0.6, sh=0)


def iceberg(cv, pts, col='#eef6fc'):
    m = poly(pts)
    S(cv, m, vgrad('#ffffff', '#a8c8dc', min(p[1] for p in pts), max(p[1] for p in pts)), bv=0.02, gl=0.6, sh=0.35)
    return m


# ------------------------------------------------------------------------------------------------ industrial
@tech('industrial', thread=T)
def hz_tech_pressure_physiology(cv):
    # a riveted steel pressure chamber with its porthole and the great gauge: what pressure does to the body
    body = union(rect(0.20, 0.44, 0.80, 0.80), ell(0.20, 0.62, 0.08, 0.18), ell(0.80, 0.62, 0.08, 0.18))
    S(cv, body, vgrad('#b8c0c8', '#4a525c', 0.44, 0.80), bv=0.04, gl=0.6, sh=0.45)
    cv.over('#3a424c', union(*[ell(x, y, 0.007) for x in np.arange(0.22, 0.80, 0.04) for y in (0.47, 0.77)]) * 0.9)
    for x in (0.34, 0.66):
        D(cv, rect(x - 0.008, 0.44, x + 0.008, 0.80), '#6a727c')
    S(cv, ell(0.50, 0.62, 0.09), '#c8963a', bv=0.02, gl=0.8, sh=0.3)
    S(cv, ell(0.50, 0.62, 0.065), rgrad(0.48, 0.60, 0.08, '#fff2c0', '#c88a3a'), bv=0.01, gl=0.9, sh=0, ol=0.5)
    cv.over('#5a3a2a', union(ell(0.51, 0.60, 0.022), rect(0.48, 0.62, 0.54, 0.68)) * ell(0.50, 0.62, 0.065) * 0.6)       # a head and shoulders inside
    for x in (0.30, 0.70):
        S(cv, rect(x - 0.03, 0.80, x + 0.03, 0.88), '#3a3e46', bv=0.006, gl=0.4, sh=0.4)
    S(cv, line([(0.58, 0.44), (0.58, 0.32)], mw(0.02, 0.008)), '#8a929c', bv=0.004, gl=0.6, sh=0.3)
    gauge(cv, 0.58, 0.22, 0.13, ang=-20)
    for (x, y, r) in ((0.30, 0.36, 0.02), (0.26, 0.28, 0.015), (0.31, 0.20, 0.012)):
        S(cv, ring(x, y, r, r, mw(0.008, 0.003)), '#d8f0ff', bv=0.003, gl=0.9, sh=0, ol=0.3)


@tech('industrial', thread=T)
def hz_tech_polar_exploration(cv):
    # a wooden ship frozen into the pack, the aurora overhead, a dog sledge on the ice
    for i, (x, c) in enumerate(((0.30, '#50f0a0'), (0.55, '#40d890'), (0.78, '#70f0c0'))):
        cur = poly([(x - 0.16, 0.06), (x + 0.10, 0.04), (x + 0.04, 0.34), (x - 0.20, 0.36)])
        cv.add(c, blur(cur, 0.03) * np.clip((YN - 0.04) / 0.32, 0, 1) * 0.85)
    cv.over(vgrad('#e8f2f8', '#a8c4d4', 0.62, 1.0), band(0.64, 1.02))
    hull = poly([(0.16, 0.58), (0.80, 0.56), (0.74, 0.68), (0.24, 0.70)])
    S(cv, hull, vgrad('#6a4a30', '#2a1a10', 0.56, 0.70), bv=0.015, gl=0.3, sh=0.4)
    D(cv, rect(0.18, 0.58, 0.78, 0.60), '#c8a878')
    for x, h in ((0.30, 0.40), (0.48, 0.46), (0.64, 0.38)):                       # bare masts and yards
        S(cv, rect(x - 0.012, 0.58 - h, x + 0.012, 0.58), '#5a3a22', bv=0.004, gl=0.4, sh=0.3)
        for t in (0.25, 0.55):
            S(cv, rect(x - 0.08 + 0.02 * t, 0.58 - h * (1 - t) - 0.008, x + 0.08 - 0.02 * t, 0.58 - h * (1 - t) + 0.008), '#5a3a22', bv=0.003, sh=0.2)
    cv.over('#2a1a10', lines([((0.30, 0.18), (0.48, 0.12)), ((0.48, 0.12), (0.64, 0.20)), ((0.64, 0.20), (0.84, 0.54)), ((0.30, 0.18), (0.14, 0.56))], mw(0.005, 0.002)) * 0.7)
    for pts in ([(0.04, 0.72), (0.18, 0.62), (0.30, 0.68), (0.26, 0.76), (0.06, 0.78)], [(0.60, 0.70), (0.74, 0.62), (0.92, 0.66), (0.96, 0.74), (0.70, 0.76)],
                [(0.10, 0.86), (0.22, 0.80), (0.36, 0.84), (0.30, 0.92), (0.12, 0.92)]):
        iceberg(cv, pts)
    sx, sy = 0.50, 0.86                                                            # the sledge and its dogs
    S(cv, poly([(sx, sy - 0.03), (sx + 0.12, sy - 0.03), (sx + 0.12, sy), (sx, sy)]), '#8a5a30', bv=0.006, gl=0.4, sh=0.3)
    cv.over('#3a2a1a', line([(sx - 0.02, sy + 0.01), (sx + 0.14, sy + 0.01)], mw(0.008, 0.003)))
    for i in range(3):
        dx = sx - 0.06 - i * 0.07
        S(cv, union(ell(dx, sy - 0.01, 0.025, 0.014), ell(dx - 0.025, sy - 0.025, 0.012)), '#4a4a50', bv=0.004, gl=0.3, sh=0.25)
        cv.over('#2a2a2a', lines([((dx - 0.012, sy), (dx - 0.014, sy + 0.02)), ((dx + 0.015, sy), (dx + 0.017, sy + 0.02))], mw(0.006, 0.0025)))
    thin(cv, line([(sx, sy - 0.015), (sx - 0.22, sy - 0.015)], mw(0.005, 0.002)), '#2a2a2a', sh=0)


# ------------------------------------------------------------------------------------------------ atomic
@tech('atomic', field='orbit', thread=T, limb_y=0.90)
def hz_tech_stratospheric_ballooning(cv):
    # a tall silver balloon in the dark-blue stratosphere, its sealed round gondola hanging far below
    cv.over(vgrad('#0a1440', '#3a6ab0', 0.0, 0.9), band(-1, 0.90) * 0.55)
    cx = 0.48
    env = poly([(cx + 0.17 * math.sin(math.pi * t) ** 0.8 * (1.1 - 0.5 * t), 0.06 + 0.56 * t) for t in np.linspace(0, 1, 30)] +
               [(cx - 0.17 * math.sin(math.pi * t) ** 0.8 * (1.1 - 0.5 * t), 0.06 + 0.56 * t) for t in np.linspace(1, 0, 30)])
    S(cv, env, hgrad('#ffffff', '#7a8494', cx - 0.18, cx + 0.18), bv=0.04, gl=0.9, sh=0.4)
    cv.over('#a8b0bc', lines([((cx + k * 0.06, 0.12), (cx + k * 0.02, 0.60)) for k in (-2, -1, 0, 1, 2)], mw(0.005, 0.002)) * env * 0.6)
    cv.over('#c8ccd4', lines([((cx, 0.62), (cx - 0.04, 0.70)), ((cx, 0.62), (cx + 0.04, 0.70))], mw(0.005, 0.002)))
    S(cv, ell(cx, 0.76, 0.065), rgrad(cx - 0.02, 0.74, 0.08, '#e8ecf0', '#5a6270'), bv=0.025, gl=0.9, sh=0.4)
    D(cv, ell(cx + 0.02, 0.76, 0.018), '#2a3a5a')
    D(cv, rect(cx - 0.065, 0.755, cx + 0.065, 0.765), '#8a6a2a')


@tech('atomic', thread=T)
def hz_tech_bathyscaphes(cv):
    # a bathyscaphe in the black deep: the long petrol float above, the steel sphere below, its lamps on a smoking vent
    cv.over(vgrad('#0a2a3a', '#02060c', 0.0, 1.0), rect(-1, -1, 2, 2) * 0.85)
    S(cv, poly([(0.70, 0.94), (0.76, 0.56), (0.80, 0.52), (0.86, 0.56), (0.90, 0.94)]), vgrad('#5a4a3a', '#2a2018', 0.5, 0.94), bv=0.015, gl=0.2, sh=0.4)
    puffs(cv, [(0.82, 0.46, 0.045), (0.84, 0.36, 0.06), (0.80, 0.24, 0.07), (0.84, 0.12, 0.07)], col='#2a2a30', a=0.85)
    cv.glow(ell(0.80, 0.53, 0.03), '#ff8a30', 0.03, 0.6)
    float_ = union(ell(0.42, 0.36, 0.34, 0.11), rect(0.36, 0.20, 0.48, 0.28))
    S(cv, float_, vgrad('#e8e8e0', '#7a7a74', 0.20, 0.47), bv=0.03, gl=0.6, sh=0.4)
    D(cv, rect(0.10, 0.37, 0.76, 0.39), '#c8a03a')
    for x in (0.34, 0.50):
        S(cv, rect(x - 0.012, 0.46, x + 0.012, 0.54), '#5a5e66', bv=0.004, gl=0.5, sh=0.3)
    S(cv, ell(0.42, 0.60, 0.10), rgrad(0.39, 0.57, 0.12, '#8a96a4', '#2a323c'), bv=0.035, gl=0.8, sh=0.4)
    S(cv, ell(0.46, 0.62, 0.025), '#ffe8a0', bv=0.006, gl=0.9, sh=0, ol=0.6)
    for (x, y) in ((0.62, 0.50), (0.24, 0.50)):
        glowdot(cv, x, y, 0.015, '#fff6c8', 0.9)
    cv.add('#fff6c8', blur(poly([(0.62, 0.50), (0.86, 0.62), (0.76, 0.76)]), 0.03) * 0.3)


# ------------------------------------------------------------------------------------------------ information
@tech('information', thread=T)
def hz_tech_analog_missions(cv):
    # a two-storey white habitat on red desert ground, a crew member in a mock pressure suit beside it
    cv.over(vgrad('#8ab8d8', '#e8d0b0', 0.0, 0.62), band(-1, 0.62))
    cv.over(vgrad('#c8603a', '#7a3418', 0.60, 1.0), poly([(-0.1, 0.62), (0.3, 0.58), (0.7, 0.64), (1.1, 0.60), (1.1, 1.1), (-0.1, 1.1)]))
    S(cv, poly([(0.70, 0.62), (0.80, 0.52), (0.92, 0.62)]), '#a84a28', bv=0.01, gl=0.2, sh=0.3)
    hab = union(rect(0.10, 0.44, 0.62, 0.80), ell(0.36, 0.44, 0.26, 0.10) * band(-9, 0.44), ell(0.36, 0.80, 0.26, 0.04))
    S(cv, hab, hgrad('#ffffff', '#a8acb4', 0.10, 0.62), bv=0.03, gl=0.6, sh=0.45)
    D(cv, rect(0.10, 0.60, 0.62, 0.615), '#c8ccd4')
    for x in (0.18, 0.28, 0.38, 0.48):
        S(cv, ell(x, 0.52, 0.022), '#8ac8f0', bv=0.006, gl=0.9, sh=0, ol=0.6)
    S(cv, union(rect(0.16, 0.66, 0.28, 0.80), ell(0.22, 0.66, 0.06, 0.03)), '#8a929c', bv=0.008, gl=0.5, sh=0.2)   # the airlock
    S(cv, ell(0.22, 0.68, 0.018), '#8ac8f0', bv=0.004, gl=0.9, sh=0, ol=0.5)
    S(cv, ell(0.48, 0.70, 0.022), '#8ac8f0', bv=0.006, gl=0.9, sh=0, ol=0.6)
    S(cv, line([(0.30, 0.34), (0.30, 0.22)], mw(0.01, 0.004)), '#8a929c', bv=0.003, gl=0.5, sh=0.2)
    S(cv, ell(0.30, 0.22, 0.03, 0.012), '#d8dce2', bv=0.004, gl=0.6, sh=0.2)
    person(cv, 0.72, 0.88, 0.38, d=-1, pose='walk', coat='#eef0f2', legs='#dcdfe4', head='spacehelm')
    S(cv, rect(0.75, 0.62, 0.81, 0.72), '#d8dce2', bv=0.006, gl=0.5, sh=0.2)


if __name__ == '__main__':
    run('icons_r11_tech_rq', ICONS, 'r11_tech_rq', procs=4)
